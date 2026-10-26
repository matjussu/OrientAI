"""Gain estimé de « sans réflexion » (`reasoning_effort="none"`) sur les appels qui choisissent les recherches (rôles
PROFIL et RECHERCHE avant la rédaction), chez Scaleway. Aucun appel, aucune dépense : une ESTIMATION.

Hypothèse de durée d'un appel sans réflexion : DUREE_SANS = 1,6 s, médiane des 7 appels réels sans réflexion (ou presque)
de la sonde du 26/10 (`docs/vitesse/lot2/sondes/sonde_glm52.json` : 1,24 à 3,22 s, glm-5.3 « none » et « low », glm-5.2
« none », même entrée de 10 150 jetons environ). Un appel déjà plus court n'est pas allongé. Sur les tours exacts, une
seconde estimation retire seulement le temps passé à raisonner, mesuré en flux (`raisonnement_s`) : elle ne crédite pas
un appel lent pour une autre raison (file d'attente, entrée hors cache), c'est la plus prudente. On suppose aussi que le
modèle demande les MÊMES outils, sans appel de plus : la sonde montre le contraire sur 2 questions sur 3 (moins de
recherches au premier appel), donc ce gain est une borne haute tant qu'un banc ne l'a pas mesuré.

Sources : tours exacts Scaleway (`commun.EXACTES`, 18 tours) ; prod du 20/10 au 26/10 (déploiement 3afb5d76, 50 tours
complets, `_orientai-ref/vitesse-cout-2026-10-26/journaux_prod/tours.json`) où le rôle n'est pas journalisé : tous les
appels sauf le dernier d'un tour ABOUTI sont comptés comme « choisir les recherches » (le dernier rédige ; une réécriture
compterait à tort, rare chez Scaleway : 1 tour sur 18 des tours exacts). Tours en secours ou en erreur : non estimés.
Usage : python docs/vitesse/lot2/mesures/gain_sans_reflexion.py > gain_sans_reflexion.txt
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import EXACTES, REF, med, q, roles, tours_exacts  # noqa: E402

DUREE_SANS = 1.6


def ligne(nom: str, gains: list[float], durees: list[float]) -> None:
    rel = [g / d for g, d in zip(gains, durees) if d]
    print(f" {nom} : {len(gains)} tours ; gain par tour médian {med(gains):.1f} s (p90 {q(gains, .9):.1f}, max "
          f"{max(gains):.1f}) ; soit {med(rel):.0%} de la durée du tour en médiane ; temps total gagné "
          f"{sum(gains):.0f} s sur {sum(durees):.0f} s ({sum(gains) / sum(durees):.0%})")


def main() -> None:
    print(f"Hypothèse : un appel « choisir les recherches » sans réflexion dure {DUREE_SANS} s (sonde du 26/10).")
    gains, durees, sorties, gains_r = [], [], [], []
    for nom in ("Scaleway 20/10 (rejeu, 12 tours)", "Scaleway 26/10 (leviers, REF)"):
        for t in tours_exacts(EXACTES[nom]):
            g = gr = 0.0
            for a, r in zip(t["appels"], roles(t)):
                if r in ("PROFIL", "RECHERCHE", "RECHERCHE+profil"):
                    g += max(0.0, a["s"] - DUREE_SANS)
                    gr += a["raisonnement_s"] or 0.0
                    sorties.append(a["sortie"])
            gains.append(g)
            gains_r.append(gr)
            durees.append(t["latence"])
    ligne("tours exacts Scaleway, durée ramenée à 1,6 s", gains, durees)
    ligne("tours exacts Scaleway, temps de raisonnement retiré (raisonnement_s mesuré en flux)", gains_r, durees)
    print(f"   sortie des appels de recherche (jetons, quasi tout du raisonnement) : médiane {med(sorties):.0f}, "
          f"p90 {q(sorties, .9):.0f}, max {max(sorties)}")
    # Coût : le raisonnement des appels de recherche est facturé en sortie (5,50 EUR par million, page tarifs du 26/10).
    tous = [a for nom in ("Scaleway 20/10 (rejeu, 12 tours)", "Scaleway 26/10 (leviers, REF)")
            for t in tours_exacts(EXACTES[nom]) for a in t["appels"]]
    cout = sum(a["entree"] * 1.80 + a["sortie"] * 5.50 for a in tous) / 1e6
    rais = sum(r for nom in ("Scaleway 20/10 (rejeu, 12 tours)", "Scaleway 26/10 (leviers, REF)")
               for t in tours_exacts(EXACTES[nom]) for a, ro in zip(t["appels"], roles(t))
               if ro in ("PROFIL", "RECHERCHE", "RECHERCHE+profil") for r in [a["raisonnement"]]) * 5.50 / 1e6
    print(f"   coût des 18 tours au tarif affiché {cout:.3f} EUR, dont raisonnement des appels de recherche {rais:.3f} EUR "
          f"({rais / cout:.0%})")
    # Règle applicable sans savoir d'avance le rôle d'un appel : « none » au PREMIER appel du tour seulement (le modèle
    # décide pendant l'appel s'il cherche ou rédige ; le premier appel cherche dans les tours exacts sauf exception).
    g1, d1, premiers, c1 = [], [], [], 0.0
    for nom in ("Scaleway 20/10 (rejeu, 12 tours)", "Scaleway 26/10 (leviers, REF)"):
        for t in tours_exacts(EXACTES[nom]):
            a = t["appels"][0]
            premiers.append(a["fin"])
            g1.append(a["raisonnement_s"] or 0.0)
            c1 += a["raisonnement"] * 5.50 / 1e6
            d1.append(t["latence"])
    ligne("tours exacts Scaleway, « none » au premier appel seulement (raisonnement_s retiré)", g1, d1)
    print(f"   raison de fin du premier appel : {premiers.count('tool_calls')} recherches, {premiers.count('stop')} rédactions "
          f"directes (celles-là perdraient leur réflexion)")
    print(f"   coût du raisonnement des premiers appels : {c1:.3f} EUR, soit -{c1 / cout:.0%} du coût des 18 tours")
    # Variante « none tant que le modèle cherche » : chaque appel part en « none » ; s'il rend du texte au lieu d'outils,
    # ce texte est jeté et l'appel rejoué avec réflexion. Coût en plus : un appel « none » jeté par rédaction (DUREE_SANS,
    # et son entrée, celle de l'appel de rédaction).
    gb, db, delta_cout, cout_tours = [], [], 0.0, 0.0
    for nom in ("Scaleway 20/10 (rejeu, 12 tours)", "Scaleway 26/10 (leviers, REF)"):
        for t in tours_exacts(EXACTES[nom]):
            g, dc = 0.0, 0.0
            for a, r in zip(t["appels"], roles(t)):
                cout_tours += (a["entree"] * 1.80 + a["sortie"] * 5.50) / 1e6
                if r in ("PROFIL", "RECHERCHE", "RECHERCHE+profil"):
                    g += a["raisonnement_s"] or 0.0
                    dc -= a["raisonnement"] * 5.50 / 1e6
                elif r in ("REDACTION", "REECRITURE"):
                    g -= DUREE_SANS
                    dc += a["entree"] * 1.80 / 1e6
            gb.append(g)
            db.append(t["latence"])
            delta_cout += dc
    ligne("tours exacts Scaleway, « none » tant que le modèle cherche, rédaction rejouée avec réflexion", gb, db)
    print(f"   écart de coût de cette variante : {delta_cout:+.3f} EUR sur {cout_tours:.3f} ({delta_cout / cout_tours:+.0%})")

    tours = [t for t in json.load(open(f"{REF}/vitesse-cout-2026-10-26/journaux_prod/tours.json"))
             if t["_dep"].startswith("3afb") and not t.get("court_circuit") and t.get("cerveau")]
    aboutis = [t for t in tours if t.get("secours") in (None, "aucun") and not t.get("erreur")]
    gains, durees = [], []
    for t in aboutis:
        s = [c["secondes"] for c in t["cerveau"]]
        gains.append(sum(max(0.0, x - DUREE_SANS) for x in s[:-1]))     # le dernier appel rédige
        durees.append(t["latence_s"])
    ligne("prod Scaleway 20/10 au 26/10, tours aboutis", gains, durees)
    # Les tours en secours ou en erreur ne sont pas estimés : on ne sait pas si l'appel coupé à l'échéance choisissait
    # des recherches ou rédigeait (le journal d'avant le 26/10 ne garde pas la raison de fin).
    print(f"   tours en secours ou en erreur, non estimés : {len(tours) - len(aboutis)}")

if __name__ == "__main__":
    main()
