"""Chantier vitesse, B310 : l'IFSI et le paramédical d'office ? Inventaire, 0 USD, sans base.

1. Par métier paramédical : sections du corpus (`data/procedures/sections.jsonl`) qui le nomment, et leurs sources.
2. Sur les 165 tours de la phase 0 : les tours dont les messages parlent d'IFSI ou de paramédical et que le déclencheur
   de M1 (règles de santé d'office, `declencheur_sante.py`) ne prend pas ; pour eux, les sections que le modèle a
   cherchées (`chercher_connaissance`) et celles qu'il a citées.
Sortie : `inventaire_b310.txt`.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
from commun import tours_banc  # noqa: E402
from declencheur_sante import SANTE  # noqa: E402
from phase0 import JEUX  # noqa: E402

METIERS = {"infirmier (IFSI)": r"IFSI|infirmi(?!er en pratique)", "ergothérapeute": r"ergoth",
           "orthophoniste": r"orthophon", "psychomotricien": r"psychomot", "manipulateur radio": r"manipulat|électroradiolog",
           "diététicien": r"di[ée]t[ée]ti", "pédicure-podologue": r"p[ée]dicur|podolog", "orthoptiste": r"orthopt",
           "audioprothésiste": r"audioproth"}
PARAMEDICAL = re.compile("|".join(METIERS.values()) + r"|param[ée]dical", re.I)


def main() -> None:
    sections = [json.loads(x) for x in open(os.path.join(DEPOT, "data/procedures/sections.jsonl"), encoding="utf-8")]
    out = ["# B310 : IFSI et paramédical, inventaire (0 USD)\n", "## 1. Le corpus, par métier\n"]
    for m, p in METIERS.items():
        h = [s for s in sections if re.search(p, s["titre"] + " " + s["texte"], re.I)]
        out.append(f"{m:20s} {len(h):2d} sections ; sources : {sorted({s['source_id'] for s in h})}")
    cherchees, citees, tours = Counter(), Counter(), []
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            texte = " ".join([t["question"] or ""] + [h.get("content", "") for h in t["history"] or [] if h.get("role") == "user"])
            if not PARAMEDICAL.search(texte) or SANTE.search(texte):
                continue
            tours.append(t["id"])
            for o in t["outils"]:
                if o["nom"] == "chercher_connaissance":
                    cherchees.update((o.get("meta") or {}).get("sections") or [])
            citees.update(list(dict.fromkeys(t["trace"].get("citations") or [])))
    out += ["", f"## 2. Tours d'IFSI ou de paramédical hors du déclencheur de M1 : {len(tours)} "
                f"({len(set(tours))} distincts : {sorted(set(tours))})\n",
            "Sections cherchées par le modèle (les plus fréquentes) : "
            + ", ".join(f"{k} {v}" for k, v in cherchees.most_common(12)),
            "Sections citées dans la réponse : " + ", ".join(f"{k} {v}" for k, v in citees.most_common(12))]
    open(os.path.join(ICI, "inventaire_b310.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
