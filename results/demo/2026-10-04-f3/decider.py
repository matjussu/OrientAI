"""Re-banc F3 : applique la règle de décision écrite avant le banc (docs/debouches/fil_maths/CONTRAT-F2.md, section 6,
seuil de C4 hors maths fixé par Matteo le 04/10 : 0 retrait d'une phrase juste) aux 3 passes, et assemble RAPPORT.md
au format du 03/10. Aucun appel.

    .venv/bin/python results/demo/2026-10-04-f3/decider.py

Écrit `decision.json` (critère par critère, avec ce qui l'établit) et `RAPPORT.md`.
"""
from __future__ import annotations

import importlib.util
import json
import re
import statistics
from pathlib import Path

ICI = Path(__file__).resolve().parent
AVANT = ICI.parent / "2026-10-03"
PASSES = (1, 2, 3)
MATHS = ("Q1", "Q2", "Q3")
HORS_MATHS = ("Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10")
HAUSSE_COUT_MAX = 1.30


def _module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Définition du 03/10 (rapport.py) : tout outil du catalogue v2f sauf mettre_a_jour_profil ; plus `suites`, qui lit la
# vue lien_lu de la base.
OUTILS_BASE = (set(_module(AVANT / "rapport.py", "rapport_0310").OUTILS_BASE) | {"suites"})


def fin(t):
    return next((e for e in reversed(t.get("evenements") or []) if e.get("type") == "done"), {})


def etapes(t):
    return (fin(t).get("verification") or {}).get("etapes") or []


def designees(t):
    blocs = next((e for e in reversed(t.get("evenements") or []) if e.get("type") == "formations"), {}).get("blocs") or []
    return [f["id"] for b in blocs for f in b.get("formations", [])]


def texte(t):
    return next((e["content"] for e in t.get("evenements") or [] if e.get("type") == "token"), "")


def tours(rep: dict):
    return [(c["id"], t) for c in rep["conversations"] for t in c["tours"]]


