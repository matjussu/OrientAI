"""Rappel à 4 du gate G6 en mode SERVI (mixte, index « page », seuil 0,82), corpus du lot v2 contre la mesure publiée
(docs/cerveau/etape6/mesures/rappel_mixte_page.json : 18/25, corpus fd3d2ac321f1). Gratuit : vecteurs des questions en
cache (embeddings_questions_g6.npz), index recalculé le 13/10 sur go de Matteo. Compte aussi les sections ajoutées par le
lot v2 rendues à des questions de procédure (pollution). Usage : python docs/v2/mesures/rappel_g6_corpus_v2.py"""
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.eval.multiversion import gate_g6 as g  # noqa: E402
from src.v2 import connaissance as K  # noqa: E402

NEUVES = ("clairiere-", "sp-inscription-cas-general-f36520-2-02", "sp-inscription-cas-general-f36520-2-03")
pub = json.loads((RACINE / "docs/cerveau/etape6/mesures/rappel_mixte_page.json").read_text(encoding="utf-8"))
c = K.Corpus(config_index="page")
vq = g._vecteurs_questions()
avec, hors = g._requetes(g.charger_gate())
n, intrus = 0, []
for q in avec:
    rendues = [s["id"] for s in c.chercher(q["tours"][0], vecteur=vq[q["id"]]).sections]
    n += bool(set(rendues) & set(q["attendu"]["sections"]))
    intrus += [(q["id"], i) for i in rendues if i.startswith(NEUVES)]
hc = [[s["id"] for s in c.chercher(q["tours"][0], vecteur=vq[q["id"]]).sections] for q in hors]
print(f"corpus {c.empreinte[:12]} ; rappel à 4 {n}/{len(avec)} (publié {pub['rappel_4']}, corpus {pub['corpus_sha'][:12]}) ;"
      f" hors corpus sans rien {sum(not x for x in hc)}/{len(hc)} (publié {pub['hors_corpus_rien']})")
print("sections du lot v2 rendues à des questions de procédure :", intrus or "aucune")
