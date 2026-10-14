"""Diagnostic des échéances de la v2m (ordre 2026-10-14-1600), lecture seule des traces, aucun appel.

Trois runs du vertical (79 tours chacun) :
- v2l : `results/multiversion/2026-10-14_recette_v2m2/v2l__vertical.jsonl` (copie à l'octet du banc v2l du 13/10) ;
- v2m banc 1 : `results/multiversion/2026-10-14_recette_v2m/v2m__vertical.jsonl` (sorties brutes du 14/10 matin) ;
- v2m2 : `results/multiversion/2026-10-14_recette_v2m2/v2m__vertical.jsonl` (14/10 après-midi).

Par tour, depuis `trace` : `appels_modele` (secondes, finish_reason, outils_permis, caractères de raisonnement), `appels`
(tokens de sortie par appel terminé, dans l'ordre), `outils` (nom, secondes), `appels_coupes` et `echeance` (appel
coupé à l'échéance), `plafond_atteint`, `secours`. Phases :
- recherche : appels qui rendent `tool_calls` ;
- 1re écriture : premier appel qui rend `stop` avec outils permis ;
- réécritures : appels sans outils permis (après le vérificateur) ;
- coupé : l'appel en cours quand l'échéance tombe (`appels_coupes`) ;
- reste : latence du cerveau moins tout cela (outils, vérificateur, attente).

Usage (racine du worktree) : ~/projets/OrientIA/.venv/bin/python -I docs/v2/mesures/diagnostic_echeances_v2m.py
Sortie : `docs/v2/mesures/diagnostic_echeances_v2m.json`.
"""
from __future__ import annotations

import json
import statistics as st
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
R = RACINE / "results/multiversion"
RUNS = {"v2l": R / "2026-10-14_recette_v2m2/v2l__vertical.jsonl",
        "v2m_banc1": R / "2026-10-14_recette_v2m/v2m__vertical.jsonl",
        "v2m2": R / "2026-10-14_recette_v2m2/v2m__vertical.jsonl"}
MODELE = "zai-glm-5-3"
RECHERCHES = {"chercher_formations", "chercher_masters", "trouver_formation", "chercher_connaissance", "metiers",
              "suites", "comparer"}


def lire(p: Path) -> dict:
    return {f"{r['id']}.{r['turn']}": r for r in map(json.loads, p.read_text(encoding="utf-8").splitlines())}


def tour(r: dict) -> dict:
    t = r.get("trace") or {}
    am = t.get("appels_modele") or []
    sorties = [a["sortie"] for a in r.get("appels") or [] if a.get("modele") == MODELE]
    appels = []
    for i, a in enumerate(am):
        phase = ("recherche" if a.get("finish_reason") == "tool_calls" else
                 "reecriture" if not a.get("outils_permis") else "ecriture")
        s = sorties[i] if i < len(sorties) else None
        appels.append({"phase": phase, "s": a.get("secondes"), "raisonnement_car": a.get("raisonnement"),
                       "sortie_tokens": s, "s_par_k_sortie": round(1000 * a["secondes"] / s, 2) if s else None})
    coupes = t.get("appels_coupes") or []
    outils = t.get("outils") or []
    par_phase = {p: round(sum(a["s"] for a in appels if a["phase"] == p), 1) for p in ("recherche", "ecriture", "reecriture")}
    par_phase["coupe"] = round(sum(c.get("secondes") or 0 for c in coupes), 1)
    cerveau = (t.get("latence_s") or {}).get("cerveau_et_verification")
    par_phase["outils"] = round(sum(o.get("secondes") or 0 for o in outils), 1)
    par_phase["reste"] = round(cerveau - sum(par_phase.values()), 1) if cerveau is not None else None
    return {"latence": (t.get("latence_s") or {}).get("total", r.get("latency_s")), "secours": t.get("secours"),
            "echeance": bool(t.get("echeance")), "plafond_atteint": t.get("plafond_atteint"),
            "n_appels": len(am) + len(coupes), "n_coupes": len(coupes), "phases_s": par_phase,
            "raisonnement_car_total": sum(a["raisonnement_car"] or 0 for a in appels),
            "raisonnement_car_max": max([a["raisonnement_car"] or 0 for a in appels] or [0]),
            "sortie_tokens_total": sum(s for s in sorties),
            "recherches": sum(o.get("nom") in RECHERCHES for o in outils),
            "calculer": sum(o.get("nom") == "calculer" for o in outils),
            "calculer_refuses": sum(o.get("nom") == "calculer" and bool(o.get("erreur")) for o in outils),
            "lire_fiche": sum(o.get("nom") == "lire_fiche" for o in outils),
            "outils": [o.get("nom") for o in outils], "appels": appels}


