"""Lecture de l'essai d'autres modèles (ordre 2026-11-02-1825), sans modèle : chiffres par bras, temps par rôle, filtre B,
réponses pour Matteo, dossier à l'aveugle. Réunit les bras `prod` et `a1` de l'éclaireur A (référence, non rejouée) et les
bras `l4`, `f`, `m` de ce banc. Définitions : `docs/un_coup/rapport/lire.py`.

Lancement : `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/modeles/lire_modeles.py <dossier de la clé>` ; puis, une fois
la lecture figée, le même avec `--filtre` en plus, qui ne joue que le filtre B.
Sorties, dans `results/un_coup/2026-11-02_modeles/` : `lire.txt`, `lire.json`, `filtre_b.txt`, `filtre_b.json`, `reponses.json`,
`aveugle/`. La clé de l'aveugle s'écrit à part, dans le dossier passé en argument, tant que la lecture n'est pas figée.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import random
import re
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path.insert(0, str(DEPOT))
REF = DEPOT / "results/un_coup/2026-11-02_eclaireur_a"
ICI_R = DEPOT / "results/un_coup/2026-11-02_modeles"
B = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/prototype-b"
BRAS = ("prod", "a1", "l4", "f", "m")
NOMS = {"prod": "prod v2t (GLM 5.3, Scaleway)", "a1": "A, GLM 5.3 avec réflexion (Scaleway)",
        "l4": "Mistral Large 4 (high)", "f": "GLM 5.3 Flash (high)", "m": "plan GLM 5.3, rédaction Flash (high)"}
LETTRES = "ABCDE"
GRAINE = 20261102
CONNAISSANCE = "chercher_connaissance"


def _lire():
    s = importlib.util.spec_from_file_location("lire_a", DEPOT / "docs/un_coup/rapport/lire.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    m.BRAS, m.NOMS = BRAS, NOMS
    return m


def charger() -> list[dict]:
    ref = [t for t in map(json.loads, (REF / "tours.jsonl").read_text().splitlines()) if t["bras"] in ("prod", "a1")]
    return ref + [json.loads(x) for x in (ICI_R / "tours.jsonl").read_text().splitlines()]


def recherches_modele(t: dict) -> list[str]:
    return [o["nom"] for o in t["trace"].get("outils") or [] if o.get("execute") and not o.get("erreur")
            and o["nom"] != "mettre_a_jour_profil" and not o.get("par_le_code")]


def temps_par_role(tours: list[dict]) -> list[str]:
    out = ["| Bras | Appel | n | Durée médiane ; max (s) | Sortie moyenne | Réflexion moyenne | Cache moyen |", "|---|---|---|---|---|---|---|"]
    for b in BRAS:
        par = {}
        for t in tours:
            if t["bras"] == b and not t.get("erreur"):
                for a in t["appels"]:
                    par.setdefault(a.get("role") or "prod", []).append(a)
        for r, xs in par.items():
            s = [a["secondes"] for a in xs]
            out.append(f"| {b} | {r} | {len(xs)} | {statistics.median(s):.1f} ; {max(s):.1f} | "
                       f"{statistics.mean(a.get('sortie') or 0 for a in xs):.0f} | "
                       f"{statistics.mean(a.get('raisonnement') or 0 for a in xs):.0f} | "
                       f"{statistics.mean(a.get('cache') or 0 for a in xs):.0f} |")
    return out


def filtre(tours: list[dict]) -> list[str]:
    sys.path.insert(0, str(B))
    import filtre as f
    import filtre_b as fb
    ent = (f"Filtre B, variante b2 ; filtre.py {hashlib.sha256((B / 'filtre.py').read_bytes()).hexdigest()[:12]}, "
           f"filtre_b.py {hashlib.sha256((B / 'filtre_b.py').read_bytes()).hexdigest()[:12]} ; lecture seule.")
    res = []
    for t in tours:
        if t.get("erreur"):
            continue
        texte = t.get("reponse_designee") or ""
        _, retraits = f.filtrer(texte, t["valeurs"], t["ids_rendus"], t["messages_eleve"], variante="b2")
        fb.B2 = True
        rendus = {str(i) for i in t["ids_rendus"]}
        vals = [v for v in t["valeurs"] if not rendus or v.get("id") in rendus or ":" not in str(v.get("id"))]
        _, phrases = fb.filtrer(texte, vals, list(t["messages_eleve"]))
        ch = [c for p in phrases for c in p.get("chiffres", [])]
        res.append({"id": t["id"], "bras": t["bras"], "secours": t["trace"].get("secours") == "fiches", "retraits": retraits,
                    "chiffres": len(ch), "regles": [c["regle"] for c in ch]})
    (ICI_R / "filtre_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n")
    lignes = [ent, "", "Hors réponses de secours par fiches :", "",
              "| bras | tours | phrases retirées | chiffres vus | attribués à une formation | sans formation |", "|---|---|---|---|---|---|"]
    for b in BRAS:
        rs = [r for r in res if r["bras"] == b and not r["secours"]]
        tot = sum(r["chiffres"] for r in rs)
        lib = sum(1 for r in rs for x in r["regles"] if x.startswith("libre"))
        lignes.append(f"| {b} | {len(rs)} | {sum(len(r['retraits']) for r in rs)} | {tot} | {tot - lib} | "
                      f"{lib} ({100 * lib / tot:.0f} %) |" if tot else f"| {b} | {len(rs)} | 0 | 0 | 0 | - |")
    lignes += ["", "Retraits :"]
    for r in res:
        for x in r["retraits"]:
            lignes.append(f"- {r['id']} {r['bras']} : {x['phrase'][:240]!r}\n    refus : "
                          + "; ".join(f"{c['texte']} ({c['famille']}, {c['lecture']})" for c in x["refuses"]))
    (ICI_R / "filtre_b.txt").write_text("\n".join(lignes) + "\n")
    return lignes


def nommeur():
    os.environ.update(ORIENTIA_V2_VERSION="v2t",
                      ORIENTIA_BASE_C_PATH=str(DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"))
    from src.v2.outils import Outils
    outils = Outils(chemin_base=Path(os.environ["ORIENTIA_BASE_C_PATH"]), conversation=True, fil=True, l4=True)

    def nom(i):
        f = outils.par_id.get(i)
        return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")])) if f else i
    return nom


def reponses(tours: list[dict], nom) -> None:
    """Le fichier pour la page de lecture de Matteo : les réponses telles que l'élève les voit."""
    par = {(t["id"], t["bras"]): t for t in tours}
    qs = []
    for q in dict.fromkeys(t["id"] for t in tours):
        t0 = next(par[(q, b)] for b in BRAS if (q, b) in par)
        rep = []
        for b in BRAS:
            t = par.get((q, b))
            if t is None:
                continue
            tr = t["trace"]
            rep.append({"bras": b, "nom": NOMS[b], "joue": "éclaireur A, déjà joué" if b in ("prod", "a1") else "ce banc",
                        "fournisseur": sorted({a.get("fournisseur") for a in t["appels"] if a.get("fournisseur")}),
                        "reponse": t.get("reponse") or "", "fiches_montrees": [nom(i) for i in tr.get("designees") or []],
                        "duree_s": t["latence_s"], "premier_mot_s": t.get("premier_mot_s"),
                        "cout_usd": t.get("cout_facture_usd"), "appels": len(t["appels"]),
                        "recherches": recherches_modele(t), "relances": (tr.get("un_coup") or {}).get("relances"),
                        "reponse_de_secours": bool(tr.get("secours")), "reponse_vide": not (t.get("reponse") or "").strip(),
                        "panne": t.get("erreur")})
        qs.append({"id": q, "question": t0["question"], "reponses": rep})
    (ICI_R / "reponses.json").write_text(json.dumps({"ordre": "2026-11-02-1825", "bras": NOMS, "questions": qs}, ensure_ascii=False,
                                                    indent=1) + "\n")


