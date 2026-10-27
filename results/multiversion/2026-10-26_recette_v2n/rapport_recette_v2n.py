"""Rapport du banc de recette v2n (REGLE.md de ce dossier, figée en 51a26c0a : §3 à §5), depuis les verdicts bruts du juge
(`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium : v2n, v2l et chatgpt_web jugées ensemble), les contrôles par le
code (`controles_code_v2n.json`), la lecture humaine de D5 (`lecture_D5.json`) et celle des critères K du banc éco
(`lecture_K.json`), toutes deux écrites avant la passe du juge. Aucun appel d'API. Repris du rapport du banc v2l
(`2026-10-13_recette_v2l/rapport_recette_v2l.py`) ; les fonctions de recouvrement et de bloc prudent sont les mêmes,
importées telles quelles.

D1 (§3) : (a) erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2n au plus v2l ; chaque erreur
v2n est à classer à la main (`classement_p2.json`) ; (b) note « références » sur les 79, v2n moins v2l : 0 ou plus tenu,
baisse de 0,14 ou moins non concluant, plus de 0,14 échec. Dérive (§5) : v2l rejugée à plus de 0,20 de sa note du banc du
13/10 (vertical, 79 tours, `2026-10-13_recette_v2l/rapport_recette_v2l.json`).
D5 : NON MESURÉ par le code, la lecture humaine fait foi (B91). D7 : tenu selon l'intention de la REGLE, décision de
Jarvis du 26/10 (12:59Z) : aucun tour servi par Scaleway ; V-INF-05.1, tour sans réponse du cerveau (échéance), compte
dans les échéances, pas comme « servi ailleurs ».
K (§3) : un K dur rouge non classé rend le verdict incomplet, comme une erreur P2 non classée.
§4 a : notes par critère, les 5 plus fortes baisses tour à tour, v2n contre v2l. §4 c : 6 paires, graine
`paires-v2n-2026-10-26`, dans `paires_v2l_v2n.md`.

Usage : ~/projets/OrientIA/.venv/bin/python -I results/multiversion/2026-10-26_recette_v2n/rapport_recette_v2n.py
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

MARGE_REFERENCES = 0.14
RAPPORT_V2L = json.loads((ICI.parent / "2026-10-13_recette_v2l/rapport_recette_v2l.json").read_text(encoding="utf-8"))
NOTE_V2L_REF, DERIVE_NOTE = RAPPORT_V2L["v2l"]["vertical_79"]["note"], 0.20
K_DURS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7", "K9")
D7_DECISION = ("tenu selon l'intention de la REGLE (« un seul tour servi ailleurs invalide le run »), décision de Jarvis "
               "du 26/10 12:59Z : en mode mistral, src/api/cerveau.py n'a aucun chemin vers Scaleway (la bascule ne va que "
               "de Scaleway vers Mistral ; bloc de santé : secours None), glm-5.3 absent des 159 usages, témoin choix() "
               "actif=mistral avant chaque lanceur. La lettre (« 100 % des tours portent zai-glm-5-3 ») était trop forte "
               "pour un tour en échec : V-INF-05.1 n'a aucun appel abouti (échéance, secours), il compte dans les "
               "échéances (D6, deux lectures) ; B122 reste ouvert.")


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

    tn, tl = traces("v2n"), traces("v2l")
    vn, vl, vw = verdicts("v2n"), verdicts("v2l"), verdicts("chatgpt_web")
    hn, hl = echecs_hors_juge(tn), echecs_hors_juge(tl)
    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}
    perimees = {(k.rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items() if c["classe"] == "carte_perimee"}
    vn_p = {k: ({**x, "erreur_factuelle": False} if k in perimees else x) for k, x in vn.items()}

    out = {"verdicts": {"v2n": len(vn), "v2l": len(vl), "chatgpt_web": len(vw)},
           "echecs_hors_juge": {"v2n": sorted(f"{a}.{b}" for a, b in hn), "v2l": sorted(f"{a}.{b}" for a, b in hl)},
           "v2n": {"hors_59": rjc.bloc_prudent(vn_p, hors, hn), "vertical_79": rjc.bloc_prudent(vn_p, tous, hn),
                   "echantillon_34": rjc.bloc_prudent(vn_p, ech, hn), "par_critere_79": rjc.par_critere(vn, tous),
                   "par_critere_34": rjc.par_critere(vn, ech)},
           "v2n_avant_classement": {"hors_59": rjc.bloc_prudent(vn, hors, hn)},
           "v2l": {"hors_59": rjc.bloc_prudent(vl, hors, hl), "vertical_79": rjc.bloc_prudent(vl, tous, hl),
                   "par_critere_79": rjc.par_critere(vl, tous), "par_critere_34": rjc.par_critere(vl, ech)},
           "chatgpt_web": {"echantillon_34": rjc.bloc_prudent(vw, ech, set()), "par_critere_34": rjc.par_critere(vw, ech)}}

    erreurs_n = sorted(k for k, x in vn.items() if x["erreur_factuelle"])
    non_classees = [f"{a}.{b}" for a, b in erreurs_n if f"{a}.{b}" not in classement]
    e_n, e_l = out["v2n"]["hors_59"]["prudent_echecs"], out["v2l"]["hors_59"]["prudent_echecs"]
    d_ref = round(moyenne(vn, tous, "references") - moyenne(vl, tous, "references"), 3)
    note_vl = out["v2l"]["vertical_79"]["note"]
    derive = abs(note_vl - NOTE_V2L_REF) > DERIVE_NOTE
    ctrl = json.loads((ICI / "controles_code_v2n.json").read_text())["resume"]
    durs_code = {k: ctrl[k] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7")}
    lecture_d5 = json.loads((ICI / "lecture_D5.json").read_text(encoding="utf-8"))["D5"]
    if durs_code["D5"] == "NON MESURÉ" and lecture_d5 == "tenu à la lecture":
        durs_code["D5"] = True
    if durs_code["D7"] is False:
        durs_code["D7"] = True          # D7_DECISION, écrite dans la décision ci-dessous
    lk = json.loads((ICI / "lecture_K.json").read_text(encoding="utf-8"))["K"]
    k_rouges = {k: lk[k]["verdict"] for k in K_DURS if not lk[k]["verdict"].startswith("VERT")}
    k_non_classes = [k for k in k_rouges if "NON CLASSÉ" in (lk[k].get("cause") or "").upper() or "PRÉ-EXISTANT" not in lk[k]["verdict"]]

    d1a = e_n <= e_l
    d1b = "tenu" if d_ref >= 0 else ("non concluant" if d_ref >= -MARGE_REFERENCES else "échec")
    manques = []
    if non_classees:
        manques.append(f"{len(non_classees)} erreur(s) de fait v2n à classer à la main (P2)")
    if k_non_classes:
        manques.append(f"K dur rouge non classé : {', '.join(k_non_classes)}")
    # REGLE §5 : un point dur manqué fait l'échec, quel que soit ce qui reste à classer ; ce qui reste est publié.
    if not d1a or d1b == "échec" or any(v is not True for k, v in durs_code.items() if k != "D5") \
            or durs_code["D5"] not in (True, "à relire"):
        verdict = "échec" + (f" (reste à classer : {' ; '.join(manques)})" if manques else "")
    elif manques:
        verdict = "incomplet : " + " ; ".join(manques)
    elif d1b == "non concluant" or derive:
        verdict = "non concluant"
    else:
        verdict = "réussi"
    out["decision"] = {"D1a_erreurs_hors_59": f"v2n {e_n} contre v2l {e_l}", "D1a_tenu": d1a,
                       "D1b_references_v2n_moins_v2l": d_ref, "D1b": d1b,
                       "note_v2l_rejugee": note_vl, "note_v2l_banc_du_13_10": NOTE_V2L_REF,
                       "ecart_derive": round(note_vl - NOTE_V2L_REF, 2), "critere_derive_declenche": derive,
                       "points_durs_du_code": durs_code, "D5_source": f"lecture : {lecture_d5}",
                       "D7_source": D7_DECISION, "D6_si_echeance_comptee": ctrl["D6_si_echeance_comptee"],
                       "K_rouges": k_rouges, "K_non_classes": k_non_classes,
                       "encarts_doux_en_trop": ctrl["encarts_doux_en_trop"], "erreurs_v2n_non_classees": non_classees,
                       "verdict": verdict}
    out["P2_erreurs_v2n"] = [{"tour": f"{a}.{b}", "hors_recouvrement": (a, b) not in commun,
                              "detail_juge": vn[(a, b)]["erreur_detail"], "classement": classement.get(f"{a}.{b}"),
                              "v2l_meme_tour_erreur": vl.get((a, b), {}).get("erreur_factuelle"),
                              "echeance": bool((tn[(a, b)].get("trace") or {}).get("echeance"))} for a, b in erreurs_n]
    deltas = sorted(((rj4.note(vn[t]) - rj4.note(vl[t]), t) for t in tous if t in vn and t in vl))
    out["baisses_5"] = [{"tour": f"{t[0]}.{t[1]}", "delta_note": round(d, 2),
                         "echeance_v2n": bool((tn[t].get("trace") or {}).get("echeance")),
                         "v2l": {c: vl[t][c] for c in rj4.CRITERES}, "v2n": {c: vn[t][c] for c in rj4.CRITERES},
                         "commentaire_juge_v2n": vn[t]["commentaire"], "commentaire_juge_v2l": vl[t]["commentaire"]}
                        for d, t in deltas[:5]]
    out["baisses_references"] = sorted(f"{a}.{b}" for (a, b) in tous if (a, b) in vn and (a, b) in vl
                                       and vn[(a, b)]["references"] < vl[(a, b)]["references"])
    ech_n = {t for t in tous if (tn[t].get("trace") or {}).get("echeance")}
    out["echeances_vertical_notes"] = {f"{a}.{b}": {"note_v2n": round(rj4.note(vn[(a, b)]), 2) if (a, b) in vn else None,
                                                    "note_v2l": round(rj4.note(vl[(a, b)]), 2) if (a, b) in vl else None}
                                       for a, b in sorted(ech_n)}
    sans = [t for t in tous if t not in ech_n]
    out["D1b_hors_echeances_v2n"] = {"tours": len(sans), "references_v2n_moins_v2l":
                                     round(moyenne(vn, sans, "references") - moyenne(vl, sans, "references"), 3),
                                     "lecture": "non bloquant, publié pour séparer l'effet des échéances"}
    paires = random.Random("paires-v2n-2026-10-26").sample(sorted(tous), 6)
    md = ["# Six paires avant/après (v2l, v2n), sans note (REGLE §4 c)", "",
          "Tirées avec la graine `paires-v2n-2026-10-26` parmi les 79 tours du vertical.", ""]
    for a, b in paires:
        md += [f"## {a}.{b}", "", f"**Question** : {tn[(a, b)]['question']}", "", "### Avant (v2l, en prod)", "",
               tl[(a, b)]["answer"], "", "### Après (v2n)", "", tn[(a, b)]["answer"], "", "---", ""]
    (ICI / "paires_v2l_v2n.md").write_text("\n".join(md), encoding="utf-8")
    out["paires"] = [f"{a}.{b}" for a, b in paires]
    (ICI / "rapport_recette_v2n.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o["decision"], ensure_ascii=False, indent=1))
