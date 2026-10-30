"""Temps normalisé d'un tour : sa durée recalculée à un débit fixé, pour juger un banc sans le hasard du débit du jour.

Chantier vitesse, lot 3 (ordre 2026-10-30-0840 ; docs/vitesse/lot3/PHASE0-et-PLAN.md, sections 5 et 8, sur la branche
`feat/verificateur-chiffres`). Mesure qui fonde l'instrument : sur 165 tours servis par Scaleway, la durée d'un appel au
cerveau suit ses jetons de sortie, durée = constante + sortie / débit, avec une constante de -1,2 à 3,9 s (médiane
2,8 s), un débit de 119 à 228 jetons/s selon le jour et un R² de 0,65 à 0,95 (phase0.txt, §11). Le même code y donne 55
échéances sur 165 à 119 jetons/s et 4 à 200 (projection.txt) : compter les échéances réelles mesure le débit du jour.

Temps normalisé d'un tour = filtre + outils (durées mesurées) + somme, par appel au cerveau, de CONSTANTE + sortie /
DEBIT. Un appel coupé à l'échéance n'a pas de jetons relevés (B171) : ses jetons sont estimés à sa durée × le débit
observé des autres appels du tour (borne basse : l'appel aurait continué), et le tour est marqué « estimé ».
Échéance simulée : temps normalisé au-delà de l'échéance du tour (120 s par défaut). Pour un tour coupé, le temps
normalisé est une borne basse : l'échéance simulée vaut vrai si la borne la dépasse déjà, et « indéterminée » (None)
sinon. Mesure sur le banc de la v2q du 27/10 (v2p, 79 tours) : recalculé au débit du jour (149 jetons/s), un tour coupé
retombe souvent sous 120 s, puisqu'il a été coupé à 120 s : un booléen en comptait 17 sur 26 comme tenus.

Précision mesurée sur les 53 tours complets de ce banc, au débit du jour : écart signé médian au temps réel -0,2 s (pas
de biais), écart absolu médian 10,7 s, p90 26,9 s (bruit d'un tour à l'autre). L'instrument compare des médianes ; il ne
tranche pas un tour isolé près du seuil. **Pour une mesure exacte des échéances, jouer le banc avec une échéance longue
(aucun tour coupé) et appliquer les 120 s en temps normalisé** : plus aucun tour indéterminé.

Usage : `python -m src.eval.multiversion.temps_normalise <fichier.jsonl>... [--debit 150]`.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys

CONSTANTE_S = 2.8      # phase0.txt §11, médiane des 6 jeux
DEBIT = 150.0          # jetons de sortie par seconde ; débit « normal » de l'avenant de la v2q (au moins 110), arrondi
ECHEANCE_S = 120.0
SEUIL_DEBIT_APPEL_S = 3.0   # un appel plus court ne sert pas à estimer le débit du tour (la constante y domine)


def _appels_cerveau(ligne: dict) -> list[dict]:
    return [a for a in ligne.get("appels") or [] if "glm" in (a.get("modele") or "") and a.get("type") == "complete"]


def temps_normalise(ligne: dict, debit: float = DEBIT, constante: float = CONSTANTE_S,
                    echeance_s: float | None = None) -> dict:
    """{"s": temps normalisé, "appels": n, "coupes": n, "estime": bool, "echeance_simulee": bool | None}. L'échéance
    appliquée est `echeance_s`, ou 120 s : celle du produit, pas celle du banc (un banc joué à échéance longue).
    Lève ValueError sur une ligne sans trace : un tour qu'on ne sait pas mesurer ne vaut pas 0 s."""
    trace = ligne.get("trace")
    if not isinstance(trace, dict) or "latence_s" not in trace:
        raise ValueError(f"tour {ligne.get('id')}.{ligne.get('turn')} sans trace mesurable")
    appels = _appels_cerveau(ligne)
    s = (trace["latence_s"].get("filtre") or 0.0) + sum(o.get("secondes") or 0.0 for o in trace.get("outils") or [])
    s += sum(constante + (a.get("sortie") or 0) / debit for a in appels)
    coupes = [c.get("secondes") or 0.0 for c in trace.get("appels_coupes") or []]
    if coupes:
        longs = [a for a in appels if (a.get("secondes") or 0) > SEUIL_DEBIT_APPEL_S]
        observe = (sum(a["sortie"] for a in longs) / sum(a["secondes"] - constante for a in longs)) if longs else debit
        s += sum(constante + max(0.0, c - constante) * observe / debit for c in coupes)
    echeance = ECHEANCE_S if echeance_s is None else echeance_s
    simulee = True if s > echeance else (None if coupes else False)
    return {"s": round(s, 2), "appels": len(appels), "coupes": len(coupes), "estime": bool(coupes),
            "echeance_simulee": simulee}


def resume(lignes: list[dict], debit: float = DEBIT) -> dict:
    """Médiane, p90 (temps plafonnés à l'échéance), échéances simulées. Lève ValueError sur zéro tour mesuré."""
    mesures = [temps_normalise(l, debit) for l in lignes if not (l.get("trace") or {}).get("court_circuit")]
    if not mesures:
        raise ValueError("aucun tour mesuré : un résumé sur zéro tour ne prouve rien")
    ts = sorted(min(m["s"], ECHEANCE_S) for m in mesures)
    return {"tours": len(mesures), "mediane_s": round(statistics.median(ts), 1),
            "p90_s": round(ts[min(len(ts) - 1, int(0.9 * len(ts)))], 1),
            "echeances_simulees": sum(m["echeance_simulee"] is True for m in mesures),
            "indeterminees": sum(m["echeance_simulee"] is None for m in mesures),
            "dont_estimes": sum(m["estime"] for m in mesures), "debit": debit}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--debit", type=float, default=DEBIT)
    a = ap.parse_args(argv)
    for f in a.fichiers:
        lignes = [json.loads(x) for x in open(f, encoding="utf-8") if x.strip()]
        print(f, json.dumps(resume(lignes, a.debit), ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
