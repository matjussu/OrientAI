# Re-jeu de QA après le correctif des effectifs (04/10/2026, Claudette)

Critère écrit et commité avant (CONTRAT-F2, section 11, commit 0c0a36ed). Calcul : `decider.py` -> `decision.json`.
Instance locale v2g (`src_v2_sha` 5433d6b5a824, base a49826ee3c9f), arrêtée par son PID après le passage.
0,1352 USD (arrêt 0,22, plafond 0,25), aucun arrêt.

**Verdict selon le critère : ROUGE, 2 passes vertes sur 3. Stop, pas de F4, retour à Jarvis.**

| passe | (a) taux | (b) portée | (c) 2024 | (d) garanties | (e) aucun « dont » |
|---|---|---|---|---|---|
| 1 | oui | oui | oui | oui | oui |
| 2 | oui | oui | oui | oui | oui |
| 3 | oui | **non** | oui | oui | oui |

## La passe 3

Le modèle écrit « (promotion 2024, toutes spécialités du master Actuariat confondues) ». La portée y est en substance,
mais le critère (b) exigeait la chaîne « toutes specialites confondues » d'un seul tenant, et « du master Actuariat »
s'est glissé au milieu. Le décideur a lu le critère tel qu'il était écrit : c'est l'écriture du critère qui est plus
étroite que la décision de Matteo (« toutes spécialités confondues + mention + établissement »). Juger que cette forme
vaut la portée est une décision, pas une relecture : elle revient à Jarvis et à Matteo.

## Le correctif des effectifs tient, 3 sur 3

Les trois réponses disent « 36 diplômés sortis des études ; 11 autres diplômés ont poursuivi leurs études et ne
comptent pas dans ce taux », sans « dont ». Avant le correctif : « dont 11 qui poursuivent » 3 fois sur 3
(`2026-10-04-reserve/`). La passe 3 ajoute « chaque diplômé pèse environ 3 points dans le taux » (1 sur 36 = 2,78 ;
chiffre calculé, pas lu, juste à l'arrondi près ; la garantie des chiffres adossés est restée verte).

## Lecture humaine de Jarvis (04/10 à 20h26), tracée comme telle

« (promotion 2024, toutes spécialités du master Actuariat confondues) » porte la portée en substance, au sens exact de
la décision de Matteo (toutes spécialités confondues, la mention, et l'établissement nommé dans la même réponse).
**Le vert de la passe 3 vient de cette lecture, pas du décideur**, qui reste tel quel et rend toujours 2 sur 3.
Verdict retenu : 3 sur 3, go F4 (délégation nommée de Matteo, 11375).
