"""Rapport du juge du lot C (CONTRAT-lotC, section 7 ; décision de Matteo 10856, option A), depuis les verdicts bruts.
Aucun appel d'API.

Lit les verdicts `judge_v2` du lot C (v2c, vertical seulement) et de l'étape 4 (v2e4), et calcule :
- le critère principal, publié deux fois (Jarvis, 26/09 22h37) :
  a) les 59 tours hors recouvrement avec le gate F, secours compris. Lecture prudente : un tour en panne ou en secours
     vide compte comme un échec de réponse, qu'il soit jugé ou non ;
  b) sans les tours en secours du lot C, contre les MÊMES tours de l'étape 4 ;
- les garde-fous de la section 7, sur (a) : erreur de fait <= 5 sur 59, refus <= 5 sur 79, note >= 4,13 ;
- la note par critère, l'échantillon figé de 25 conversations contre ChatGPT + recherche, les verdicts des tours en
  secours, la liste des erreurs de fait.
Les fonctions de recouvrement, d'intervalle et de bloc sont celles du rapport de l'étape 4, importées telles quelles.
    .venv/bin/python docs/cerveau/lotC/mesures/rapport_juge_lotC.py
Sortie : docs/cerveau/lotC/mesures/rapport_juge_lotC.json.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
_spec = importlib.util.spec_from_file_location("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
rj4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rj4)

R = RACINE / "results/multiversion"
V_C = R / "2026-09-26_v2c/judge_v2/verdicts.jsonl"
T_C = R / "2026-09-26_v2c/v2c__vertical.jsonl"
T_E4 = R / "2026-09-26_v2e4/v2e4__vertical.jsonl"
NOTE_E4 = 4.13


def verdicts(chemin: Path, version: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(chemin))
            if x["version"] == version and x["banc"] == "vertical"}


def bloc_prudent(verd: dict, tours: list, echecs_hors_juge: set) -> dict:
    """Comme le bloc de l'étape 4, mais l'échec prudent compte aussi un secours vide (jugé ou non)."""
    b = rj4.bloc(verd, tours, set())
    echecs = {t for t in tours if (t in verd and verd[t]["erreur_factuelle"]) or t in echecs_hors_juge}
    b["prudent_echecs"] = len(echecs)
    b["part_prudente"] = round(100 * len(echecs) / len(tours), 1)
    b["ic95_prudent"] = rj4.wilson(len(echecs), len(tours))
    b.pop("prudent_erreurs_plus_pannes", None)
    return b


def par_critere(verd: dict, tours: list) -> dict:
    j = [verd[t] for t in tours if t in verd]
    return {c: round(sum(x[c] for x in j) / len(j), 2) for c in rj4.CRITERES} if j else {}


def main() -> dict:
    v = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in v["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    traces = {(r["id"], r["turn"]): r for r in map(json.loads, open(T_C))}
    secours = {k: r["trace"]["secours"] for k, r in traces.items() if (r.get("trace") or {}).get("secours")}
    pannes = {k for k, r in traces.items() if r.get("error")}
    vides = {k for k, s in secours.items() if s == "vide"}
    vc = verdicts(V_C, "v2c")
    ve4 = rj4.verdicts("v2e4", "vertical")
    pannes_e4 = {(r["id"], r["turn"]) for r in map(json.loads, open(T_E4)) if r.get("error")}
    ech = json.loads((R / "echantillon_vertical_25.json").read_text())
    tours_ech = [t for t in tous if t[0] in set(ech["ids"])]

    a59, a79 = bloc_prudent(vc, hors, pannes | vides), bloc_prudent(vc, tous, pannes | vides)
    hors_b = [t for t in hors if t not in secours]
    tous_b = [t for t in tous if t not in secours]
    out = {
        "verdicts": len(vc), "attendus": len(traces) - len(pannes),
        "recouvrement": len(commun), "hors_recouvrement": len(hors),
        "secours": {f"{a}.{b}": s for (a, b), s in sorted(secours.items())},
        "secours_hors_recouvrement": sorted(f"{a}.{b}" for (a, b) in secours if (a, b) not in commun),
        "a_secours_compris": {"hors_recouvrement_59": a59, "vertical_79": a79,
                              "par_critere_79": par_critere(vc, tous),
                              "sans_outil_de_donnees": _sans_outil(vc)},
        "b_sans_secours_memes_tours": {
            "hors_recouvrement": {"tours": len(hors_b), "lot_c": bloc_prudent(vc, hors_b, pannes),
                                  "etape4": bloc_prudent(ve4, hors_b, pannes_e4)},
            "vertical": {"tours": len(tous_b), "lot_c": bloc_prudent(vc, tous_b, pannes),
                         "etape4": bloc_prudent(ve4, tous_b, pannes_e4),
                         "par_critere_lot_c": par_critere(vc, tous_b), "par_critere_etape4": par_critere(ve4, tous_b)},
            # Relecture de Jarvis (26/09 22h44) : strictement appariés = jugés des deux côtés (V-INF-05.0, en panne à
            # l'étape 4, n'y a pas de verdict ; les lectures ci-dessus gardent 73 tours côté lot C contre 72 jugés).
            "apparies_strict": {
                "hors_recouvrement": _apparies(vc, ve4, [t for t in hors_b if t in vc and t in ve4]),
                "vertical": _apparies(vc, ve4, [t for t in tous_b if t in vc and t in ve4])}},
        "etape4_pour_memoire": {"hors_recouvrement_59": bloc_prudent(ve4, hors, pannes_e4),
                                "vertical_79": bloc_prudent(ve4, tous, pannes_e4),
                                "par_critere_79": par_critere(ve4, tous)},
        "echantillon_34": {"lot_c": bloc_prudent(vc, tours_ech, pannes | vides),
                           "chatgpt_web": rj4.bloc(rj4.verdicts("chatgpt_web", "vertical"), tours_ech, set())},
        "verdicts_des_secours": [{"tour": f"{a}.{b}", "secours": s, "erreur": vc[(a, b)]["erreur_factuelle"],
                                  "refus": vc[(a, b)]["refus"], "note": round(rj4.note(vc[(a, b)]), 2),
                                  "detail": vc[(a, b)].get("erreur_detail")}
                                 for (a, b), s in sorted(secours.items()) if (a, b) in vc],
    }
    out["critere_principal"] = {
        "plancher": "< 10 %, au plus 5 sur 59 (lecture prudente, secours compris)",
        "a_prudent": f"{a59['prudent_echecs']}/{a59['tours']}", "a_sur_juges": f"{a59['erreurs']}/{a59['juges']}",
        "tenu": a59["prudent_echecs"] <= 5,
        "b_lot_c": f"{out['b_sans_secours_memes_tours']['hors_recouvrement']['lot_c']['erreurs']}/{len(hors_b)}",
        "b_etape4": f"{out['b_sans_secours_memes_tours']['hors_recouvrement']['etape4']['prudent_echecs']}/{len(hors_b)}"}
    out["garde_fous"] = {
        "erreur_hors_recouvrement_le_5": {"valeur": a59["prudent_echecs"], "tenu": a59["prudent_echecs"] <= 5},
        "aucune_panne": {"valeur": len(pannes), "tenu": not pannes},
        "note_ge_4_13": {"valeur": a79["note"], "tenu": (a79["note"] or 0) >= NOTE_E4},
        "refus_le_5_sur_79": {"valeur": a79["refus"], "tenu": a79["refus"] <= 5},
        "secours_le_5_sur_146_constat": {"valeur": "voir bancs_lotC.json (6 au vertical, 7 au lot 0)"}}
    out["erreurs_v2c"] = [{"id": x["id"], "tour": x["turn"], "detail": x["erreur_detail"],
                           "hors_recouvrement": (x["id"], x["turn"]) not in commun,
                           "secours": secours.get((x["id"], x["turn"]))}
                          for x in vc.values() if x["erreur_factuelle"]]
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


def _apparies(vc: dict, ve4: dict, tours: list) -> dict:
    def r(verd):
        j = [verd[t] for t in tours]
        return {"erreurs": sum(x["erreur_factuelle"] for x in j), "refus": sum(x["refus"] for x in j),
                "note": round(sum(rj4.note(x) for x in j) / len(j), 2)}
    return {"tours": len(tours), "lot_c": r(vc), "etape4": r(ve4)}


def _sans_outil(vc: dict) -> dict:
    so = rj4.sans_outil_de_donnees(T_C)
    j = [vc[t] for t in so if t in vc]
    return {"tours": len(so), "juges": len(j), "erreurs": sum(x["erreur_factuelle"] for x in j),
            "note": round(sum(rj4.note(x) for x in j) / len(j), 2) if j else None}


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("verdicts", "attendus", "critere_principal", "garde_fous")},
                     ensure_ascii=False, indent=1))
    print(f"{len(o['erreurs_v2c'])} erreurs de fait (v2c)")
