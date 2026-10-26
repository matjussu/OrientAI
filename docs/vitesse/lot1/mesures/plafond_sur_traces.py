"""Lot vitesse, L3 : valeur du plafond de sortie par appel, lue sur les traces des bancs (aucun appel, aucune dépense).

Pour chaque appel au cerveau d'un banc (`trace.appels_modele` apparié dans l'ordre aux `appels` de zai-glm-5-3 du
relevé ; un tour où les deux ne s'apparient pas est écarté et compté) : jetons de sortie, durée, raison de fin. Puis,
pour chaque plafond C :
- part des appels de rédaction (fin « stop ») et de recherche (fin « tool_calls ») qui l'atteignent (seraient coupés) ;
- tours qui ont atteint l'échéance de 120 s, rejoués EN ESTIMATION : un appel abouti au-dessus de C dure C/sortie de sa
  durée, plus le repli ; un appel coupé à l'échéance (jetons inconnus) est supposé raisonner à la médiane du débit du
  banc, donc coupé à C/débit, plus le repli, borne haute (hypothèse : il raisonnait, mécanisme A du diagnostic v2m non départagé) ;
  l'appel coupé suivant est remplacé par une réécriture de durée médiane du banc. Deux durées de repli : 5 s (Scaleway,
  `low` sans raisonnement, Q5 du 26/10 : 4,4 s) et la durée médiane d'une rédaction du banc (Mistral, `low` raisonne,
  sonde du 26/10 `docs/vitesse/lot1/sondes/repli_mistral.json`).
Ce sont des estimations, pas des mesures : un tour réel peut prendre un autre chemin après la coupure.

Usage : python docs/vitesse/lot1/mesures/plafond_sur_traces.py <banc.jsonl> [...] > plafond_sur_traces.txt
Traces lues le 26/10 (sortie : plafond_sur_traces.txt) : v2l du 13/10 (`results/multiversion/2026-10-13_recette_v2l/`,
vertical et lot_v2) ; v2n du 26/10, extraites par `git show origin/feat/eco-gestion-lot1:results/multiversion/
2026-10-26_recette_v2n/v2n__vertical.jsonl` (et `v2n__lot_v2.jsonl`), branche non fusionnée.
"""
from __future__ import annotations

import json
import statistics as st
import sys

PLAFONDS = (6000, 8000, 10000, 12000, 14000)
ECHEANCE = 120.0


def appels(f: str):
    tours, ecartes = [], 0
    for x in open(f):
        l = json.loads(x)
        t = l.get("trace") or {}
        am = t.get("appels_modele") or []
        ap = [a for a in (l.get("appels") or []) if a["modele"] == "zai-glm-5-3"]
        if len(am) != len(ap):
            ecartes += 1
            continue
        tour = {"id": f"{l['id']}.{l['turn']}", "latence": l.get("latency_s"), "echeance": bool(t.get("echeance")),
                "secours": t.get("secours"),
                "appels": [{"sortie": b["sortie"], "s": a["secondes"], "fin": a["finish_reason"]} for a, b in zip(am, ap)],
                "coupes": [c["secondes"] for c in t.get("appels_coupes") or []]}
        tours.append(tour)
    return tours, ecartes


def main() -> None:
    for f in sys.argv[1:]:
        tours, ecartes = appels(f)
        tous = [a for t in tours for a in t["appels"]]
        red = sorted(a["sortie"] for a in tous if a["fin"] == "stop")
        rech = sorted(a["sortie"] for a in tous if a["fin"] == "tool_calls")
        debit = st.median(a["sortie"] / a["s"] for a in tous if a["s"] > 1 and a["sortie"] > 500)
        red_s = st.median(a["s"] for a in tous if a["fin"] == "stop")
        print(f"== {f}\n tours {len(tours)} (écartés non appariés : {ecartes}), appels aboutis {len(tous)} : "
              f"rédaction {len(red)}, recherche {len(rech)} ; débit médian {debit:.0f} jetons/s ; "
              f"rédaction médiane {red_s:.1f} s")
        q = lambda s, p: s[min(len(s) - 1, int(p * len(s)))]
        print(f" rédaction : médiane {q(red, .5)}, p90 {q(red, .9)}, p95 {q(red, .95)}, max {red[-1]} ; "
              f"recherche : médiane {q(rech, .5)}, p90 {q(rech, .9)}, p95 {q(rech, .95)}, max {rech[-1]}")
        ech = [t for t in tours if t["echeance"]]
        print(f" tours à l'échéance : {len(ech)} ({', '.join(t['id'] + ':' + str(t['secours']) for t in ech)})")
        for c in PLAFONDS:
            nr, nh = sum(x >= c for x in red), sum(x >= c for x in rech)
            res = {}
            for nom, repli in (("repli 5 s", 5.0), ("repli rédaction médiane", red_s)):
                evitees = []
                for t in ech:
                    duree = sum(a["s"] * min(1.0, c / a["sortie"]) + (repli if a["sortie"] >= c else 0)
                                for a in t["appels"])
                    for i, sc in enumerate(t["coupes"]):
                        # coupé par l'échéance, il aurait continué : borne haute sous le plafond
                        duree += (c / debit + repli) if i == 0 else red_s
                    filtre = max(0.0, (t["latence"] or 0) - sum(a["s"] for a in t["appels"]) - sum(t["coupes"]))
                    if duree + min(filtre, 3.0) < ECHEANCE:
                        evitees.append(t["id"])
                res[nom] = evitees
            print(f"  C={c:>6} : rédactions coupées {nr}/{len(red)} ({100 * nr / len(red):.1f} %), recherches coupées "
                  f"{nh}/{len(rech)} ({100 * nh / len(rech):.1f} %) ; échéances évitées (estimation) : "
                  + " ; ".join(f"{k} {len(v)}/{len(ech)}" for k, v in res.items()))


if __name__ == "__main__":
    main()
