"""Mesures de départ du lot C (panne, vitesse, ex æquo), depuis les traces existantes de l'étape 4 (aucun appel d'API).

Lecture seule :
- results/multiversion/2026-09-26_v2e4/ : bancs après rejeu (v2e4__vertical, v2e4__lot0), premier passage
  (bancs_passage1/), gate F 1a (palier1a/) ; code joué 3b8b951 ;
- results/multiversion/2026-09-25_v2/ : étape 3, pour la comparaison v0 / v1.
Sortie : docs/cerveau/lotC/mesures/depart_lotC.json. Commande, depuis la racine du dépôt :
    python3 docs/cerveau/lotC/mesures/depart_lotC.py
Ne touche ni src/v2 ni les traces. La partie ex æquo rejoue `trouver_formation` sur la base locale : elle demande le
.venv (`.venv/bin/python`) ; sans lui, elle est sautée et le dit. Elle lit le code en place : le JSON commité a été
produit avec le code de l'étape 4 (3b8b951). Rejouée après le lot C (X1), les tailles de groupe sont les mêmes, mais
`ex_aequo_caches` tombe à null pour les groupes de 11 à 25, que l'outil montre désormais en entier.
"""
from __future__ import annotations

import json
import math
import statistics as st
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
E4 = RACINE / "results/multiversion/2026-09-26_v2e4"
E3 = RACINE / "results/multiversion/2026-09-25_v2"
SORTIE = Path(__file__).with_suffix(".json")
MODELE = "zai-glm-5-3"
BANCS_E4 = {"vertical": E4 / "v2e4__vertical.jsonl", "lot0": E4 / "v2e4__lot0.jsonl",
            "gatef_1a": E4 / "palier1a/v2e4__gatef.jsonl"}
BANCS_E3 = {"vertical": E3 / "v2__vertical.jsonl", "lot0": E3 / "v2__lot0.jsonl", "gatef": E3 / "v2__gatef.jsonl"}
PLAFONDS_JETONS = (3000, 4000, 6000, 8000)
ECHEANCES_S = (30, 45, 60, 90)


def lire(p: Path) -> list[dict]:
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def rang(xs, p):
    """p-quantile au rang le plus proche (convention du RAPPORT de l'étape 4)."""
    xs = sorted(xs)
    return round(xs[max(0, math.ceil(p * len(xs)) - 1)], 2) if xs else None


def resume(xs):
    return {"n": len(xs), "mediane": round(st.median(xs), 2) if xs else None, "p90": rang(xs, 0.9),
            "p99": rang(xs, 0.99), "max": round(max(xs), 2) if xs else None}


def appels_alignes(t: dict) -> list[dict]:
    """Chaque appel au modèle principal : secondes et fin (trace) avec jetons de sortie (relevé du client), dans l'ordre.
    Le relevé porte aussi l'appel du filtre (mistral-small) : on ne garde que le modèle principal."""
    rel = [a for a in (t.get("appels") or []) if a["modele"] == MODELE]
    tr = (t.get("trace") or {}).get("appels_modele") or []
    if len(rel) != len(tr):
        return []
    return [{"secondes": a["secondes"], "fin": a["finish_reason"], "sortie": r["sortie"], "entree": r["entree"],
             "raisonnement": a.get("raisonnement") or 0} for a, r in zip(tr, rel)]


def loi(appels: list[dict]) -> dict:
    """secondes = a + b * (jetons de sortie / 1000), moindres carrés sur tous les appels alignés."""
    x = [a["sortie"] / 1000 for a in appels]
    y = [a["secondes"] for a in appels]
    mx, my = st.fmean(x), st.fmean(y)
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
    return {"a": round(my - b * mx, 2), "b_par_k": round(b, 2), "n": len(x)}


