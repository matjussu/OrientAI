"""Ce qui se passe dans les coupures de la recette (demande de Jarvis du 29/10, après l'arrêt à 36 tours). 0 USD.

Lu sur les 12 tours joués par les trois bras (V-INF-21.0, joué par C seul, exclu). Le journal par appel (`appels`) donne
le modèle, la durée, la raison de fin et les jetons de raisonnement ; il ne garde PAS le texte du raisonnement, et un
appel coupé par l'échéance n'y figure pas (l'exception part avant l'écriture du journal). Pour un appel coupé, la durée
minimale est le délai qui lui restait (motif « échéance de X s dépassée, le flux écrit encore »), et ses jetons sont
ESTIMÉS à cette durée fois le débit médian du bras.
Sortie : `analyse_coupures.json` dans ce dossier.
Usage : .venv/bin/python results/multiversion/2026-10-29_recette_lot_chiffres/analyse_coupures.py
"""
from __future__ import annotations

import json
import re
import statistics as st
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
BRAS = {"A": "v2r", "B": "v2r9", "C": "v2r9l"}
CERVEAU = ("glm-5.3", "zai-glm-5-3")


def charger(v: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, (ICI / f"{v}__vertical.jsonl").open(encoding="utf-8"))}


def main() -> int:
    d = {b: charger(v) for b, v in BRAS.items()}
    cles = sorted(set(d["A"]) & set(d["B"]) & set(d["C"]))
    out = {"tours": [f"{i}.{t}" for i, t in cles], "bras": {}, "par_tour": {}}
    for b in BRAS:
        ap_tous = [a for k in cles for a in d[b][k]["appels"] if a["modele"] in CERVEAU]
        debit = st.median([a["sortie"] / a["secondes"] for a in ap_tous if a["secondes"] and a["sortie"]])
        r_outils = [a["raisonnement"] or 0 for a in ap_tous if a["fin"] == "tool_calls"]
        r_1re = []
        coupes, secours, longs = [], Counter(), []
        for k in cles:
            x = d[b][k]
            t = x["trace"]
            ap = [a for a in x["appels"] if a["modele"] in CERVEAU]
            stops = [a for a in ap if a["fin"] == "stop"]
            if stops:
                r_1re.append(stops[0]["raisonnement"] or 0)
            longs += [{"tour": f"{k[0]}.{k[1]}", "fin": a["fin"], "secondes": a["secondes"],
                       "raisonnement": a["raisonnement"]} for a in ap if (a["raisonnement"] or 0) >= 8000]
            e = t.get("echeance")
            if e:
                secours[t.get("secours") or "aucun"] += 1
                m = re.search(r"échéance de ([\d.]+) s dépassée", e.get("motif") or "")
                s = float(m.group(1)) if m else None
                coupes.append({"tour": f"{k[0]}.{k[1]}", "avant_1re_redaction": not stops,
                               "appel_coupe_s_min": s, "jetons_estimes_min": round(s * debit) if s else None,
                               "raisonnement_journalise_avant": sum(a["raisonnement"] or 0 for a in ap),
                               "recherches_avant": sum(1 for a in ap if a["fin"] == "tool_calls"), "secours": t.get("secours")})
            out["par_tour"].setdefault(f"{k[0]}.{k[1]}", {})[b] = {
                "appels": "".join("S" if a["fin"] == "stop" else "L" if a["fin"] == "length" else "t" for a in ap),
                "raisonnement": [a["raisonnement"] for a in ap], "echeance": bool(e), "secours": t.get("secours")}
        out["bras"][b] = {
            "debit_median_jetons_s": round(debit, 1),
            "raisonnement_appels_de_recherche": {"n": len(r_outils), "mediane": st.median(r_outils),
                                                 "p90": sorted(r_outils)[int(0.9 * len(r_outils))],
                                                 "max": max(r_outils), "total": sum(r_outils)},
            "raisonnement_1re_redaction_finie": {"n": len(r_1re), "mediane": st.median(r_1re) if r_1re else None},
            "appels_8000_jetons_ou_plus": longs,
            "echeances": len(coupes), "avant_1re_redaction": sum(c["avant_1re_redaction"] for c in coupes),
            "secours_servis": dict(secours), "coupes": coupes}
    (ICI / "analyse_coupures.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({b: {k: v for k, v in x.items() if k not in ("coupes", "appels_8000_jetons_ou_plus")}
                      for b, x in out["bras"].items()}, ensure_ascii=False, indent=1))
    for b, x in out["bras"].items():
        print(b, "longs", x["appels_8000_jetons_ou_plus"])
        for c in x["coupes"]:
            print("  ", c)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
