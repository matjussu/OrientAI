"""Rapport du banc de recette v2m2 (REGLE.md de ce dossier : §2, §3 D1, §5, §6), depuis les verdicts bruts du juge
(`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium, grille RUBRIC_V2M : v2m, v2l et chatgpt_web jugées ensemble),
les contrôles par le code (`controles_code_v2m2.json`) et la lecture humaine de D5 (`lecture_D5.json`, écrite avant
tout verdict lu). Aucun appel d'API. Recouvrement et intervalle de Wilson : ceux de l'étape 4 (`rapport_juge.py`),
importés tels quels ; le bloc est réécrit ici parce que la grille v2m n'a pas les critères de l'étape 4.

D1 (§3) : erreurs de fait sur les 59 tours hors recouvrement, lecture prudente (erreur du juge ou panne) : v2m au plus
v2l ; chaque erreur v2m est classée à la main (`classement_p2.json` : « erreur », « carte_perimee » ou
« juge_en_tort »). Notes par critère (v2m, v2l, ChatGPT) ; une petite différence est « non concluant » (pas de passe de
bruit, §2). §5 : les 10 paires de lecture de Matteo, dans `paires_v2l_v2m.md`.

Usage : ~/projets/OrientIA/.venv/bin/python -I results/multiversion/2026-10-14_recette_v2m2/rapport_recette_v2m2.py
"""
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
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


rj4 = _module("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")

CRITERES = ("justesse", "repond_question", "clarte", "comprehension")   # RUBRIC_V2M, src/eval/battery/judge.py


def verdicts(version: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(ICI / "judge/verdicts.jsonl"))
            if x["version"] == version and x["banc"] == "vertical"}


def traces(version: str) -> dict:
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(ICI / f"{version}__vertical.jsonl"))}


def echecs_hors_juge(tr: dict) -> set:
    return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}


def note(x: dict) -> float:
    return sum(x[c] for c in CRITERES) / len(CRITERES)


def bloc(verd: dict, tours: list, echecs: set) -> dict:
    juges = [verd[t] for t in tours if t in verd]
    err = {t for t in tours if (t in verd and verd[t]["erreur_factuelle"]) or t in echecs}
    return {"tours": len(tours), "juges": len(juges), "erreurs_juge": sum(x["erreur_factuelle"] for x in juges),
            "prudent_echecs": len(err), "part_prudente": round(100 * len(err) / len(tours), 1),
            "ic95_prudent": rj4.wilson(len(err), len(tours)), "refus": sum(x["refus"] for x in juges),
            "note": round(sum(note(x) for x in juges) / len(juges), 2) if juges else None,
            "par_critere": {c: round(sum(x[c] for x in juges) / len(juges), 2) for c in CRITERES} if juges else {}}


