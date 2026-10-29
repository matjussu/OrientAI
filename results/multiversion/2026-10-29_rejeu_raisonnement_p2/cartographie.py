"""Cartographie de la réflexion du cerveau (demande de Matteo 13790, relayée par Jarvis) : par type d'appel, ce qui
occupe le raisonnement, en part du texte et en secondes. 0 USD, sur les 22 appels capturés au rejeu du 29/10.

Méthode (heuristique, à lire comme telle) :
- type d'appel :
  - « recherche » : fin `tool_calls`, ou appel coupé dont le texte prépare un appel d'outil ;
  - « rédaction » : fin `stop`, ou appel coupé après la dernière recherche sans préparer d'outil ;
  - le filtre (mistral-small) ne raisonne pas et n'est pas capturé ; aucune réécriture n'a eu lieu sur ces 6 tours ;
- catégorie : chaque paragraphe (bloc séparé par une ligne vide) va dans la catégorie dont les motifs y apparaissent
  le plus souvent (à égalité, l'ordre de `CATEGORIES`) ; un paragraphe écrit surtout en français est un brouillon de la réponse (le raisonnement est
  en anglais) ;
- secondes de raisonnement d'un appel : durée de l'appel fois raisonnement sur sortie (jetons) pour un appel abouti, la
  durée entière pour un appel coupé ; réparties entre catégories au prorata des caractères (vitesse supposée uniforme).
Sorties : `cartographie.json`.
Usage : python3 results/multiversion/2026-10-29_rejeu_raisonnement_p2/cartographie.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
BRAS = {"A": "v2r", "B": "v2r9"}
CATEGORIES = [
    ("arrondis", r"\bround|arrondi|\b\d sur \d+\b|\bwithin 2|off by \d|fraction|oral form"),
    ("jetons_libelles", r"\bjetons?\b|\blibellés?\b|\blabels?\b|\[\[[^\]]*#|\bformat\b|calcul de Clairière|\bplaceholder"),
    ("choix_outil", r"chercher_formations|lire_fiche|trouver_formation|\bmetiers\b|\bsuites\b|chercher_connaissance|"
                    r"(should|need to|let me|I'?ll|I will|could) (also )?(search|call|read|look up|check)|another search|"
                    r"more fiches|which fiches|read (the|its|their) fiches?|ids?=\["),
    ("relecture_regles", r"the (rules?|instructions?|prompt) (says?|is|are)|rules? says?|per my instructions|I'?m (not )?"
                         r"allowed|instructions? says?|la consigne|\"(Avant de|Tu ne|Ne |Dis |Nomme |Quand tu)"),
    ("prudence_source", r"\bsource|from memory|\baffirm|\bclaim|\bassert|speculat|careful|\brisk|interpretation|"
                        r"do I know|I can'?t say|verdict|not sure|uncertain|safely"),
    ("lecture_resultats", r"\d+ ?%|\bplaces\b|candidats|psup:|mm:|taux d'accès|results? (show|give)|the search (found|"
                          r"returned|gives?)"),
    ("comprehension", r"\bstudent\b|\buser\b|élève|\basks?\b|profil|terminale|\bwants?\b"),
    ("portee_completude", r"complete|brief|keep it|worth|needed|focus|élargir|over-engineer|should I (mention|include)"),
]
FR = re.compile(r"\b(le|la|les|des|du|un|une|tu|ton|ta|tes|est|sont|avec|pour|dans|sur|qui|que)\b", re.I)
EN = re.compile(r"\b(the|and|is|are|with|for|in|on|that|this|I|it|should|would|let)\b", re.I)


def categorie(p: str) -> str:
    if len(FR.findall(p)) >= 6 and len(FR.findall(p)) > 2 * len(EN.findall(p)):
        return "brouillon"
    # La catégorie qui a le plus de motifs dans le paragraphe ; à égalité, l'ordre de `CATEGORIES`.
    n = [(len(re.findall(m, p, re.I)), -i, k) for i, (k, m) in enumerate(CATEGORIES)]
    best = max(n)
    return best[2] if best[0] else "autre"


def type_appel(a: dict, texte: str, dernier: bool) -> str:
    if a.get("fin") == "tool_calls":
        return "recherche"
    if a.get("fin") == "stop":
        return "redaction"
    prepare = re.search(r"(?i)(let me|I'?ll|I will|I need to|I should) (call|search)\b", texte[-1500:])
    return "recherche" if prepare else "redaction"


def main() -> int:
    appels = []
    for b, v in BRAS.items():
        for x in map(json.loads, (ICI / f"{v}__vertical.jsonl").open(encoding="utf-8")):
            k = f"{x['id']}.{x['turn']}"
            ac = x["appels_cerveau"]
            for i, a in enumerate(ac):
                t = (ICI / "raisonnements" / f"{k}_{b}_{i}.txt").read_text(encoding="utf-8")
                s_r = a["secondes"] if a.get("echec") else a["secondes"] * (a["raisonnement"] or 0) / max(a["sortie"] or 1, 1)
                par = [p for p in re.split(r"\n\s*\n", t) if p.strip()] or [t]
                car: dict[str, int] = {}
                for p in par:
                    c = categorie(p)
                    car[c] = car.get(c, 0) + len(p)
                tot = sum(car.values()) or 1
                appels.append({"tour": k, "bras": b, "rang": i, "type": type_appel(a, t, i == len(ac) - 1),
                               "coupe": bool(a.get("echec")), "secondes": a["secondes"],
                               "secondes_raisonnement": round(s_r, 1), "caracteres": len(t),
                               "secondes_par_categorie": {c: round(s_r * n / tot, 1) for c, n in car.items()}})
    synthese = {}
    for typ in ("recherche", "redaction"):
        for b in (*BRAS, "tous"):
            sel = [a for a in appels if a["type"] == typ and (b == "tous" or a["bras"] == b)]
            sec: dict[str, float] = {}
            for a in sel:
                for c, s in a["secondes_par_categorie"].items():
                    sec[c] = sec.get(c, 0) + s
            tot = sum(sec.values()) or 1
            synthese[f"{typ}/{b}"] = {"appels": len(sel), "secondes_raisonnement": round(tot, 1),
                                      "par_categorie": {c: {"s": round(s, 1), "part": round(s / tot, 3)}
                                                        for c, s in sorted(sec.items(), key=lambda z: -z[1])}}
    (ICI / "cartographie.json").write_text(json.dumps({"appels": appels, "synthese": synthese}, ensure_ascii=False,
                                                      indent=1), encoding="utf-8")
    for k, s in synthese.items():
        print(f"{k:16} {s['appels']:2} appels, {s['secondes_raisonnement']:6.1f} s :",
              ", ".join(f"{c} {v['s']} s ({v['part']:.0%})" for c, v in s["par_categorie"].items()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
