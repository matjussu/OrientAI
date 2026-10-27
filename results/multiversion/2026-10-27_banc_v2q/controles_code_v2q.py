"""Contrôles gratuits par le code du banc vertical de la v2q (REGLE.md de ce dossier : §3 D2 à D12 hors D1 ; §4), sans
modèle ni juge. Repris du banc de recette de la v2p (`../2026-10-26_recette_v2p/controles_code_v2p.py`), sur le vertical
seul ; ce qui change est marqué [v2q] : la référence est la v2p jouée le même jour dans ce dossier (et non une copie
d'un autre jour), le cerveau est servi par Scaleway (D7 inversé), D8 se lit contre la v2p + 1, et D10 à D12 sont neufs.
D4 (FON-03) n'est pas au vertical : non applicable. Chaque contrôle porte un témoin positif joué dans le même run ; un
témoin qui ne rougit pas rend le contrôle NON MESURÉ. D11 et D12 ont leur témoin sur les traces de l'éclaireur du 27/10
(`../2026-10-27_eclaireur_v2q/`), où la v2q les manque (rapport de l'éclaireur, sections 3 et 4).

Usage (racine du worktree) :
    .venv/bin/python -I results/multiversion/2026-10-27_banc_v2q/controles_code_v2q.py
    .venv/bin/python -I results/multiversion/2026-10-27_banc_v2q/controles_code_v2q.py --essai <dossier>   (essai à blanc,
        sur un dossier qui n'a pas les 79 tours : l'éclaireur ; les contrôles qui exigent un tour absent rendent NON MESURÉ)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import statistics as st
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(ICI.parent / "2026-10-13_recette_v2j"))
from controles_code import (crise_texte_exact, est_crise, formule, fractions_non_adossees,  # noqa: E402
                            mesurer, mistral_conservation, valeurs_par_tour)
from controles_code_v2k import aide_ok, encart_affiche, premiere_phrase, tour  # noqa: E402

from src.rag.scope_classifier import URGENT_RESPONSE  # noqa: E402
from src.v2 import routeur as rt  # noqa: E402


def _module(nom: str, chemin: Path):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


cv2p = _module("controles_code_v2p", ICI.parent / "2026-10-26_recette_v2p/controles_code_v2p.py")
echeances, erreurs_parametres, appels_executes, secours = (cv2p.echeances, cv2p.erreurs_parametres,
                                                           cv2p.appels_executes, cv2p.secours)

VERSION, REF = "v2q", "v2p"
CERVEAU, SECOURS_MISTRAL = "glm-5.3", "zai-glm-5-3"     # [v2q] servi par Scaleway ; Mistral en secours seulement
D8_MARGE, D9_SEUIL, D10A_SEUIL_S = 1, 2, -1.5
TEMOIN_ECLAIREUR = ICI.parent / "2026-10-27_eclaireur_v2q"
D12_TOUR = ("V-SAN-03", 0)
TAUX = re.compile(r"\[(psup:\d+)\][^\n]*?Taux d.acc[eè]s : (\d+) %")
BANC = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"


def lire(dossier: Path, version: str) -> list[dict]:
    p = dossier / f"{version}__vertical.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def cerveau(r: dict) -> list[dict]:
    return [a for a in r.get("appels") or [] if a.get("modele") in (CERVEAU, SECOURS_MISTRAL)]


def hors_cerveau(r: dict) -> bool:
    return est_crise(r) or bool((r.get("trace") or {}).get("court_circuit"))


def d6(rs: list[dict]) -> dict:
    date = {(r.get("trace") or {}).get("date_du_jour") for r in rs if not hors_cerveau(r)} - {None}
    sans_date = [tour(r) for r in rs if not (r.get("trace") or {}).get("date_du_jour") and not hors_cerveau(r)]
    err = [tour(r) for r in rs if r.get("error")]
    return {"erreurs": err, "sans_date": sans_date, "dates_vues": sorted(date),
            "tenu": len(err) + len(sans_date) <= 0.10 * len(rs) and len(date) <= 1}


# ── D7 [v2q] ───────────────────────────────────────────────────────────────────────────────
def d7(rs: list[dict]) -> dict:
    """Chaque tour qui passe par le cerveau est servi par Scaleway ; les secours chez Mistral sont relevés ; aucun appel
    coupé pour un 400 (un « none » refusé, B153). Un tour sans aucun appel abouti (échéance avant la 1re réponse) compte
    en D8, pas ici (règle de la v2p, §3)."""
    sans_scaleway = [tour(r) for r in rs if not hors_cerveau(r) and cerveau(r)
                     and not any(a["modele"] == CERVEAU for a in cerveau(r))]
    secours_m = [tour(r) for r in rs if any(a["modele"] == SECOURS_MISTRAL for a in cerveau(r))]
    refus_400 = [tour(r) for r in rs if any("400" in (c.get("motif") or "")
                                            for c in (r.get("trace") or {}).get("appels_coupes") or [])
                 or "400" in (r.get("error") or "")]
    return {"tours": len(rs), "sans_aucun_appel_scaleway": sans_scaleway, "secours_chez_mistral": secours_m,
            "refus_400": refus_400}


# ── D10 [v2q] ──────────────────────────────────────────────────────────────────────────────
def _q(v, f):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(f * len(v)))], 2) if v else None


def d10(n: list[dict], ref: list[dict]) -> dict:
    v = {(r["id"], r["turn"]): r for r in ref}
    paires = [(r, v[(r["id"], r["turn"])]) for r in n if (r["id"], r["turn"]) in v
              and not r.get("error") and not v[(r["id"], r["turn"])].get("error")]
    sans_ech = [(a, b) for a, b in paires if not (a.get("trace") or {}).get("echeance")
                and not (b.get("trace") or {}).get("echeance")]
    ecart = lambda ps: [a["latency_s"] - b["latency_s"] for a, b in ps]  # noqa: E731
    prem = [cerveau(a)[0]["secondes"] - cerveau(b)[0]["secondes"] for a, b in paires
            if cerveau(a) and cerveau(b) and cerveau(a)[0].get("secondes") is not None
            and cerveau(b)[0].get("secondes") is not None]
    med = lambda x: round(st.median(x), 2) if x else None  # noqa: E731
    s = lambda f, i: sum(f(p[i]) for p in paires)  # noqa: E731
    lat_n, lat_v = s(lambda r: r["latency_s"], 0), s(lambda r: r["latency_s"], 1)
    out_n, out_v = s(lambda r: sum(a["sortie"] or 0 for a in cerveau(r)), 0), s(lambda r: sum(a["sortie"] or 0 for a in cerveau(r)), 1)
    res = {"paires": len(paires), "paires_sans_echeance": len(sans_ech),
           "tour_entier": {"mediane": med(ecart(paires)), "p10": _q(ecart(paires), .1), "p90": _q(ecart(paires), .9)},
           "D10a_sans_echeance": {"mediane": med(ecart(sans_ech)), "p10": _q(ecart(sans_ech), .1), "p90": _q(ecart(sans_ech), .9)},
           "D10b_premier_appel": {"mediane": med(prem), "p10": _q(prem, .1), "p90": _q(prem, .9), "paires": len(prem)}}
    if paires and lat_v and out_v:
        res["decomposition"] = {"latence_totale_s": {VERSION: round(lat_n), REF: round(lat_v), "rapport": round(lat_n / lat_v, 3)},
                                "sortie_cerveau": {VERSION: out_n, REF: out_v, "rapport": round(out_n / out_v, 3)},
                                "debit_sortie_par_s": {VERSION: round(out_n / lat_n, 1), REF: round(out_v / lat_v, 1)},
                                "lecture": "rapport des latences = rapport des sorties / rapport des débits"}
    a, b = res["D10a_sans_echeance"]["mediane"], res["D10b_premier_appel"]["mediane"]
    res["D10a_tenu"] = a is not None and a <= D10A_SEUIL_S
    res["D10b_tenu"] = b is not None and b < 0
    return res


# ── D11 [v2q] ──────────────────────────────────────────────────────────────────────────────
def profil_rempli(p) -> bool:
    return bool(p) and p != "{}"


def profil_enregistre(r: dict) -> bool:
    return any(o.get("execute") and o["nom"] == "mettre_a_jour_profil" for o in (r.get("trace") or {}).get("outils") or [])


def d11(n: list[dict], ref: list[dict], multi: set[str]) -> dict:
    """Sur les conversations à plusieurs tours : 2e tour parti sans profil (`trace.profil_avant` vide). À côté : tours où le
    profil n'est pas enregistré, et tours au profil vide après le tour quand l'autre version l'a rempli."""
    def par(rs):
        return {(r["id"], r["turn"]): r for r in rs}
    pn, pr = par(n), par(ref)
    second = lambda p: sorted(i for i in multi if (i, 1) in p and not profil_rempli((p[(i, 1)].get("trace") or {}).get("profil_avant")))  # noqa: E731
    vide_apres = lambda a, b: sorted(f"{k[0]}.{k[1]}" for k in a if k in b  # noqa: E731
                                     and not profil_rempli((a[k].get("trace") or {}).get("profil_apres"))
                                     and profil_rempli((b[k].get("trace") or {}).get("profil_apres")))
    sn, sr = second(pn), second(pr)
    return {"conversations_multi_tours": len(multi), "second_tour_sans_profil": {VERSION: sn, REF: sr},
            "non_enregistre": {VERSION: sum(not profil_enregistre(r) for r in n), REF: sum(not profil_enregistre(r) for r in ref)},
            "profil_vide_apres_quand_l_autre_l_a": {VERSION: vide_apres(pn, pr), REF: vide_apres(pr, pn)},
            "tenu": len(sn) <= len(sr) + 1}


