"""Compte les unités dont les métiers changent avec la règle de portée d'une ligne de liste (06/10, après le 1er tour du
banc final). Aucun appel. Lancer depuis la racine : PYTHONPATH=. python results/demo/2026-10-06-metiers-v05/portee_ligne_liste.py"""
import json, sys
sys.path.insert(0, "docs/metiers/mesures")
from effet_c5_v05 import corpus_bancs, corpus_historique
from src.v2 import verificateur as vf
from src.v2.outils import Outils
o = Outils(chemin_base="data/processed/base_etape_c.sqlite", conversation=True, fil=True); o.activer_metiers()
def ancien(a, i):
    if a.unites[i]["metiers"]:
        return a.unites[i]["metiers"]
    for j in [i - 1, *(a.unites[i]["intro"] or [])]:
        if 0 <= j < len(a.unites) and a.unites[j]["para"] == a.unites[i]["para"] and a.unites[j]["metiers"]:
            return a.unites[j]["metiers"]
    return []
def compter(textes):
    n, ex = 0, []
    for t in textes:
        a = vf.AnalyseC5(t, o.lexique_metiers, o.lexique_diplomes)
        for i in range(len(a.unites)):
            if ancien(a, i) != a.metiers_de(i):
                n += 1; ex.append(a.unites[i].get("texte") or a.unites[i].get("phrase") or str(a.unites[i])[:200])
    return n, ex
bancs = [tour["texte"] for c in corpus_bancs() for tour in c["tours"]]
hist = corpus_historique()
p1 = json.load(open("results/demo/2026-10-06-metiers-v05/reponses_passe1.json"))
b1 = [t["brouillons"][0] for c in p1["conversations"] for t in c["tours"] if t.get("brouillons")]
fa = json.load(open("results/demo/2026-10-06-metiers-v05/reponses_final_arrete_99ebc61e1ee6_passe1.json"))
bf = [t["brouillons"][0] for c in fa["conversations"] for t in c["tours"] if t.get("brouillons")]
for nom, ts in [("bancs", bancs), ("historique", hist), ("brouillons passe 1", b1), ("brouillon final arrêté", bf)]:
    n, ex = compter(ts)
    print(nom, len(ts), "textes,", n, "unités changent")
    for e in ex[:4]: print("   ", str(e)[:160])
