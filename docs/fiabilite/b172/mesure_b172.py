"""Mesure B172 (27/10), hors ligne : temps avant le premier octet des appels aboutis, contre les appels de la panne.

    .venv/bin/python -m docs.fiabilite.b172.mesure_b172 SORTIE.json REJEU_DIR PANNE_DIR SONDE.json

- REJEU_DIR : `_orientai-ref/diagnostic-latence-2026-10-20` (rejeux en flux du 20/10, `rejeu*/tours_*.jsonl`) ;
- PANNE_DIR : `panne_scaleway_2026-10-27/` du banc v2q (traces sans flux des tours de la panne) ;
- SONDE.json : `sonde_flux_scaleway_2026-10-27.json`.
"""
from __future__ import annotations

import glob
import json
import statistics as st
import sys
from pathlib import Path


def resume(xs):
    xs = sorted(xs)
    return {"n": len(xs), "mediane": round(st.median(xs), 3), "max": max(xs),
            "p90": xs[min(len(xs) - 1, int(0.9 * len(xs)))]} if xs else {"n": 0}


def main(sortie, rejeu, panne, sonde):
    out = {"rejeu_20_10": {}, "panne_27_10": {}, "sonde_27_10": {}}
    for f in sorted(glob.glob(f"{rejeu}/rejeu*/tours_*.jsonl")):
        entete = json.loads(Path(f.replace("tours_", "entete_").replace(".jsonl", ".json")).read_text())
        pj, duree = [], []
        for ligne in open(f, encoding="utf-8"):
            for a in json.loads(ligne).get("appels") or []:
                if a.get("premier_jeton_s") is not None:
                    pj.append(a["premier_jeton_s"])
                    duree.append(a["secondes"])
        fournisseur = "scaleway" if "scaleway" in entete.get("base_url", "") else "mistral"
        out["rejeu_20_10"][Path(f).name] = {"fournisseur": fournisseur, "premier_jeton_s": resume(pj),
                                            "duree_appel_s": resume(duree)}
    for f in sorted(glob.glob(f"{panne}/*__vertical.jsonl")):
        coupes, tours = [], 0
        for ligne in open(f, encoding="utf-8"):
            d = json.loads(ligne)
            tours += 1
            coupes += [c["secondes"] for c in (d.get("trace") or {}).get("appels_coupes") or []
                       if "ReadTimeout" in c.get("motif", "")]
        out["panne_27_10"][Path(f).name] = {"tours": tours, "appels_coupes_readtimeout_s": sorted(coupes)}
    s = json.loads(Path(sonde).read_text())
    out["sonde_27_10"] = {k: {"secondes": s[k]["secondes"], **(s[k].get("mesure") or {})}
                          for k in ("B_flux_outil", "C_flux_raisonnement")}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for k, v in out["rejeu_20_10"].items():
        print(k, v["fournisseur"], "premier jeton", v["premier_jeton_s"], "appel", v["duree_appel_s"])
    for k, v in out["panne_27_10"].items():
        print(k, v)
    print(out["sonde_27_10"])


if __name__ == "__main__":
    main(*sys.argv[1:5])
