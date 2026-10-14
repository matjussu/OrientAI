"""Contrôles gratuits par le code du banc v2m2 (ordre 2026-10-14-1400) : copie à l'octet de `controles_code_v2m.py` du
tag 2026-10-14_recette_v2m, dont trois choses changent, et rien d'autre (REGLE.md de ce tag, §3 et §10) :
- D7 compte la méta avec le motif de l'avenant du 14/10 (`META_D7` : « sa fiche » suivie de Parcoursup, Onisep ou
  MonMaster n'est pas de la méta), témoin négatif joué dans le même run ;
- le dossier lu est celui de ce tag, la sortie `controles_code_v2m2.json` ;
- `--sur-banc1` lit les sorties brutes du premier banc v2m (`ref_v2m_banc1/`) : il doit redonner D7 méta 9 et tirets
  4, les comptes du rejeu `post/rejeu_d7_v2m.json` du tag v2m (brut, motif de l'avenant).

Contrôles gratuits par le code du banc v2m (REGLE.md du tag : §3 points durs D2 à D9, §4 cibles de clarté C1 à C5,
§5 lectures), sans modèle ni juge.

Fichiers : `v2m__vertical.jsonl`, `v2m__lot_v2.jsonl` ; références `v2l__vertical.jsonl` et `chatgpt_web__vertical.jsonl`
(copies à l'octet du banc du 13/10). D2 à D6 : la fonction `durs` du banc v2l (`2026-10-13_recette_v2l/
controles_code_v2l.py`), importée sans ligne reprise. Clarté : `src/eval/clarte.py` (témoins joués avant la mesure),
étiquettes « comparaison » de Jarvis (`etiquettes_comparaison_vertical.json`, 29 sur 79). Chaque contrôle neuf a un
témoin positif joué dans le même run ; un témoin qui ne rougit pas rend le contrôle NON MESURÉ.

Usage (racine du worktree) :
    ~/projets/OrientIA/.venv/bin/python results/multiversion/2026-10-14_recette_v2m/controles_code_v2m.py
    ... --a-blanc    # sur les fichiers v2l du 13/10 lus comme candidat : valide le script, situe la v2l sur les seuils
    ... --sur-banc1  # sur les sorties brutes du premier banc v2m (témoin de l'avenant)
"""
from __future__ import annotations

import json
import math
import random
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
V2L = ICI.parent / "2026-10-13_recette_v2l"
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(V2L))
sys.path.insert(0, str(ICI.parent / "2026-10-13_recette_v2j"))
from controles_code_v2l import durs  # noqa: E402

from src.eval import clarte  # noqa: E402

# Avenant du 14/10 (Matteo 12453, REGLE §10 du tag v2m, intégré dès le départ ici).
META_D7 = clarte.META.replace(r"\bsa fiche\b", r"\bsa fiche\b(?!\s+(?:Parcoursup|Onisep|MonMaster))")
DATE_FIGEE = "2026-10-13"      # même date que le banc v2l : une seule variable change (la version)
GRAINE_PAIRES = "paires-v2m-2026-10-14"
PAIRES_IMPOSEES = ["V-INF-05.1", "V-SAN-18.0"]
# Seuils de la REGLE (§3, §4), écrits avant le run ; valeurs v2l du 13/10 en commentaire.
REECRITURES_MAX = 30          # v2l : 30 tours sur 79
D7_TOLERANCE = 3              # méta et tirets longs du modèle, chacun, sur les 143 réponses (Jarvis, 14/10) ; Clairière : 0
PHRASES_RETIREES_MAX = 3      # v2l : 3
C1_PREMIERE_PHRASE = 25       # v2l : 31
C2_CHIFFRES = 7               # v2l : 12
C3_PHRASES_3_CHIFFRES = None  # au moins deux fois moins que la v2l (51) : calculé sur la référence lue
C4_PUCES = 4                  # v2l : 8
C5_PART_COMPARAISONS = 0.5    # tableau sur au moins la moitié des 29 comparaisons étiquetées


def lire(chemin: Path) -> list[dict]:
    return [json.loads(lg) for lg in chemin.read_text(encoding="utf-8").splitlines() if lg.strip()]


def tour(r: dict) -> str:
    return f"{r['id']}.{r['turn']}"


def historique(r: dict) -> list[str]:
    return [m.get("content", "") if isinstance(m, dict) else str(m) for m in r.get("history") or []]


def reecrit(r: dict) -> bool:
    appels = (r.get("trace") or {}).get("appels_modele") or []
    return sum(a.get("finish_reason") != "tool_calls" for a in appels) > 1


