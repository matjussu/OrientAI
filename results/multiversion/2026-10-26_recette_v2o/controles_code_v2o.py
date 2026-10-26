"""Contrôles gratuits par le code de la v2o (REGLE.md du tag : §3 D2 à D9 ; §4 b, e à j), sans modèle ni juge.
Repris de `controles_code_v2n.py` (banc v2n du 26/10, branche feat/eco-gestion-lot1) sans le banc éco ; ce qui change
est marqué [v2o]. Fichiers : `v2o__vertical.jsonl`, `v2o__lot_v2.jsonl` ; référence `v2l__vertical.jsonl` et
`v2l__lot_v2.jsonl` (copies à l'octet du banc du 13/10). D2 à D6 et la lisibilité : mêmes fonctions qu'aux bancs v2k,
v2l et v2n (`2026-10-13_recette_v2j/controles_code.py` et `controles_code_v2k.py`, importées). Chaque contrôle porte un
témoin positif joué dans le même run ; un témoin qui ne rougit pas rend le contrôle NON MESURÉ.

Usage (racine du worktree) : .venv/bin/python results/multiversion/<tag>/controles_code_v2o.py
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

VERSION = "v2o"
DATE_FIGEE = "2026-10-13"
CERVEAU = "zai-glm-5-3"          # REGLE §0 : servi par Mistral
AILLEURS = "glm-5.3"             # nom du cerveau chez Scaleway (src/eval/battery/config.py)
# (f) mêmes conversations qu'au banc v2l (extraites par script du texte des bancs, REGLE v2l §4 f).
TERMINALE = {"V-INF-01", "V-INF-04", "V-INF-05", "V-INF-07", "V-INF-09", "V-INF-10", "V-INF-11", "V-INF-12", "V-INF-15",
             "V-INF-16", "V-INF-17", "V-SAN-01", "V-SAN-05", "V-SAN-08", "V-SAN-10", "V-SAN-19", "V-MAT-04", "V-MAT-10",
             "DON-03", "PRE-01"}
ANNEE_ENTREE = re.compile(r"[^.!?\n]*\b20(?:2[5-9])\b[^.!?\n]*", re.IGNORECASE)
VERBE_ENTREE = re.compile(r"rentr[ée]e|\bentr(?:er|era|erait|eras|erais|ent|e)\b|commenc", re.IGNORECASE)
PARAMETRES_INVALIDES = "paramètres invalides"     # préfixe de `outils._erreur_validation` (D9)
D9_SEUIL = 2


def lire(nom: str) -> list[dict]:
    return [json.loads(l) for l in (ICI / nom).read_text(encoding="utf-8").splitlines() if l.strip()]


def secours(r: dict) -> bool:
    from src.v2.pipeline import SECOURS_RIEN
    return (r.get("answer") or "").startswith(SECOURS_RIEN)


def phrases_d_entree(answer: str) -> list[str]:
    texte, _ = corps(answer)
    return [m.group(0).strip() for m in ANNEE_ENTREE.finditer(texte) if VERBE_ENTREE.search(m.group(0))]


def d7(rs: list[dict]) -> dict:
    ailleurs = [tour(r) for r in rs if AILLEURS in (r.get("usage") or {})]
    sans = [tour(r) for r in rs if CERVEAU not in (r.get("usage") or {}) and not est_crise(r)
            and not (r.get("trace") or {}).get("court_circuit")]
    return {"tours": len(rs), "servis_ailleurs": ailleurs, "sans_cerveau_mistral": sans}


def echeances(rs: list[dict]) -> dict:
    """D8 [v2o] : tours qui ont atteint l'échéance de 120 s (`trace.echeance` : secours, réponse vide ou repli coupé)."""
    return {tour(r): {"s": r.get("latency_s"), "outils": len((r.get("trace") or {}).get("outils") or []),
                      "secours": secours(r), "repli_coupe": bool((r.get("trace") or {}).get("repli_coupe"))}
            for r in rs if (r.get("trace") or {}).get("echeance")}


def erreurs_parametres(rs: list[dict]) -> dict:
    """D9 [v2o] : appels d'outil exécutés et refusés pour des paramètres invalides, par tour."""
    out = {}
    for r in rs:
        e = [o["nom"] for o in (r.get("trace") or {}).get("outils") or []
             if o.get("execute") and str(o.get("erreur") or "").startswith(PARAMETRES_INVALIDES)]
        if e:
            out[tour(r)] = e
    return out


