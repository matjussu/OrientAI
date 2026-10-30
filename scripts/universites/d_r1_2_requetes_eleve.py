"""D-R1-2 (go de Jarvis du 30/10) : effet du filtre de type « par le grade » sur trois requêtes d'élève, avant
(levier `grade_ignore`, le filtre d'avant) et après. Charge la base complète : au tour.

    python scripts/universites/d_r1_2_requetes_eleve.py
Sortie : docs/universites/dauphine/lot/mesures/d_r1_2_requetes_eleve.json
"""
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
from src.v2.outils import Outils  # noqa: E402

REQUETES = [
    ("licence info Paris", "trouver_formation", {"texte": "licence informatique", "types": ["licence"], "commune": "Paris"}),
    ("licence info Paris", "chercher_formations", {"types": ["licence"], "communes": ["Paris"],
                                                   "intitule_contient": "informatique", "limite": 50}),
    ("licence éco Lyon", "trouver_formation", {"texte": "licence économie", "types": ["licence"], "commune": "Lyon"}),
    ("licence éco Lyon", "chercher_formations", {"types": ["licence"], "communes": ["Lyon"],
                                                 "intitule_contient": "économie", "limite": 50}),
    ("licence droit", "trouver_formation", {"texte": "licence droit", "types": ["licence"]}),
    ("licence droit", "chercher_formations", {"types": ["licence"], "intitule_contient": "droit", "limite": 50}),
]


def jouer(levier):
    if levier:
        os.environ["ORIENTIA_SABOTAGE_V2"] = levier
    else:
        os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    o = Outils(chemin_base=RACINE / "data/processed/base_etape_c.sqlite", conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_perimetre()
    out = []
    for nom, outil, args in REQUETES:
        r = o.executer(outil, args)
        out.append({"requete": nom, "outil": outil, "args": args, "ids": r.ids, "erreur": r.erreur,
                    "tete": r.texte.splitlines()[:2]})
    return out


avant, apres = jouer("grade_ignore"), jouer(None)
res = []
for a, b in zip(avant, apres):
    res.append({"requete": a["requete"], "outil": a["outil"], "args": a["args"], "nb_avant": len(a["ids"]),
                "nb_apres": len(b["ids"]), "entres": [i for i in b["ids"] if i not in a["ids"]],
                "sortis": [i for i in a["ids"] if i not in b["ids"]], "tete_avant": a["tete"], "tete_apres": b["tete"],
                "erreurs": [a["erreur"], b["erreur"]]})
sortie = RACINE / "docs/universites/dauphine/lot/mesures/d_r1_2_requetes_eleve.json"
sortie.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for x in res:
    print(x["requete"], x["outil"], x["nb_avant"], "->", x["nb_apres"], "entrés", x["entres"], "sortis", x["sortis"])
