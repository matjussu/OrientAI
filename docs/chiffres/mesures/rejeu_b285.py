"""Rejeu de B285 (secours sans perte) et du jeton de citation sur les 24 tours de l'éclaireur, avec le code de la branche
(preuve demandée par Jarvis le 28/10). 0 USD, aucune base chargée : seules les fiches citées par les traces sont lues,
en lecture seule.

Pour chaque tour qui a un brouillon, le texte que le nettoyage a reçu (1er brouillon en cas de secours, sinon le
dernier) passe par les fonctions servies, dans l'ordre du pipeline (`_nettoyer` puis `_fin`) :
`chiffres.controler` -> `retirer_phrases_marquees(phrases_a_retirer)` -> `nommer` -> `rendre` -> `retirer_fragments`.
Valeurs, identifiants rendus et textes d'outils cumulés sur la conversation jusqu'au tour, comme `EtatConversation`.
Le code d'avant B285 est rejoué de même, en retirant aussi les valeurs hors proposition et les jetons invalides.

Contrôle des paires, indépendant de `nommer` : pour chaque valeur hors proposition gardée, le premier nom écrit après
elle dans sa proposition doit être celui de SA formation, recalculé ici depuis la fiche (établissement et commune).
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_b285.py
"""
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
FICHIERS = ["results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__lot_v2.jsonl"]


def fiches(ids: set[str]) -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    q = ",".join("?" * len(ids))
    communes = {}
    for i, c in con.execute(f"SELECT id, commune FROM lieu WHERE id IN ({q}) ORDER BY id, rang", sorted(ids)):
        communes.setdefault(i, c)
    return {i: {"id": i, "intitule": t, "etablissement": e, "type": ty, "espace": es, "specialite": sp,
                "commune": communes.get(i)}
            for i, t, e, ty, es, sp in con.execute(
                f"SELECT id, intitule, etablissement, type, espace, specialite FROM formation WHERE id IN ({q})",
                sorted(ids))}


def nom_attendu(f: dict) -> str:
    """Recalculé ici, sans `nom_court` : l'établissement, et la commune s'il ne la contient pas."""
    e, c = f.get("etablissement") or "", f.get("commune") or ""
    return e if not c or c.lower() in e.lower() else f"{e}, {c}"


def main() -> int:
    lignes = [json.loads(x) for f in FICHIERS for x in (RACINE / f).read_text(encoding="utf-8").splitlines()]
    ids = {v["id"] for x in lignes for o in x["trace"]["outils"] for v in (o.get("valeurs") or [])}
    ids |= {i for x in lignes for o in x["trace"]["outils"] for i in (o.get("ids_rendus") or [])}
    par_id = fiches({i for i in ids if not ch.est_ensemble(i)})
    par_conv = defaultdict(list)
    for f, x in ((f, json.loads(l)) for f in FICHIERS for l in (RACINE / f).read_text(encoding="utf-8").splitlines()):
        par_conv[(f.split("/")[2], x["id"])].append(x)
    n, retirees, details = Counter(), [], []
    for (_, cid), xs in par_conv.items():
        valeurs, rendus, textes = [], [], []
        for x in sorted(xs, key=lambda y: y["turn"]):
            t = x["trace"]
            for o in t["outils"]:
                valeurs += o.get("valeurs") or []
                rendus += [i for i in (o.get("ids_rendus") or []) if i not in rendus]
                if o.get("texte") and not o.get("erreur"):
                    textes.append(o["texte"])
            b = [y for y in t["brouillons"] if y]
            if not b:
                continue
            texte = b[0] if t.get("secours") == "brouillon" else b[-1]
            v = ch.controler(texte, valeurs, None, rendus, par_id, textes)
            n["tours"] += 1
            # code d'avant B285 : tout relevé retire sa phrase
            avant = dict(v, valeurs_hors_phrase=v["valeurs_hors_phrase"] + v["valeurs_a_nommer"])
            fautifs = [x["jeton"] for x in v["jetons_invalides"]]
            p_avant = ch.phrases_a_retirer(avant, valeurs, None)
            n["phrases_retirees_avant"] += len(ch.retirer_phrases_marquees(
                texte, lambda ph: p_avant(ph) or any(j in ph for j in fautifs))[1])
            # B285
            net, r = ch.retirer_phrases_marquees(texte, ch.phrases_a_retirer(v, valeurs, None))
            nomme, noms = ch.nommer(net, valeurs, rendus, par_id)
            servi, ecrites, invalides = ch.rendre(nomme, valeurs, rendus, par_id, textes)
            servi, fragments = ch.retirer_fragments(servi)
            n["phrases_retirees_b285"] += len(r) + len(fragments)
            n["noms_ecrits"] += len(noms)
            n["jetons_invalides_fiche"] += sum(1 for j in invalides if not ch._non_rendu(j))
            n["citations"] += servi.count("» (selon ")
            n["paires_suspectes_retirees"] += len(v["valeurs_hors_phrase"])
            for ph in r + fragments:
                motif = ("chiffre libre" if ch.libres(ph, valeurs, None) else
                         "lieu concurrent" if any(x["jeton"] in ph for x in v["lieux_concurrents"]) else
                         "paire suspecte" if any(x["jeton"] in ph for x in v["valeurs_hors_phrase"]) else "fragment")
                retirees.append({"tour": f"{cid}.{x['turn']}", "motif": motif, "phrase": ph})
            # contrôle des paires, indépendant de `nommer`
            for ligne in nomme.split("\n"):
                for prop in re.split(r"(?<=[;.!?])\s+", ligne):
                    gardes = {h["jeton"] for h in ch.valeurs_hors_phrase(prop, valeurs) if not h["suspect"]}
                    for m in ch.VALEUR.finditer(prop):
                        if m.group(0) not in gardes or ch.resoudre(m.group(1), ch.analyser(m.group(2))[0],
                                                                   valeurs)[0] is None:
                            continue
                        apres = prop[m.end():]
                        candidats = [(apres.find(f"({nn['nom']})"), nn["nom"]) for nn in noms
                                     if f"({nn['nom']})" in apres]
                        if not candidats:
                            n["paires_sans_nom"] += 1
                            details.append({"tour": f"{cid}.{x['turn']}", "defaut": "sans nom", "prop": prop})
                            continue
                        premier = min(candidats)[1]
                        n["paires_controlees"] += 1
                        if premier != nom_attendu(par_id[m.group(1)]) and premier not in ch.nom(m.group(1), par_id):
                            n["paires_fausses"] += 1
                            details.append({"tour": f"{cid}.{x['turn']}", "defaut": "nom d'une autre formation",
                                            "prop": prop, "nom": premier})
    sortie = {"comptes": dict(n), "phrases_retirees": retirees, "defauts_paires": details}
    (Path(__file__).resolve().parent / "rejeu_b285.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                                      encoding="utf-8")
    print(json.dumps(dict(n), ensure_ascii=False, indent=1))
    for r in retirees:
        print(r["tour"], r["motif"], "|", r["phrase"][:150])
    for d in details:
        print(d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
