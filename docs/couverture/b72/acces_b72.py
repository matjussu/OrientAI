"""B72, test d'accès gratuit (METHODE.md) : mot de la discipline contre mot du métier, par diplôme de santé nommé
d'après un métier. Compte les fiches du diplôme rendues par chercher_formations (nb_resultats, avant la limite de 20)
et par trouver_formation (candidats). Lecture seule, aucun modèle.
usage : python -I acces_b72.py <racine_depot> <base.sqlite>"""
import sqlite3
import sys

racine, base = sys.argv[1], sys.argv[2]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)

# (motif SQL de l'intitulé du diplôme, mot de la discipline, mot du métier)
CAS = [("%Orthophoniste%", "orthophonie", "orthophoniste"),
       ("%Ergoth_rapeute%", "ergothérapie", "ergothérapeute"),
       ("%Psychomotricien%", "psychomotricité", "psychomotricien"),
       ("%Orthoptiste%", "orthoptie", "orthoptiste"),
       ("%P_dicure-Podologue%", "podologie", "podologue"),
       ("%Audioproth_siste%", "audioprothèse", "audioprothésiste"),
       ("%Kin_sith_rapeute%", "kinésithérapie", "kinésithérapeute"),
       ("%lectroradiologie%", "radiologie", "électroradiologie"),
       ("%Infirmier%", "soins infirmiers", "infirmier")]


def compte(nom, args, ids_diplome):
    r = o.executer(nom, args)
    assert r.erreur is None, r.erreur
    rendus = set(r.ids)
    if nom == "chercher_formations":
        return f"{len(rendus & ids_diplome)} rendues / {r.meta.get('nb_resultats')} trouvées"
    return f"{len(rendus & ids_diplome)} rendues / {r.meta.get('nb_candidats')} candidats"


print("| diplôme (fiches en base) | mot | chercher_formations | trouver_formation |")
for motif_sql, discipline, metier in CAS:
    ids = {i for (i,) in con.execute("select id from formation where intitule like ?", (motif_sql,))}
    for mot in (discipline, metier):
        cf = compte("chercher_formations", {"intitule_contient": mot}, ids)
        tf = compte("trouver_formation", {"texte": mot}, ids)
        print(f"| {motif_sql.strip('%')} ({len(ids)}) | {mot} | {cf} | {tf} |")
