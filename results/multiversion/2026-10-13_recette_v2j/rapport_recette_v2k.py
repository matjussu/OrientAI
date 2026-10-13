"""Rapport du banc de recette v2k (REGLE.md de ce dossier : §3 à §5, avenants §7 à §9), depuis les verdicts bruts du juge
(`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium : v2k, v2i et chatgpt_web jugées ensemble) et les contrôles par le
code (`controles_code_v2k.json`). Aucun appel d'API. Les fonctions de recouvrement et de bloc prudent sont celles des
rapports du 26/09 et de la recette v2i, importées telles quelles.

D1 (§3) : (a) erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2k au plus v2i ; chaque erreur v2k
est à classer à la main (`classement_p2.json` : « erreur » ou « carte_perimee ») ; (b) note « références » sur les 79,
v2k moins v2i : 0 ou plus tenu, baisse de 0,14 ou moins non concluant, plus de 0,14 échec.
Dérive (§5, lue sous §7 a) : v2i rejugée à plus de 0,20 de 4,21 ; publiée, elle ne mesure plus une dérive (juge changé).
§4 a : notes par critère, et les 5 plus fortes baisses tour à tour (note globale) v2k contre v2i.
§4 c : 6 paires tirées avec la graine `paires-v2j-2026-10-13` parmi les 79 tours, écrites dans `paires_v2i_v2k.md`.

Usage : ~/projets/OrientIA/.venv/bin/python -I results/multiversion/2026-10-13_recette_v2j/rapport_recette_v2k.py
"""
from __future__ import annotations

import importlib.util
import json
import random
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
rjc = _module("rjc", RACINE / "docs/cerveau/lotC/mesures/rapport_juge_lotC.py")

MARGE_REFERENCES = 0.14            # §3, mesurée sur Opus low (§7 a : non mesurée sous Sonnet medium)
NOTE_V2I_12_10, DERIVE_NOTE = 4.21, 0.20


def verdicts(version: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(ICI / "judge/verdicts.jsonl"))
            if x["version"] == version and x["banc"] == "vertical"}


def traces(version: str) -> dict:
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(ICI / f"{version}__vertical.jsonl"))}


def echecs_hors_juge(tr: dict) -> set:
    return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}


def moyenne(verd: dict, tours: list, c: str) -> float:
    j = [verd[t][c] for t in tours if t in verd]
    return round(sum(j) / len(j), 3)


