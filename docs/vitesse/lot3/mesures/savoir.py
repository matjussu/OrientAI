"""Savoir hors données : sujets réels relevés dans les raisonnements (question de Matteo 13838, point 3). 0 USD.

Source : l'échantillon étiqueté de la capture du 29/10 (`results/multiversion/2026-10-29_capture_reflexion/`,
`echantillon.json`, `etiquettes.json`, 450 tirages pondérés par la longueur). Les 71 tirages étiquetés « P » (savoir hors
des données et prudence) portent sur 59 paragraphes distincts, classés ici à la main par SUJET, sur leurs 330 premiers
caractères (Claudette 2, 30/10). Un tirage vaut 1/150 des secondes de raisonnement de son type d'appel (méthode du
rapport de la capture, section 2). Pour chaque sujet : est-il déjà dans la base de connaissance (`data/procedures/
sections.jsonl`), et le paragraphe tombe-t-il avant tout appel à `chercher_connaissance` dans son tour.

Sortie : `savoir.txt`.
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
CAP = os.path.join(DEPOT, "results/multiversion/2026-10-29_capture_reflexion")
sys.path.insert(0, CAP)
import lire_capture as lc  # noqa: E402

SUJETS = {
    "A": "réforme des études de santé de 2027 (PASS, LAS, MMOPK, qui est concerné)",
    "B": "accès en kiné et aux formations paramédicales (concours, Parcoursup)",
    "C": "sens d'un indicateur (définition InserSup, alternance d'un master, part des bacs pro, libellé PASS)",
    "D": "complétude et portée des résultats (liste complète ? « en France » ou « dans mes sources » ?)",
    "E": "frais et aides (IFSI, CVEC, public ou privé, bourses régionales)",
    "F": "prudence de jugement sans donnée (verdict sur une moyenne, « atout », « les plus demandés »)",
    "G": "contenu et nature d'un diplôme ou d'un parcours (BUT, double licence, parcours DEFI, prépa, voies vers un métier)",
    "H": "poursuites d'études et passerelles (BUT vers master, licence pro, prépa vers écoles, après un BTS)",
    "I": "règles et calendriers de procédure (vœux Parcoursup, réorientation, MonMaster 2027, critères d'un jury)",
    "J": "spécialités attendues",
    "K": "distances entre villes",
    "L": "identité d'un établissement (fusion, nom officiel)",
    "M": "durée d'un diplôme",
}
# Une lettre par paragraphe distinct, dans l'ordre de `paragraphes()` (classement du 30/10, lu sur 330 caractères).
CLASSEMENT = ("AAHGGBAGABABJHEEGBKAI"      # 0 à 20 : appels de recherche
              "GCIDJICFALCFGAMHDKCCCID"    # 21 à 43 : rédactions
              "ECFDCFEFFFCEHEH")           # 44 à 58 : réécritures
assert len(CLASSEMENT) == 59


def paragraphes():
    ap = lc.appels()
    ech = json.load(open(os.path.join(CAP, "echantillon.json")))
    et = json.load(open(os.path.join(CAP, "etiquettes.json")))
    vus: dict[tuple, list] = {}
    for typ, v in ech.items():
        lab = et[typ].split()
        for n, (k, j) in enumerate(v):
            if lab[n] == "P":
                vus.setdefault((k, j), [typ, 0])[1] += 1
    return ap, [(k, j, typ, c) for (k, j), (typ, c) in vus.items()]


def main() -> None:
    ap, par = paragraphes()
    assert len(par) == len(CLASSEMENT), (len(par), len(CLASSEMENT))
    sec_type = defaultdict(float)
    for a in ap:
        sec_type[a["type"]] += a["secondes_raisonnement"]
    tours = {f"{x['id']}.{x['turn']}": x for x in map(json.loads, open(os.path.join(CAP, "v2r__vertical.jsonl")))}
    agg = defaultdict(lambda: {"tirages": 0, "s": 0.0, "premier_appel": 0, "domaines": defaultdict(int)})
    for (k, j, typ, c), lettre in zip(par, CLASSEMENT):
        g = agg[lettre]
        a = ap[k]
        g["tirages"] += c
        g["s"] += c * sec_type[typ] / 150
        g["domaines"][a["domaine"]] += c
        g["premier_appel"] += c if a["rang"] == 0 else 0     # avant tout résultat d'outil du tour
    total_s = sum(g["s"] for g in agg.values())
    lat = sum(x["latency_s"] for x in tours.values())
    out = ["# Savoir hors données : sujets relevés dans les raisonnements (capture du 29/10, 19 tours)\n",
           f"71 tirages « P » sur 450, 59 paragraphes distincts ; {total_s:.0f} s de raisonnement estimées, sur "
           f"{sum(sec_type.values()):.0f} s de raisonnement et {lat:.0f} s de durée des 19 tours.\n",
           f"{'sujet':4s} {'tirages':>7s} {'secondes':>8s} {'part P':>7s} {'au 1er appel':>12s}  domaines  libellé"]
    for lettre, g in sorted(agg.items(), key=lambda x: -x[1]["s"]):
        dom = " ".join(f"{d}:{n}" for d, n in sorted(g["domaines"].items()))
        out.append(f"{lettre:4s} {g['tirages']:7d} {g['s']:8.1f} {g['s'] / total_s:7.0%} {g['premier_appel']:12d}  "
                   f"{dom:18s} {SUJETS[lettre]}")
    out.append("\n« au 1er appel » : tirages tombés dans le 1er appel du tour, avant tout résultat d'outil.")
    open(os.path.join(ICI, "savoir.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
