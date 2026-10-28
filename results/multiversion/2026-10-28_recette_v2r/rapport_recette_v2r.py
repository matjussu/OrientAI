"""Rapport de la recette P1 (v2r) ; dérivé à l'identique de `../2026-10-26_recette_v2p/rapport_recette_v2p.py` : version
v2r, référence v2p (copies à l'octet du 26/10, rejugées dans la même passe), dérive contre la note de la v2p au banc du
26/10, K des deux bancs (éco et questions neuves), avenant E12 de la v2p retiré [P1]. Texte d'origine :
Rapport du banc de recette v2r (REGLE.md de ce dossier, figée en bef0ff4e : §3 à §6), depuis les verdicts bruts du juge
(`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium : v2r, v2p et chatgpt_web jugées ensemble), les contrôles par le
code (`controles_code_v2r.json`), la lecture humaine de D5 (`lecture_D5.json`) et celle des critères K du banc éco
(`lecture_K.json`), toutes deux écrites avant la passe du juge. Aucun appel d'API. Repris du rapport du banc v2p
(`2026-10-13_recette_v2p/rapport_recette_v2p.py`) ; les fonctions de recouvrement et de bloc prudent sont les mêmes,
importées telles quelles.

D1 (§3) : (a) erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2r au plus v2p ; chaque erreur
v2r est à classer à la main (`classement_p2.json`) ; (b) note « références » sur les 79, v2r moins v2p : 0 ou plus tenu,
baisse de 0,14 ou moins non concluant, plus de 0,14 échec. Dérive (§5) : v2p rejugée à plus de 0,20 de sa note du banc du
13/10 (vertical, 79 tours, `2026-10-13_recette_v2p/rapport_recette_v2p.json`).
D5 : la lecture humaine fait foi quand le code rend NON MESURÉ ou « à relire » (B91). D7 : ne compte que les tours
servis ailleurs ; un tour sans appel abouti compte en D8 (REGLE v2r §3). D8, D9 : contrôles du code.
K (§3) : un K dur rouge classé, qui n'est pas un délai, fait l'échec ; non classé, il laisse le verdict incomplet.
Section 6 : un point dur qui tombe sur des délais est relu après le rejeu ciblé (`../2026-10-28_rejeu_v2r_d8/rejeu.json`),
sur les mêmes tours des deux côtés (amendement de Jarvis), effectif publié.
§4 a : notes par critère, les 5 plus fortes baisses tour à tour, v2r contre v2p. §4 c : 6 paires, graine
`paires-v2r-2026-10-28`, dans `paires_v2p_v2r.md`.

Usage : ~/projets/OrientIA/.venv/bin/python -I results/multiversion/2026-10-26_recette_v2r/rapport_recette_v2r.py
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
RAPPORT_V2P = json.loads((ICI.parent / "2026-10-26_recette_v2p/rapport_recette_v2p.json").read_text(encoding="utf-8"))
NOTE_V2P_REF, DERIVE_NOTE = RAPPORT_V2P["v2p"]["vertical_79"]["note"], 0.20   # [P1] la v2p au banc du 26/10
K_DURS = ("K1", "K2", "K3", "K4", "K5", "K6", "K7", "K9")
AVENANT_13 = {"K7": "diag_e12_hors_ligne.json ; lecture de la reponse_rendue de E12 par Jarvis, 28/10 01h50"}
K_DURS_NOTE = "REGLE v2r §3 : D7 ne compte que les tours servis ailleurs ; un tour sans appel abouti compte en D8."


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

    tn, tl = traces("v2r"), traces("v2p")
    vn, vl, vw = verdicts("v2r"), verdicts("v2p"), verdicts("chatgpt_web")
    hn, hl = echecs_hors_juge(tn), echecs_hors_juge(tl)
    cl_p = ICI / "classement_p2.json"
    classement = json.loads(cl_p.read_text(encoding="utf-8")) if cl_p.exists() else {}
    perimees = {(k.rsplit(".", 1)[0], int(k.rsplit(".", 1)[1])) for k, c in classement.items() if c["classe"] == "carte_perimee"}
    vn_p = {k: ({**x, "erreur_factuelle": False} if k in perimees else x) for k, x in vn.items()}

    out = {"verdicts": {"v2r": len(vn), "v2p": len(vl), "chatgpt_web": len(vw)},
           "echecs_hors_juge": {"v2r": sorted(f"{a}.{b}" for a, b in hn), "v2p": sorted(f"{a}.{b}" for a, b in hl)},
           "v2r": {"hors_59": rjc.bloc_prudent(vn_p, hors, hn), "vertical_79": rjc.bloc_prudent(vn_p, tous, hn),
                   "echantillon_34": rjc.bloc_prudent(vn_p, ech, hn), "par_critere_79": rjc.par_critere(vn, tous),
                   "par_critere_34": rjc.par_critere(vn, ech)},
           "v2r_avant_classement": {"hors_59": rjc.bloc_prudent(vn, hors, hn)},
           "v2p": {"hors_59": rjc.bloc_prudent(vl, hors, hl), "vertical_79": rjc.bloc_prudent(vl, tous, hl),
                   "par_critere_79": rjc.par_critere(vl, tous), "par_critere_34": rjc.par_critere(vl, ech)},
           "chatgpt_web": {"echantillon_34": rjc.bloc_prudent(vw, ech, set()), "par_critere_34": rjc.par_critere(vw, ech)}}

    erreurs_n = sorted(k for k, x in vn.items() if x["erreur_factuelle"])
    non_classees = [f"{a}.{b}" for a, b in erreurs_n if f"{a}.{b}" not in classement]
    e_n, e_l = out["v2r"]["hors_59"]["prudent_echecs"], out["v2p"]["hors_59"]["prudent_echecs"]
    d_ref = round(moyenne(vn, tous, "references") - moyenne(vl, tous, "references"), 3)
    note_vl = out["v2p"]["vertical_79"]["note"]
    derive = abs(note_vl - NOTE_V2P_REF) > DERIVE_NOTE
    ctrl = json.loads((ICI / "controles_code_v2r.json").read_text())["resume"]
    durs_code = {k: ctrl[k] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8", "D9")}
    lecture_d5 = json.loads((ICI / "lecture_D5.json").read_text(encoding="utf-8"))["D5"]
    if durs_code["D5"] == "NON MESURÉ" and lecture_d5 == "tenu à la lecture":
        durs_code["D5"] = True
    lk = json.loads((ICI / "lecture_K_eco.json").read_text(encoding="utf-8"))["K"]
    k7_origine = lk["K7"]["verdict"]
    # [P1] K des questions neuves (lecture_K_neuves.json) : un K dur lu « rouge » compte comme ceux de l'éco.
    kn = json.loads((ICI / "lecture_K_neuves.json").read_text(encoding="utf-8"))
    for bloc in ("bts", "masters", "l3", "p1"):
        for k, v in kn[bloc].items():
            if str(v).lower().startswith("rouge"):
                lk[f"neuves:{bloc}:{k}"] = {"verdict": "ROUGE", "cause": str(v)}
    # K (REGLE v2r §3) : un K dur rouge dont la cause est classée (pas « NON CLASSÉ ») et n'est pas un délai fait l'échec ;
    # un K rouge non classé laisse le verdict incomplet.
    k_rouges = {k: lk[k]["verdict"] for k in list(K_DURS) + [k for k in lk if k.startswith("neuves:")]
                if not lk[k]["verdict"].startswith("VERT")}
    k_non_classes = [k for k in k_rouges if "NON CLASSÉ" in (lk[k].get("cause") or "").upper()]
    # Avenant 13 de la REGLE (décision de Jarvis du 28/10, 01h50) : K7 inscrit « rouge, cause hors P1, mesurée », pas un
    # vert ; il ne fait pas l'échec (section 4 : « sauf cause mesurée hors de P1, avec la mesure »).
    for k, motif in AVENANT_13.items():
        if k in k_rouges:
            k_rouges[k] = f"ROUGE, cause hors P1, mesurée ({motif})"
    k_manques = [k for k in k_rouges if k not in k_non_classes and "PRÉ-EXISTANT" not in lk[k]["verdict"]
                 and k not in AVENANT_13]

    d1a = e_n <= e_l
    d1b = "tenu" if d_ref >= 0 else ("non concluant" if d_ref >= -MARGE_REFERENCES else "échec")

    # Section 6 : rejeu ciblé alterné, lu dans ../2026-10-28_rejeu_v2r_d8/rejeu.json (comptage écrit avant le rejeu).
    rj = ICI.parent / "2026-10-28_rejeu_v2r_d8/rejeu.json"
    rejeu = json.loads(rj.read_text(encoding="utf-8")) if rj.exists() else None
    lecture_rejeu = rejeu["lecture"] if rejeu else "non joué"
    non_imputables = bool(rejeu) and rejeu["complet"] and lecture_rejeu.startswith("délais non imputables")
    gris = bool(rejeu) and rejeu["complet"] and lecture_rejeu.startswith("non concluant")
    ech_n = {t for t in tous if (tn[t].get("trace") or {}).get("echeance")}
    secours_vide = {t for t in hn}
    # Relecture appariée (amendement de Jarvis) : mêmes tours retirés des deux côtés, effectif publié.
    hors_ech = [t for t in hors if t not in ech_n]
    tous_ech = [t for t in tous if t not in ech_n]
    relu = {"tours_retires": sorted(f"{a}.{b}" for a, b in ech_n),
            "D1a": {"effectif": f"59 - {len(hors) - len(hors_ech)} = {len(hors_ech)} tours",
                    "v2r": rjc.bloc_prudent(vn_p, hors_ech, hn - ech_n)["prudent_echecs"],
                    "v2p": rjc.bloc_prudent(vl, hors_ech, hl - ech_n)["prudent_echecs"]},
            "D1b": {"effectif": f"79 - {len(ech_n)} = {len(tous_ech)} tours",
                    "references_v2r_moins_v2p": round(moyenne(vn, tous_ech, "references") - moyenne(vl, tous_ech, "references"), 3)}}
    relu["D1a"]["tenu"] = relu["D1a"]["v2r"] <= relu["D1a"]["v2p"]
    r_d = relu["D1b"]["references_v2r_moins_v2p"]
    relu["D1b"]["lecture"] = "tenu" if r_d >= 0 else ("non concluant" if r_d >= -MARGE_REFERENCES else "échec")
    # Un point dur « tombe sur des délais » s'il serait tenu sans les tours en échéance de la v2r (REGLE §6).
    d1a_sur_delais = (not d1a) and relu["D1a"]["tenu"]
    d1b_sur_delais = d1b != "tenu" and relu["D1b"]["lecture"] == "tenu"
    durs = dict(durs_code)
    if durs["D5"] in ("NON MESURÉ", "à relire") and lecture_d5 == "tenu à la lecture":
        durs["D5"] = True
    sur_delais = [k for k, ok in (("D8", durs["D8"] is not True), ("D1a", d1a_sur_delais), ("D1b", d1b_sur_delais)) if ok]
    if non_imputables:
        if durs["D8"] is not True:
            durs["D8"] = True
        d1a_lu = d1a or d1a_sur_delais
        d1b_lu = "tenu" if d1b_sur_delais else d1b
    else:
        d1a_lu, d1b_lu = d1a, d1b
    manques = []
    if non_classees:
        manques.append(f"{len(non_classees)} erreur(s) de fait v2r à classer à la main (P2)")
    if k_non_classes:
        manques.append(f"K dur rouge non classé : {', '.join(k_non_classes)}")
    durs_manques = [k for k, v in durs.items() if v is not True]
    autres_manques = [k for k in durs_manques if k != "D8"] + (["D1a"] if not d1a_lu and not d1a_sur_delais else []) \
        + (["D1b"] if d1b_lu == "échec" and not d1b_sur_delais else []) + [f"{k} (rouge, pas un délai)" for k in k_manques]
    en_attente_rejeu = [k for k in sur_delais if rejeu is None or not rejeu["complet"]]
    imputables = bool(rejeu) and rejeu["complet"] and lecture_rejeu.startswith("délais imputables")
    if autres_manques or (imputables and sur_delais):
        verdict = "échec : " + ", ".join(autres_manques + ([f"{', '.join(sur_delais)} (délais imputables, rejeu)"] if imputables and sur_delais else []))
    elif en_attente_rejeu:
        verdict = "en attente du rejeu ciblé (" + ", ".join(en_attente_rejeu) + ")"
    elif manques:
        verdict = "incomplet : " + " ; ".join(manques)
    elif gris and sur_delais or d1b_lu == "non concluant" or derive:
        verdict = "non concluant"
    else:
        verdict = "réussi"
    if manques and verdict.startswith("échec"):
        verdict += " (reste à classer : " + " ; ".join(manques) + ")"
    out["decision"] = {"D1a_erreurs_hors_59": f"v2r {e_n} contre v2p {e_l}", "D1a_tenu": d1a,
                       "D1b_references_v2r_moins_v2p": d_ref, "D1b": d1b,
                       "note_v2p_rejugee": note_vl, "note_v2p_banc_du_26_10": NOTE_V2P_REF,
                       "ecart_derive": round(note_vl - NOTE_V2P_REF, 2), "critere_derive_declenche": derive,
                       "points_durs_du_code": durs_code, "D5_source": f"lecture : {lecture_d5}",
                       "D6_si_echeance_comptee": ctrl["D6_si_echeance_comptee"],
                       "K7_lecture_d_origine": k7_origine, "K_rouges": k_rouges, "K_manques_hors_delais": k_manques, "K_non_classes": k_non_classes,
                       "points_tombant_sur_des_delais": sur_delais, "rejeu_cible": lecture_rejeu,
                       "relecture_appariee_sans_echeances": relu,
                       "encarts_doux_en_trop": ctrl["encarts_doux_en_trop"], "erreurs_v2r_non_classees": non_classees,
                       "verdict": verdict}
    out["P2_erreurs_v2r"] = [{"tour": f"{a}.{b}", "hors_recouvrement": (a, b) not in commun,
                              "detail_juge": vn[(a, b)]["erreur_detail"], "classement": classement.get(f"{a}.{b}"),
                              "v2p_meme_tour_erreur": vl.get((a, b), {}).get("erreur_factuelle"),
                              "echeance": bool((tn[(a, b)].get("trace") or {}).get("echeance"))} for a, b in erreurs_n]
    deltas = sorted(((rj4.note(vn[t]) - rj4.note(vl[t]), t) for t in tous if t in vn and t in vl))
    out["baisses_5"] = [{"tour": f"{t[0]}.{t[1]}", "delta_note": round(d, 2),
                         "echeance_v2r": bool((tn[t].get("trace") or {}).get("echeance")),
                         "v2p": {c: vl[t][c] for c in rj4.CRITERES}, "v2r": {c: vn[t][c] for c in rj4.CRITERES},
                         "commentaire_juge_v2r": vn[t]["commentaire"], "commentaire_juge_v2p": vl[t]["commentaire"]}
                        for d, t in deltas[:5]]
    out["baisses_references"] = sorted(f"{a}.{b}" for (a, b) in tous if (a, b) in vn and (a, b) in vl
                                       and vn[(a, b)]["references"] < vl[(a, b)]["references"])
    out["echeances_vertical_notes"] = {f"{a}.{b}": {"note_v2r": round(rj4.note(vn[(a, b)]), 2) if (a, b) in vn else None,
                                                    "note_v2p": round(rj4.note(vl[(a, b)]), 2) if (a, b) in vl else None}
                                       for a, b in sorted(ech_n)}
    sans = [t for t in tous if t not in ech_n]
    out["D1b_hors_echeances_v2r"] = {"tours": len(sans), "references_v2r_moins_v2p":
                                     round(moyenne(vn, sans, "references") - moyenne(vl, sans, "references"), 3),
                                     "lecture": "non bloquant, publié pour séparer l'effet des échéances"}
    paires = random.Random("paires-v2r-2026-10-28").sample(sorted(tous), 6)
    md = ["# Six paires avant/après (v2p, v2r), sans note (REGLE §4 c)", "",
          "Tirées avec la graine `paires-v2r-2026-10-28` parmi les 79 tours du vertical.", ""]
    for a, b in paires:
        md += [f"## {a}.{b}", "", f"**Question** : {tn[(a, b)]['question']}", "", "### Avant (v2p, en prod)", "",
               tl[(a, b)]["answer"], "", "### Après (v2r)", "", tn[(a, b)]["answer"], "", "---", ""]
    (ICI / "paires_v2p_v2r.md").write_text("\n".join(md), encoding="utf-8")
    out["paires"] = [f"{a}.{b}" for a, b in paires]
    (ICI / "rapport_recette_v2r.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o["decision"], ensure_ascii=False, indent=1))