def main() -> dict:
    banc = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    ids_ech = set(json.loads((RACINE / "results/multiversion/echantillon_vertical_25.json").read_text())["ids"])
    ech = [t for t in tous if t[0] in ids_ech]
    assert (len(tous), len(hors), len(ech)) == (79, 59, 34)

    tk, ti = traces("v2k"), traces("v2i")
    vk, vi, vw = verdicts("v2k"), verdicts("v2i"), verdicts("chatgpt_web")
    hk, hi = echecs_hors_juge(tk), echecs_hors_juge(ti)
    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}
    perimees = {(k.rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items() if c["classe"] == "carte_perimee"}
    vk_p = {k: ({**x, "erreur_factuelle": False} if k in perimees else x) for k, x in vk.items()}

    out = {"verdicts": {"v2k": len(vk), "v2i": len(vi), "chatgpt_web": len(vw)},
           "v2k": {"hors_59": rjc.bloc_prudent(vk_p, hors, hk), "vertical_79": rjc.bloc_prudent(vk_p, tous, hk),
                   "echantillon_34": rjc.bloc_prudent(vk_p, ech, hk), "par_critere_79": rjc.par_critere(vk, tous),
                   "par_critere_34": rjc.par_critere(vk, ech)},
           "v2k_avant_classement": {"hors_59": rjc.bloc_prudent(vk, hors, hk)},
           "v2i": {"hors_59": rjc.bloc_prudent(vi, hors, hi), "vertical_79": rjc.bloc_prudent(vi, tous, hi),
                   "par_critere_79": rjc.par_critere(vi, tous), "par_critere_34": rjc.par_critere(vi, ech)},
           "chatgpt_web": {"echantillon_34": rjc.bloc_prudent(vw, ech, set()), "par_critere_34": rjc.par_critere(vw, ech)}}

    erreurs_k = sorted(k for k, x in vk.items() if x["erreur_factuelle"])
    non_classees = [f"{a}.{b}" for a, b in erreurs_k if f"{a}.{b}" not in classement]
    e_k, e_i = out["v2k"]["hors_59"]["prudent_echecs"], out["v2i"]["hors_59"]["prudent_echecs"]
    d_ref = round(moyenne(vk, tous, "references") - moyenne(vi, tous, "references"), 3)
    note_vi = out["v2i"]["vertical_79"]["note"]
    derive = abs(note_vi - NOTE_V2I_12_10) > DERIVE_NOTE
    ctrl = json.loads((ICI / "controles_code_v2k.json").read_text())["resume"]
    durs_code = {k: ctrl[k] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6")}

    d1a = e_k <= e_i
    d1b = "tenu" if d_ref >= 0 else ("non concluant" if d_ref >= -MARGE_REFERENCES else "échec")
    if non_classees:
        verdict = f"incomplet : {len(non_classees)} erreur(s) de fait v2k à classer à la main (P2)"
    elif not d1a or d1b == "échec" or any(v is not True for k, v in durs_code.items() if k != "D5") \
            or durs_code["D5"] not in (True, "à relire"):
        verdict = "échec"
    elif d1b == "non concluant" or derive:
        verdict = "non concluant"
    else:
        verdict = "réussi" if ctrl["lisibilite_ameliore"] else "réussi, forme à trancher"
    out["decision"] = {"D1a_erreurs_hors_59": f"v2k {e_k} contre v2i {e_i}", "D1a_tenu": d1a,
                       "D1b_references_v2k_moins_v2i": d_ref, "D1b": d1b,
                       "note_v2i_rejugee": note_vi, "ecart_a_4_21": round(note_vi - NOTE_V2I_12_10, 2),
                       "critere_derive_declenche": derive, "lecture_derive": "§7 a : juge changé, ne mesure plus une dérive",
                       "points_durs_du_code": durs_code, "encarts_doux_en_trop": ctrl["encarts_doux_en_trop"],
                       "lisibilite_amelioree": ctrl["lisibilite_ameliore"], "erreurs_v2k_non_classees": non_classees,
                       "verdict": verdict}
    out["P2_erreurs_v2k"] = [{"tour": f"{a}.{b}", "hors_recouvrement": (a, b) not in commun,
                              "detail_juge": vk[(a, b)]["erreur_detail"], "classement": classement.get(f"{a}.{b}"),
                              "v2i_meme_tour_erreur": vi.get((a, b), {}).get("erreur_factuelle")} for a, b in erreurs_k]
    deltas = sorted(((rj4.note(vk[t]) - rj4.note(vi[t]), t) for t in tous if t in vk and t in vi))
    out["baisses_5"] = [{"tour": f"{t[0]}.{t[1]}", "delta_note": round(d, 2),
                         "v2i": {c: vi[t][c] for c in rj4.CRITERES}, "v2k": {c: vk[t][c] for c in rj4.CRITERES},
                         "commentaire_juge_v2k": vk[t]["commentaire"], "commentaire_juge_v2i": vi[t]["commentaire"]}
                        for d, t in deltas[:5]]
    out["baisses_references"] = sorted(f"{a}.{b}" for (a, b) in tous if (a, b) in vk and (a, b) in vi
                                       and vk[(a, b)]["references"] < vi[(a, b)]["references"])

    paires = random.Random("paires-v2j-2026-10-13").sample(sorted(tous), 6)
    md = ["# Six paires avant/après (v2i, v2k), sans note (REGLE §4 c)", "",
          "Tirées avec la graine `paires-v2j-2026-10-13` parmi les 79 tours du vertical.", ""]
    for a, b in paires:
        md += [f"## {a}.{b}", "", f"**Question** : {tk[(a, b)]['question']}", "", "### Avant (v2i)", "",
               ti[(a, b)]["answer"], "", "### Après (v2k)", "", tk[(a, b)]["answer"], "", "---", ""]
    (ICI / "paires_v2i_v2k.md").write_text("\n".join(md), encoding="utf-8")
    out["paires"] = [f"{a}.{b}" for a, b in paires]
    (ICI / "rapport_recette_v2k.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o["decision"], ensure_ascii=False, indent=1))
