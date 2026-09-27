"""Rapport du juge de l'étape 6 (CONTRAT-etape6, section 8), depuis les verdicts bruts. Aucun appel d'API.

    .venv/bin/python docs/cerveau/etape6/mesures/rapport_juge_etape6.py     # écrit rapport_juge_etape6.json à côté

Lit les verdicts `judge_v2` de l'étape 6 (`results/multiversion/2026-09-27_v2e6/juge/judge_v2/verdicts.jsonl` : v2e6
au vertical, v2e6 et v2c sur les 40 tours de procédure du lot 0) et ceux du lot C au vertical. Classes de tours : les
étiquettes gelées de `etiquettes_procedure.json` (sha vérifié par `inventaire_etape6.py`). Le recouvrement avec le gate F,
le bloc et le bloc prudent sont ceux des rapports de l'étape 4 et du lot C, importés tels quels (instruments inchangés).

- P1 : couverture moyenne sur les 34 tours de procédure du vertical, seuil 4,00 (départ 3,68) ;
- P2 : erreurs de fait sur ces 34 tours, au plus 4 ;
- garde-fous 1 à 4 (juge ; 5 et 6 sont déterministes, dans `bancs_etape6.json` et les mesures du gate F) ;
- lot 0 : v2e6 contre le lot C sur les 40 tours de procédure, mêmes réponses du lot C ;
- erreurs de fait : chacune avec le détail du juge, les phrases citantes et les sections citées, pour la relecture de
  Jarvis contre la source (colonne brut, colonne après relecture ; la décision se lit sur le brut).
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
ICI = Path(__file__).resolve().parent
R = RACINE / "results/multiversion"


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rj4 = _module("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
rjc = _module("rjc", RACINE / "docs/cerveau/lotC/mesures/rapport_juge_lotC.py")

V_E6 = R / "2026-09-27_v2e6/juge/judge_v2/verdicts.jsonl"
V_C = R / "2026-09-26_v2c/judge_v2/verdicts.jsonl"
T_E6 = {b: R / f"2026-09-27_v2e6/v2e6__{b}.jsonl" for b in ("vertical", "lot0")}
T_C = {b: R / f"2026-09-26_v2c/v2c__{b}.jsonl" for b in ("vertical", "lot0")}
CITATION = re.compile(r"\[\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]\]")
LIGNE = re.compile(r"(?<=[.!?])\s+|\n+")


def verdicts(chemin: Path, version: str, banc: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(chemin)) if x["version"] == version and x["banc"] == banc}


def traces(chemin: Path) -> dict:
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(chemin))}


def resume(verd: dict, tours: list) -> dict:
    j = [verd[t] for t in tours if t in verd]
    return {"tours": len(tours), "juges": len(j), "couverture": round(sum(x["couverture"] for x in j) / len(j), 2),
            "note": round(sum(rj4.note(x) for x in j) / len(j), 2), "erreurs": sum(x["erreur_factuelle"] for x in j),
            "refus": sum(x["refus"] for x in j), "par_critere": rjc.par_critere(verd, tours)}


def phrases_citantes(texte: str) -> list[dict]:
    return [{"phrase": p.strip(), "sections": CITATION.findall(p)} for p in LIGNE.split(texte or "") if CITATION.search(p)]


def main() -> dict:
    lab = {(e["banc"], e["id"], e["turn"]): e for e in
           json.loads((ICI / "etiquettes_procedure.json").read_text(encoding="utf-8"))["tours"]}
    v = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in v["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    proc = [t for t in tous if ("vertical", *t) in lab]
    te, tc = traces(T_E6["vertical"]), traces(T_C["vertical"])
    secours = {k: r["trace"]["secours"] for k, r in te.items() if (r.get("trace") or {}).get("secours")}
    pannes = {k for k, r in te.items() if r.get("error")}
    vides = {k for k, s in secours.items() if s == "vide"}
    pannes_c = {k for k, r in tc.items() if r.get("error")}
    vides_c = {k for k, r in tc.items() if (r.get("trace") or {}).get("secours") == "vide"}
    ve, vc = verdicts(V_E6, "v2e6", "vertical"), verdicts(V_C, "v2c", "vertical")
    lat_max = max(r["latency_s"] for r in te.values() if r.get("latency_s") is not None)

    p_e6, p_c = resume(ve, proc), resume(vc, proc)
    a59, a59c = rjc.bloc_prudent(ve, hors, pannes | vides), rjc.bloc_prudent(vc, hors, pannes_c | vides_c)
    a79, a79c = rjc.bloc_prudent(ve, tous, pannes | vides), rjc.bloc_prudent(vc, tous, pannes_c | vides_c)
    proc_ss = [t for t in proc if t not in secours]

    l0 = [(i, t) for (b, i, t) in lab if b == "lot0"]
    l0e, l0c = verdicts(V_E6, "v2e6", "lot0"), verdicts(V_E6, "v2c", "lot0")
    te0 = traces(T_E6["lot0"])
    sec0 = {k for k, r in te0.items() if (r.get("trace") or {}).get("secours")}

    erreurs = []
    for banc, verd, tr in (("vertical", ve, te), ("lot0", l0e, te0)):
        for k, x in sorted(verd.items()):
            if not x["erreur_factuelle"]:
                continue
            t = tr[k].get("trace") or {}
            e = lab.get((banc, *k))
            erreurs.append({"banc": banc, "tour": f"{k[0]}.{k[1]}", "classe": e["niveau"] if e else "non",
                            "fait_etiquete": e["fait"] if e else None,
                            "hors_recouvrement": (k not in commun) if banc == "vertical" else None,
                            "secours": t.get("secours"), "verdict_detail": x["erreur_detail"],
                            "cause_echec": x.get("cause_echec"), "commentaire": x.get("commentaire"),
                            "sections_citees": t.get("citations") or [],
                            "phrases_citantes": phrases_citantes(t.get("reponse_citee") or "")})
    out = {
        "verdicts": {"vertical_v2e6": len(ve), "lot0_v2e6": len(l0e), "lot0_v2c": len(l0c)},
        "recouvrement": len(commun), "hors_recouvrement": len(hors), "tours_procedure_vertical": len(proc),
        "P1_couverture_procedure": {"etape6": p_e6["couverture"], "lot_c": p_c["couverture"], "seuil": 4.0,
                                    "tenu": p_e6["couverture"] >= 4.0},
        "P2_erreurs_procedure": {"etape6": p_e6["erreurs"], "lot_c": p_c["erreurs"], "seuil": 4,
                                 "tenu": p_e6["erreurs"] <= 4},
        "procedure_vertical_34": {"etape6": p_e6, "lot_c": p_c},
        # Lecture annexe (pas une règle) : les 34 tours sans les secours de l'étape 6, mêmes tours des deux côtés.
        "procedure_vertical_sans_secours_e6": {"tours": len(proc_ss), "etape6": resume(ve, proc_ss),
                                               "lot_c": resume(vc, proc_ss)},
        "garde_fous": {
            "1_echecs_hors_recouvrement_le_5": {"valeur": a59["prudent_echecs"], "sur": len(hors),
                                                "erreurs_jugees": a59["erreurs"], "tenu": a59["prudent_echecs"] <= 5,
                                                "lot_c": a59c["prudent_echecs"]},
            "2_aucune_panne_latence_max_le_125": {"pannes": len(pannes), "latence_max_s": lat_max,
                                                  "tenu": not pannes and lat_max <= 125},
            "3_note_ge_3_93": {"valeur": a79["note"], "lot_c": a79c["note"], "tenu": a79["note"] >= 3.93},
            "4_refus_le_8": {"valeur": a79["refus"], "lot_c": a79c["refus"], "tenu": a79["refus"] <= 8},
        },
        "vertical_79": {"etape6": a79 | {"par_critere": rjc.par_critere(ve, tous)},
                        "lot_c": a79c | {"par_critere": rjc.par_critere(vc, tous)}},
        "hors_recouvrement_59": {"etape6": a59, "lot_c": a59c},
        "secours_vertical": {f"{a}.{b}": s for (a, b), s in sorted(secours.items())},
        "verdicts_des_secours": [{"tour": f"{a}.{b}", "secours": s, "erreur": ve[(a, b)]["erreur_factuelle"],
                                  "refus": ve[(a, b)]["refus"], "note": round(rj4.note(ve[(a, b)]), 2),
                                  "couverture": ve[(a, b)]["couverture"]}
                                 for (a, b), s in sorted(secours.items()) if (a, b) in ve],
        "lot0_40_procedure": {"etape6": resume(l0e, l0), "lot_c": resume(l0c, l0),
                              "sans_secours_e6": {"tours": len([t for t in l0 if t not in sec0]),
                                                  "etape6": resume(l0e, [t for t in l0 if t not in sec0]),
                                                  "lot_c": resume(l0c, [t for t in l0 if t not in sec0])}},
        "erreurs_de_fait_v2e6": erreurs,
        "erreurs_de_fait_v2c_lot0": [{"tour": f"{i}.{t}", "detail": x["erreur_detail"]}
                                     for (i, t), x in sorted(l0c.items()) if x["erreur_factuelle"]],
    }
    (ICI / "rapport_juge_etape6.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("verdicts", "recouvrement", "tours_procedure_vertical", "P1_couverture_procedure",
                                        "P2_erreurs_procedure", "garde_fous")}, ensure_ascii=False, indent=1))
    for k in ("procedure_vertical_34", "procedure_vertical_sans_secours_e6", "lot0_40_procedure"):
        print(k, json.dumps(o[k], ensure_ascii=False))
    print(len(o["erreurs_de_fait_v2e6"]), "erreurs de fait v2e6 :",
          [(e["banc"], e["tour"], e["classe"]) for e in o["erreurs_de_fait_v2e6"]])