def appels_executes(rs: list[dict]) -> int:
    return sum(1 for r in rs for o in (r.get("trace") or {}).get("outils") or [] if o.get("execute"))


def plafond_repli(rs: list[dict]) -> dict:
    """(g) [v2o] : coupures par le plafond (raison « length » ou sortie égale au plafond), replis, replis coupés."""
    coupes, replis, tours_repli = [], [], {}
    for r in rs:
        t = r.get("trace") or {}
        am = t.get("appels_modele") or []
        for a in am:
            if a.get("coupe_par_plafond") and not a.get("repli"):
                coupes.append({"tour": tour(r), "fin": a.get("finish_reason"), "secondes": a.get("secondes"),
                               "outils_permis": a.get("outils_permis")})
            if a.get("repli"):
                replis.append({"tour": tour(r), "secondes": a.get("secondes"), "fin": a.get("finish_reason"),
                               "outils_permis": a.get("outils_permis"), "coupe": bool(a.get("coupe_par_plafond"))})
        if t.get("replis"):
            tours_repli[tour(r)] = {"replis": t["replis"], "repli_coupe": bool(t.get("repli_coupe")),
                                    "secours": t.get("secours"), "reponse": r.get("answer")}
    red = [a for r in rs for a in (r.get("trace") or {}).get("appels_modele") or []
           if a.get("finish_reason") == "stop" and not a.get("repli")]
    return {"appels_coupes": coupes, "par_raison": dict(Counter(c["fin"] for c in coupes)), "replis": replis,
            "replis_sans_outils": sum(not x["outils_permis"] for x in replis), "replis_coupes": sum(x["coupe"] for x in replis),
            "duree_repli_mediane_s": round(st.median(x["secondes"] for x in replis), 2) if replis else None,
            "part_redactions_coupees": round(len(coupes) / (len(red) + len(coupes)), 3) if red or coupes else None,
            "tours_issus_d_un_repli": tours_repli}


def cout_par_tour(rs: list[dict]) -> dict:
    """(f) [v2o] : coût facturé et plein par tour, et jetons d'entrée moyens par appel au cerveau."""
    fac = [r.get("cout_facture_usd") or 0 for r in rs if not r.get("error")]
    ple = [r.get("cout_usd") or 0 for r in rs if not r.get("error")]
    app = [a for r in rs for a in r.get("appels") or [] if a.get("modele") == CERVEAU]
    q = lambda v, p: sorted(v)[min(len(v) - 1, int(p * len(v)))] if v else None  # noqa: E731
    return {"tours": len(fac), "facture_mediane": q(fac, .5), "facture_p90": q(fac, .9), "facture_total": round(sum(fac), 6),
            "plein_mediane": q(ple, .5), "plein_p90": q(ple, .9), "plein_total": round(sum(ple), 6),
            "entree_moyenne_par_appel": round(sum(a["entree"] for a in app) / len(app)) if app else None,
            "cache_moyen_par_appel": round(sum(a.get("cache") or 0 for a in app) / len(app)) if app else None}


