"""R-1 : les appels BTS dont seul un compte change au rejeu ne changent que par les 2 BTS retypés de B31.

Méthode (la première version comparait les fiches affichées, tronquées : son témoin positif ne voyait rien, 10/10) :
on rejoue ces appels, avec le code du lot, sur une COPIE de la base du lot où les 2 BTS sont remis en « autre » ; leurs
sorties doivent être identiques, à l'octet, aux sorties d'avant le lot (rejeu de `main` sur la base de prod). Témoin
positif, dans le même run : sur la base du lot non modifiée, les mêmes appels doivent différer.

    python -I verifier_b31_bts.py <racine_code> <classement.json> <rejeu_avant.json> <base_lot> <copie_de_travail>
"""
import json, shutil, sqlite3, sys

racine, classement, avant_p, base_lot, copie = sys.argv[1:6]
sys.path.insert(0, racine)
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

B31_BTS = ("psup_app:45640", "psup_app:45918")
appels = [x for x in json.load(open(classement, encoding="utf-8"))["liste"] if x["motif"].startswith("B31 : comptes BTS")]
assert appels, "aucun appel à vérifier : instrument vide"
avant = {(o, json.dumps(s["arguments"], sort_keys=True, ensure_ascii=False)): s.get("texte")
         for o, l in json.load(open(avant_p, encoding="utf-8"))["sorties"].items() for s in l}
shutil.copyfile(base_lot, copie)
with sqlite3.connect(copie) as con:
    con.executemany("UPDATE formation SET type = 'autre' WHERE id = ?", [(i,) for i in B31_BTS])


def sorties(base):
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return {(x["outil"], json.dumps(x["arguments"], sort_keys=True, ensure_ascii=False)):
            o.executer(x["outil"], json.dumps(x["arguments"], ensure_ascii=False), EtatConversation()).texte
            for x in appels}


remis, lot = sorties(copie), sorties(base_lot)
egaux_remis = sum(remis[k] == avant[k] for k in remis)
differents_lot = sum(lot[k] != avant[k] for k in lot)
print(json.dumps({"appels": len(appels), "identiques_a_avant_avec_les_2_BTS_remis_en_autre": egaux_remis,
                  "temoin_differents_sur_la_base_du_lot": differents_lot,
                  "verdict": "vert" if egaux_remis == len(appels) == differents_lot else "ROUGE"}, ensure_ascii=False))
