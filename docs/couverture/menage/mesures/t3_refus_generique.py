"""T3 (B29, refus générique de `metiers`) : mesure avant toute proposition. Aucun modèle.

Pour chaque demande `metiers(mention=...)` qui reçoit le refus générique (« précise le niveau et la mention ») sur le
code passé, parmi les appels archivés et les cas du test d'accès de B26 : quels diplômes de la base une liste « proches »
nommerait. Règle sondée (une seule, pour savoir si elle sert) : les noeuds `dn:` des types que `metier_lu` relie, qui
partagent au moins un mot plein (mots vides et niveau retirés) avec la demande, rangés par nombre de mots partagés,
5 au plus.

    python -I t3_refus_generique.py <racine_code> <appels.json> <base.sqlite> <sortie.json>
"""
import json, sys
racine, entree, base, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2 import metiers as mt
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
con = o.base.con
ACCES_B26 = ["BTS cybersécurité", "BTS services numériques aux organisations"]
NIVEAUX = {"BTS", "BUT", "LICENCE", "MASTER", "DOCTORAT", "CS", "DIPLOME", "CPGE"}
types = [r[0] for r in con.execute("SELECT DISTINCT n.type_formation FROM metier_lu m JOIN noeud n ON n.noeud_id = m.de")]
noeuds = [(k, lib, set(mt._mots_lot4(lib)) - NIVEAUX) for k, lib in con.execute(
    f"SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'diplome_national' AND type_formation IN "
    f"({','.join('?' * len(types))}) AND noeud_id IN (SELECT de FROM metier_lu)", types)]
demandes = [a["mention"] for a in json.load(open(entree, encoding="utf-8"))["metiers"] if a.get("mention")] + ACCES_B26
lignes = []
for d in dict.fromkeys(demandes):
    t = o.executer("metiers", {"mention": d}, EtatConversation()).texte
    if "précise le niveau et la mention" not in t:
        continue
    mots = set(mt._mots_lot4(d)) - NIVEAUX
    score = sorted(((len(mots & m), lib) for _, lib, m in noeuds if mots & m), key=lambda x: (-x[0], x[1]))
    lignes.append({"demande": d, "source": "acces_b26" if d in ACCES_B26 else "archive", "mots": sorted(mots),
                   "proches": [lib for _, lib in score[:5]], "candidats": len(score)})
json.dump({"noeuds_relies": len(noeuds), "refus_generiques": len(lignes), "lignes": lignes},
          open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for l in lignes:
    print(l["demande"], "->", l["candidats"], l["proches"])
