# Éclaireur L3 : arrêt du 30/10 vers 16h20 (Claudette 2)

Go 13880, joué de 14h56 à 16h20 Paris. Arrêt par la garde L3 (`lire_eclaireur.py garde`, rc 6 de `jouer.sh`) sur
V-MAT-14.1 de la v2t : le 1er appel au cerveau a été coupé à 120 s (`ReadTimeout: échéance de 120 s dépassée, le flux
écrit encore`), trace sans appel. 10 conversations jouées sur 12 (V-INF-17 et V-INF-18 non jouées), 19 tours par bras.
Dépense : 4,11 USD au registre (`budget.json`), plafond 9,00.

## Cause (lue dans le code)

L'échéance longue du banc (`ORIENTIA_BANC_ECHEANCE_S=600`, `versions/v2j.py`) n'allonge que le délai du TOUR. Chaque
APPEL au cerveau reste plafonné à 120 s : `src/v2/pipeline.py:465`, `timeout_ms = min(reste, TIMEOUT_MS)` avec
`TIMEOUT_MS = 120_000`, à l'identique en v2t et en v2u. Au débit bas de Scaleway de l'après-midi, des appels isolés
dépassent 120 s.

## Ampleur (mesurée sur les traces, champ `trace.echeance`)

- L3 : 11 tours réellement coupés sur 38. v2t (7) : V-SAN-10.0, V-INF-12.0, V-INF-04.0, V-INF-04.1, V-SAN-20.1,
  V-INF-14.0, V-MAT-14.1. v2u (4) : V-INF-08.0, V-INF-04.1, V-SAN-20.1, V-INF-14.0.
- Éclaireur L2 (même jour, 13h17 à 14h05) : 0 tour coupé sur 30, appel le plus long 78 s ; son résultat n'est pas touché.

## Faute de garde

La règle supposait « aucun tour coupé », mais aucune garde ne vérifiait l'absence d'échéance réelle : le contrôle commun
(`artefacts.manques_lanceur`) et la garde L2 (f193ad65) exemptent un tour à l'échéance, et la garde L3 ne regarde que
l'appariement. Les 10 premiers tours coupés gardaient un appel antérieur apparié et sont passés sans arrêt.

## Lecture

Aucune. K4 (un tour coupé coûte moins, 7 coupés contre 4), K1 et K2 (V-SAN-10.0 coupé en A, V-SAN-20.1 sur les deux) et
K5 (V-INF-04.1 coupé sur les deux) seraient faussés. Suite : arbitrage de Jarvis (levier de banc sur le plafond par appel,
gardes d'échéance réelle, rejeu).
