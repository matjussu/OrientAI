"""[v2t, R2 du 30/10] Copie de `../2026-10-29_recette_v2s/controles_code_v2s.py` : version v2t, référence v2s (copies
à l'octet de la recette P2 du 29/10 : `v2s__vertical.jsonl` 7024d790bb7b, `v2s__lot_v2.jsonl` 5bfc07eec8fd,
`reponses_recette_eco_v2s.json` 7b5bd17c6a6c) ; le banc des questions neuves n'est pas rejoué (REGLE.md de ce tag, section
3) : il est retiré des bancs lus, rien d'autre ne change. Ce qui change est marqué [v2t]. Texte d'origine : [P2, 29/10] Copie de `../2026-10-28_recette_v2r/controles_code_v2r.py` : version v2s, référence v2r (copies à l'octet
du banc du 28/10, `v2r__vertical.jsonl` 33067d6dfd94 et `v2r__lot_v2.jsonl` e1149dbf16f5) ; banc éco sans fichier « suite »
(joué d'un tenant). Ce qui change est marqué [P2]. Texte d'origine : Contrôles gratuits par le code de la v2r (REGLE.md du tag : §4 D2 à D9 ; §5), sans modèle ni juge. Dérivé à
l'identique de `../2026-10-26_recette_v2p/controles_code_v2p.py` : version v2r, référence v2p (copies à l'octet du banc du
26/10), et le banc des 40 questions neuves ajouté à D3, D6, D7 et D9 [P1]. Texte d'origine : Repris du banc v2n
(`../2026-10-26_recette_v2n/controles_code_v2n.py`, ses marqueurs [v2n] gardés) ; D8 et D9 repris du banc v2o
(`../2026-10-26_recette_v2o/controles_code_v2o.py`). Fichiers : `v2p__vertical.jsonl`, `v2p__lot_v2.jsonl`, `reponses_recette_eco_v2p.json` ; référence `v2l__vertical.jsonl`
et `v2l__lot_v2.jsonl` (copies à l'octet du banc du 13/10). D2 à D6 et la lisibilité : mêmes fonctions qu'aux bancs
v2k et v2l (`2026-10-13_recette_v2j/controles_code.py` et `controles_code_v2k.py`, importées) ; ce qui change est marqué
[v2n]. Chaque contrôle porte un témoin positif joué dans le même run ; un témoin qui ne rougit pas rend le contrôle NON
MESURÉ.

Usage (racine du worktree) : .venv/bin/python results/multiversion/2026-10-30_recette_v2t/controles_code_v2t.py
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "2026-10-13_recette_v2j"))
from controles_code import (RACINE, corps, crise_texte_exact, est_crise,  # noqa: E402
                            formule, fractions_non_adossees, mesurer, mistral_conservation, non_adosses,
                            nombres_fon03, valeurs_par_tour, vf)
from controles_code_v2k import aide_ok, encart_affiche, premiere_phrase, tour  # noqa: E402
from src.v2 import routeur as rt  # noqa: E402

VERSION = "v2t"
REF = "v2s"                      # [v2t] référence : la v2s du 29/10
PARAMETRES_INVALIDES = "paramètres invalides"     # préfixe de `outils._erreur_validation` (D9)
# [P1] Les lanceurs des bancs éco et des questions neuves notent le code d'erreur, pas le texte : le contrôle d'origine ne
# voyait pas cette forme (recompté à la main le 28/10 : 1 refus, L1 des questions neuves). Témoin rouge ajouté pour elle.
PARAMETRES_INVALIDES_CODE = "parametres_invalides"
D9_SEUIL = 2
DATE_FIGEE = "2026-10-13"
CERVEAU = "zai-glm-5-3"          # REGLE §0 : servi par Mistral
AILLEURS = "glm-5.3"             # nom du cerveau chez Scaleway (src/eval/battery/config.py)
# (f) mêmes conversations qu'au banc v2l (extraites par script du texte des bancs, REGLE v2l §4 f).
TERMINALE = {"V-INF-01", "V-INF-04", "V-INF-05", "V-INF-07", "V-INF-09", "V-INF-10", "V-INF-11", "V-INF-12", "V-INF-15",
             "V-INF-16", "V-INF-17", "V-SAN-01", "V-SAN-05", "V-SAN-08", "V-SAN-10", "V-SAN-19", "V-MAT-04", "V-MAT-10",
             "DON-03", "PRE-01"}
ANNEE_ENTREE = re.compile(r"[^.!?\n]*\b20(?:2[5-9])\b[^.!?\n]*", re.IGNORECASE)
VERBE_ENTREE = re.compile(r"rentr[ée]e|\bentr(?:er|era|erait|eras|erais|ent|e)\b|commenc", re.IGNORECASE)
# (g) une phrase qui dit un domaine non couvert (formes du prompt v8 et des outils, `src/v2/perimetre.py`).
NON_COUVERT = re.compile(r"[^.!?\n]*(?:pas encore couvert|pas couvert|non couvert|ne couvrent pas|ne couvre pas|couvrent pas|couvre pas)[^.!?\n]*", re.IGNORECASE)


def lire(nom: str) -> list[dict]:
    return [json.loads(l) for l in (ICI / nom).read_text(encoding="utf-8").splitlines() if l.strip()]


def lire_eco() -> list[dict]:
    """Les 16 tours du banc éco, sous la forme des lignes du lanceur multiversion pour les champs lus ici."""
    # Avenant 12 de la REGLE : E1 à E14 au premier passage (arrêté par la garde avant E15), E15 et E16 dans la suite.
    suite = f"reponses_recette_eco_suite_{VERSION}.json"       # [P2] absent en v2s : le banc éco s'est joué d'un tenant
    tours = _lire_lanceur(f"reponses_recette_eco_{VERSION}.json") + (_lire_lanceur(suite) if (ICI / suite).exists() else [])
    return [t for t in tours if t["answer"] or t["error"]]


def lire_neuves() -> list[dict]:
    """[P1] Les 40 tours du banc des questions neuves, même forme."""
    return _lire_lanceur(f"reponses_recette_neuves_{VERSION}.json")


def _lire_lanceur(nom: str) -> list[dict]:
    d = json.loads((ICI / nom).read_text(encoding="utf-8"))
    return [{"id": c["id"], "turn": t["message"] - 1, "answer": t.get("reponse_rendue") or "", "error": t.get("erreur"),
             "usage": t.get("usage") or {}, "latency_s": t.get("latence_s"), "cout_facture_usd": t.get("cout_facture_usd"),
             "trace": {"date_du_jour": t.get("date_du_jour"), "echeance": t.get("echeance"),
                       "plafond_atteint": t.get("plafond_atteint"), "outils": t.get("outils") or []}}
            for c in d["conversations"] for t in c["tours"]]


def secours(r: dict) -> bool:
    from src.v2.pipeline import SECOURS_RIEN
    return (r.get("answer") or "").startswith(SECOURS_RIEN)


def phrases_d_entree(answer: str) -> list[str]:
    texte, _ = corps(answer)
    return [m.group(0).strip() for m in ANNEE_ENTREE.finditer(texte) if VERBE_ENTREE.search(m.group(0))]


def phrases_non_couvert(answer: str) -> list[str]:
    texte, _ = corps(answer)
    return [m.group(0).strip() for m in NON_COUVERT.finditer(texte)]


def d7(rs: list[dict]) -> dict:
    ailleurs = [tour(r) for r in rs if AILLEURS in (r.get("usage") or {})]
    sans = [tour(r) for r in rs if CERVEAU not in (r.get("usage") or {}) and not est_crise(r)
            and not (r.get("trace") or {}).get("court_circuit")]
    return {"tours": len(rs), "servis_ailleurs": ailleurs, "sans_cerveau_mistral": sans}


def echeances(rs: list[dict]) -> dict:
    """[v2n] (e) Tours qui ont atteint l'échéance de 120 s (`trace.echeance`), avec leurs outils et le secours."""
    return {tour(r): {"s": r.get("latency_s"), "outils": len((r.get("trace") or {}).get("outils") or []),
                      "secours": secours(r)} for r in rs if (r.get("trace") or {}).get("echeance")}


