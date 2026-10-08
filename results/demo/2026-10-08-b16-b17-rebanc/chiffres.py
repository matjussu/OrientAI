"""Rebanc B16/B17/B23 : chiffres bruts du déroulé (critères A3 à A7, B3 de docs/couverture/b16_b17/CRITERE-rebanc.md),
lus dans les trois archives. Lecture seule. Tours communs = les 10 questions du plan `banc` (Q1 à Q10) ; N = N1 à N7 ;
M = M1 à M5. Latence médiane et p90 au rang le plus proche (méthode du rapport du 08/10).

    python3 results/demo/2026-10-08-b16-b17-rebanc/chiffres.py > results/demo/2026-10-08-b16-b17-rebanc/chiffres.json
"""
import json
import math
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
tours, empreintes = [], set()
for p in (1, 2, 3):
    d = json.load(open(ICI / f"reponses_rebanc_b16b17_v2i_passe{p}.json", encoding="utf-8"))
    e = d["empreinte"]
    empreintes.add((e["src_v2_sha"], e["base_sha_fichier"], e.get("base_empreinte"), e["prompt_fichier_sha"]))
    assert not d.get("arret"), d.get("arret")
    for c in d["conversations"]:
        for t in c["tours"]:
            groupe = "M" if c["id"].startswith("M") else "N" if c["id"].startswith("N") else "commun"
            tours.append({"passe": p, "q": c["id"], "i": t["message"], "groupe": groupe, "erreur": t.get("erreur"),
                          "latence": t.get("latence_s"), "facture": t.get("cout_facture_usd"),
                          "reecrit": len(t.get("brouillons") or []) > 1, "retraits": len(t.get("phrases_retirees") or []),
                          "f06": t.get("f06_declenche") or []})


def rang(xs, q):
    xs = sorted(xs)
    return xs[max(0, math.ceil(q * len(xs)) - 1)]


out = {"tours": len(tours), "empreintes_servies": sorted(empreintes), "en_erreur": [t for t in tours if t["erreur"]],
       "facture_total": round(sum(t["facture"] or 0 for t in tours), 4)}
for g in ("commun", "N", "M"):
    ts = [t for t in tours if t["groupe"] == g]
    lat = [t["latence"] for t in ts]
    out[g] = {"tours": len(ts), "latence_mediane": rang(lat, 0.5), "latence_p90": rang(lat, 0.9), "latence_max": max(lat),
              "facture_par_tour": round(sum(t["facture"] or 0 for t in ts) / len(ts), 4),
              "reecritures": [(t["passe"], t["q"], t["i"], t["f06"]) for t in ts if t["reecrit"]],
              "retraits": sum(t["retraits"] for t in ts)}
out["reecritures_par_passe"] = {p: sum(t["reecrit"] for t in tours if t["passe"] == p) for p in (1, 2, 3)}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
