"""Rapport du banc de recette v2i (REGLE.md de ce dossier, écrite avant le run), depuis les verdicts bruts. Aucun appel d'API.

Lit `judge_v2/verdicts.jsonl` de ce tag (versions v2i et v2iA : la même réponse, cartes S et cartes A ; v2c : lot C
figé ; chatgpt_web : référence du 25/09 figée), les traces (`*__vertical.jsonl`) et le classement manuel de P2
(`classement_p2.json`, s'il existe : {"<id>.<tour>": {"classe": "carte_perimee" | "erreur", ...}}). Les fonctions de
recouvrement, de bloc et de bloc prudent sont celles des rapports du 26/09, importées telles quelles.
    .venv/bin/python -I results/multiversion/2026-10-12_recette_v2i/rapport_recette.py
Sortie : rapport_recette.json (à côté)."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rj4 = _module("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
rjc = _module("rjc", RACINE / "docs/cerveau/lotC/mesures/rapport_juge_lotC.py")

G1_MAX, G2_MIN = 5, 3.93                     # 26/09 : 5/59 (lecture a, prudente) et note 3,93 (REGLE.md, section 3)
DERIVE_ECHECS, DERIVE_NOTE = 2, 0.20          # P1
LIMITE_G1, LIMITE_G2 = 6, 3.88                # P7
P8 = ("V-INF-02", "V-INF-04", "V-INF-05", "V-INF-08", "V-MAT-08", "V-SAN-05", "V-SAN-15", "V-SAN-16")


def verdicts(version: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(ICI / "judge_v2/verdicts.jsonl"))
            if x["version"] == version and x["banc"] == "vertical"}


def traces(version: str) -> dict:
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(ICI / f"{version}__vertical.jsonl"))}


def echecs_hors_juge(tr: dict) -> set:
    """Tour en erreur technique ou en secours vide : échec dans la lecture prudente, jugé ou non (lot C, 26/09)."""
    return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}


def lire(verd: dict, tous: list, hors: list, ech: list, hj: set, perimees: set = frozenset()) -> dict:
    """G1 (59, prudent), G2 (79), sur 34, et la même chose sans les conversations de P8. `perimees` : tours sortis de
    G1 par P2 (leur erreur n'est pas comptée)."""
    v = {k: ({**x, "erreur_factuelle": False} if k in perimees else x) for k, x in verd.items()}
    sans = lambda ts: [t for t in ts if t[0] not in P8]  # noqa: E731
    return {"hors_recouvrement_59": rjc.bloc_prudent(v, hors, hj), "vertical_79": rjc.bloc_prudent(v, tous, hj),
            "echantillon_34": rjc.bloc_prudent(v, ech, hj),
            "p8_hors_recouvrement_46": rjc.bloc_prudent(v, sans(hors), hj),
            "p8_vertical_66": rjc.bloc_prudent(v, sans(tous), hj),
            "par_critere_79": rjc.par_critere(v, tous)}


def main() -> dict:
    banc = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    ids_ech = set(json.loads((RACINE / "results/multiversion/echantillon_vertical_25.json").read_text())["ids"])
    ech = [t for t in tous if t[0] in ids_ech]
    assert (len(tous), len(hors), len(ech)) == (79, 59, 34), (len(tous), len(hors), len(ech))

    tv, tc = traces("v2i"), traces("v2c")
    hj_v, hj_c = echecs_hors_juge(tv), echecs_hors_juge(tc)
    vS, vA, vC, vW = verdicts("v2i"), verdicts("v2iA"), verdicts("v2c"), verdicts("chatgpt_web")
    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}
    perimees = {(k.rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items()
                if c["classe"] == "carte_perimee"}
    erreurs_s = sorted(k for k, x in vS.items() if x["erreur_factuelle"])
    non_classees = [f"{a}.{b}" for a, b in erreurs_s if f"{a}.{b}" not in classement]

    out = {"verdicts": {"v2i": len(vS), "v2iA": len(vA), "v2c": len(vC), "chatgpt_web": len(vW)},
           "S_v2i_avec_perimees": lire(vS, tous, hors, ech, hj_v),
           "S_v2i_sans_perimees": lire(vS, tous, hors, ech, hj_v, perimees),
           "S_lot_c_rejuge": lire(vC, tous, hors, ech, hj_c),
           "S_chatgpt_web_34": rjc.bloc_prudent(vW, ech, set()),
           "A_v2i": lire(vA, tous, hors, ech, hj_v)}

    # Décision (REGLE.md, section 3) : sur la lecture S, cartes périmées sorties de G1 (P2).
    g1 = out["S_v2i_sans_perimees"]["hors_recouvrement_59"]["prudent_echecs"]
    g2 = out["S_v2i_sans_perimees"]["vertical_79"]["note"]
    c59, c79 = out["S_lot_c_rejuge"]["hors_recouvrement_59"], out["S_lot_c_rejuge"]["vertical_79"]
    derive = abs(c59["prudent_echecs"] - G1_MAX) > DERIVE_ECHECS or abs(c79["note"] - G2_MIN) > DERIVE_NOTE
    g1_ok, g2_ok = g1 <= G1_MAX, g2 >= G2_MIN
    if non_classees:
        verdict = f"incomplet : {len(non_classees)} erreur(s) de fait v2i non classées (P2)"
    elif derive:
        verdict = "non concluant (dérive du juge, P1)"
    elif g1_ok and g2_ok:
        verdict = "gelable"
    elif (g1 <= LIMITE_G1 and g2 >= LIMITE_G2) and (g1 == LIMITE_G1 or g2 < G2_MIN):
        verdict = "à la limite (P7)"
    else:
        verdict = "non gelable"
    out["decision"] = {"G1": f"{g1}/59", "G1_tenu": g1_ok, "G2": g2, "G2_tenu": g2_ok,
                       "G1_avec_perimees": f"{out['S_v2i_avec_perimees']['hors_recouvrement_59']['prudent_echecs']}/59",
                       "P1_lot_c_rejuge": {"G1": f"{c59['prudent_echecs']}/59", "note": c79["note"], "derive": derive},
                       "verdict": verdict, "non_classees": non_classees}

    # P2 et P9 : chaque erreur de fait v2i en S, son classement, le verdict A du même tour.
    out["P2_erreurs_v2i_S"] = [
        {"tour": f"{a}.{b}", "hors_recouvrement": (a, b) not in commun, "p8": a in P8,
         "detail_juge": vS[(a, b)]["erreur_detail"], "classement": classement.get(f"{a}.{b}"),
         "A_erreur": vA.get((a, b), {}).get("erreur_factuelle"), "A_detail": vA.get((a, b), {}).get("erreur_detail")}
        for a, b in erreurs_s]
    out["P9_desaccords"] = [e["tour"] for e in out["P2_erreurs_v2i_S"]
                            if (e["classement"] or {}).get("classe") == "carte_perimee" and e["A_erreur"]]
    # P3 et P4 : secours, refus.
    sec = {f"{a}.{b}": (r.get("trace") or {}).get("secours") for (a, b), r in tv.items()
           if (r.get("trace") or {}).get("secours")}
    out["P3_secours_v2i"] = {"nombre": len(sec), "vides": sum(s == "vide" for s in sec.values()), "tours": sec,
                             "constat_plus_de_6": len(sec) > 6}
    out["P4_refus"] = {"v2i_S_79": out["S_v2i_avec_perimees"]["vertical_79"]["refus"],
                       "lot_c_rejuge_79": c79["refus"], "lot_c_26_09": 8,
                       "v2i_S_refus_p8": sum(1 for k, x in vS.items() if x["refus"] and k[0] in P8)}
    out["erreurs_techniques_v2i"] = sorted(f"{a}.{b}" for (a, b), r in tv.items() if r.get("error"))
    (ICI / "rapport_recette.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o["decision"], ensure_ascii=False, indent=1))
