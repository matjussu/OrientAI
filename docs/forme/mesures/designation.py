"""Mesures du contrat du lot B (docs/forme/CONTRAT-forme-lotB.md, sections 1, 4 et 8), hors ligne, 0 appel API.

    python docs/forme/mesures/designation.py      # -> docs/forme/mesures/designation.json

Corpus : les traces v2e5 du 27/09 (results/multiversion/2026-09-27_v2e5/, g5, gatef, lot0, vertical), hors
court-circuit, et docs/forme/mesures/regle_forme.json pour le critère (c). Sonde du vérificateur sur tous les
identifiants de la base C, avec son témoin positif dans le même run : sans témoin, un zéro ne prouverait rien.
"""
from __future__ import annotations

import json
import math
import sqlite3
import statistics as st
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402

TAG = RACINE / "results/multiversion/2026-09-27_v2e5"
BANCS = ("g5", "gatef", "lot0", "vertical")
SORTIE = Path(__file__).with_name("designation.json")


def rang_proche(xs: list[float], p: float) -> float:
    """Percentile au rang le plus proche (rang = plafond de p x n), la définition du PROTOCOLE multiversion."""
    s = sorted(xs)
    return s[max(0, math.ceil(p * len(s)) - 1)]


def traces() -> list[dict]:
    out = []
    for b in BANCS:
        for ligne in (TAG / f"v2e5__{b}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(ligne)
            if r.get("trace") and not r["trace"].get("court_circuit"):
                out.append(r)
    return out


def sortie(r: dict) -> int:
    return sum(u.get("sortie", 0) for m, u in (r.get("usage") or {}).items() if m == "zai-glm-5-3")


def mesurer() -> dict:
    recs = traces()
    appels_outils = [a["secondes"] for r in recs for a in r["trace"]["appels_modele"]
                     if a.get("finish_reason") == "tool_calls"]
    executes = [o for r in recs for o in r["trace"]["outils"] if o.get("execute")]
    erreurs = Counter(str(o["erreur"]) for o in executes if o.get("erreur"))
    repetitions = sum(1 for r in recs for a, b in zip(r["trace"]["etapes"], r["trace"]["etapes"][1:]) if a == b)
    par_banc = {}
    for b in ("g5", "gatef"):
        rb = [r for r in recs if r["banc"] == b]
        par_banc[b] = {"tours": len(rb), "appels_mediane": st.median(len(r["trace"]["appels_modele"]) for r in rb),
                       "sortie_moyenne": round(sum(map(sortie, rb)) / len(rb))}
    regle = json.loads((Path(__file__).with_name("regle_forme.json")).read_text(encoding="utf-8"))
    n_c = [int(x["n_c"]) for x in regle["corpus"]["v2e5"]["reponses"] if str(x["court_circuit"]) != "True"]

    # Sonde du vérificateur : aucun nombre lu dans un marqueur, sur tous les identifiants ; témoin positif.
    ids = [i for (i,) in sqlite3.connect(RACINE / "data/processed/base_etape_c.sqlite").execute("SELECT id FROM formation")]
    sec = {"s1": {"texte": "Les vœux se formulent en janvier.", "source_id": "x"}}
    lus = c2 = c1 = 0
    for i in ids:
        t = f"La formation [[{i}]] ouvre. Selon la page [[s1]], la formation [[{i}]] ouvre en septembre."
        lus += len(vf.chiffres(t))
        c2 += len(vf.nombres_hors_section(t, sec))
        c1 += len(vf.citations_invalides(t, sec))
    temoin = "La formation [[psup:2495]] a 52 places. Selon la page [[s1]], il faut 3 ans."
    temoin_chiffres = [(c.value, c.unit) for c in vf.chiffres(temoin)]
    temoin_c2 = vf.nombres_hors_section(temoin, sec)
    if not temoin_chiffres or not temoin_c2:
        raise SystemExit("témoin positif muet : la sonde est aveugle, ses zéros ne prouvent rien")

    return {
        "tours": len(recs),
        "fin_annoncee": sum(1 for r in recs if r["trace"].get("fin_annoncee")),
        "reecritures": sum(1 for r in recs if len(r["trace"].get("brouillons") or []) > 1),
        "appels_a_outils": {"n": len(appels_outils), "mediane_s": round(st.median(appels_outils), 1),
                            "p90_s": round(rang_proche(appels_outils, 0.9), 1)},
        "sortie_moyenne": round(sum(map(sortie, recs)) / len(recs)),
        "par_banc": par_banc,
        "critere_c": {"tours_au_moins_1": sum(1 for x in n_c if x >= 1), "moyenne": round(sum(n_c) / len(n_c), 1),
                      "max": max(n_c)},
        "outils_executes": len(executes), "outils_en_erreur": dict(erreurs),
        "tours_avec_erreur": sum(1 for r in recs if any(o.get("execute") and o.get("erreur")
                                                         for o in r["trace"]["outils"])),
        "etapes": sum(len(r["trace"]["etapes"]) for r in recs), "repetitions_consecutives": repetitions,
        "sonde_marqueurs": {"identifiants": len(ids), "nombres_lus": lus, "c2": c2, "c1": c1,
                            "temoin_chiffres": temoin_chiffres, "temoin_c2": [x["valeur"] for x in temoin_c2]},
    }


if __name__ == "__main__":
    m = mesurer()
    SORTIE.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(m, ensure_ascii=False, indent=1))
