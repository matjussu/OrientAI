"""M6 : sondes des outils (code 6f0c6b1a, base servie), sorties brutes coupées."""
import sys, json
from pathlib import Path
sys.path.insert(0, ".")
from src.v2.outils import Outils
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
o = Outils(chemin_base=B, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_licence_pro(); o.activer_perimetre()
def x(outil, args, n=900):
    r = o.executer(outil, args)
    print(f"### {outil}({json.dumps(args, ensure_ascii=False)})\n{r.texte[:n]}\n")
    return r
x("trouver_formation", {"texte": "PASS à Schœlcher"})
x("trouver_formation", {"texte": "PASS à Schoelcher"}, 300)
x("trouver_formation", {"texte": "LAS à Vandœuvre-lès-Nancy"}, 400)
x("trouver_formation", {"texte": "PASS à Poitiers"}, 400)
x("trouver_formation", {"texte": "BTS à Vandœuvre-lès-Nancy"}, 300)
x("chercher_formations", {"types": ["cs"], "communes": ["81004"]}, 400)
x("chercher_formations", {"intitule_contient": "Certificat de Spécialisation", "communes": ["81004"]}, 700)
x("chercher_formations", {"types": ["licence"], "communes": ["72181"], "intitule_contient": "Droit"}, 900)
x("chercher_formations", {"intitule_contient": "médico-économique", "communes": ["75056"]}, 500)
x("chercher_formations", {"intitule_contient": "medico-economique", "communes": ["75056"]}, 500)
x("chercher_formations", {"intitule_contient": "économique", "communes": ["75056"]}, 300)
x("lire_fiche", {"id": "psup:39312"}, 700)
x("trouver_formation", {"texte": "D.E Educateur Spécialisé - en apprentissage", "commune": "21231"}, 600)
x("chercher_formations", {"types": ["pass"], "communes": ["97229"]}, 900)
x("comparer", {"ids": ["psup:26861", "psup:8736"]}, 900)
