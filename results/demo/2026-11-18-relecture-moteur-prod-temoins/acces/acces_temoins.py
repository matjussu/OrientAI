"""Test d'accès des 3 témoins réels (joué le 18/11 : `python -I acces_temoins.py <racine src> <sortie.json>`, racine =
git archive de origin/main pour « avant », la tête pour « après » ; l'alternance a d'abord été jouée sans detail=true,
fichiers acces_avant/apres.json, puis avec, acces_alternance_detail_*.json) (procédure moteur de la relecture, 3.3) : la chaîne attendue sort-elle de l'outil ?"""
import json, sys
racine = sys.argv[1]
sys.path.insert(0, racine)
from src.v2.outils import Outils
o = Outils(conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_licence_pro(); o.activer_perimetre()
APPELS = {
    "alternance": [("trouver_formation", {"texte": "BTS collaborateur juriste notarial INFN Paris"}),
                   ("lire_fiche", {"id": "psup:9555", "detail": True})],
    "comparer_prix": [("comparer", {"ids": ["psup_app:24981", "psup:25090"]})],
    "las": [("trouver_formation", {"texte": "licence portail Sciences de la vie et de la terre Université de Bretagne Sud Lorient"})],
}
ATTENDUS = {"alternance": ("autres établissements", "d'autres établissements", "autre établissement", "pas rattach",
                           "pas dans cet établissement"),
            "comparer_prix": ("gratuit", "Gratuit"),
            "las": ("LAS", "accès santé", "Accès santé", "Accès Santé")}
out = {}
for nom, appels in APPELS.items():
    textes = []
    for outil, args in appels:
        try:
            textes.append(o.executer(outil, args).texte)
        except Exception as e:
            textes.append(f"ERREUR {type(e).__name__}: {e}")
    t = "\n".join(textes)
    out[nom] = {"trouves": [a for a in ATTENDUS[nom] if a in t], "texte": t}
print(json.dumps({k: v["trouves"] for k, v in out.items()}, ensure_ascii=False))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
