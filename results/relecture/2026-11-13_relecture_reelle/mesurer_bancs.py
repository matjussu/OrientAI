"""Mesure des 4 bancs de caviardage (ordre 2026-11-13-0921), en agrégé seulement.
Usage : PYTHONPATH=. python results/relecture/2026-11-13_relecture_reelle/mesurer_bancs.py <sortie.json>
Avant : lancé sur git archive de ee844010 ; après : sur la branche."""
import json, sys
from collections import Counter
from src.relecture import bancs
from src.relecture.caviardage import caviarder
sortie = {}
for nom in ("caviardage.jsonl", "caviardage_temoin.jsonl", "caviardage_temoin3.jsonl", "caviardage_temoin4.jsonl"):
    cas = bancs.lire(nom)
    m = bancs.mesurer_caviardage(cas)
    c = bancs.mesurer_copies(cas)
    # passages retirés au total dans les réponses (sur-caviardage brut, toutes étiquettes)
    n_rep = Counter(); n_q = Counter()
    for x in cas:
        r = caviarder(x["question"], x.get("reponse"))
        for p in r.passages_reponse: n_rep[p.etiquette] += 1
        for p in r.passages_question: n_q[p.etiquette] += 1
    sortie[nom] = {"cas": m["cas"], "fuites": m["fuites"], "retirer": m["retirer"], "perdus": m["perdus"], "garder": m["garder"],
                   "copies": {k: c[k] for k in ("ecrites", "perdues", "motifs", "fuites_fortes_ecrites")},
                   "retraits_reponse": dict(n_rep), "retraits_question": dict(n_q),
                   }    # pas de détail : les bancs 3 et 4 ne se lisent pas cas par cas
json.dump(sortie, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for k, v in sortie.items():
    print(k, "cas", v["cas"], "fuites", v["fuites"], "perdus", v["perdus"], "/", v["garder"], "copies", v["copies"], "rep", sum(v["retraits_reponse"].values()))