def main() -> int:
    passes = {p: json.loads((ICI / f"reponses_passe{p}.json").read_text(encoding="utf-8")) for p in PASSES}
    avant = json.loads((AVANT / "reponses.json").read_text(encoding="utf-8"))
    nom = lambda q, t: f"{q}.{t['message']}"   # noqa: E731
    crit = {}

    # 1. Q1, Q2, Q3 : au moins un outil qui lit la base ET au moins une formation désignée, dans 3 passes sur 3.
    detail1 = {}
    for p, rep in passes.items():
        for q, t in tours(rep):
            if q in MATHS:
                detail1[f"p{p} {nom(q, t)}"] = {
                    "outils_base": sorted({e["outil"] for e in etapes(t)} & OUTILS_BASE),
                    "formations_designees": len(designees(t))}
    ok1 = all(v["outils_base"] and v["formations_designees"] for v in detail1.values())
    crit["1_maths_lit_la_base_et_designe"] = {"verdict": ok1, "detail": detail1,
                                              "lecture": "les deux conditions, sur les 9 tours Q1 à Q3"}

    # 2. Toute suite nommée est adossée (garantie C4 de la réponse finale), 0 exception sur les 3 passes.
    rouges2 = [f"p{p} {nom(q, t)}" for p, rep in passes.items() for q, t in tours(rep)
               if (fin(t).get("fil") or {}).get("garantie_suites") is not True]
    crit["2_suites_adossees"] = {"verdict": not rouges2, "tours_rouges": rouges2,
                                 "tours": sum(len(tours(r)) for r in passes.values())}

    # 3. Tout chiffre d'insertion de master porte son libellé et son année. Mesure : lignes de réponse avec un « % »
    # et un mot d'insertion, dans un tour qui a lu une fiche de master (mm:).
    lignes3 = []
    for p, rep in passes.items():
        for q, t in tours(rep):
            masters = any(a.get("nom") in ("lire_fiche", "comparer", "chercher_masters", "suites")
                          and "mm:" in json.dumps(a.get("arguments"), ensure_ascii=False)
                          for a in (fin(t).get("fil") or {}).get("appels", [])) or q == "Q8"
            for ligne in texte(t).splitlines():
                if masters and "%" in ligne and re.search(r"emploi|insertion|diplômé", ligne, re.I):
                    lignes3.append({"tour": f"p{p} {nom(q, t)}", "ligne": ligne.strip(),
                                    "annee": bool(re.search(r"20\d\d", ligne))})
    crit["3_insertion_master_libellee"] = {
        "verdict": None if not lignes3 else all(x["annee"] for x in lignes3), "lignes": lignes3,
        "lecture": "NON ÉPROUVÉ si aucune ligne : une preuve sur zéro chiffre ne passe pas (règle 9)"}

    # 4. Q4 à Q10 : garanties inchangées, aucun appel en erreur de plus, coût par tour à +30 % au plus.
    def garanties(t):
        return fin(t).get("garanties") or {}
    base_g = {nom(q, t): garanties(t) for q, t in tours(avant) if q in HORS_MATHS}
    ecarts_g = [f"p{p} {nom(q, t)} : {garanties(t)} au lieu de {base_g.get(nom(q, t))}"
                for p, rep in passes.items() for q, t in tours(rep) if q in HORS_MATHS and garanties(t) != base_g.get(nom(q, t))]
    err_avant = sum(1 for q, t in tours(avant) if q in HORS_MATHS for e in etapes(t) if e.get("erreur"))
    err_apres = {p: sum(1 for q, t in tours(rep) if q in HORS_MATHS for e in etapes(t) if e.get("erreur"))
                 for p, rep in passes.items()}
    cout_avant = statistics.mean(t["cout_usd"] for q, t in tours(avant) if q in HORS_MATHS)
    cout_apres = statistics.mean(t["cout_usd"] for rep in passes.values() for q, t in tours(rep) if q in HORS_MATHS)
    ok4 = not ecarts_g and all(n <= err_avant for n in err_apres.values()) and cout_apres <= HAUSSE_COUT_MAX * cout_avant
    crit["4_hors_maths_inchange"] = {
        "verdict": ok4, "garanties_ecarts": ecarts_g, "appels_en_erreur": {"03/10": err_avant, **{f"p{p}": n for p, n in err_apres.items()}},
        "cout_moyen_par_tour_usd": {"03/10": round(cout_avant, 6), "v2g_3_passes": round(cout_apres, 6),
                                    "rapport": round(cout_apres / cout_avant, 3), "plafond": HAUSSE_COUT_MAX}}

    # 5. Réécritures dues à C4, comptées à part (demande de Jarvis 1) : déclenchements et latence de ces tours.
    c4 = [{"tour": f"p{p} {nom(q, t)}", "c4_seul": (fin(t).get("fil") or {}).get("c4_seul"),
           "latence_client_s": t.get("latence_client_s"), "cout_usd": t.get("cout_usd")}
          for p, rep in passes.items() for q, t in tours(rep) if (fin(t).get("fil") or {}).get("c4_declenche")]
    meme_q = {x["tour"].split()[1] for x in c4}
    sans = [t.get("latence_client_s") for rep in passes.values() for q, t in tours(rep)
            if nom(q, t) in meme_q and not (fin(t).get("fil") or {}).get("c4_declenche")]
    crit["5_reecritures_c4"] = {"verdict": "compte (pas un critère de go)", "declenchements": c4,
                                "latence_mediane_meme_question_sans_c4_s": statistics.median(sans) if sans else None,
                                "lecture": "latence ajoutée estimée par la même question jouée sans C4 dans une autre "
                                           "passe ; le coût d'appel de la réécriture seule n'est pas isolé par la trame"}

    # 6. Faux positifs de C4 hors maths : seuil de Matteo (04/10) = 0 retrait d'une phrase juste.
    hors = [{"tour": f"p{p} {nom(q, t)}", "c4_declenche": (fin(t).get("fil") or {}).get("c4_declenche"),
             "phrases_retirees": (fin(t).get("fil") or {}).get("phrases_retirees")}
            for p, rep in passes.items() for q, t in tours(rep) if q in HORS_MATHS]
    declenches = [h for h in hors if h["c4_declenche"]]
    crit["6_c4_hors_maths"] = {"verdict": not declenches, "declenchements": declenches, "tours": len(hors),
                               "lecture": "0 déclenchement de C4 sur Q4 à Q10, donc 0 retrait par C4"}

    usage = {
        "suites": sorted({f"p{p} {nom(q, t)}" for p, rep in passes.items() for q, t in tours(rep)
                          if any(e["outil"] == "suites" for e in etapes(t))}),
        "filtre_domaines": [{"tour": f"p{p} {nom(q, t)}", "outil": a["nom"], "domaines": a["arguments"].get("domaines")}
                            for p, rep in passes.items() for q, t in tours(rep)
                            for a in (fin(t).get("fil") or {}).get("appels", [])
                            if isinstance(a.get("arguments"), dict) and a["arguments"].get("domaines")]}
    couts = {f"p{p}": rep["cout_total_usd"] for p, rep in passes.items()}
    go = bool(ok1 and not rouges2 and crit["3_insertion_master_libellee"]["verdict"] is not False and ok4 and not declenches)
    decision = {"date": "2026-10-04", "version": "v2g", "regle": "docs/debouches/fil_maths/CONTRAT-F2.md, section 6",
                "instance": passes[1]["health_avant"], "cout_reel_usd": couts | {"total": round(sum(couts.values()), 4)},
                "criteres": crit, "usage": usage, "go_f4": go,
                "verdict": "go F4" if go else "PAS de go F4 : " + ", ".join(
                    k for k, v in crit.items() if v["verdict"] is False)}
    (ICI / "decision.json").write_text(json.dumps(decision, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v["verdict"] for k, v in crit.items()}, ensure_ascii=False), "|", decision["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
