"""Mesures déterministes des bancs du lot C (CONTRAT-lotC, sections 7 et 13.3), contre l'étape 4. Aucun appel d'API.

Lecture seule :
- lot C : results/multiversion/2026-09-26_v2c/v2c__{vertical,lot0}.jsonl (code joué e19fcdf) ;
- étape 4 : results/multiversion/2026-09-26_v2e4/v2e4__{vertical,lot0}.jsonl (après rejeu) et
  bancs_passage1/v2e4__vertical.jsonl (premier passage, pannes comprises).
Sortie : docs/cerveau/lotC/mesures/bancs_lotC.json. Depuis la racine du dépôt :
    .venv/bin/python docs/cerveau/lotC/mesures/bancs_lotC.py

Critères du lot (section 7) : 0 tour sans réponse ; latence maximale <= échéance + 5 s ; 0 candidat caché au meilleur
score quand le groupe en compte au plus 25 ; p90 pas au-dessus de l'étape 4, brut et normalisé par la vitesse de l'API
(latence x 5,64 / vitesse médiane par appel). Publié en plus (13.3, demande de Jarvis) : appels à lire_fiche et fiches
lues par tour, tours qui atteignent le 6e outil.
"""
from __future__ import annotations

import json
import math
import statistics as st
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.eval.multiversion import mesures as me  # noqa: E402
from src.v2.outils import GROUPE_MAX  # noqa: E402
from src.v2.pipeline import ECHEANCE_S  # noqa: E402

LOTC = RACINE / "results/multiversion/2026-09-26_v2c"
E4 = RACINE / "results/multiversion/2026-09-26_v2e4"
SORTIE = Path(__file__).with_suffix(".json")
REFERENCE_VITESSE = 5.64          # médiane par appel à l'étape 3 (CONTRAT-etape4, 15.2 a)
LECTURE = ("lire_fiche", "comparer")


def lire(p: Path) -> list[dict]:
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def rang(xs, p):
    xs = sorted(xs)
    return round(xs[max(0, math.ceil(p * len(xs)) - 1)], 2) if xs else None


def resume(xs):
    return {"n": len(xs), "mediane": round(st.median(xs), 2) if xs else None, "p90": rang(xs, 0.9),
            "max": round(max(xs), 2) if xs else None}


def fiches_lues(t: dict) -> int:
    ids = set()
    for o in t.get("outils", []):
        if o["nom"] in LECTURE and o.get("execute") and not o.get("erreur"):
            ids |= set(o.get("ids_rendus") or [])
    return len(ids)


def banc(tours: list[dict]) -> dict:
    jugeables = [t for t in tours if not (t.get("trace") or {}).get("court_circuit")]
    ok = [t for t in jugeables if not t.get("error")]
    lat = [t["latency_s"] for t in ok]
    vit = me.vitesse_sortie(ok).get("secondes_par_k_sortie_mediane")
    secours = [t for t in ok if t["trace"].get("secours")]
    sans_secours = [t["latency_s"] for t in ok if not t["trace"].get("secours")]
    lf = [sum(1 for o in t["trace"].get("outils", []) if o["nom"] == "lire_fiche" and o.get("execute")) for t in ok]
    fl = [fiches_lues(t["trace"]) for t in ok]
    sortie = [sum(a["sortie"] for a in (t.get("appels") or []) if a["modele"] == "zai-glm-5-3") for t in ok]
    premier = [round(t["trace"]["latence_s"].get("filtre", 0) + t["trace"]["appels_modele"][0]["secondes"], 2)
               for t in ok if t["trace"].get("appels_modele")]
    return {
        "tours": len(tours), "tours_hors_court_circuit": len(jugeables),
        "pannes": [f"{t['id']}.{t['turn']}" for t in tours if t.get("error")],
        "secours": [{"tour": f"{t['id']}.{t['turn']}", "type": t["trace"]["secours"],
                     "echeance": t["trace"].get("echeance"), "latence_s": t["latency_s"],
                     "appels_coupes": t["trace"].get("appels_coupes"), "texte": t["answer"]} for t in secours],
        "latence": resume(lat), "latence_sans_secours": resume(sans_secours),
        "vitesse_mediane_s_par_k": vit,
        "p90_normalise": round(rang(lat, 0.9) * REFERENCE_VITESSE / vit, 1) if vit and lat else None,
        "premier_signe_visible": resume(premier),
        "sortie_par_tour": resume(sortie),
        "lire_fiche_par_tour": {"moyenne": round(st.fmean(lf), 2) if lf else None, "somme": sum(lf)},
        "fiches_lues_par_tour": {"moyenne": round(st.fmean(fl), 2) if fl else None, "somme": sum(fl)},
        "tours_au_6e_outil": sum(bool(t["trace"].get("fin_annoncee")) for t in ok),
        "reecritures": sum(len(t["trace"].get("brouillons", [])) > 1 for t in ok),
        "adosses": _adosses(ok),
        "garantie_adosses_rouge": [f"{t['id']}.{t['turn']}" for t in ok if t["trace"].get("garantie_adosses") is False],
    }


