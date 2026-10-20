# Banc éclaireur : cerveau servi par Scaleway, par le chemin de prod

Ordre 2026-10-20-1015 (go de Matteo 13095, périmètre 13096), Claudette, 20/10/2026. Code : branche
`feature/cerveau-scaleway`, commit fbc2b381 (copie jetable par `git archive`, base de prod 8f1827b322de). Suite du banc
comparé du matin (`~/projets/_orientai-ref/diagnostic-latence-2026-10-20/RAPPORT-mistral-scaleway.md`).

Dépense : 0,7555 USD au tarif plein (majorant, entrée sans remise de cache), dont 0,6058 EUR chez Scaleway pour le
cerveau. Plafond 2 EUR.

## En une minute

1. **Le vrai chemin de la prod marche avec Scaleway** : `demarrer`, `lancer`, `flux` de `src/api/v2.py`, appels au
   modèle sans flux comme en prod, `ORIENTIA_CERVEAU=scaleway`. 6 tours sur 6 aboutis, chaque appel au cerveau servi
   par Scaleway (18 appels), aucune bascule, aucun secours d'échéance, garanties « chiffres adossés » et « citations »
   vertes sur les 6.
2. **Durée** : médiane 24,8 s (9,2 à 64,8 s). Q5 (PASS ou LAS à Lyon) reste la plus longue, 64,8 s.
3. **La bascule marche de bout en bout** : avec le levier `scaleway_en_panne` (503 simulé avant tout réseau), Q1 a fait
   ses 2 appels chez Mistral en secours, réponse complète, garanties vertes, jetons comptés sous `zai-glm-5-3`.
4. **/health** du service démarré : `cerveau.actif = scaleway`, secours Mistral déclaré, aucune anomalie ; le levier
   posé y apparaît (`sabotage`), ce qui fait rougir le canary.

## Tours

Chemin de prod, `ORIENTIA_CERVEAU=scaleway`, 20/10 de 10h16 à 10h21 heure de Paris (horodatage +0200 des en-têtes des relevés), joués à la suite (pas en
alternance avec Mistral : ce banc vérifie le code, il ne compare pas les fournisseurs). Trace : `tours_scaleway.jsonl`
(trames, ligne de journal du tour, réponse).

| question | durée | appels au cerveau | caractères | coût (USD, tarif plein) |
|---|---|---|---|---|
| Q1 maths après le bac | 9,2 s | 2, Scaleway | 1 212 | 0,0527 |
| Q2 prépa MP ou licence | 16,5 s | 2, Scaleway | 2 574 | 0,0685 |
| Q4 BUT ou licence info | 28,2 s | 3, Scaleway | 3 165 | 0,1217 |
| Q5 PASS ou LAS à Lyon | 64,8 s | 3, Scaleway | 4 134 | 0,1649 |
| Q7 infirmier | 21,4 s | 3, Scaleway | 2 144 | 0,0864 |
| Q8 master info à Bordeaux | 36,1 s | 5, Scaleway | 1 409 | 0,1878 |

Bascule (`tours_bascule.jsonl`) : Q1, 49,2 s, appels `scaleway HTTP 503 -> mistral secours` deux fois, 2 040
caractères, 0,0736 USD.

Pour situer, sans comparer (autres moments, autre mode d'appel, 6 questions) : le matin, Scaleway en flux 27,2 s de
médiane sur 12 tours, Mistral en flux 48,7 s (banc alterné), Mistral en flux 36,2 s (rejeu de 08h34).

## Relecture (un relecteur, une passe)

- Aucune erreur de fait vue. Q5 donne « 710 places et 29 % », juste d'après la base relue ce matin ; Q8 classe le
  MIAGE de Bordeaux en tête avec 2 diplômés sur 3 en emploi contre 63 % pour le master Informatique, cohérent.
- Q1 ne cite pas le CUPGE (le défaut de Mistral du matin ne peut donc pas se reproduire ici) et demande la voie et la
  région de l'élève.
- Q4 écrit « hacker éuse éthique » ; la base porte « hacker/euse (pirate informatique) éthique ». Origine non établie
  (le modèle recopie librement : « hacker éthique » dans 5 réponses du matin, « hacker/euse éthique » dans une). Noté au
  BACKLOG.

## Ce que ce banc n'établit pas

- La justesse en général : 7 réponses lues, pas de juge.
- La vitesse de Scaleway vendredi : une fenêtre de 5 minutes un mardi matin.
- Les limites de débit de Scaleway (requêtes par minute) : non mesurées.
- Le coût réel : majorant, aucune remise de cache comptée (Scaleway n'en publie pas pour glm-5.3, page lue le 20/10).

## Fichiers

| quoi | où |
|---|---|
| Script du banc | `eclaireur.py` (lit MISTRAL_API_KEY et SCALEWAY_API_KEY dans le `.env` donné, sans les afficher) |
| Témoins réels de prod, pour la procédure | `temoins_prod.py`, testé à sec par `tester_a_sec.py` (25 cas sur 25, sans réseau ni clé) |
| Procédure de mise en prod | `docs/prod/PROCEDURE-cerveau-scaleway.md` |
