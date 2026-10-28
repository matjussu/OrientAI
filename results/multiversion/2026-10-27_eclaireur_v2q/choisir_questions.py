"""Choix des 12 questions de l'éclaireur v2q (REGLE.md, section 2), tiré des traces du banc de recette de la v2p du
26/10 (`../2026-10-26_recette_v2p/v2p__vertical.jsonl`, joué chez Mistral) ; aucune liste tapée à la main.

Règle, dans l'ordre de priorité (la garde de budget coupe par la fin) :
1. les 3 questions de la sonde du 26/10 (`docs/vitesse/lot2/sondes/sonde_glm52.json`) ;
2. les conversations à un tour qui ont atteint l'échéance au banc v2p ;
3. celles à un tour où la v2p a fait au plus une recherche (risque « réponse sans recherche ») ;
4. pour compléter à 12 : en alternant santé et maths (domaines encore peu présents), la plus longue (latence v2p) non
   encore prise.
Seules les conversations à un tour sont prises : 12 questions, 12 tours par version.
Coût estimé chez Scaleway : jetons mesurés au banc v2p, au tarif plein de Scaleway (`PRICES["glm-5.3"]`, aucun tarif de
cache publié), filtre et embedding au tarif Mistral.

    .venv/bin/python results/multiversion/2026-10-27_eclaireur_v2q/choisir_questions.py   (depuis la racine du dépôt)
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))

from src.eval.battery.config import PRICES  # noqa: E402
from src.eval.multiversion.lanceur import charger_banc  # noqa: E402

TRACES = ICI.parent / "2026-10-26_recette_v2p/v2p__vertical.jsonl"
SONDE = RACINE / "docs/vitesse/lot2/sondes/sonde_glm52.json"
N = 12


def recherches(r: dict) -> int:
    return sum(1 for o in r["trace"].get("outils", []) if o.get("execute") and o["nom"] != "mettre_a_jour_profil")


def cout_scaleway(r: dict) -> float:
    total = 0.0
    for m, u in r["usage"].items():
        pin, pout = PRICES["glm-5.3" if m == "zai-glm-5-3" else m]
        total += (u.get("entree", 0) * pin + u.get("sortie", 0) * pout) / 1e6
    return total


def ids_sonde() -> list[str]:
    s = SONDE.read_text(encoding="utf-8")
    items, _ = charger_banc("vertical")
    vus = [i["id"] for i in items if f'"{i["id"]}.0"' in s or f'"{i["id"]}"' in s]
    return vus


def choisir() -> tuple[list[tuple[str, str]], dict]:
    items, _ = charger_banc("vertical")
    un = [i["id"] for i in items if len(i["turns"]) == 1]
    v2p = {r["id"]: r for r in map(json.loads, TRACES.read_text(encoding="utf-8").splitlines()) if r["turn"] == 0}
    choix: list[tuple[str, str]] = []

    def prendre(i, motif):
        if i not in [c for c, _ in choix] and len(choix) < N:
            choix.append((i, motif))

    for i in ids_sonde():
        prendre(i, "sonde du 26/10")
    for i in sorted((i for i in un if v2p[i]["trace"].get("echeance")), key=lambda i: -v2p[i]["latency_s"]):
        prendre(i, "échéance au banc v2p")
    for i in sorted((i for i in un if recherches(v2p[i]) <= 1), key=lambda i: (recherches(v2p[i]), i)):
        prendre(i, f"{recherches(v2p[i])} recherche au banc v2p")
    restes = {d: sorted((i for i in un if i.startswith(d)), key=lambda i: -v2p[i]["latency_s"]) for d in ("V-SAN", "V-MAT")}
    while len(choix) < N and any(restes.values()):
        for d in ("V-SAN", "V-MAT"):
            while restes[d] and restes[d][0] in [c for c, _ in choix]:
                restes[d].pop(0)
            if restes[d]:
                prendre(restes[d].pop(0), "plus longue restante de son domaine")
    couts = [cout_scaleway(v2p[i]) for i, _ in choix]
    tous = sorted(cout_scaleway(v2p[i]) for i in un)
    stats = {"tours_un_seul": len(un), "estime_par_version_usd": round(sum(couts), 3),
             "estime_deux_versions_usd": round(2 * sum(couts), 3), "max_selection_usd": round(max(couts), 3),
             "mediane_36_usd": round(statistics.median(tous), 3), "max_36_usd": round(tous[-1], 3)}
    return [(i, m) for i, m in choix], {**stats, "par_question": {i: round(c, 3) for (i, _), c in zip(choix, couts)}}


if __name__ == "__main__":
    choix, stats = choisir()
    for n, (i, m) in enumerate(choix, 1):
        print(f"{n:2} {i:9} {m:38} {stats['par_question'][i]:.3f} USD")
    print(json.dumps({k: v for k, v in stats.items() if k != "par_question"}, ensure_ascii=False))
    print("LIMITE=" + ",".join(i for i, _ in choix))