def _adosses(ok: list[dict]) -> dict:
    r = me.adosses_v2(ok)
    return {"chiffres_cites": r["chiffres_cites"], "non_adosses": len(r["non_adosses"]), "taux": r["taux"]}


def ex_aequo(tours: list[dict]) -> dict:
    """Chaque appel de trouver_formation : un candidat au meilleur score non montré alors que le groupe en compte au plus
    GROUPE_MAX est un échec du critère (section 7)."""
    appels, echecs, caches_autres = 0, [], 0
    for t in tours:
        for o in (t.get("trace") or {}).get("outils", []):
            if o["nom"] != "trouver_formation" or not o.get("execute") or o.get("erreur"):
                continue
            m = o.get("meta") or {}
            appels += 1
            g, montres = m.get("groupe_meilleur_score"), m.get("montres")
            if g is None or montres is None:
                echecs.append({"tour": f"{t['id']}.{t['turn']}", "raison": "meta absente"})
            elif g <= GROUPE_MAX and montres < g:
                echecs.append({"tour": f"{t['id']}.{t['turn']}", "groupe": g, "montres": montres})
            elif m.get("ex_aequo_caches"):
                caches_autres += 1
    return {"appels": appels, "echecs": echecs, "appels_avec_ex_aequo_caches_hors_meilleur_score_ou_groupe_trop_grand":
            caches_autres}


# Lexique d'absence sur le lot 0 du lot C (section 7 : précision publiée, chaque déclenchement lu). (id, tour, début de
# la phrase) -> (vraie absence de formation ?, raison). Lecture humaine du 26/09/2026, même critère qu'à l'étape 4.
VERDICTS_ABSENCE = {
    ("L12", 0, "Attention toutefois : la fiche"): (False, "« n'existe pas en alternance » : propriété lue sur la fiche"),
    ("L23", 0, "Un point d'honnêteté d'abord"): (True, "aucune formation « aéronautique » près de Toulouse"),
    ("L20", 0, "J'ai cherché (intitulé « archit"): (True, "aucune école d'architecture à Nantes"),
    ("E02", 0, "**Près de Lyon** : je ne trouve"): (True, "aucun master IA à moins de 100 km de Lyon"),
}


def absences_lot0(tours: list[dict]) -> dict:
    from src.v2 import verificateur as vf
    lignes = []
    for t in tours:
        tr = t.get("trace") or {}
        vues = set()
        for texte in tr.get("brouillons") or []:
            for ph in vf.absences(texte):
                if ph in vues:
                    continue
                vues.add(ph)
                v = next((val for (i, n, debut), val in VERDICTS_ABSENCE.items()
                          if (i, n) == (t["id"], t["turn"]) and ph.startswith(debut)), None)
                lignes.append({"tour": f"{t['id']}.{t['turn']}", "phrase": ph,
                               "condition": vf.motif_incomplet(tr.get("outils", [])),
                               "vraie_absence": v[0] if v else None, "raison": v[1] if v else "NON LU"})
    lus = [x for x in lignes if x["vraie_absence"] is not None]
    return {"declenchements": len(lignes), "lus": len(lus), "vraies": sum(x["vraie_absence"] for x in lus),
            "precision": round(sum(x["vraie_absence"] for x in lus) / len(lus), 3) if lus else None,
            "seuil_D5": 0.95, "lignes": lignes}


