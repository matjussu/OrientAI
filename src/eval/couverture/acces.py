"""Test d'accès d'un lot de couverture (METHODE.md, règle 1), générique : hors ligne, aucun modèle (lot L0 de la couverture
totale, ordre 2026-10-27-0900). Tiré de `docs/domaines/eco_gestion/lot1/mesures/acces_eco.py` et `acces_tableau.py`.

Un lot écrit une SPÉCIFICATION (JSON) au lieu d'un script :
- `categories` : nom -> condition SQL sur `formation f` (les fiches d'un type visé) ;
- `temoins` : nom -> condition SQL ; le témoin est le plus petit id qui la remplit, tiré de la base, jamais tapé
  (règle 13 iii) ; absent de la base, ses cas sont « non joués » ;
- `standard` : types pour lesquels les quatre formulations de METHODE.md sont produites d'office (nom complet, sigle,
  « c'est quoi X », « X ça mène où ») : `{"type", "nom", "sigle", "categorie", "temoin", "mention", "filtre_types"}` ;
- `cas` : cas écrits à la main, `{"type", "formulation", "outil", "arguments", "vise"}` ; dans `arguments`, la chaîne
  « $temoin:NOM » est remplacée par l'id du témoin ;
- `acceptes` : `[{"type", "outil", "decision"}]`, les cases « pas encore relié » explicitement acceptées ;
- `hors_perimetre` : préfixes de type pour lesquels une recherche doit porter la note de domaine non couvert ;
- `types_neufs` (lot L4) : la base porte des types que `src/v2` ne connaît pas encore (ni filtrables ni exclus) et
  refuserait d'ouvrir (`outils.verifier_types`) ; `true` pose le levier existant `ORIENTIA_SABOTAGE_V2=types_figes` pour
  ce jeu seulement, et l'écrit dans la sortie. Un cas ne filtre jamais par un type neuf (le schéma le refuserait) ;
- `l4` (train P2, v2s) : les outils sont construits avec les types du lot L4 filtrables (`Outils(l4=True)`), sans levier ;
  vrai par défaut (la version servie), faux par défaut avec `types_neufs` (le jeu du lot L4 rejoué tel quel) ; écrit dans
  la sortie.

Verdicts (écrits avant de lire les sorties, ceux du test éco) :
- recherche ou fiche (un type visé) : VERT si au moins une fiche du type visé est rendue, ROUGE sinon ou sur erreur ;
- metiers et suites : ROUGE sur erreur ou refus ; ROUGE si une prépa reçoit la chaîne des voies scientifiques (témoin
  B118) ; « pas encore relié » : ACCEPTÉ si le cas est dans `acceptes`, ROUGE sinon ; VERT sinon ;
- hors périmètre : VERT si la note de domaine non couvert est rendue (recherches) ;
- un ROUGE déjà ROUGE avant (même cas, sortie « avant ») est PRÉ-EXISTANT : il ne vient pas du lot.

    python -m src.eval.couverture.acces jouer <spec.json> <base.sqlite> <sortie.json>     # sous unshare -rn
    python -m src.eval.couverture.acces tableau <spec.json> <avant.json> <apres.json> <sortie.md>
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
from pathlib import Path

# V3b (C5, 18/11) : fiches d'école `univ:e…` (et les autres `univ:`) et fiches de concours `concours:<clé>`.
MOTIF_ID = re.compile(r"(?:psup|psup_app|mm):[0-9A-Z]+|univ:[0-9a-z]+|concours:[a-z_]+")
VOIES_SCIENTIFIQUES = re.compile(r"étoilées|MP\*|X-ENS|Mines-Ponts|voies scientifiques")
NOTE_NON_COUVERT = "que par des formations rattachées à un domaine couvert"


def cas_standard(t: dict) -> list[dict]:
    """Les quatre formulations de METHODE.md (règle 1), et leurs variantes d'outil, pour un type."""
    vise, nom, sigle = t["categorie"], t["nom"], t.get("sigle")
    filtre = {"types": t["filtre_types"]} if t.get("filtre_types") else {}
    # Lot L2 : un master se cherche par `chercher_masters` et sa mention (`"masters": true` dans la spécification).
    recherche = ({"formulation": "nom complet", "outil": "chercher_masters",
                  "arguments": {"mention_contient": t.get("intitule_contient", nom)}, "vise": vise} if t.get("masters") else
                 {"formulation": "nom complet", "outil": "chercher_formations",
                  "arguments": {**filtre, "intitule_contient": t.get("intitule_contient", nom)}, "vise": vise})
    c = [recherche,
         {"formulation": "nom complet", "outil": "trouver_formation", "arguments": {"texte": nom}, "vise": vise}]
    if sigle:
        c.append({"formulation": "sigle", "outil": "trouver_formation", "arguments": {"texte": sigle}, "vise": vise})
    if t.get("temoin"):
        c += [{"formulation": "« c'est quoi » (fiche)", "outil": "lire_fiche",
               "arguments": {"id": f"$temoin:{t['temoin']}", "detail": True}, "vise": vise},
              {"formulation": "« ça mène où » (fiche)", "outil": "metiers", "arguments": {"id": f"$temoin:{t['temoin']}"},
               "vise": None}]
    c.append({"formulation": "« ça mène où » (mention)", "outil": "metiers",
              "arguments": {"mention": t.get("mention", nom)}, "vise": None})
    return [{"type": t["type"], **x} for x in c]