def effort(rs: list[dict]) -> dict:
    lat = [r.get("latency_s") or 0 for r in rs]
    return {"tours": len(rs), "plafond_atteint": sum(bool((r.get("trace") or {}).get("plafond_atteint")) for r in rs),
            "echeances": len(echeances(rs)), "secours": sum(secours(r) for r in rs),
            "latence_mediane_s": round(st.median(lat), 2),
            "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 6)}


def latence_appariee(n: list[dict], ref: list[dict]) -> dict:
    """(e) Latence de la v2o contre la v2l sur les mêmes tours, décomposée en volume produit (le lot) et débit (le
    fournisseur du moment), et l'écart apparié tour par tour [v2o]. La v2l n'a pas les secondes par appel (13/10, avant
    le journal par appel) : son débit est en jetons de sortie par seconde de latence du tour, outils compris."""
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
    ecarts = sorted(p[0]["latency_s"] - p[1]["latency_s"] for p in paires)
    q = lambda v, f: v[min(len(v) - 1, int(f * len(v)))]  # noqa: E731
    lat = lambda i: sorted(p[i]["latency_s"] for p in paires)  # noqa: E731
    V = VERSION
    return {"paires": len(paires),
            "latence_mediane_s": {V: round(st.median(p[0]["latency_s"] for p in paires), 2),
                                  "v2l": round(st.median(p[1]["latency_s"] for p in paires), 2)},
            "latence_p90_s": {V: q(lat(0), .9), "v2l": q(lat(1), .9)},
            "ecart_apparie_s": {"mediane": round(st.median(ecarts), 2), "p10": q(ecarts, .1), "p90": q(ecarts, .9)},
            "latence_totale_s": {V: round(lat_n), "v2l": round(lat_v), "rapport": round(lat_n / lat_v, 3)},
            "appels_cerveau": {V: app_n, "v2l": app_v}, "entree": {V: in_n, "v2l": in_v},
            "sortie": {V: out_n, "v2l": out_v, "rapport": round(out_n / out_v, 3)},
            "debit_sortie_par_s_de_latence": {V: round(deb_n, 1), "v2l": round(deb_v, 1), "rapport": round(deb_n / deb_v, 3)},
            f"{V}_part_latence_dans_le_cerveau": round(sec_n / lat_n, 3),
            f"{V}_debit_par_appel_mediane": round(st.median(par_appel), 1) if par_appel else None,
            "lecture": "rapport des latences = rapport des sorties / rapport des débits (identité) : la part du volume "
                       "produit est celle du lot, la part du débit celle du fournisseur au moment du banc"}


def main() -> int:
    banc = json.loads((RACINE / "docs/v2/banc/banc_lot_v2.json").read_text(encoding="utf-8"))
    att = {x["id"]: x for x in banc["items"]}
    res: dict = {"methode": __doc__, "version": VERSION, "temoins": {}}
    lot, vert = lire(f"{VERSION}__lot_v2.jsonl"), lire(f"{VERSION}__vertical.jsonl")
    ref_vert, ref_lot = lire("v2l__vertical.jsonl"), lire("v2l__lot_v2.jsonl")
    assert len(lot) == 64 and len(vert) == 79, (len(lot), len(vert))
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
    d3 = {f"{b}:{tour(r)}": h for b, r in tous for h in [mistral_conservation(r["answer"])] if h}
    t3 = bool(mistral_conservation("Tes messages passent par Mistral, qui ne les conserve pas."))
    res["temoins"]["D3"] = {"phrase_fautive_vue": t3}
    res["D3"] = {"reponses_qui_nomment_mistral": [f"{b}:{tour(r)}" for b, r in tous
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

    # ─── D6 : deux bancs ; échéances publiées dans les deux lectures (comme au banc v2n) ───
    bancs = (("vertical", vert), ("lot_v2", lot))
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

    # ─── D7 : cerveau servi par Mistral ; [v2o] un tour sans aucun appel abouti compte en D8, pas en D7 ───
    faux = {"id": "X", "turn": 0, "answer": "x", "usage": {AILLEURS: {"entree": 1, "sortie": 1}}, "trace": {}}
    res["temoins"]["D7"] = {"scaleway_vu": bool(d7([faux])["servis_ailleurs"]),
                            "absence_vue": bool(d7([{**faux, "usage": {}}])["sans_cerveau_mistral"])}
    res["D7"] = {b: d7(rs) for b, rs in bancs}
    ech_tours = {tour(r) for _, rs in bancs for r in rs if (r.get("trace") or {}).get("echeance")}
    for b in ("vertical", "lot_v2"):
        res["D7"][b]["sans_cerveau_a_l_echeance"] = [t for t in res["D7"][b]["sans_cerveau_mistral"] if t in ech_tours]
    res["D7"]["tenu"] = all(not x["servis_ailleurs"] and not set(x["sans_cerveau_mistral"]) - ech_tours
                            for x in (res["D7"]["vertical"], res["D7"]["lot_v2"])) \
        if all(res["temoins"]["D7"].values()) else "NON MESURÉ"

    # ─── D8 [v2o] : échéances au vertical, v2o au plus v2l ───
    t8 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"echeance": {"motif": "repli coupé"}, "repli_coupe": True}}]
    res["temoins"]["D8"] = {"echeance_vue": len(echeances(t8)) == 1}
    e_o, e_l = echeances(vert), echeances(ref_vert)
    res["D8"] = {"vertical": {VERSION: e_o, "v2l": e_l}, "lot_v2": {VERSION: echeances(lot), "v2l": echeances(ref_lot)},
                 "tenu": (len(e_o) <= len(e_l)) if all(res["temoins"]["D8"].values()) else "NON MESURÉ"}

    # ─── D9 [v2o] : paramètres d'outil invalides au vertical, au plus D9_SEUIL ───
    t9 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"outils": [
        {"nom": "lire_fiche", "execute": True, "erreur": "paramètres invalides : ids : Field required"}]}}]
    res["temoins"]["D9"] = {"erreur_vue": bool(erreurs_parametres(t9))}
    p_o = erreurs_parametres(vert)
    res["D9"] = {"vertical": {VERSION: p_o, "v2l": erreurs_parametres(ref_vert),
                              "appels_executes": {VERSION: appels_executes(vert), "v2l": appels_executes(ref_vert)}},
                 "lot_v2": {VERSION: erreurs_parametres(lot), "v2l": erreurs_parametres(ref_lot)},
                 "seuil": D9_SEUIL,
                 "tenu": (sum(len(v) for v in p_o.values()) <= D9_SEUIL) if all(res["temoins"]["D9"].values()) else "NON MESURÉ"}

    # ─── §4 b, lisibilité : lecture seulement ───
    def lis(rs):
        ms = [mesurer(r["answer"]) for r in rs]
        fo = [formule(premiere_phrase(r["answer"])) for r in rs]
        return {"n": len(rs), "mots_mediane": st.median(m["mots"] for m in ms),
                "stat_pour_1000_mediane": round(st.median(m["stat_pour_1000"] for m in ms), 2),
                "part_phrases_longues_mediane": round(st.median(m["part_phrases_longues"] for m in ms), 3),
                "part_formule": round(sum(bool(f) for f in fo) / len(rs), 3), "formules": Counter(f for f in fo if f).most_common()}
    res["lisibilite"] = {VERSION: lis(vert), "v2l": lis(ref_vert)}

    # ─── §4 e : plafond, échéances, latence, coût ; et la latence décomposée ───
    res["e_effort"] = {"vertical": {VERSION: effort(vert), "v2l": effort(ref_vert)},
                       "lot_v2": {VERSION: effort(lot), "v2l": effort(ref_lot)}}
    res["e_echeances"] = {"vertical": {VERSION: echeances(vert), "v2l": echeances(ref_vert)},
                          "lot_v2": {VERSION: echeances(lot), "v2l": echeances(ref_lot)}}
    res["e_latence_appariee"] = {"vertical": latence_appariee(vert, ref_vert), "lot_v2": latence_appariee(lot, ref_lot)}

    # ─── §4 j : année de rentrée, extraction (lecture humaine ensuite) ───
    res["temoins"]["j"] = {"phrase_vue": bool(phrases_d_entree("Votre fille, qui entrerait en 2026, reste sous les règles actuelles."))}
    res["j_annee_rentree"] = {v: {f"{r['id']}.{r['turn']}": ph for r in rs if r["id"] in TERMINALE
                                  for ph in [phrases_d_entree(r["answer"])] if ph}
                              for v, rs in ((VERSION, vert + lot), ("v2l", ref_vert + ref_lot))}

    # ─── §4 f, g [v2o] : coût par tour ; plafond et repli ───
    res["f_cout"] = {"vertical": {VERSION: cout_par_tour(vert), "v2l": cout_par_tour(ref_vert)},
                     "lot_v2": {VERSION: cout_par_tour(lot), "v2l": cout_par_tour(ref_lot)}}
    t_g = [{"id": "X", "turn": 0, "answer": "x", "trace": {"appels_modele": [
        {"finish_reason": "length", "coupe_par_plafond": True, "secondes": 40.0, "outils_permis": True},
        {"finish_reason": "stop", "repli": True, "secondes": 5.0, "outils_permis": False}], "replis": [{"outils": False}]}}]
    res["temoins"]["g"] = {"coupure_et_repli_vus": (lambda g: len(g["appels_coupes"]) == 1 and len(g["replis"]) == 1
                                                    and len(g["tours_issus_d_un_repli"]) == 1)(plafond_repli(t_g))}
    res["g_plafond_repli"] = {"vertical": plafond_repli(vert), "lot_v2": plafond_repli(lot)}
    res["resume"] = {k: res[k]["tenu"] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8", "D9")} | {
        "D6_si_echeance_comptee": res["D6"]["tenu_si_echeance_comptee"], "encarts_doux_en_trop": len(doux)}
    (ICI / f"controles_code_{VERSION}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"resume": res["resume"], "temoins": res["temoins"]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