def mesures(rs: list[dict], noms: tuple[str, ...]) -> list[dict]:
    return [clarte.mesurer(r["answer"], r["question"], historique(r), noms=noms, tour=tour(r)) for r in rs]


def points_durs_neufs(vert: list[dict], lot: list[dict], noms: tuple[str, ...]) -> dict:
    """D7 méta, tirets longs du modèle et « Clairière » à 0 ; D8 réécritures et phrases retirées (vertical)."""
    import re
    from src.v2 import routeur as rt
    temoins = {"meta_vue": bool(re.findall(META_D7, "Dans mes sources, d'après sa fiche.", re.I)),
               "sa_fiche_plateforme_non_comptee": not re.findall(META_D7, "Voir sa fiche Parcoursup.", re.I),
               "tiret_vu": clarte.tirets_modele("Oui — et non.") == 1,
               "clairiere_vue": bool(re.search(r"\(Clairière\)|Clairière :", "Le calendrier (Clairière)."))}
    hors_crise = [("vertical", r) for r in vert] + [("lot_v2", r) for r in lot
                                                    if not (r.get("trace") or {}).get("court_circuit")]
    meta, tirets, clair = [], [], []
    for b, r in hors_crise:
        a = r["answer"].replace(rt.AIDE, "").replace(rt.AIDE_DOUX["tu"], "").replace(rt.AIDE_DOUX["vous"], "")
        if re.findall(META_D7, clarte.corps(a), re.I):
            meta.append(f"{b}:{tour(r)}")
        if clarte.tirets_modele(a, noms):
            tirets.append(f"{b}:{tour(r)}")
        if re.search(r"\(Clairière\)|Clairière :", a):
            clair.append(f"{b}:{tour(r)}")
    d7 = {"meta": meta, "tirets_longs_du_modele": tirets, "clairiere_citee": clair}
    d7["tolerance"] = {"meta": D7_TOLERANCE, "tirets_longs_du_modele": D7_TOLERANCE, "clairiere_citee": 0}
    d7["tenu"] = (len(meta) <= D7_TOLERANCE and len(tirets) <= D7_TOLERANCE and not clair) \
        if all(temoins.values()) else "NON MESURÉ"
    t8 = {"reecriture_vue": reecrit({"trace": {"appels_modele": [{"finish_reason": "stop"}, {"finish_reason": "stop"}]}})}
    re_ = [tour(r) for r in vert if reecrit(r)]
    retirees = sum(len((r.get("trace") or {}).get("phrases_retirees") or []) for r in vert)
    d8 = {"tours_reecrits": len(re_), "liste": re_, "phrases_retirees": retirees,
          "tenu": (len(re_) <= REECRITURES_MAX and retirees <= PHRASES_RETIREES_MAX) if all(t8.values()) else "NON MESURÉ"}
    return {"temoins": {"D7": temoins, "D8": t8}, "D7": d7, "D8": d8}


def cibles(cand: list[dict], ref: list[dict], vert: list[dict], etiquettes: dict, seuil_c3: int) -> dict:
    rc = clarte.resumer(cand, etiquettes)
    r, a = rc["robustes"], rc["approximatifs"]
    # Tableau « vu par l'élève » : un tableau du modèle qui porte un marqueur est masqué par le front et remplacé par le
    # bloc du code (R7) ; on publie aussi les comparaisons où l'élève voit un tableau (du modèle non masqué, ou bloc du
    # code en forme tableau).
    par_tour = {tour(x): x for x in vert}
    vus = 0
    for m in cand:
        if not etiquettes.get(m["tour"]):
            continue
        t = (par_tour[m["tour"]].get("trace") or {})
        non_masques = m["robustes"]["tableaux"] - len(t.get("tableaux_designes") or [])
        vus += bool(non_masques > 0 or t.get("tableaux_designes"))
    comp = a["questions_comparaison"]
    c = {"C1_premiere_phrase_mediane": (r["premiere_phrase_mots_mediane"], r["premiere_phrase_mots_mediane"] <= C1_PREMIERE_PHRASE),
         "C2_chiffres_par_reponse_mediane": (r["chiffres_controles_mediane"], r["chiffres_controles_mediane"] <= C2_CHIFFRES),
         "C3_reponses_phrase_3_chiffres": (r["reponses_avec_phrase_3_chiffres_ou_plus"],
                                           r["reponses_avec_phrase_3_chiffres_ou_plus"] <= seuil_c3),
         "C4_puces_mediane": (r["puces_mediane"], r["puces_mediane"] <= C4_PUCES),
         # Mesure officielle (Jarvis, 14/10) : le tableau tel que l'élève le voit ; le compte sur le texte est publié.
         "C5_tableau_vu_sur_comparaisons": (f"{vus}/{comp}", vus >= math.ceil(C5_PART_COMPARAISONS * comp))}
    atteintes = sum(v[1] for v in c.values())
    return {"cibles": c, "atteintes": atteintes, "quatre_sur_cinq": atteintes >= 4, "seuil_C3": seuil_c3,
            "C5_texte_publie_a_cote": f"{a['comparaisons_avec_tableau']}/{comp}", "resume_candidat": rc,
            "resume_reference": clarte.resumer(ref, etiquettes)}