def preparer(spec: dict, con: sqlite3.Connection) -> tuple[dict, dict, list[dict], list[dict]]:
    """Catégories, témoins, cas à jouer, cas non joués (témoin absent de la base)."""
    # « ids:a,b » : une catégorie d'identifiants hors de la table formation (fiches de concours, V3b, 18/11).
    cat = {k: (set(w[4:].split(",")) if w.startswith("ids:") else
               {r[0] for r in con.execute(f"SELECT f.id FROM formation f WHERE {w}")}) for k, w in spec["categories"].items()}
    tem = {}
    for k, w in spec.get("temoins", {}).items():
        r = con.execute(f"SELECT f.id FROM formation f WHERE {w} ORDER BY f.id LIMIT 1").fetchone()
        tem[k] = r[0] if r else None
    tous = [c for t in spec.get("standard", []) for c in cas_standard(t)] + list(spec.get("cas", []))
    jouer, non_joues = [], []
    for c in tous:
        if c["vise"] is not None and c["vise"] not in cat:
            raise ValueError(f"catégorie inconnue {c['vise']!r} ({c['type']}, {c['formulation']})")
        texte = json.dumps(c["arguments"], ensure_ascii=False)
        absents = [n for n in re.findall(r"\$temoin:([\w-]+)", texte) if tem.get(n) is None]
        if absents:
            non_joues.append(c)
            continue
        args = json.loads(re.sub(r"\$temoin:([\w-]+)", lambda m: tem[m.group(1)], texte))
        jouer.append({**c, "arguments": args})
    if not jouer:
        raise ValueError("aucun cas jouable : le test d'accès porterait sur zéro cas")
    return cat, tem, jouer, non_joues


def outils_servis(base: str, perimetre: bool = True, l4: bool = True):
    """Activation des outils de la version servie (conversation, fil, métiers v0.6, lot v2, périmètre si le code l'a).
    `perimetre=False` (clé `"perimetre": false` de la spécification) : sans la phrase de périmètre, pour une base que le
    code servi refuse d'ouvrir tant que src/v2 ne connaît pas ses domaines (lot L1, B180) ; écrit dans la sortie."""
    from src.v2.outils import Outils
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=l4)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    if perimetre and hasattr(o, "activer_perimetre"):
        o.activer_perimetre()
    return o