def mediane(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 2) if xs else None


def resume_run(ts: dict) -> dict:
    appels = [a for t in ts.values() for a in t["appels"]]
    return {"tours": len(ts), "echeances": sorted(k for k, t in ts.items() if t["echeance"]),
            "secours": {k: t["secours"] for k, t in ts.items() if t["secours"]},
            "latence_mediane": mediane([t["latence"] for t in ts.values()]),
            "latence_p90": round(sorted(t["latence"] for t in ts.values())[int(0.9 * len(ts))], 1),
            "tours_au_dessus_de_90s": sum(t["latence"] > 90 for t in ts.values()),
            "plafond_atteint": sum(bool(t["plafond_atteint"]) for t in ts.values()),
            "appels_par_tour_median": mediane([t["n_appels"] for t in ts.values()]),
            "reecritures_tours": sum(any(a["phase"] == "reecriture" for a in t["appels"]) for t in ts.values()),
            "calculer_appels": sum(t["calculer"] for t in ts.values()),
            "calculer_refuses": sum(t["calculer_refuses"] for t in ts.values()),
            "tours_avec_calculer": sum(t["calculer"] > 0 for t in ts.values()),
            "par_appel": {p: {"n": sum(a["phase"] == p for a in appels),
                              "s_median": mediane([a["s"] for a in appels if a["phase"] == p]),
                              "raisonnement_car_median": mediane([a["raisonnement_car"] for a in appels if a["phase"] == p]),
                              "sortie_tokens_median": mediane([a["sortie_tokens"] for a in appels if a["phase"] == p]),
                              "s_par_k_sortie_median": mediane([a["s_par_k_sortie"] for a in appels if a["phase"] == p])}
                          for p in ("recherche", "ecriture", "reecriture")},
            "s_par_k_sortie_median_tous_appels": mediane([a["s_par_k_sortie"] for a in appels]),
            "phases_s_somme": {p: round(sum(t["phases_s"][p] or 0 for t in ts.values()), 0)
                               for p in ("recherche", "ecriture", "reecriture", "coupe", "outils", "reste")}}


REF_S_PAR_K = 3.62   # médiane du banc 1 (matin), appels de plus de 200 tokens de sortie : calculée par complements()


def quantile(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))]


def complements(p: Path) -> dict:
    """Débit du fournisseur, queue du raisonnement de recherche, lecture, calculer, et chaque échéance recalculée au
    débit du matin (`REF_S_PAR_K`)."""
    recs = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]
    spk, rr = [], []
    for r in recs:
        so = [a["sortie"] for a in r["appels"] if a["modele"] == MODELE]
        for i, a in enumerate(r["trace"]["appels_modele"]):
            if i < len(so) and so[i] > 200:
                spk.append(1000 * a["secondes"] / so[i])
            if a["finish_reason"] == "tool_calls":
                rr.append(a["raisonnement"])
    avec = [r for r in recs if any(o["nom"] == "calculer" for o in r["trace"]["outils"])]
    sans = [r for r in recs if r not in avec]

    def max_rech(r):
        return max([a["raisonnement"] for a in r["trace"]["appels_modele"] if a["finish_reason"] == "tool_calls"] or [0])

    echeances = {}
    for r in recs:
        t = r["trace"]
        if not t.get("echeance"):
            continue
        so = [a["sortie"] for a in r["appels"] if a["modele"] == MODELE]
        reel = sum(a["secondes"] for a in t["appels_modele"])
        matin = sum(min(a["secondes"], so[i] * REF_S_PAR_K / 1000 + 0.5) if i < len(so) else a["secondes"]
                    for i, a in enumerate(t["appels_modele"]))
        echeances[f"{r['id']}.{r['turn']}"] = {"secours": t.get("secours"), "appels_termines_s": round(reel, 1),
                                               "au_debit_du_matin_s": round(matin, 1),
                                               "appel_coupe_apres_s": round(sum(c["secondes"] for c in t.get("appels_coupes") or []), 1)}
    return {"s_par_k_sortie": {"p50": round(st.median(spk), 2), "p90": round(quantile(spk, .9), 2),
                               "lents_plus_de_8": sum(x > 8 for x in spk)},
            "raisonnement_recherche_car": {"p50": quantile(rr, .5), "p90": quantile(rr, .9), "p99": quantile(rr, .99)},
            "appels_recherche_plus_de_30s": sum(a["secondes"] > 30 for r in recs for a in r["trace"]["appels_modele"]
                                                if a["finish_reason"] == "tool_calls"),
            "appel_termine_le_plus_long_s": max(a["secondes"] for r in recs for a in r["trace"]["appels_modele"]),
            "fiches_lues": sum(len(o["arguments"].get("ids") or ([o["arguments"]["id"]] if o["arguments"].get("id") else []))
                               for r in recs for o in r["trace"]["outils"] if o["nom"] == "lire_fiche"),
            "calculer": {"latence_mediane_avec": mediane([r["latency_s"] for r in avec]),
                         "latence_mediane_sans": mediane([r["latency_s"] for r in sans]),
                         "max_raisonnement_recherche_median_avec": mediane([max_rech(r) for r in avec]),
                         "max_raisonnement_recherche_median_sans": mediane([max_rech(r) for r in sans])} if avec else None,
            "echeances_au_debit_du_matin": echeances}


