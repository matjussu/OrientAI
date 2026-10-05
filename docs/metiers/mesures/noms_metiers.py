"""Mesure [N1] du contrat Métiers v0.4 : la table des noms des métiers (ordre 2026-10-05-1805). Lecture seule, 0 appel.

    METIERS_BASE=<base métiers v0.4> python docs/metiers/mesures/noms_metiers.py

Lit le brut Onisep épinglé (sha contrôlé) et la base, écrit `noms_metiers.json` :
- marques de féminin rencontrées dans les noms du brut (« /ne », « /euse »...), avec leur nombre : la liste fermée de
  `src.v2.metiers._FEMININ` doit les couvrir, et tout « /x » restant est listé pour relecture ;
- pour les métiers relus (vue `metier_lu`) : nombre de formes, formes partagées avec une autre fiche et leurs fiches ;
- taille du lexique de C5 (formes résolues vers un seul métier relu), et les noms qui manquaient au banc du 05/10.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect import graphe_metiers as gm  # noqa: E402
from src.v2 import metiers as mt  # noqa: E402


def main() -> int:
    fiches = gm.fiches_brutes()
    noms_bruts = [x for f in fiches.values() for x in (f["nom_metier"], f["libelle_masculin"], f["libelle_feminin"],
                                                       *(f.get("synonymes") or [])) if x]
    marques = Counter(m.group(0) for x in noms_bruts for m in re.finditer(r"/[^\s/()\-,]+", x))
    hors_liste = {m: k for m, k in marques.items() if not mt._FEMININ.fullmatch(m)}
    table = gm.noms_metiers(fiches, gm.ReferencesMetiers.charger().noms)
    con = sqlite3.connect(f"file:{os.environ['METIERS_BASE']}?mode=ro", uri=True)
    relus = sorted({r[0].removeprefix("met:") for r in con.execute("SELECT DISTINCT metier FROM metier_lu")})
    partagees = {m: table[m]["homonymes"] for m in relus if table[m]["homonymes"]}
    lex = mt.lexique(con)
    t = mt.table_noms(con)
    sortie = {
        "fiches_du_brut": len(fiches),
        "marques_feminin": dict(marques.most_common()),
        "marques_hors_liste": hors_liste,
        "metiers_relus": len(relus),
        "formes_des_relus": sum(len(table[m]["noms"]) for m in relus),
        "formes_partagees_des_relus": sum(len(v) for v in partagees.values()),
        "partagees": partagees,
        "lexique_c5": len(lex),
        "banc_0510": {nom: t.resoudre(nom) for nom in ("data scientist", "professeur de mathématiques", "chercheur",
                                                         "enseignant-chercheur", "statisticien", "ingénieur/e calcul",
                                                         "mathématicien", "ingénieur")},
    }
    p = Path(__file__).with_name("noms_metiers.json")
    p.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in sortie.items() if k not in ("partagees", "marques_feminin")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