def jouer(spec_chemin: str, base: str, sortie: str) -> int:
    from src.v2 import outils as mod
    from src.v2.pipeline import EtatConversation
    spec = json.loads(Path(spec_chemin).read_text(encoding="utf-8"))
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    cat, tem, cas, non_joues = preparer(spec, con)
    if spec.get("types_neufs"):
        os.environ["ORIENTIA_SABOTAGE_V2"] = "types_figes"
    if spec.get("types_neufs") and spec.get("l4"):
        raise ValueError("types_neufs et l4 s'excluent : le levier masquerait ce que la v2s doit prouver")
    o = outils_servis(base, spec.get("perimetre", True), bool(spec.get("l4", not spec.get("types_neufs"))))
    out = []
    for c in cas:
        try:
            r = o.executer(c["outil"], json.dumps(c["arguments"], ensure_ascii=False), EtatConversation())
            t, err = r.texte, None
        except Exception as e:  # noqa: BLE001 - une exception est une sortie du test, pas une panne du test
            t, err = "", f"{type(e).__name__}: {e}"
        rendus = set(MOTIF_ID.findall(t))
        out.append({**c, "erreur": err, "fiches_rendues": len(rendus),
                    "du_type_vise": len(rendus & cat[c["vise"]]) if c["vise"] else None,
                    "dit_voies_scientifiques": bool(VOIES_SCIENTIFIQUES.search(t)),
                    "note_domaine_non_couvert": NOTE_NON_COUVERT in t, "pas_encore_relie": "pas encore relié" in t or "Pas de métiers dans les sources" in t,
                    "texte": t})
    racine = str(Path(mod.__file__).parents[2])
    Path(sortie).write_text(json.dumps(
        {"lot": spec.get("lot"), "code": mod.__file__.replace(racine, "<racine>"), "base": base, "temoins": tem,
         "perimetre_active": spec.get("perimetre", True), "types_neufs": bool(spec.get("types_neufs")),
         "l4": bool(spec.get("l4", not spec.get("types_neufs"))),
         "categories": {k: len(v) for k, v in cat.items()}, "cas": out,
         "non_joues": [{"type": c["type"], "formulation": c["formulation"], "outil": c["outil"]} for c in non_joues]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"cas": len(out), "non_joues": len(non_joues), "categories": {k: len(v) for k, v in cat.items()}},
                     ensure_ascii=False))
    return 0


def verdict(x: dict, spec: dict) -> str:
    t = x["erreur"] or x["texte"]
    if x["erreur"] or t.startswith("erreur"):
        return "ROUGE (erreur ou refus)"
    if x["vise"]:
        return "VERT" if x["du_type_vise"] else "ROUGE (0 du type visé)"
    if x["dit_voies_scientifiques"]:
        return "ROUGE (chaîne des voies scientifiques)"
    if any(x["type"].startswith(p) for p in spec.get("hors_perimetre", [])) and x["outil"] != "metiers":
        return "VERT (note du domaine non couvert)" if x["note_domaine_non_couvert"] else "ROUGE (aucune note)"
    if x["pas_encore_relie"]:
        acc = {(a["type"], a["outil"]): a["decision"] for a in spec.get("acceptes", [])}
        cle = (x["type"], x["outil"])
        return f"ACCEPTÉ ({acc[cle]})" if cle in acc else "ROUGE (pas encore relié)"
    return "VERT"


def _court(x: dict | None) -> str:
    if x is None:
        return "non joué (fiche absente de la base)"
    t = (x["erreur"] or x["texte"]).replace("\n", " ").replace("|", "/")
    n = f"{x['du_type_vise']}/{x['fiches_rendues']} du type visé ; " if x["vise"] else ""
    return n + t[:90]


def cle_cas(x: dict) -> tuple:
    return x["type"], x["formulation"], x["outil"], json.dumps(x["arguments"], sort_keys=True, ensure_ascii=False)


def tableau(spec_chemin: str, avant: str, apres: str, sortie: str) -> int:
    spec = json.loads(Path(spec_chemin).read_text(encoding="utf-8"))
    a, b = json.loads(Path(avant).read_text(encoding="utf-8")), json.loads(Path(apres).read_text(encoding="utf-8"))
    par_avant = {cle_cas(x): x for x in a["cas"]}
    lignes = ["| type | outil | formulation | avant | après | verdict après |", "|---|---|---|---|---|---|"]
    comptes: dict[str, int] = {}
    for x in b["cas"]:
        v = verdict(x, spec)
        av = par_avant.get(cle_cas(x))
        if v.startswith("ROUGE") and av is not None and verdict(av, spec).startswith("ROUGE"):
            v = "PRÉ-EXISTANT (" + v + ", déjà rouge avant le lot)"
        comptes[v.split(" ")[0]] = comptes.get(v.split(" ")[0], 0) + 1
        lignes.append(f"| {x['type']} | {x['outil']} | {x['formulation']} | {_court(av)} | {_court(x)} | {v} |")
    entete = [f"Avant : code `{a['code']}` sur `{a['base']}` ; après : code `{b['code']}` sur `{b['base']}`.",
              f"Cas joués après : {len(b['cas'])} ; verdicts : {json.dumps(comptes, ensure_ascii=False)}.", ""]
    Path(sortie).write_text("\n".join(entete + lignes) + "\n", encoding="utf-8")
    print(json.dumps(comptes, ensure_ascii=False))
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["jouer"] and len(argv) == 4:
        return jouer(*argv[1:])
    if argv[:1] == ["tableau"] and len(argv) == 5:
        return tableau(*argv[1:])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