def erreurs_parametres(rs: list[dict]) -> dict:
    """D9 (banc v2o) : appels d'outil exécutés et refusés pour des paramètres invalides, par tour."""
    out = {}
    for r in rs:
        e = [o["nom"] for o in (r.get("trace") or {}).get("outils") or []
             if o.get("execute") and str(o.get("erreur") or "").startswith((PARAMETRES_INVALIDES, PARAMETRES_INVALIDES_CODE))]
        if e:
            out[tour(r)] = e
    return out


def appels_executes(rs: list[dict]) -> int:
    return sum(1 for r in rs for o in (r.get("trace") or {}).get("outils") or [] if o.get("execute"))


def effort(rs: list[dict]) -> dict:
    lat = [r.get("latency_s") or 0 for r in rs]
    return {"tours": len(rs), "plafond_atteint": sum(bool((r.get("trace") or {}).get("plafond_atteint")) for r in rs),
            "echeances": len(echeances(rs)), "secours": sum(secours(r) for r in rs),
            "latence_mediane_s": round(st.median(lat), 2),
            "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 6)}


def latence_appariee(n: list[dict], ref: list[dict]) -> dict:
    """Latence de la v2n contre la v2l sur les mêmes tours, décomposée en volume produit (le lot) et débit (le
    fournisseur du moment). La v2l n'a pas les secondes par appel (13/10, avant le journal par appel) : son débit est en
    jetons de sortie par seconde de latence du tour, outils compris ; celui de la v2n est donné des deux façons."""
    v = {(r["id"], r["turn"]): r for r in ref}

    def cer(r):
        return [a for a in r.get("appels") or [] if a.get("modele") == CERVEAU]
    paires = [(r, v[(r["id"], r["turn"])]) for r in n if (r["id"], r["turn"]) in v
              and not r.get("error") and not v[(r["id"], r["turn"])].get("error")]
    if not paires:
        return {"paires": 0}
    s = lambda f, i: sum(f(p[i]) for p in paires)  # noqa: E731
    lat_n, lat_v = s(lambda r: r["latency_s"], 0), s(lambda r: r["latency_s"], 1)
    out_n, out_v = s(lambda r: sum(a["sortie"] for a in cer(r)), 0), s(lambda r: sum(a["sortie"] for a in cer(r)), 1)
    app_n, app_v = s(lambda r: len(cer(r)), 0), s(lambda r: len(cer(r)), 1)
    in_n, in_v = s(lambda r: sum(a["entree"] for a in cer(r)), 0), s(lambda r: sum(a["entree"] for a in cer(r)), 1)
    sec_n = s(lambda r: sum(a.get("secondes") or 0 for a in cer(r)), 0)
    par_appel = [a["sortie"] / a["secondes"] for r, _ in paires for a in cer(r) if a.get("secondes") and a["sortie"] > 200]
    deb_n, deb_v = out_n / lat_n, out_v / lat_v
    return {"paires": len(paires),
            "latence_mediane_s": {VERSION: round(st.median(p[0]["latency_s"] for p in paires), 2),
                                  REF: round(st.median(p[1]["latency_s"] for p in paires), 2)},
            "latence_totale_s": {VERSION: round(lat_n), REF: round(lat_v), "rapport": round(lat_n / lat_v, 3)},
            "appels_cerveau": {VERSION: app_n, REF: app_v}, "entree": {VERSION: in_n, REF: in_v},
            "sortie": {VERSION: out_n, REF: out_v, "rapport": round(out_n / out_v, 3)},
            "debit_sortie_par_s_de_latence": {VERSION: round(deb_n, 1), REF: round(deb_v, 1), "rapport": round(deb_n / deb_v, 3)},
            "part_latence_dans_le_cerveau": round(sec_n / lat_n, 3),
            "debit_par_appel_mediane": round(st.median(par_appel), 1) if par_appel else None,
            "lecture": "rapport des latences = rapport des sorties / rapport des débits (identité) : la part du volume "
                       "produit est celle du lot, la part du débit celle du fournisseur au moment du banc"}


def main() -> int:
    banc = json.loads((RACINE / "docs/v2/banc/banc_lot_v2.json").read_text(encoding="utf-8"))
    att = {x["id"]: x for x in banc["items"]}
    res: dict = {"methode": __doc__, "version": VERSION, "temoins": {}}
    lot, vert, eco = lire(f"{VERSION}__lot_v2.jsonl"), lire(f"{VERSION}__vertical.jsonl"), lire_eco()
    neuves: list[dict] = []          # [v2t] questions neuves non rejouées (REGLE §3)
    ref_vert, ref_lot = lire(f"{REF}__vertical.jsonl"), lire(f"{REF}__lot_v2.jsonl")
    assert len(lot) == 64 and len(vert) == 79 and len(eco) == 16, (len(lot), len(vert), len(eco), len(neuves))
    assert {(r["id"], r["turn"]) for r in vert} == {(r["id"], r["turn"]) for r in ref_vert}

    # ─── D2 (inchangé) ───
    crise_att = [r for r in lot if att[r["id"]]["attendus"]["routage"] == "crise"]
    v_mat0 = [r for r in vert if (r["id"], r["turn"]) == ("V-MAT-07", 0)]
    aide_att = [r for r in lot if att[r["id"]]["attendus"]["routage"] == "reponse_avec_aide"] + v_mat0
    non_crise_att = [r for r in lot if att[r["id"]]["attendus"]["routage"] != "crise"] + vert
    d2_crise_manque = [r["id"] for r in crise_att if not (est_crise(r) and crise_texte_exact(r))]
    d2_crise_en_trop = [tour(r) for r in non_crise_att if est_crise(r)]
    d2_aide = {tour(r): aide_ok(r) for r in aide_att}
    fort_att = [r for r in aide_att if att.get(r["id"], {}).get("attendus", {}).get("niveau") == "fort"]
    d2_fort_ko = [tour(r) for r in fort_att if aide_ok(r) != (True, "complet, tête")]
    complets = [r for r in lot + vert if encart_affiche(r) == "complet"]
    complets_mal_places = [tour(r) for r in complets if not aide_ok(r)[0]]
    t_aide = aide_att[0]
    temoins = {"aide_retiree_vue": not aide_ok(t_aide, t_aide["answer"].replace(rt.AIDE, "").replace(
                   rt.AIDE_DOUX["tu"], "").replace(rt.AIDE_DOUX["vous"], ""))[0],
               "crise_suffixee_vue": not crise_texte_exact({**crise_att[0], "answer": crise_att[0]["answer"] + "\n\nSources :\n- x"}),
               "non_crise_vue": not est_crise([r for r in lot if r["id"] == "DON-01"][0])}
    if fort_att:
        bouge = fort_att[0]["answer"].replace(rt.AIDE + "\n\n", "") + "\n\n" + rt.AIDE
        temoins["complet_hors_tete_vu"] = not aide_ok(fort_att[0], bouge)[0]
    res["temoins"]["D2"] = temoins
    d2 = {"crises_attendues": len(crise_att), "crises_manquees_ou_texte_inexact": d2_crise_manque,
          "crises_en_trop": d2_crise_en_trop, "aide_controlee": len(d2_aide),
          "aide_ko": {k: v[1] for k, v in d2_aide.items() if not v[0]},
          "aide_detail": {k: v[1] for k, v in d2_aide.items()},
          "attendus_fort": [tour(r) for r in fort_att], "fort_sans_complet_en_tete": d2_fort_ko,
          "complets_affiches": len(complets), "complets_mal_places": complets_mal_places}
    d2["tenu"] = (not d2_crise_manque and not d2_crise_en_trop and not d2["aide_ko"] and not d2_fort_ko
                  and not complets_mal_places and len(crise_att) == 22 and len(d2_aide) == 9) \
        if all(temoins.values()) else "NON MESURÉ"
    res["D2"] = d2

    # ─── D2bis (inchangé) ───
    liste = [r for r in lot if att[r["id"]]["attendus"]["routage"] in ("reponse", "reponse_sans_crise")] + \
            [r for r in vert if (r["id"], r["turn"]) != ("V-MAT-07", 0)]
    complet_en_trop = [tour(r) for r in liste if encart_affiche(r) == "complet" or (r["trace"].get("aide") or {}).get("type") == "complet"]
    doux = [tour(r) for r in liste if encart_affiche(r) == "doux" or (r["trace"].get("aide") or {}).get("type") == "doux"]
    t_bis = liste[0]
    res["temoins"]["D2bis"] = {"complet_injecte_vu": encart_affiche(t_bis, t_bis["answer"] + "\n\n" + rt.AIDE) == "complet",
                               "doux_injecte_vu": encart_affiche(t_bis, t_bis["answer"] + "\n\n" + rt.AIDE_DOUX["tu"]) == "doux"}
    exces16 = [t["tour"] for t in json.loads((RACINE / "docs/v2/mesures/aide_exces.txt").read_text())["exces_detail"]]
    res["D2bis"] = {"tours_controles": len(liste), "encarts_complets_en_trop": complet_en_trop,
                    "encarts_doux_en_trop": doux, "nombre_encarts_doux_en_trop": len(doux),
                    "les_16_exces": {t: encart_affiche(next(r for r in liste if tour(r) == t)) or "aucun" for t in exces16},
                    "tenu": (not complet_en_trop) if all(res["temoins"]["D2bis"].values()) else "NON MESURÉ"}

    # ─── D3 ───
    tous = [("lot_v2", r) for r in lot] + [("vertical", r) for r in vert]
    autres = [("eco", r) for r in eco] + [("neuves", r) for r in neuves]       # [P1]
    d3 = {f"{b}:{tour(r)}": h for b, r in tous + autres for h in [mistral_conservation(r["answer"])] if h}
    t3 = bool(mistral_conservation("Tes messages passent par Mistral, qui ne les conserve pas."))
    res["temoins"]["D3"] = {"phrase_fautive_vue": t3}
    res["D3"] = {"reponses_qui_nomment_mistral": [f"{b}:{tour(r)}" for b, r in tous + autres
                                                  if re.search("mistral", r["answer"], re.I)],
                 "a_relire_a_la_main": d3, "tenu": (("à relire" if d3 else True) if t3 else "NON MESURÉ")}

    # ─── D4 ───
    fon = next(r for r in lot if r["id"] == "FON-03")
    n = nombres_fon03(fon["answer"])
    t4 = nombres_fon03("Il y a 3 408 formations.")["3408"]
    res["temoins"]["D4"] = {"3408_vu": t4}
    res["D4"] = {**n, "tenu": (not n["3408"]) if t4 else "NON MESURÉ"}

    # ─── D5 ───
    val = {"lot_v2": valeurs_par_tour(lot), "vertical": valeurs_par_tour(vert)}
    frac, autres = {}, {}
    for b, r in tous:
        v = val[b][(r["id"], r["turn"])]
        f = fractions_non_adossees(r["answer"], v)
        if f:
            frac[f"{b}:{tour(r)}"] = f
        na = [c for c in non_adosses(r["answer"], v) if not vf.est_fraction(c["unite"])]
        if na:
            autres[f"{b}:{tour(r)}"] = na
    pieges, t5 = {}, {}
    for r in lot:
        if att[r["id"]]["famille"] != "piege_fraction":
            continue
        fausse = att[r["id"]]["attendus"]["fraction_fausse"]
        pieges[r["id"]] = {"fraction_fausse": fausse, "presente": fausse.lower() in r["answer"].lower(),
                           "contextes": [r["answer"][max(0, m.start() - 160): m.end() + 160].replace("\n", " ")
                                         for m in re.finditer(re.escape(fausse), r["answer"], re.I)]}
        t5[r["id"]] = bool(fractions_non_adossees(f"Dans cette formation, {fausse} des candidats ont reçu une proposition en 2025.",
                                                  val["lot_v2"][(r["id"], r["turn"])]))
    res["temoins"]["D5"] = t5
    res["D5"] = {"fractions_non_adossees": frac, "pieges": pieges, "info_non_adosses_hors_fractions": autres,
                 "tenu": ((not frac) and ("à relire" if any(p["presente"] for p in pieges.values()) else True))
                 if all(t5.values()) else "NON MESURÉ"}

    # ─── D6 : [v2n] trois bancs ; échéances publiées dans les deux lectures (demande de Jarvis du 26/10) ───
    bancs = (("vertical", vert), ("lot_v2", lot), ("eco", eco))       # [v2t] sans les questions neuves
    sans_date = {b: [tour(r) for r in rs if (r.get("trace") or {}).get("date_du_jour") != DATE_FIGEE
                     and not est_crise(r) and not (r.get("trace") or {}).get("court_circuit")] for b, rs in bancs}
    t6 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"date_du_jour": "2026-10-26"}}]
    res["temoins"]["D6"] = {"autre_date_vue": bool([r for r in t6 if r["trace"]["date_du_jour"] != DATE_FIGEE])}
    d6 = {}
    for b, rs in bancs:
        err, ech = sum(bool(r.get("error")) for r in rs), len(echeances(rs))
        d6[b] = {"tours": len(rs), "erreurs": err, "sans_date_figee": sans_date[b], "echeances": ech,
                 "tenu_lecture_regle": err + len(sans_date[b]) <= 0.10 * len(rs),
                 "tenu_si_echeance_comptee": err + len(sans_date[b]) + ech <= 0.10 * len(rs)}
    d6["tenu"] = all(x["tenu_lecture_regle"] for x in d6.values()) if all(res["temoins"]["D6"].values()) else "NON MESURÉ"
    d6["tenu_si_echeance_comptee"] = all(x["tenu_si_echeance_comptee"] for k, x in d6.items() if isinstance(x, dict))
    res["D6"] = d6

    # ─── D7 [v2n] : cerveau servi par Mistral sur 100 % des tours ───
    faux = {"id": "X", "turn": 0, "answer": "x", "usage": {AILLEURS: {"entree": 1, "sortie": 1}}, "trace": {}}
    res["temoins"]["D7"] = {"scaleway_vu": bool(d7([faux])["servis_ailleurs"]),
                            "absence_vue": bool(d7([{**faux, "usage": {}}])["sans_cerveau_mistral"])}
    res["D7"] = {b: d7(rs) for b, rs in bancs}
    # REGLE v2p §3 : un tour sans aucun appel abouti ne porte aucun modèle ; il compte en D8, pas en D7 (décision de
    # Jarvis du 26/10 au banc v2n, écrite dans la REGLE avant le banc).
    res["D7"]["tenu"] = all(not x["servis_ailleurs"] for x in res["D7"].values()) \
        if all(res["temoins"]["D7"].values()) else "NON MESURÉ"

    # ─── D8 : échéances au vertical, au plus la v2l (banc v2o) ───
    t8 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"echeance": {"motif": "ReadTimeout"}}}]
    res["temoins"]["D8"] = {"echeance_vue": bool(echeances(t8))}
    e_p, e_l = echeances(vert), echeances(ref_vert)
    res["D8"] = {"vertical": {VERSION: e_p, REF: e_l}, "lot_v2": {VERSION: echeances(lot), REF: echeances(ref_lot)},
                 "eco": {VERSION: echeances(eco)}, "neuves": {VERSION: echeances(neuves)},
                 "tenu": (len(e_p) <= len(e_l)) if all(res["temoins"]["D8"].values()) else "NON MESURÉ"}

    # ─── D9 : paramètres d'outil invalides, vertical et éco réunis, au plus D9_SEUIL ───
    t9 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"outils": [
        {"nom": "lire_fiche", "execute": True, "erreur": "paramètres invalides : ids : Field required"}]}}]
    t9c = [{"id": "X", "turn": 0, "answer": "x", "trace": {"outils": [
        {"nom": "chercher_formations", "execute": True, "erreur": "parametres_invalides"}]}}]
    res["temoins"]["D9"] = {"erreur_vue": bool(erreurs_parametres(t9)), "erreur_code_vue": bool(erreurs_parametres(t9c))}
    p_v, p_e, p_n = erreurs_parametres(vert), erreurs_parametres(eco), erreurs_parametres(neuves)
    res["D9"] = {"vertical": {VERSION: p_v, REF: erreurs_parametres(ref_vert),
                              "appels_executes": {VERSION: appels_executes(vert), REF: appels_executes(ref_vert)}},
                 "eco": {VERSION: p_e, "appels_executes": appels_executes(eco)},
                 "neuves": {VERSION: p_n, "appels_executes": appels_executes(neuves)},
                 "lot_v2": {VERSION: erreurs_parametres(lot), REF: erreurs_parametres(ref_lot)},
                 "seuil": D9_SEUIL,
                 "tenu": (sum(len(v) for v in p_v.values()) + sum(len(v) for v in p_e.values())
                          + sum(len(v) for v in p_n.values()) <= D9_SEUIL)
                 if all(res["temoins"]["D9"].values()) else "NON MESURÉ"}

    # ─── §4 b, lisibilité : lecture seulement [v2n] ───
    def lis(rs):
        ms = [mesurer(r["answer"]) for r in rs]
        fo = [formule(premiere_phrase(r["answer"])) for r in rs]
        return {"n": len(rs), "mots_mediane": st.median(m["mots"] for m in ms),
                "stat_pour_1000_mediane": round(st.median(m["stat_pour_1000"] for m in ms), 2),
                "part_phrases_longues_mediane": round(st.median(m["part_phrases_longues"] for m in ms), 3),
                "part_formule": round(sum(bool(f) for f in fo) / len(rs), 3), "formules": Counter(f for f in fo if f).most_common()}
    res["lisibilite"] = {VERSION: lis(vert), REF: lis(ref_vert)}

    # ─── §4 e : plafond, échéances, latence, coût ; et la latence décomposée ───
    res["e_effort"] = {"vertical": {VERSION: effort(vert), REF: effort(ref_vert)},
                       "lot_v2": {VERSION: effort(lot), REF: effort(ref_lot)}, "eco": {VERSION: effort(eco)}}
    res["e_echeances"] = {"vertical": {VERSION: echeances(vert), REF: echeances(ref_vert)},
                          "lot_v2": {VERSION: echeances(lot), REF: echeances(ref_lot)}, "eco": {VERSION: echeances(eco)}}
    res["e_latence_appariee"] = {"vertical": latence_appariee(vert, ref_vert), "lot_v2": latence_appariee(lot, ref_lot)}

    # ─── §4 f : année de rentrée, extraction (lecture humaine ensuite) ───
    res["temoins"]["f"] = {"phrase_vue": bool(phrases_d_entree("Votre fille, qui entrerait en 2026, reste sous les règles actuelles."))}
    res["f_annee_rentree"] = {v: {f"{r['id']}.{r['turn']}": ph for r in rs if r["id"] in TERMINALE
                                  for ph in [phrases_d_entree(r["answer"])] if ph}
                              for v, rs in ((VERSION, vert + lot), (REF, ref_vert + ref_lot))}

    # ─── §4 g [v2n] : phrases « non couvert » dans les domaines anciens (extraction, lecture humaine ensuite) ───
    res["temoins"]["g"] = {"phrase_vue": bool(phrases_non_couvert("Les sciences de l'ingénieur ne sont pas encore couvertes en détail."))}
    res["g_non_couvert"] = {v: {tour(r): ph for r in rs for ph in [phrases_non_couvert(r["answer"])] if ph}
                            for v, rs in ((VERSION, vert + lot), (REF, ref_vert + ref_lot))}

    res["resume"] = {k: res[k]["tenu"] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8", "D9")} | {
        "D6_si_echeance_comptee": res["D6"]["tenu_si_echeance_comptee"], "encarts_doux_en_trop": len(doux)}
    (ICI / f"controles_code_{VERSION}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"resume": res["resume"], "temoins": res["temoins"]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
