"""Chantier vitesse : échéances projetées selon les lots (question de Matteo 13838, point 1). 0 USD.

Simulation tour par tour sur les 165 tours de `phase0.py`, à débit fixé : un appel dure C + jetons de sortie / débit
(régression de `phase0.txt`, §11 : constante de 1 à 4 s, médiane 2,8 s ; R² 0,65 à 0,95). Le filtre et les outils
gardent leur durée mesurée. Un tour dont le temps simulé dépasse 120 s est une échéance.

Leviers simulés (cumulables) :
- L2 : réécriture due aux seuls chiffres sans réflexion : la réécriture ne garde que son texte (sortie - raisonnement) ;
- L3 : outils améliorés (AUDIT-outils.md) : appels « profil seul » retirés (T1, profil par le code) et appels qui ne
  font que relancer un outil après une erreur ou un vide (T3, l'outil résout le nom) ; la lecture d'office des premiers
  résultats est écartée (audit §6.2) ;
- B305 : la réécriture n'est pas lancée s'il reste moins de 30 s (réponse identique, servie plus tôt) ;
- GR : garde des recherches : un appel de recherche qui partirait après T = 50 s est remplacé par une rédaction
  forcée sans outils, de la durée médiane mesurée des rédactions forcées (après le plafond des 6 recherches).

Les tours coupés à l'échéance n'ont pas de jetons relevés pour l'appel coupé (B171) : ses jetons sont estimés à sa durée
× le débit de son jeu (borne basse), et s'il n'y avait pas encore de rédaction, une rédaction de taille médiane est
ajoutée (hypothèse). Ces tours sont comptés à part : « tours complets » (tout mesuré) et « tours coupés » (estimés).
"""
from __future__ import annotations

import os
import sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
sys.path.insert(0, DEPOT)
from commun import med, q, roles, tours_banc  # noqa: E402
from phase0 import CHERCHE, FORMATIONS, JEUX, LECTURES, causes_reecriture, ids_lus  # noqa: E402

C = 2.8
ECHEANCE = 120.0
B305_N = 30.0
GR_T = 50.0
DEBIT_JEU = {"v2p 27/10 banc v2q": 149, "v2p 27/10 éclaireur v2q": 119, "v2r 29/10 capture": 130,
             "v2r 29/10 éclaireur (b)": 151, "v2r 29/10 recette lot chiffres": 137, "v2s 29/10 éclaireur (b) 2": 228}


def retirables(t: dict, lecture=False) -> set[int]:
    """Indices des appels que L3 retire : appel « profil seul » (piste T1 de l'audit des outils : profil enregistré par le
    code), relance du même outil après une erreur ou un vide (piste T3 : l'outil résout le nom). Avec `lecture`, aussi la
    lecture seule devinable (top 3) : écartée par l'audit (§6.2, solde de coût négatif), gardée pour comparaison."""
    out, outils, tete = set(), t["outils"], set()
    rs = roles(t)
    prec_rates: set[str] = set()
    for k, (a, r) in enumerate(zip(t["appels"], rs)):
        idx = a.get("indices")
        if r == "PROFIL":
            out.add(k)
        if idx is None:
            continue
        noms = {outils[i]["nom"] for i in idx}
        if r.startswith("RECHERCHE"):
            lus = [i for x in idx for i in ids_lus(outils[x])]
            if (lecture and noms <= LECTURES | {"mettre_a_jour_profil"} and noms & LECTURES and lus
                    and set(lus) <= tete):
                out.add(k)
            elif prec_rates & noms and noms <= prec_rates | {"mettre_a_jour_profil"}:
                out.add(k)       # l'appel ne fait que relancer ce qui venait d'échouer
        prec_rates = {outils[i]["nom"] for i in idx if outils[i].get("execute", True) and (
            outils[i].get("erreur") or (outils[i]["nom"] in FORMATIONS and not outils[i].get("ids_rendus")))}
        for i in idx:
            if outils[i]["nom"] in CHERCHE:
                tete |= {str(x) for x in (outils[i].get("ids_rendus") or [])[:3]}
    return out