def pannes() -> dict:
    p1 = lire(E4 / "bancs_passage1/v2e4__vertical.jsonl")
    apres = {(t["id"], t["turn"]): t for t in lire(E4 / "v2e4__vertical.jsonl")}
    out = []
    for t in p1:
        if not t.get("error"):
            continue
        u = (t.get("usage") or {}).get(MODELE, {})
        r = apres.get((t["id"], t["turn"]))
        out.append({"id": t["id"], "tour": t["turn"], "latence_s": t["latency_s"],
                    "erreur": t["error"].split("\n")[0][:120],
                    "appels_aboutis_avant": u.get("appels"), "sortie_avant_panne": u.get("sortie"),
                    "trace_gardee": bool(t.get("trace")), "releve_appels_garde": bool(t.get("appels")),
                    "rejeu": None if r is None else {"latence_s": r["latency_s"], "panne": bool(r.get("error"))}})
    return {"premier_passage": out, "n_premier_passage": len(out),
            "n_apres_rejeu": sum(1 for t in apres.values() if t.get("error"))}


def banc(nom: str, p: Path) -> dict:
    tours = [t for t in lire(p) if t.get("trace") and not t["trace"].get("court_circuit") and not t.get("error")]
    appels, lat, premier, par_tour = [], [], [], []
    for t in tours:
        al = appels_alignes(t)
        tr = t["trace"]
        L = tr["latence_s"]["total"]
        lat.append(L)
        appels += al
        if tr.get("appels_modele"):
            premier.append(round(tr["latence_s"].get("filtre", 0) + tr["appels_modele"][0]["secondes"], 2))
        par_tour.append({"L": L, "appels": al, "reecriture": len(tr.get("brouillons", [])) > 1,
                         "relance_vide": bool(tr.get("relance_vide")),
                         "plus_long": max((a["secondes"] for a in tr.get("appels_modele", [])), default=0)})
    lo = loi(appels)
    # Plafond de jetons par appel : un appel au-delà de K s'arrête à K. Borne optimiste : rien d'autre ne change.
    # Borne prudente : l'appel coupé est suivi d'un appel de relance à la durée médiane des appels qui rédigent.
    med_stop = st.median([a["secondes"] for a in appels if a["fin"] == "stop"])
    plafonds = {}
    for K in PLAFONDS_JETONS:
        cap = lo["a"] + lo["b_par_k"] * K / 1000
        opt, pru, touches, tours_touches = [], [], 0, 0
        for pt in par_tour:
            gain = sum(max(0.0, a["secondes"] - cap) for a in pt["appels"] if a["sortie"] > K)
            n = sum(1 for a in pt["appels"] if a["sortie"] > K)
            touches += n
            tours_touches += n > 0
            opt.append(pt["L"] - gain)
            pru.append(pt["L"] - gain + n * med_stop)
        plafonds[str(K)] = {"secondes_au_plafond": round(cap, 1), "appels_touches": touches,
                            "part_appels": round(touches / len(appels), 3), "tours_touches": tours_touches,
                            "p90_optimiste": rang(opt, 0.9), "p90_prudent": rang(pru, 0.9)}
    # Échéance du tour : au-delà de T secondes, réponse de secours. Borne basse de la latence (secours instantané).
    echeances = {str(T): {"tours_touches": sum(1 for x in lat if x > T), "p90_si_secours_instantane": rang(
        [min(x, T) for x in lat], 0.9)} for T in ECHEANCES_S}
    sans_reecriture = []
    for pt in par_tour:
        al = pt["appels"]
        # Appels de la réécriture : ceux après le premier appel qui rédige (fin « stop »), quand il y a réécriture.
        i = next((k for k, a in enumerate(al) if a["fin"] == "stop"), None)
        retire = sum(a["secondes"] for a in al[i + 1:]) if pt["reecriture"] and i is not None else 0
        sans_reecriture.append(pt["L"] - retire)
    return {
        "tours": len(tours), "latence": resume(lat), "appels_par_tour": resume([len(pt["appels"]) for pt in par_tour]),
        "secondes_par_appel": resume([a["secondes"] for a in appels]),
        "sortie_par_appel": resume([a["sortie"] for a in appels]),
        "part_du_plus_long_appel_mediane": round(st.median([pt["plus_long"] / pt["L"] for pt in par_tour]), 2),
        "appels_qui_demandent_des_outils": resume([a["secondes"] for a in appels if a["fin"] == "tool_calls"]),
        "appels_qui_redigent": resume([a["secondes"] for a in appels if a["fin"] == "stop"]),
        "loi_par_appel": lo, "reecritures": sum(pt["reecriture"] for pt in par_tour),
        "relances_vides": sum(pt["relance_vide"] for pt in par_tour),
        "p90_sans_appels_de_reecriture": rang(sans_reecriture, 0.9),
        "premier_signe_visible_s": resume(premier),
        "plafond_de_jetons": plafonds, "echeance_du_tour": echeances,
    }