def main() -> dict:
    banc = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    ids_ech = set(json.loads((RACINE / "results/multiversion/echantillon_vertical_25.json").read_text())["ids"])
    ech = [t for t in tous if t[0] in ids_ech]
    assert (len(tous), len(hors), len(ech)) == (79, 59, 34)

    tm, tl = traces("v2m"), traces("v2l")
    vm, vl, vw = verdicts("v2m"), verdicts("v2l"), verdicts("chatgpt_web")
    assert (len(vm), len(vl), len(vw)) == (79, 79, 34), (len(vm), len(vl), len(vw))
    hm, hl = echecs_hors_juge(tm), echecs_hors_juge(tl)
    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}
    # Comme au banc v2l : seule « carte_perimee » sort du compte. « juge_en_tort » reste compté et publié à côté
    # (out["decision"]["juge_en_tort"]) : la REGLE ne dit pas qu'il sort du compte, Jarvis et Matteo tranchent.
    perimees = {(k.rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items()
                if c["classe"] == "carte_perimee"}
    vm_p = {k: ({**x, "erreur_factuelle": False} if k in perimees else x) for k, x in vm.items()}

    out = {"verdicts": {"v2m": len(vm), "v2l": len(vl), "chatgpt_web": len(vw)},
           "v2m": {"hors_59": bloc(vm_p, hors, hm), "vertical_79": bloc(vm_p, tous, hm), "echantillon_34": bloc(vm_p, ech, hm)},
           "v2m_avant_classement": {"hors_59": bloc(vm, hors, hm), "vertical_79": bloc(vm, tous, hm)},
           "v2l": {"hors_59": bloc(vl, hors, hl), "vertical_79": bloc(vl, tous, hl), "echantillon_34": bloc(vl, ech, hl)},
           "chatgpt_web": {"echantillon_34": bloc(vw, ech, set())}}

    erreurs_m = sorted(k for k, x in vm.items() if x["erreur_factuelle"])
    non_classees = [f"{a}.{b}" for a, b in erreurs_m if f"{a}.{b}" not in classement]
    e_m, e_l = out["v2m"]["hors_59"]["prudent_echecs"], out["v2l"]["hors_59"]["prudent_echecs"]
    j_m, j_l = out["v2m"]["vertical_79"]["par_critere"]["justesse"], out["v2l"]["vertical_79"]["par_critere"]["justesse"]
    ctrl = json.loads((ICI / "controles_code_v2m2.json").read_text())["resume"]
    durs_code = {k: ctrl[k] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8")}
    d1 = e_m <= e_l
    if non_classees:
        verdict = f"incomplet : {len(non_classees)} erreur(s) de fait v2m à classer à la main (P2)"
    elif not d1 or any(v is not True for v in durs_code.values()):
        verdict = "échec"
    elif not ctrl["quatre_sur_cinq"]:
        verdict = "échec (moins de 4 cibles sur 5)"
    elif j_m < j_l:
        verdict = "non concluant (justesse moyenne v2m sous la v2l sans erreur de fait de plus), Matteo tranche"
    else:
        verdict = "réussi côté code et juge ; reste la lecture de Matteo (§5, §6)"
    out["decision"] = {"D1_erreurs_hors_59_prudent": f"v2m {e_m} contre v2l {e_l}", "D1_tenu": d1,
                       "justesse_moyenne_79": {"v2m": j_m, "v2l": j_l},
                       "points_durs_du_code": durs_code, "cibles_atteintes": ctrl["cibles_atteintes"],
                       "erreurs_v2m_non_classees": non_classees,
                       "juge_en_tort": sorted(k for k, c in classement.items() if c["classe"] == "juge_en_tort"),
                       "verdict": verdict}
    out["P2_erreurs_v2m"] = [{"tour": f"{a}.{b}", "hors_recouvrement": (a, b) not in commun,
                              "detail_juge": vm[(a, b)]["erreur_detail"], "classement": classement.get(f"{a}.{b}"),
                              "v2l_meme_tour_erreur": vl.get((a, b), {}).get("erreur_factuelle")} for a, b in erreurs_m]
    out["erreurs_v2l"] = sorted(f"{a}.{b}" for (a, b), x in vl.items() if x["erreur_factuelle"])
    deltas = sorted(((note(vm[t]) - note(vl[t]), t) for t in tous if t in vm and t in vl))
    out["baisses_5"] = [{"tour": f"{t[0]}.{t[1]}", "delta_note": round(d, 2),
                         "v2l": {c: vl[t][c] for c in CRITERES}, "v2m": {c: vm[t][c] for c in CRITERES},
                         "commentaire_juge_v2m": vm[t]["commentaire"], "commentaire_juge_v2l": vl[t]["commentaire"]}
                        for d, t in deltas[:5]]

    paires = json.loads((ICI / "controles_code_v2m2.json").read_text())["paires"]
    md = ["# Dix paires (v2l, v2m), sans note (REGLE §5)", "",
          "8 tirées avec la graine `paires-v2m-2026-10-14` parmi les 77 autres tours, plus V-INF-05.1 et V-SAN-18.0.",
          "Pour chaque paire : « plus clair », « pareil » ou « moins clair », et « une information utile a disparu : "
          "oui ou non ». Les cartes de formation affichées sous la réponse ne sont pas reproduites ici.", ""]
    for p in paires:
        a, b = p.rsplit(".", 1)
        k = (a, int(b))
        md += [f"## {p}", "", f"**Question** : {tm[k]['question']}", "", "### Avant (v2l, en prod)", "",
               tl[k]["answer"], "", "### Après (v2m)", "", tm[k]["answer"], "", "---", ""]
    (ICI / "paires_v2l_v2m.md").write_text("\n".join(md), encoding="utf-8")
    out["paires"] = paires
    (ICI / "rapport_recette_v2m2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("verdicts", "decision")}, ensure_ascii=False, indent=1))