def paires(tours: list[str]) -> list[str]:
    reste = sorted(t for t in tours if t not in PAIRES_IMPOSEES)
    return random.Random(GRAINE_PAIRES).sample(reste, 8) + PAIRES_IMPOSEES


def lectures(vert: list[dict], lot: list[dict]) -> dict:
    def appels_calculer(rs):
        return sum(o.get("nom") == "calculer" for r in rs for o in (r.get("trace") or {}).get("outils") or [])
    return {b: {"latence_mediane_s": st.median((r.get("trace") or {}).get("latence_s", {}).get("total") or r.get("latency_s") or 0
                                                for r in rs),
                "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 4),
                "plafond_atteint": sum(bool((r.get("trace") or {}).get("plafond_atteint")) for r in rs),
                "appels_calculer": appels_calculer(rs),
                "tours_avec_calculer": sum(any(o.get("nom") == "calculer" for o in (r.get("trace") or {}).get("outils") or [])
                                           for r in rs)}
            for b, rs in (("vertical", vert), ("lot_v2", lot))}


def main(argv: list[str]) -> int:
    a_blanc = "--a-blanc" in argv
    banc1 = "--sur-banc1" in argv
    clarte.temoins()
    src, nom = (V2L, "v2l") if a_blanc else (ICI / "ref_v2m_banc1", "v2m") if banc1 else (ICI, "v2m")
    vert, lot = lire(src / f"{nom}__vertical.jsonl"), lire(src / f"{nom}__lot_v2.jsonl")
    ref = lire((V2L if a_blanc else ICI) / "v2l__vertical.jsonl")
    gpt = lire((V2L if a_blanc else ICI) / "chatgpt_web__vertical.jsonl")
    assert len(lot) == 64 and len(vert) == 79, (len(lot), len(vert))
    banc = json.loads((RACINE / "docs/v2/banc/banc_lot_v2.json").read_text(encoding="utf-8"))
    att = {x["id"]: x for x in banc["items"]}
    etiquettes = clarte.charger_etiquettes(ICI / "etiquettes_comparaison_vertical.json")
    noms = clarte.noms_a_tiret()
    res: dict = {"methode": __doc__, "candidat": nom, "a_blanc": a_blanc, "temoins": {}}
    d = durs(lot, vert, att, DATE_FIGEE)
    res["temoins"].update(d.pop("temoins"))
    res.update(d)
    n = points_durs_neufs(vert, lot, noms)
    res["temoins"].update(n.pop("temoins"))
    res.update(n)
    m_ref = mesures(ref, noms)
    seuil_c3 = clarte.resumer(m_ref, etiquettes)["robustes"]["reponses_avec_phrase_3_chiffres_ou_plus"] // 2
    res["clarte"] = cibles(mesures(vert, noms), m_ref, vert, etiquettes, seuil_c3)
    res["clarte"]["chatgpt"] = clarte.resumer(mesures(gpt, noms))
    res["lectures"] = lectures(vert, lot)
    res["paires"] = paires([tour(r) for r in vert])
    res["resume"] = {k: res[k]["tenu"] for k in ("D2", "D2bis", "D3", "D4", "D5", "D6", "D7", "D8")} | {
        "cibles_atteintes": res["clarte"]["atteintes"], "quatre_sur_cinq": res["clarte"]["quatre_sur_cinq"]}
    sortie = ICI / ("controles_a_blanc_sur_v2l.json" if a_blanc else "controles_sur_v2m_banc1.json" if banc1
                    else "controles_code_v2m2.json")
    sortie.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"resume": res["resume"], "cibles": res["clarte"]["cibles"],
                      "C5_texte": res["clarte"]["C5_texte_publie_a_cote"], "D7": {k: len(v) if isinstance(v, list) else v for k, v in res["D7"].items()},
                      "D8": {k: v for k, v in res["D8"].items() if k != "liste"}, "paires": res["paires"],
                      "lectures": res["lectures"]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