def aveugle(tours: list[dict], dossier_cle: Path, nom) -> None:
    """Une page par question : réponses sous des lettres mélangées, sans durée ni coût, et les textes rendus par les outils
    de chaque réponse pour vérifier les faits. Aucun nom de bras ni de modèle."""
    d = ICI_R / "aveugle"
    d.mkdir(exist_ok=True)
    alea = random.Random(GRAINE)
    cle = {}
    par = {(t["id"], t["bras"]): t for t in tours}
    for q in dict.fromkeys(t["id"] for t in tours):
        ordre = [b for b in BRAS if (q, b) in par]
        alea.shuffle(ordre)
        cle[q] = dict(zip(LETTRES, ordre))
        t0 = par[(q, ordre[0])]
        lignes = [f"# {q}", "", f"> {t0['question']}", ""]
        sources = [f"# Textes rendus par les outils, {q}", ""]
        for l, b in zip(LETTRES, ordre):
            t = par[(q, b)]
            lignes += [f"## Réponse {l}", "", t.get("reponse") or "(aucune réponse : panne)", ""]
            sources += [f"## Réponse {l}", ""]
            for o in t["trace"].get("outils") or []:
                if o.get("execute") and not o.get("erreur"):
                    sources += [f"### {o['nom']} {json.dumps(o.get('arguments'), ensure_ascii=False)}", "", o.get("texte") or "", ""]
        (d / f"{q}.md").write_text("\n".join(lignes) + "\n")
        (d / f"{q}_sources.md").write_text("\n".join(sources) + "\n")
    dossier_cle.mkdir(parents=True, exist_ok=True)
    (dossier_cle / "cle_aveugle.json").write_text(json.dumps(cle, ensure_ascii=False, indent=1) + "\n")