def main() -> dict:
    runs = {n: {k: tour(r) for k, r in lire(p).items()} for n, p in RUNS.items()}
    assert all(len(v) == 79 for v in runs.values())
    cibles = sorted({k for ts in runs.values() for k, t in ts.items() if t["echeance"]})
    out = {"runs": {n: resume_run(ts) | {"complements": complements(RUNS[n])} for n, ts in runs.items()},
           "tours_a_l_echeance_un_run_au_moins": cibles,
           "par_tour": {k: {n: {c: runs[n][k][c] for c in ("latence", "secours", "plafond_atteint", "n_appels",
                                                            "n_coupes", "phases_s", "raisonnement_car_total",
                                                            "raisonnement_car_max", "sortie_tokens_total",
                                                            "recherches", "lire_fiche", "calculer", "calculer_refuses",
                                                            "outils")}
                            | {"appels": [(a["phase"], a["s"], a["raisonnement_car"], a["sortie_tokens"])
                                          for a in runs[n][k]["appels"]]}
                            for n in runs} for k in cibles}}
    # Mêmes tours, trois runs : écarts de latence et ce qui les porte, sur les 79.
    deltas = []
    for k in runs["v2l"]:
        a, b, c = runs["v2l"][k], runs["v2m_banc1"][k], runs["v2m2"][k]
        deltas.append({"tour": k, "v2l": a["latence"], "v2m_banc1": b["latence"], "v2m2": c["latence"],
                       "raisonnement_v2l": a["raisonnement_car_total"], "raisonnement_v2m2": c["raisonnement_car_total"],
                       "sortie_v2l": a["sortie_tokens_total"], "sortie_v2m2": c["sortie_tokens_total"],
                       "calculer_v2m2": c["calculer"]})
    out["memes_tours"] = {
        "latence_mediane": {n: mediane([d[n] for d in deltas]) for n in ("v2l", "v2m_banc1", "v2m2")},
        "raisonnement_total_median": {"v2l": mediane([d["raisonnement_v2l"] for d in deltas]),
                                      "v2m2": mediane([d["raisonnement_v2m2"] for d in deltas])},
        "sortie_totale_mediane": {"v2l": mediane([d["sortie_v2l"] for d in deltas]),
                                  "v2m2": mediane([d["sortie_v2m2"] for d in deltas])},
        "tours_v2m2_plus_lents_que_v2l": sum(d["v2m2"] > d["v2l"] for d in deltas),
        "tours_v2m2_plus_lents_que_banc1": sum(d["v2m2"] > d["v2m_banc1"] for d in deltas),
        "plus_grands_ecarts_v2m2_moins_v2l": sorted(deltas, key=lambda d: d["v2l"] - d["v2m2"])[:10]}
    (Path(__file__).with_suffix(".json")).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({"runs": o["runs"], "cibles": o["tours_a_l_echeance_un_run_au_moins"],
                      "memes_tours": {k: v for k, v in o["memes_tours"].items() if k != "plus_grands_ecarts_v2m2_moins_v2l"}},
                     ensure_ascii=False, indent=1))
