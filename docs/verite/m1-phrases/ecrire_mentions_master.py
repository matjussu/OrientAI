"""Écrit `src/v2/mentions_master.json` et `src/v2/mentions_licence.json` : nom InserSup d'une mention (majuscules sans
accents) -> libellé Onisep de la même mention (« master mention X », « licence mention X », accents compris), quand le
rapprochement est exact et unique : établissements, accents retirés et minuscules des deux côtés ; noeuds nationaux,
`norme_libelle` des deux côtés (la fonction qui a fait leur nom). Masters : noms des lignes
d'établissement et des noeuds nationaux ; licences : noms des noeuds nationaux (M1, bloc national, Jarvis 03/12). Listes
extraites par script, jamais tapées (règle 13 iii). Écrit aussi la mesure, `libelles_mentions_national.json`.

    .venv/bin/python docs/verite/m1-phrases/ecrire_mentions_master.py <csv onisep> <base.sqlite>
"""
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from libelles_mentions_lib import correspondances, noms_nationaux, rapprocher  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.collect.insertion import norme_libelle  # noqa: E402

con = sqlite3.connect(sys.argv[2])
racine = Path(__file__).resolve().parents[3]
etab = correspondances(sys.argv[1], con)[0]
mesure = {}
for nom_fichier, prefixe, type_noeud, base in (("mentions_master.json", "master mention ", "Master LMD", etab),
                                               ("mentions_licence.json", "licence mention ", "Licence générale", {})):
    exacts, ambigus, absents = rapprocher(sys.argv[1], prefixe, noms_nationaux(con, type_noeud), norme_libelle)
    mesure[type_noeud] = {"noms": len(exacts) + len(ambigus) + len(absents), "exacts": len(exacts),
                          "ambigus": ambigus, "absents": absents}
    tout = {**base, **exacts}
    (racine / "src/v2" / nom_fichier).write_text(json.dumps(dict(sorted(tout.items())), ensure_ascii=False, indent=0)
                                                 + "\n", encoding="utf-8")
    print(f"{len(tout)} mentions écrites dans src/v2/{nom_fichier}")
(Path(__file__).parent / "libelles_mentions_national.json").write_text(
    json.dumps(mesure, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
