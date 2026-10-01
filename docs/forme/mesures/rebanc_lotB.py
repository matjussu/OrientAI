"""Mesures du re-banc du lot B (docs/forme/CONTRAT-forme-lotB.md, section 8), hors ligne, 0 appel API.

    python docs/forme/mesures/rebanc_lotB.py --tag 2026-10-xx_v2f [--version v2f] [--avant 2026-09-27_v2e5]

Lit `results/multiversion/<tag>/<version>__<banc>.jsonl` et, pour l'avant, les traces v2e5 du 27/09 sur les mêmes
bancs. Écrit `results/multiversion/<tag>/rebanc_lotB.json` et imprime le tableau des seuils.

Mesures (seuils écrits avant le run, contrat 8.3 et 8.4) :
- D1  marqueur de formation `[[id]]` laissé dans la réponse affichée : 0, bloquant ;
- D1b identifiant de formation sous une autre forme dans la réponse (`[psup:…]`, `psup:123`) : publié ;
- D2  parmi les tours où (c) >= 1 (critère de docs/forme/mesures/regle_forme.py, rejoué sur le texte affiché), part
      de ceux qui ont au moins une formation désignée valide : >= 90 %, bloquant. Les secours sont hors dénominateur
      (un secours « fiches » est désigné par le code, pas par le modèle) et comptés à part ;
- D3  marqueurs invalides / marqueurs écrits : <= 5 %, alerte ;
- D4  accord de forme : classe sur les désignées contre classe sur (c) ; 10 désaccords tirés (graine GRAINE_D4) ;
- D5  répartition des formes rendues par `src/api/forme.py` ;
- N1, N2, N6, N7, N8, N9 : adossés et citations, pannes et latence max, secours, appels et jetons par tour, p90.
N3 à N5 (gate F, G5) : `python -m src.eval.multiversion.gate_f` et `gate_g5`, instruments existants.

Contrôle de l'instrument : joué sur les traces v2e5 (`--version v2e5 --tag 2026-09-27_v2e5`), D2 doit être bas,
puisque le prompt v3 ne demande aucun marqueur. Un D2 haut sur v2e5 voudrait dire que l'instrument ne mesure rien.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sqlite3
import statistics as st
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).parent))
import regle_forme as rf  # noqa: E402

from src.api import forme  # noqa: E402
from src.v2 import designation as des  # noqa: E402

R = RACINE / "results/multiversion"
BANCS = ("palier0", "gatef", "g5")
GRAINE_D4 = "lotB-D4-2026-10-01"
SEUIL_D2, SEUIL_D3 = 0.90, 0.05
AVANT = {"g5": {"appels_mediane": 3.0, "sortie_moyenne": 4740, "secours": 3},
         "gatef": {"appels_mediane": 3.0, "sortie_moyenne": 6060, "secours": 0}}   # designation.json, RAPPORT v2e5
FUITE_ID = re.compile(r"\b(?:psup|psup_app|mm):[A-Za-z0-9]")


def p90(xs: list[float]) -> float | None:
    s = sorted(xs)
    return s[max(0, math.ceil(0.9 * len(s)) - 1)] if s else None


def sortie(r: dict) -> int:
    return sum(u.get("sortie", 0) for m, u in (r.get("usage") or {}).items() if m == "zai-glm-5-3")


def forme_rendue(t: dict, con: sqlite3.Connection, texte: str) -> str:
    """R0 à R7 (contrat 2.2), une étiquette par tour ; R6 et R7 priment, puis R5, puis la forme du bloc unique."""
    if forme.verification(t, texte)["ouvrir"]:
        return "R6_absence"
    b = forme.formations(t, con)
    if b is None:
        return "R0_texte"
    if b["tableaux_remplaces"]:
        return "R7_tableau_remplace"
    if len(b["blocs"]) == 2:
        return "R5_deux_plateformes"
    x = b["blocs"][0]
    return {"fiche": "R1_fiche", "liste": "R2_liste"}.get(x["forme"]) or (
        "R4_groupe" if x["groupe_par_etablissement"] else "R3_tableau")


def lire(tag: str, version: str, banc: str) -> list[dict]:
    chemins = [R / tag / f"{version}__{banc}.jsonl"] if banc != "palier0" else sorted((R / tag / "palier0").glob("*__*.jsonl"))
    out = []
    for c in chemins:
        if c.exists():
            out += [json.loads(l) | {"banc_mesure": banc} for l in c.read_text(encoding="utf-8").splitlines() if l.strip()]
    return out


def mesurer(tag: str, version: str) -> dict:
    con = sqlite3.connect(rf.BASE)
    recs = [r for b in BANCS for r in lire(tag, version, b)]
    if not recs:
        raise SystemExit(f"aucune trace {version} sous results/multiversion/{tag}/")
    fiches = rf.charger_fiches(set().union(*(rf.ids_utiles(r) for r in recs)))
    lignes, ecrits, invalides = [], 0, 0
    for r in recs:
        t = r.get("trace") or {}
        if r.get("error") or not t:
            lignes.append({"id": r["id"], "turn": r.get("turn"), "banc": r["banc_mesure"], "panne": True})
            continue
        texte = r.get("answer") or ""
        a = rf.analyser(r, con, fiches)
        ec = des.ecrits(t.get("reponse_designee") or "")
        ecrits += len(ec)
        invalides += len(t.get("designations_invalides") or [])
        d = t.get("designees") or []
        lignes.append({
            "id": r["id"], "turn": r.get("turn"), "banc": r["banc_mesure"], "panne": False,
            "court_circuit": bool(t.get("court_circuit")), "secours": t.get("secours") or "aucun",
            "n_c": a["n_c"], "n_designees": len(d), "designees_par": t.get("designees_par"),
            "d1": len(des.MARQUEUR.findall(texte)), "d1b": FUITE_ID.findall(des.MARQUEUR.sub("", texte)),
            "classe_c": rf.classe(a["n_c"]), "classe_d": rf.classe(len(d)),
            "forme": forme_rendue(t, con, texte),
            "adosses": t.get("garantie_adosses"), "citations": t.get("garantie_citations"),
            "latence_s": r.get("latency_s"), "appels": len(t.get("appels_modele") or []), "sortie": sortie(r),
        })
    ok = [x for x in lignes if not x["panne"] and not x["court_circuit"]]
    denom = [x for x in ok if x["n_c"] >= 1 and x["secours"] == "aucun"]
    couverts = [x for x in denom if x["n_designees"] >= 1]
    desaccords = [x for x in ok if x["classe_c"] != x["classe_d"] and x["secours"] == "aucun"]
    tirage = random.Random(GRAINE_D4).sample(desaccords, min(10, len(desaccords)))
    par_banc = {}
    for b in BANCS:
        xs = [x for x in ok if x["banc"] == b]
        if not xs:
            continue
        par_banc[b] = {"tours": len(xs), "pannes": sum(1 for x in lignes if x["banc"] == b and x["panne"]),
                       "secours": sum(1 for x in xs if x["secours"] != "aucun"),
                       "appels_mediane": st.median(x["appels"] for x in xs),
                       "sortie_moyenne": round(sum(x["sortie"] for x in xs) / len(xs)),
                       "latence_max_s": max(x["latence_s"] or 0 for x in xs),
                       "latence_p90_s": p90([x["latence_s"] for x in xs if x["latence_s"] is not None])}
    return {
        "tag": tag, "version": version, "tours": len(lignes),
        "D1": sum(x.get("d1", 0) for x in ok), "D1b": [(x["id"], x["turn"], x["d1b"]) for x in ok if x["d1b"]],
        "D2": {"tours_c_au_moins_1": len(denom), "couverts": len(couverts),
               "taux": round(len(couverts) / len(denom), 4) if denom else None,
               "non_couverts": [(x["id"], x["turn"], x["n_c"]) for x in denom if x["n_designees"] == 0],
               "secours_hors_denominateur": sum(1 for x in ok if x["n_c"] >= 1 and x["secours"] != "aucun")},
        "D3": {"ecrits": ecrits, "invalides": invalides, "taux": round(invalides / ecrits, 4) if ecrits else None},
        "D4": {"accord": round(1 - len(desaccords) / len([x for x in ok if x["secours"] == "aucun"]), 4) if ok else None,
               "desaccords": len(desaccords), "tirage": [(x["id"], x["turn"], x["classe_c"], x["classe_d"]) for x in tirage]},
        "D5": dict(Counter(x["forme"] for x in ok)),
        "N1": {"adosses_rouges": [(x["id"], x["turn"]) for x in ok if x["adosses"] is False],
               "citations_rouges": [(x["id"], x["turn"]) for x in ok if x["citations"] is False]},
        "par_banc": par_banc, "avant": AVANT,
        "lignes": lignes,
    }


def verdict(m: dict) -> list[tuple[str, str, bool | None]]:
    d2 = m["D2"]["taux"]
    out = [("D1 marqueurs affichés", str(m["D1"]), m["D1"] == 0),
           ("D2 couverture", f"{m['D2']['couverts']}/{m['D2']['tours_c_au_moins_1']} = {d2}",
            None if d2 is None else d2 >= SEUIL_D2),
           ("D3 invalides", f"{m['D3']['invalides']}/{m['D3']['ecrits']}",
            None if m["D3"]["taux"] is None else m["D3"]["taux"] <= SEUIL_D3),
           ("N1 adossés et citations", f"{len(m['N1']['adosses_rouges'])} + {len(m['N1']['citations_rouges'])} rouges",
            not m["N1"]["adosses_rouges"] and not m["N1"]["citations_rouges"])]
    for b, x in m["par_banc"].items():
        out.append((f"N2 {b} pannes, latence max", f"{x['pannes']}, {x['latence_max_s']} s",
                    x["pannes"] == 0 and x["latence_max_s"] <= 125))
        if b in AVANT:
            a = AVANT[b]
            out += [(f"N6 {b} secours", f"{x['secours']} (avant {a['secours']})", x["secours"] <= a["secours"] + 2),
                    (f"N7 {b} appels/tour médiane", f"{x['appels_mediane']} (avant {a['appels_mediane']})",
                     x["appels_mediane"] <= a["appels_mediane"]),
                    (f"N8 {b} jetons de sortie/tour", f"{x['sortie_moyenne']} (plafond {round(a['sortie_moyenne'] * 1.05)})",
                     x["sortie_moyenne"] <= a["sortie_moyenne"] * 1.05),
                    (f"N9 {b} latence p90 (publiée)", f"{x['latence_p90_s']} s", None)]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--version", default="v2f")
    ap.add_argument("--sortie", default=None, help="chemin du JSON (défaut : <tag>/rebanc_lotB.json)")
    a = ap.parse_args()
    m = mesurer(a.tag, a.version)
    m["verdict"] = [{"mesure": n, "valeur": v, "tenu": t} for n, v, t in verdict(m)]
    sortie_ = Path(a.sortie) if a.sortie else R / a.tag / f"rebanc_lotB_{a.version}.json"
    sortie_.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for x in m["verdict"]:
        etat = {True: "tenu", False: "NON TENU", None: "publié"}[x["tenu"]]
        print(f"{x['mesure']:<38} {x['valeur']:<34} {etat}")
    print("D5", m["D5"])
    print(f"-> {sortie_}")


if __name__ == "__main__":
    main()