def simuler(t: dict, D: float, ref: dict, L2=False, L3=False, B305=False, GR=False) -> tuple[float, bool]:
    """(temps simulé du tour, estimé ?)."""
    rs = roles(t)
    tr = t["trace"]
    temps = ((tr.get("latence_s") or {}).get("filtre") or 0.0) + sum(o.get("secondes") or 0 for o in t["outils"])
    retire = retirables(t) if L3 else set()
    chiffres_seuls = causes_reecriture(tr) == {"chiffres"}
    coupe_tok = sum(max(0.0, s - C) * DEBIT_JEU[t["jeu"]] for s in t["coupes"])
    a_redige = "REDACTION" in rs
    for k, (a, r) in enumerate(zip(t["appels"], rs)):
        if k in retire:
            continue
        if r == "REDACTION":
            temps += C + a["sortie"] / D
            break
        if GR and r.startswith("RECHERCHE") and temps >= GR_T:
            return temps + C + ref["forcee"] / D, False
        temps += C + a["sortie"] / D
    if not a_redige:
        if GR and temps >= GR_T:
            return temps + C + ref["forcee"] / D, True
        return temps + C + coupe_tok / D + C + ref["libre"] / D, True
    post = [(a, r) for a, r in zip(t["appels"], rs) if r.startswith("REECRITURE")]
    coupe_post = bool(t["coupes"])
    if not post and not coupe_post:
        return temps, False
    if B305 and ECHEANCE - temps < B305_N:
        return temps, coupe_post
    for a, r in post:
        tok = (a["sortie"] - a["raisonnement"]) if (L2 and chiffres_seuls and r == "REECRITURE") else a["sortie"]
        temps += C + tok / D
    if coupe_post:
        tok = ref["texte_reecriture"] if (L2 and chiffres_seuls) else max(coupe_tok, ref["reecriture"])
        temps += C + tok / D
    return temps, coupe_post


def main() -> None:
    tous = []
    for nom, chemin in JEUX.items():
        for tr in tours_banc(chemin):
            tr["jeu"] = nom
            if tr["appels"] is not None:
                tous.append(tr)
    red_libre = [a["sortie"] for t in tous for a, r in zip(t["appels"], roles(t)) if r == "REDACTION" and a["permis"]]
    red_forcee = [a["sortie"] for t in tous for a, r in zip(t["appels"], roles(t)) if r == "REDACTION" and not a["permis"]]
    reec = [a for t in tous for a, r in zip(t["appels"], roles(t)) if r == "REECRITURE"]
    ref = {"libre": med(red_libre), "forcee": med(red_forcee), "reecriture": med([a["sortie"] for a in reec]),
           "texte_reecriture": med([a["sortie"] - a["raisonnement"] for a in reec])}
    sortie = []
    p = sortie.append
    p("# Échéances projetées selon les lots (0 USD, simulation sur les 165 tours)\n")
    p(f"Jetons de sortie médians : rédaction libre {ref['libre']:.0f}, rédaction forcée sans outils {ref['forcee']:.0f} "
      f"({len(red_forcee)} mesurées), réécriture {ref['reecriture']:.0f}, texte seul d'une réécriture "
      f"{ref['texte_reecriture']:.0f}. Constante par appel {C} s.\n")
    scen = [("référence (v2s)", {}), ("B305 seul", {"B305": True}), ("garde recherches seule", {"GR": True}),
            ("B305 + garde recherches", {"B305": True, "GR": True}), ("L2 seul", {"L2": True}), ("L3 seul", {"L3": True}),
            ("L2 + L3", {"L2": True, "L3": True}),
            ("L2 + L3 + B305", {"L2": True, "L3": True, "B305": True}),
            ("L2 + L3 + B305 + garde recherches", {"L2": True, "L3": True, "B305": True, "GR": True})]
    complets = [t for t in tous if not t["echeance"]]
    coupes = [t for t in tous if t["echeance"]]
    p(f"Tours complets {len(complets)} (tout mesuré) ; tours coupés {len(coupes)} (appel coupé et suite estimés).\n")
    for D in (119, 150, 200):
        p(f"## Débit {D} jetons/s\n")
        p(f"{'scénario':38s} {'éch. complets':>14s} {'éch. coupés':>12s} {'total':>6s} {'méd s':>6s} {'p90 s':>6s}")
        for nom, kw in scen:
            res = [(t, *simuler(t, D, ref, **kw)) for t in tous]
            e_c = sum(1 for t, s, _ in res if not t["echeance"] and s > ECHEANCE)
            e_x = sum(1 for t, s, _ in res if t["echeance"] and s > ECHEANCE)
            ts = [min(s, ECHEANCE) for _, s, _ in res]
            p(f"{nom:38s} {e_c:6d} / {len(complets):<5d} {e_x:5d} / {len(coupes):<4d} {e_c + e_x:6d} {med(ts):6.1f} "
              f"{q(ts, .9):6.1f}")
        p("")
    p("Lecture : « éch. complets » = tours qui ont fini à temps dans le banc et qui dépasseraient 120 s au débit dit ; "
      "« éch. coupés » = tours coupés dans le banc qui le resteraient (estimation). Temps plafonnés à 120 s.")
    open(os.path.join(ICI, "projection.txt"), "w").write("\n".join(sortie) + "\n")
    print("\n".join(sortie))


if __name__ == "__main__":
    main()
