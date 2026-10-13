"""B72, lecture seule : rejeu hors ligne des appels de V-SAN-06.0 sur la base 9b47 et le code de main (src/v2 identique).
usage : python -I sonde_b72.py <racine_depot> <base.sqlite>"""
import json
import sys

racine, base = sys.argv[1], sys.argv[2]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)


def appel(nom, args):
    r = o.executer(nom, args)
    ids = r.ids
    assert r.erreur is None, r.erreur
    print(f"== {nom} {json.dumps(args, ensure_ascii=False)}\n   ids : {ids}")
    return ids


pres = json.dumps({"commune": "Montpellier", "rayon_km": 150})
appel("chercher_formations", {"intitule_contient": "orthophonie", "pres_de": pres})        # rejeu exact
appel("trouver_formation", {"commune": "Montpellier", "texte": "orthophonie"})             # rejeu exact
appel("chercher_formations", {"intitule_contient": "orthophoniste", "pres_de": pres})      # témoin positif
appel("trouver_formation", {"commune": "Montpellier", "texte": "orthophoniste"})
appel("chercher_formations", {"intitule_contient": "orthophoniste"})                       # sans lieu : les 22 ?
appel("chercher_formations", {"intitule_contient": "orthophonie"})
f = o.par_id["psup:28053"]
print("intitule_norm de psup:28053 :", f["intitule_norm"])