def main():
    cle = Path(sys.argv[1])
    tours = charger()
    lire = _lire()
    if len(sys.argv) > 2 and sys.argv[2] == "--filtre":    # après la lecture figée (règle, section 5), jamais avant
        print("\n".join(filtre(tours)))
        return
    st = lire.par_bras(tours)
    for b in BRAS:
        ok = [t for t in tours if t["bras"] == b and not t.get("erreur")]
        st[b]["sans_procedure"] = [t["id"] for t in ok if CONNAISSANCE not in recherches_modele(t)]
        st[b]["fournisseurs"] = sorted({a.get("fournisseur") for t in ok for a in t["appels"] if a.get("fournisseur")})
        st[b]["reponses_vides"] = [t["id"] for t in ok if not (t.get("reponse") or "").strip()]
    lignes = [f"Essai d'autres modèles, {len(tours)} tours (prod et a1 : éclaireur A, déjà joués)", "", *lire.tableau_bras(st), "",
              "Tours sans recherche de procédure (chercher_connaissance) : relevé, pas une faute en soi :"]
    lignes += [f"- {b} : {', '.join(st[b]['sans_procedure']) or 'aucun'}" for b in BRAS]
    lignes += ["", "Temps par appel :", "", *temps_par_role(tours), "", "Par question :", "", *lire.tableau_questions(tours), ""]
    lignes += ["Attention : la ligne « servis par Mistral (secours) » compte, pour l4, f et m, les appels normaux chez Mistral.", ""]
    lignes += ["Réponses vides (la ligne pannes ne les compte pas) :"] + [f"- {b} : {', '.join(st[b]['reponses_vides']) or 'aucune'}" for b in BRAS] + [""]
    (ICI_R / "lire.txt").write_text("\n".join(lignes) + "\n")
    (ICI_R / "lire.json").write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
    print("\n".join(lignes))
    nom = nommeur()
    reponses(tours, nom)
    aveugle(tours, cle, nom)


if __name__ == "__main__":
    main()
