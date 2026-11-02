"""Limite du tour servie : l'échéance du moteur et le budget de la route (ordre 2026-11-02-1710, décision de Matteo 14054 et
14056 : « mieux vaut une vraie réponse à 150 s qu'une liste de chiffres à 120 s »).

Pourquoi : éclaireur A du 02/11, bras prod, 3 échéances sur 12, aucune due à une réécriture (coupées pendant l'appel qui
rédige, ou brouillon fini à 119 s) ; recette v2t, 14 échéances sur 143 (brouillon 5, vide 5, fiches 4), servie par Mistral.

Choix par `ORIENTIA_ECHEANCE_S`, lu UNE fois au démarrage (`src/api/v2.py`, `demarrer`), comme `ORIENTIA_VERIFICATEUR` :
c'est le seul endroit qui décide. Sans variable, 120 s : la fusion seule ne change rien. Une valeur invalide ne coupe pas
le service : 120 s servent, et `anomalie` le dit dans `/health`, où le canary rougit.

Chaîne des délais, chaque étage au-dessus du précédent (docs/prod/CONTRAT-interface-v2.md, section 4) :
échéance < route (échéance + `MARGE_ROUTE_S`) < client du site 270 s < `maxDuration` du relais 300 s. Une seule variable
règle les deux premiers étages, pour qu'on ne puisse pas relever l'échéance et oublier la route, qui couperait le tour en
`ORIENTIA_TIMEOUT`. `ECHEANCE_MAX_S` garde la route sous le client du site : mesure du 02/11, le relais tient 280 s et
coupe avant 320 s, le client est à 270 s.
"""
from __future__ import annotations

import math
import os

from src.v2.pipeline import ECHEANCE_S

VARIABLE = "ORIENTIA_ECHEANCE_S"
VARIABLE_ROUTE = "ORIENTIA_V2_STREAM_TIMEOUT_S"
MARGE_ROUTE_S = 30.0        # filtre + marge : 150 s pour 120 s, la valeur d'avant (CONTRAT-interface-v2, section 4)
ECHEANCE_MIN_S = 30.0       # en dessous, le premier appel au cerveau n'aboutit presque jamais (supposé, non mesuré)
ECHEANCE_MAX_S = 230.0      # route à 260 s, sous le client du site (270 s)


def _route(echeance_s: float) -> tuple[float, str | None]:
    """Le budget de la route : la variable si elle reste au-dessus de l'échéance, sinon échéance + marge."""
    brut = os.environ.get(VARIABLE_ROUTE)
    if not brut:
        return echeance_s + MARGE_ROUTE_S, None
    try:
        route = float(brut)
    except ValueError:
        route = math.nan
    if math.isfinite(route) and route > echeance_s:
        return route, None
    return echeance_s + MARGE_ROUTE_S, f"{VARIABLE_ROUTE}={brut!r} n'est pas au-dessus de l'échéance ({echeance_s:g} s)"


def choix() -> dict:
    """L'échéance demandée par la variable, celle qui sert vraiment, et le budget de la route qui en découle."""
    brut = (os.environ.get(VARIABLE) or "").strip()
    echeance, anomalie = ECHEANCE_S, None
    if brut:
        try:
            valeur = float(brut)
        except ValueError:
            valeur = math.nan
        if ECHEANCE_MIN_S <= valeur <= ECHEANCE_MAX_S:
            echeance = valeur
        else:
            anomalie = f"{VARIABLE}={brut!r} invalide ; attendu de {ECHEANCE_MIN_S:g} à {ECHEANCE_MAX_S:g} s"
    route, anomalie_route = _route(echeance)
    return {"demande": brut or None, "echeance_s": echeance, "route_s": route,
            "anomalie": " ; ".join(filter(None, [anomalie, anomalie_route])) or None}


def sante(c: dict) -> dict:
    """Bloc `limite_tour` de `/health` (placé après `verificateur` : l'ordre des clés d'avant est gardé)."""
    return {"echeance_s": c["echeance_s"], "route_s": c["route_s"], "demande": c["demande"], "anomalie": c["anomalie"]}