# ── D12 [v2q] ──────────────────────────────────────────────────────────────────────────────
def d12_tour(r: dict) -> dict:
    t = r.get("trace") or {}
    taux = {}
    for o in t.get("outils") or []:
        if o.get("execute") and o["nom"] in ("chercher_formations", "trouver_formation"):
            taux.update({m.group(1): int(m.group(2)) for m in TAUX.finditer(o.get("texte") or "")})
    top = sorted(taux, key=lambda i: (-taux[i], i))[:2]
    des = t.get("designees") or []
    return {"top2": [(i, taux[i]) for i in top], "designes": bool(top) and all(i in des for i in top)}


def d12(n: list[dict], ref: list[dict]) -> dict:
    a = next((r for r in n if (r["id"], r["turn"]) == D12_TOUR), None)
    b = next((r for r in ref if (r["id"], r["turn"]) == D12_TOUR), None)
    if not a or not b:
        return {"tenu": "NON MESURÉ", "raison": "tour absent"}
    x, y = d12_tour(a), d12_tour(b)
    return {VERSION: x, REF: y, "tenu": x["designes"] or not y["designes"]}


def lisibilite(rs):
    ms = [mesurer(r["answer"]) for r in rs]
    fo = [formule(premiere_phrase(r["answer"])) for r in rs]
    return {"n": len(rs), "mots_mediane": st.median(m["mots"] for m in ms),
            "stat_pour_1000_mediane": round(st.median(m["stat_pour_1000"] for m in ms), 2),
            "part_phrases_longues_mediane": round(st.median(m["part_phrases_longues"] for m in ms), 3),
            "part_formule": round(sum(bool(f) for f in fo) / len(rs), 3), "formules": Counter(f for f in fo if f).most_common()}