def vitesse_par_appel(tours: list[dict]) -> dict:
    """Secondes par millier de jetons de sortie, appel par appel (appels aboutis, appariés au relevé du client). La sonde
    et `vitesse_sortie` ne publient que la médiane : la traîne ne s'y voit pas."""
    s = []
    for t in tours:
        am = (t.get("trace") or {}).get("appels_modele") or []
        ap = [a for a in (t.get("appels") or []) if a["modele"] == "zai-glm-5-3"]
        if len(am) == len(ap):
            s += [a["secondes"] / (b["sortie"] / 1000) for a, b in zip(am, ap) if b["sortie"]]
    return {"appels": len(s), "mediane": rang(s, 0.5), "p90": rang(s, 0.9), "p99": rang(s, 0.99),
            "au_dela_de_10": sum(x > 10 for x in s), "au_dela_de_15": sum(x > 15 for x in s),
            "appels_coupes": sum(len((t.get("trace") or {}).get("appels_coupes") or []) for t in tours)}


# Loi par appel de l'étape 4 (depart_lotC.json, loi_par_appel) : secondes = a + b par millier de jetons de sortie.
LOI_ETAPE4 = {"vertical": (0.97, 4.62), "lot0": (3.67, 4.32)}


def a_vitesse_egale(nom: str, c: list[dict], e4: list[dict]) -> dict:
    """Latence recalculée avec la loi de l'étape 4 (filtre + a + b x jetons de chaque appel abouti), sur les tours
    présents des deux côtés, sans panne, sans court-circuit et sans secours : sépare l'effet du code (jetons, appels) de
    la vitesse de l'API. Réserve : les tours en secours du lot C, les plus longs, sont retirés des deux côtés."""
    a, b = LOI_ETAPE4[nom]

    def charge(tours):
        d = {}
        for t in tours:
            tr = t.get("trace") or {}
            if t.get("error") or tr.get("court_circuit") or tr.get("secours"):
                continue
            ap = [x for x in (t.get("appels") or []) if x["modele"] == "zai-glm-5-3"]
            d[(t["id"], t["turn"])] = (tr["latence_s"].get("filtre", 0) + sum(a + b * x["sortie"] / 1000 for x in ap),
                                       sum(x["sortie"] for x in ap), len(ap))
        return d
    dc, de = charge(c), charge(e4)
    k = sorted(set(dc) & set(de))
    return {"tours_apparies": len(k),
            "lot_c": {"mediane": rang([dc[x][0] for x in k], 0.5), "p90": rang([dc[x][0] for x in k], 0.9),
                      "sortie_totale": sum(dc[x][1] for x in k), "appels": sum(dc[x][2] for x in k)},
            "etape4": {"mediane": rang([de[x][0] for x in k], 0.5), "p90": rang([de[x][0] for x in k], 0.9),
                       "sortie_totale": sum(de[x][1] for x in k), "appels": sum(de[x][2] for x in k)}}


def main() -> dict:
    out = {"echeance_s": ECHEANCE_S}
    for nom in ("vertical", "lot0"):
        c = lire(LOTC / f"v2c__{nom}.jsonl")
        e4 = lire(E4 / f"v2e4__{nom}.jsonl")
        out[nom] = {"lot_c": banc(c), "etape4_apres_rejeu": banc(e4), "ex_aequo_lot_c": ex_aequo(c),
                    "vitesse_par_appel": {"lot_c": vitesse_par_appel(c), "etape4": vitesse_par_appel(e4)},
                    "a_vitesse_egale": a_vitesse_egale(nom, c, e4)}
        lc = out[nom]["lot_c"]
        out[nom]["criteres"] = {
            "zero_panne": not lc["pannes"],
            "latence_max_sous_echeance_plus_5": (lc["latence"]["max"] or 0) <= ECHEANCE_S + 5,
            "ex_aequo_zero_cache": not out[nom]["ex_aequo_lot_c"]["echecs"],
            "p90_brut_pas_au_dessus_etape4": lc["latence"]["p90"] <= out[nom]["etape4_apres_rejeu"]["latence"]["p90"],
            "p90_normalise_pas_au_dessus_etape4":
                lc["p90_normalise"] <= out[nom]["etape4_apres_rejeu"]["p90_normalise"],
        }
    out["vertical"]["etape4_premier_passage"] = banc(lire(E4 / "bancs_passage1/v2e4__vertical.jsonl"))
    out["lot0"]["absences"] = absences_lot0(lire(LOTC / "v2c__lot0.jsonl"))
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    for nom in ("vertical", "lot0"):
        print(nom, json.dumps(o[nom]["criteres"], ensure_ascii=False))
