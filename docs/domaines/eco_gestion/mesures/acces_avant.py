"""Test d'accès « avant » (METHODE.md, règle 1) : ce que les outils rendent AUJOURD'HUI, sur la base de prod, quand un
élève nomme une formation d'économie-gestion. Lecture seule, aucun modèle, aucun réseau.
Pour chaque formulation : fiches rendues par chercher_formations (intitulé) et trouver_formation (texte), avec le
domaine de chacune ; et la sortie de metiers pour une mention.
usage : python -I acces_avant.py <racine_depot> <base.sqlite>"""
import collections
import sqlite3
import sys

racine, base = sys.argv[1], sys.argv[2]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)    # comme la v2l servie
o.activer_lot_v2()
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
domaine = dict(con.execute("select id, domaine from formation"))

FORMULATIONS = ["licence d'économie", "économie", "éco-gestion", "licence de gestion", "AES", "BUT GEA",
                "techniques de commercialisation", "BTS MCO", "comptabilité et gestion", "DCG", "prépa ECG",
                "école de commerce", "master finance", "Dauphine", "sciences des organisations"]
MENTIONS = ["licence Économie", "licence Gestion", "master Finance", "BUT Techniques de commercialisation"]


def resume(r):
    if r.erreur:
        return f"erreur : {r.erreur[:60]}"
    doms = collections.Counter(domaine.get(i, "hors base") for i in r.ids)
    n = r.meta.get("nb_resultats", r.meta.get("nb_candidats"))
    return f"{len(r.ids)} rendues ({n} trouvées) {dict(doms) if doms else ''}"


print("| formulation | chercher_formations (intitulé) | trouver_formation |")
print("|---|---|---|")
for f in FORMULATIONS:
    cf = o.executer("chercher_formations", {"intitule_contient": f})
    tf = o.executer("trouver_formation", {"texte": f})
    print(f"| {f} | {resume(cf)} | {resume(tf)} |")

print()
print("| mention (metiers) | sortie |")
print("|---|---|")
for m in MENTIONS:
    r = o.executer("metiers", {"mention": m})
    texte = (r.texte or "")[:160].replace("\n", " ").replace("|", "/")
    print(f"| {m} | {len(r.ids)} ids ; {texte} |")