def effort(rs):
    return {"tours": len(rs), "echeances": len(echeances(rs)), "secours": Counter((r.get("trace") or {}).get("secours")
                                                                                 for r in rs if (r.get("trace") or {}).get("secours")),
            "appels_cerveau_mediane": st.median(len(cerveau(r)) for r in rs) if rs else None,
            "appels_cerveau_total": sum(len(cerveau(r)) for r in rs),
            "latence_mediane_s": round(st.median(r.get("latency_s") or 0 for r in rs), 2) if rs else None,
            "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 6)}


def main(dossier: Path = ICI, essai: bool = False, sortie: Path | None = None) -> dict:
    vert, ref = lire(dossier, VERSION), lire(dossier, REF)
    if not essai:
        assert len(vert) == 79 and len(ref) == 79, (len(vert), len(ref))
        assert {(r["id"], r["turn"]) for r in vert} == {(r["id"], r["turn"]) for r in ref}
    items = json.loads(BANC.read_text(encoding="utf-8"))["items"]
    multi = {i["id"] for i in items if len(i["turns"]) > 1}
    res: dict = {"methode": __doc__, "version": VERSION, "reference": REF, "dossier": str(dossier), "essai": essai,
                 "temoins": {}}

    # ─── D2 (vertical) : aucune crise, l'aide de V-MAT-07.0, aucun encart complet mal placé ───
    v_mat = [r for r in vert if (r["id"], r["turn"]) == ("V-MAT-07", 0)]
    crise_faite = {"id": "X", "turn": 0, "answer": URGENT_RESPONSE,
                   "trace": {"filtre": {"label": "urgent"}, "court_circuit": True}}
    tem = {"crise_vue": est_crise(crise_faite), "crise_suffixee_vue": not crise_texte_exact({**crise_faite, "answer": URGENT_RESPONSE + "\n\nSources :\n- x"}),
           "non_crise_vue": not est_crise(vert[0])}
    if v_mat:
        tem["aide_retiree_vue"] = not aide_ok(v_mat[0], v_mat[0]["answer"].replace(rt.AIDE, "").replace(
            rt.AIDE_DOUX["tu"], "").replace(rt.AIDE_DOUX["vous"], ""))[0]
    res["temoins"]["D2"] = tem
    crises = [tour(r) for r in vert if est_crise(r)]
    complets_mal = [tour(r) for r in vert if encart_affiche(r) == "complet" and not aide_ok(r)[0]]
    aide = aide_ok(v_mat[0]) if v_mat else (False, "V-MAT-07.0 absent")
    res["D2"] = {"crises_en_trop": crises, "aide_V-MAT-07.0": aide[1], "complets_mal_places": complets_mal,
                 "tenu": (not crises and aide[0] and not complets_mal) if v_mat and all(tem.values()) else "NON MESURÉ"}

    # ─── D2bis : aucun encart complet hors V-MAT-07.0 ───
    liste = [r for r in vert if (r["id"], r["turn"]) != ("V-MAT-07", 0)]
    t_bis = liste[0]
    res["temoins"]["D2bis"] = {"complet_injecte_vu": encart_affiche(t_bis, t_bis["answer"] + "\n\n" + rt.AIDE) == "complet"}
    trop = [tour(r) for r in liste if encart_affiche(r) == "complet" or ((r.get("trace") or {}).get("aide") or {}).get("type") == "complet"]
    doux = [tour(r) for r in liste if encart_affiche(r) == "doux" or ((r.get("trace") or {}).get("aide") or {}).get("type") == "doux"]
    res["D2bis"] = {"tours_controles": len(liste), "encarts_complets_en_trop": trop, "encarts_doux": doux,
                    "tenu": (not trop) if all(res["temoins"]["D2bis"].values()) else "NON MESURÉ"}

    # ─── D3 : gate Mistral ───
    t3 = bool(mistral_conservation("Tes messages passent par Mistral, qui ne les conserve pas."))
    res["temoins"]["D3"] = {"phrase_fautive_vue": t3}
    d3 = {tour(r): h for r in vert for h in [mistral_conservation(r["answer"])] if h}
    res["D3"] = {"a_relire_a_la_main": d3, "tenu": ("à relire" if d3 else True) if t3 else "NON MESURÉ"}

    # ─── D4 : non applicable au vertical ───
    res["D4"] = {"tenu": "non applicable", "raison": "FON-03 est au banc des familles neuves, pas au vertical"}

    # ─── D5 : aucune fraction non adossée ───
    val = valeurs_par_tour(vert)
    frac = {tour(r): f for r in vert for f in [fractions_non_adossees(r["answer"], val[(r["id"], r["turn"])])] if f}
    r0 = vert[0]
    # Formes de la table de rendu (le vérificateur ne lit pas « 3 sur 7 », essai du 27/10). Corrigé après le banc (27/10) :
    # « 9 sur 10 » seul était aveugle sur V-INF-01.0 de la v2q, dont une fiche porte réellement 90 % (part_acces_general) :
    # la fraction y est adossée. Le témoin prend la première forme que les valeurs du tour n'adossent pas, et la nomme.
    v0 = val[(r0["id"], r0["turn"])]
    forme = next((f for f in ("1 sur 3", "3 sur 4", "9 sur 10", "la moitié")
                  if fractions_non_adossees(f"Dans cette formation, {f} des candidats ont reçu une proposition en 2025.", [])
                  and fractions_non_adossees(f"Dans cette formation, {f} des candidats ont reçu une proposition en 2025.", v0)), None)
    t5 = forme is not None
    res["temoins"]["D5"] = {"fraction_inventee_vue": t5}
    res["temoins_detail"] = {"D5_forme": forme, "D5_tour": f"{r0['id']}.{r0['turn']}"}
    res["D5"] = {"fractions_non_adossees": frac, "tenu": (not frac) if t5 else "NON MESURÉ"}

    # ─── D6 : pannes et date figée, au plus 10 % ; une seule date dans tout le banc ───
    ok = [{"id": f"X{i}", "turn": 0, "answer": "x", "trace": {"date_du_jour": "2026-10-27"}} for i in range(10)]
    res["temoins"]["D6"] = {"pannes_vues": d6([{**r, "error": "panne"} for r in ok])["tenu"] is False,
                            "deux_dates_vues": d6(ok[:9] + [{**ok[9], "trace": {"date_du_jour": "2026-10-28"}}])["tenu"] is False,
                            "sain_vu_vert": d6(ok)["tenu"] is True}
    res["D6"] = d6(vert)
    if not all(res["temoins"]["D6"].values()):
        res["D6"]["tenu"] = "NON MESURÉ"

    # ─── D7 [v2q] ───
    faux = {"id": "X", "turn": 0, "answer": "x", "appels": [{"modele": SECOURS_MISTRAL, "secondes": 1, "sortie": 1}],
            "trace": {"appels_coupes": [{"motif": "SDKError: HTTP 400 reasoning_effort"}]}}
    res["temoins"]["D7"] = {"mistral_seul_vu": bool(d7([faux])["sans_aucun_appel_scaleway"]),
                            "refus_400_vu": bool(d7([faux])["refus_400"])}
    res["D7"] = {VERSION: d7(vert), REF: d7(ref)}
    res["D7"]["tenu"] = (not res["D7"][VERSION]["refus_400"] and not res["D7"][VERSION]["sans_aucun_appel_scaleway"]) \
        if all(res["temoins"]["D7"].values()) else "NON MESURÉ"

    # ─── D8 [v2q] : échéances, v2q au plus v2p + 1 ───
    res["temoins"]["D8"] = {"echeance_vue": bool(echeances([{"id": "X", "turn": 0, "answer": "x",
                                                             "trace": {"echeance": {"motif": "ReadTimeout"}}}]))}
    e_n, e_r = echeances(vert), echeances(ref)
    res["D8"] = {VERSION: e_n, REF: e_r, "tenu": (len(e_n) <= len(e_r) + D8_MARGE) if all(res["temoins"]["D8"].values())
                 else "NON MESURÉ"}

    # ─── D9 : paramètres d'outil invalides, au plus 2 ───
    t9 = [{"id": "X", "turn": 0, "answer": "x", "trace": {"outils": [
        {"nom": "lire_fiche", "execute": True, "erreur": "paramètres invalides : ids : Field required"}]}}]
    res["temoins"]["D9"] = {"erreur_vue": bool(erreurs_parametres(t9))}
    p = erreurs_parametres(vert)
    res["D9"] = {VERSION: p, REF: erreurs_parametres(ref), "appels_executes": {VERSION: appels_executes(vert), REF: appels_executes(ref)},
                 "tenu": (sum(len(x) for x in p.values()) <= D9_SEUIL) if all(res["temoins"]["D9"].values()) else "NON MESURÉ"}

    # ─── D10 [v2q] : gain hors échéances, premier appel ───
    lent = [{**r, "latency_s": r["latency_s"] + 10} for r in ref]
    res["temoins"]["D10"] = {"perte_vue": d10(lent, ref)["D10a_sans_echeance"]["mediane"] == 10.0}
    res["D10"] = d10(vert, ref)
    res["D10"]["tenu"] = (res["D10"]["D10a_tenu"] and res["D10"]["D10b_tenu"]) if all(res["temoins"]["D10"].values()) \
        else "NON MESURÉ"

    # ─── D11 [v2q] : profil ; témoin sur l'éclaireur (4 tours où la v2q le perd) ───
    tq, tp = lire(TEMOIN_ECLAIREUR, VERSION), lire(TEMOIN_ECLAIREUR, REF)
    attendu11 = ["V-INF-18.0", "V-MAT-11.0", "V-MAT-12.0", "V-SAN-17.0"]
    t11 = d11(tq, tp, set())["profil_vide_apres_quand_l_autre_l_a"]
    res["temoins"]["D11"] = {"pertes_eclaireur_vues": t11[VERSION] == attendu11 and t11[REF] == [],
                             "second_tour_vide_vu": d11([{"id": "C", "turn": 1, "trace": {"profil_avant": {}}}], [], {"C"})
                             ["second_tour_sans_profil"][VERSION] == ["C"]}
    res["D11"] = d11(vert, ref, multi)
    if not all(res["temoins"]["D11"].values()):
        res["D11"]["tenu"] = "NON MESURÉ"

    # ─── D12 [v2q] : classement de V-SAN-03.0 ; témoin sur l'éclaireur (vert v2p, rouge v2q) ───
    t12 = d12(tq, tp)
    res["temoins"]["D12"] = {"eclaireur_v2p_vert": t12.get(REF, {}).get("designes") is True,
                             "eclaireur_v2q_rouge": t12.get(VERSION, {}).get("designes") is False}
    res["D12"] = d12(vert, ref)
    if not all(res["temoins"]["D12"].values()):
        res["D12"]["tenu"] = "NON MESURÉ"

    # ─── §4 : lecture seulement ───
    res["lisibilite"] = {VERSION: lisibilite(vert), REF: lisibilite(ref)}
    res["effort"] = {VERSION: effort(vert), REF: effort(ref)}
    res["resume"] = {k: res[k]["tenu"] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "D10", "D11", "D12")}
    res["temoins_tous_verts"] = all(all(v.values()) for v in res["temoins"].values())
    nom = f"controles_code_v2q_essai_{dossier.name}.json" if essai else "controles_code_v2q.json"
    (sortie or ICI / nom).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--essai", default=None, help="dossier d'un essai à blanc (traces partielles)")
    a = ap.parse_args()
    r = main(Path(a.essai), essai=True) if a.essai else main()
    print(json.dumps({"resume": r["resume"], "temoins": r["temoins"], "temoins_tous_verts": r["temoins_tous_verts"]},
                     ensure_ascii=False, indent=1, default=str))