def v0_contre_v1() -> dict:
    out = {}
    for nom, p3, p4 in (("vertical", BANCS_E3["vertical"], BANCS_E4["vertical"]),
                        ("lot0", BANCS_E3["lot0"], BANCS_E4["lot0"]),
                        ("gatef", BANCS_E3["gatef"], BANCS_E4["gatef_1a"])):
        r = {}
        for v, p in (("v0_etape3", p3), ("v1_etape4", p4)):
            al = [a for t in lire(p) if t.get("trace") and not t.get("error") for a in appels_alignes(t)]
            r[v] = {"appels": len(al), "sortie": sum(a["sortie"] for a in al),
                    "entree_mediane": st.median([a["entree"] for a in al]),
                    "raisonnement_caracteres": sum(a["raisonnement"] for a in al)}
        r["rapport_sortie"] = round(r["v1_etape4"]["sortie"] / r["v0_etape3"]["sortie"], 2)
        r["rapport_raisonnement"] = round(r["v1_etape4"]["raisonnement_caracteres"]
                                          / r["v0_etape3"]["raisonnement_caracteres"], 2)
        out[nom] = r
    return out


def ex_aequo() -> dict:
    """Taille du groupe des candidats au meilleur score, pour chaque appel distinct de trouver_formation des traces
    des étapes 3 et 4 (rejoué sur la base locale). Un groupe de plus de 10 est coupé par la limite de l'outil."""
    try:
        sys.path.insert(0, str(RACINE))
        from src.v2.outils import Outils, TrouverFormation
    except ImportError as e:
        return {"saute": f"import impossible ({e}) : lancer avec .venv/bin/python"}
    o = Outils()
    vus: dict[str, dict] = {}
    for p in list(BANCS_E3.values()) + list(BANCS_E4.values()):
        for t in lire(p):
            for x in (t.get("trace") or {}).get("outils", []):
                a = x.get("arguments")
                if x["nom"] != "trouver_formation" or not x.get("execute") or x.get("erreur") or not isinstance(a, dict):
                    continue
                k = json.dumps(a, sort_keys=True, ensure_ascii=False)
                if k in vus:
                    continue
                try:
                    res = o.trouver_formation(TrouverFormation(**a))
                except Exception:  # noqa: BLE001 - un appel devenu invalide sur la base actuelle est compté à part
                    vus[k] = {"id": t["id"], "invalide": True}
                    continue
                c = res.meta.get("candidats") or []
                if not c:
                    vus[k] = {"id": t["id"], "vide": True}
                    continue
                s1 = c[0]["score"]
                g = sum(1 for z in c if z["score"] == s1) + (res.meta.get("ex_aequo_caches", 0) if c[-1]["score"] == s1
                                                             else 0)
                vus[k] = {"id": t["id"], "arguments": a, "score_du_meilleur": s1, "groupe_au_meilleur_score": g,
                          "nb_candidats": res.meta["nb_candidats"], "ex_aequo_caches": res.meta.get("ex_aequo_caches")}
    pleins = [v for v in vus.values() if "groupe_au_meilleur_score" in v]
    return {"appels_distincts": len(vus), "vides": sum(1 for v in vus.values() if v.get("vide")),
            "invalides": sum(1 for v in vus.values() if v.get("invalide")),
            "groupe_au_meilleur_score_plus_de_10": sorted(
                [v for v in pleins if v["groupe_au_meilleur_score"] > 10],
                key=lambda v: (-v["score_du_meilleur"], v["groupe_au_meilleur_score"])),
            "groupe_au_meilleur_score_10_ou_moins": sum(1 for v in pleins if v["groupe_au_meilleur_score"] <= 10)}


def main() -> None:
    sortie = {"pannes": pannes(), "bancs_etape4": {n: banc(n, p) for n, p in BANCS_E4.items()},
              "v0_contre_v1": v0_contre_v1(), "ex_aequo": ex_aequo()}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit : {SORTIE.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
