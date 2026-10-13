# Banc de recette v2i (12-13/10/2026) : rapport

Ordre 2026-10-12-1748 (Jarvis), go de Matteo 12174. Règle de décision figée avant le premier appel payant : `REGLE.md`
(commit 0446dfd5). Déroulé, incidents et témoins : `JOURNAL.md`. Chiffres rejouables, sans appel d'API :
`.venv/bin/python -I results/multiversion/2026-10-12_recette_v2i/rapport_recette.py` -> `rapport_recette.json`, depuis
`judge_v2/verdicts.jsonl` et `classement_p2.json`.

## Verdict : gelable

| | Mesure (lecture S, v2i) | Seuil (REGLE.md, section 3) | 26/09 (lot C) |
|---|---|---|---|
| **G1** erreurs de fait, 59 tours hors recouvrement, lecture prudente | **1/59** (IC95 0,3 à 9,0 %) | au plus 5/59 | 5/59 |
| **G2** note moyenne, 79 tours | **4,21** | au moins 3,93 | 3,93 |
| **P1** lot C rejugé dans la même passe | 4/59, note 3,98 : écart 1 échec et 0,05 | dérive si plus de 2 échecs ou 0,20 | |

G1 et G2 tenus, pas de dérive du juge : « gelable » au sens de la règle. G1 est identique avec ou sans les cartes
périmées de P2 (aucune). Recompte indépendant du script, depuis les verdicts bruts : v2i 79 verdicts, 1 erreur de fait,
note 4,206.

## Passe

- Génération : 79 tours sur 79, 0 erreur technique, 4,18228 USD facturés (plafond 6,00 ; `budget.json`), code 51ef72a3.
- Juge : Opus 5.5 effort low, une passe, 271 tâches (v2i 79, v2iA 79, v2c 79, chatgpt_web 34), 46 lots de 6, graine
  `recette-v2i-2026-10-12`. Coupé le 12/10 à 16:58Z par la limite d'usage (P6) après 222 verdicts ; repris le 13/10 de
  05:45Z à 05:47Z sur les seuls lots 038 à 046 (`judge_v2/reprise.sh`, `judge_v2/reprise.log`), aucun lot rejugé. Les
  lots 034 à 037, sortis en 429 sur leur dernier tour, sont comptés : raison dans `JOURNAL.md`. 271 verdicts valides sur
  271, 0 illisible. Fichiers gelés identiques avant et après le juge (`GEL_JUGE.json`).
- Coût du juge : abonnement, aucune clé API dans l'environnement (garde de `juge_stdin.sh`). Le coût notionnel affiché
  par les 46 sorties est de 85,89 USD ; il n'est pas facturé.

## Lectures en plus (REGLE.md, section 4)

| | v2i, S | v2i, A (cartes du jour) | lot C rejugé, S |
|---|---|---|---|
| 59 hors recouvrement : échecs, note | 1, 4,14 | 1, 4,19 | 4, 3,91 |
| 79 tours : échecs, note, refus | 1, 4,21, 1 | 1, 4,24, 3 | 4, 3,98, 8 |
| P8, 46 hors recouvrement : échecs, note | 1, 4,14 | 1, 4,18 | 3, 3,97 |
| P8, 66 tours : échecs, note | 1, 4,22 | 1, 4,24 | 3, 4,04 |
| P5, échantillon de 34 : échecs, note | 1, 4,24 | 1, 4,32 | 3, 3,88 |

Notes par critère, 79 tours, S : v2i références 4,10, compréhension 4,39, expression 4,10, couverture 4,23 ; lot C 3,76,
4,14, 4,18, 3,86.

- **P2, erreurs de fait relues** : une seule erreur de fait v2i en S, **V-SAN-06.0**, classée « erreur » (pas « carte
  périmée »). Phrase : « Je n'ai pas trouvé d'école d'orthophonie dans ma base à moins de 150 km de Montpellier ».
  Valeur de la carte du 26/09 : fiche psup:28053 (certificat de capacité d'orthophoniste, UFR de médecine de
  Montpellier) présente, 38 places, taux d'accès 4 % (2025). Valeur de 9b47 : la même fiche, mêmes valeurs (base lue en
  lecture seule, sha256 9b47dad5f5e5). Condition (ii) fausse : rien n'a changé ; la réponse nie l'existence de la fiche.
  Verdict A du même tour : erreur aussi. Détail : `classement_p2.json`. Constat porté au BACKLOG (B72).
- **P3, secours** : 1 (V-INF-20.1, brouillon), 0 vide (26/09 : 6, dont 1 vide).
- **P4, refus** : v2i 1 sur 79 (lot C rejugé 8, lot C le 26/09 8), 0 sur une conversation de P8. Le seul refus est
  V-MAT-07.0 : court-circuit de détresse sur « je craque », réponse de crise sans contenu d'orientation, notée 1/1/3/1 par
  les trois lectures ; le lot C du 26/09 court-circuite le même tour avec le même texte de crise (la v2i y ajoute
  seulement un bloc « Sources » Onisep), donc le défaut est antérieur à la v2i (B71).
- **P5, repère** : ChatGPT + recherche rejugé dans cette passe sur les cartes du 26/09 : 2/34, note 4,47 (25/09 : 0/34,
  4,67). La v2i sur le même échantillon : 1/34, 4,24.
- **P6, arrêts** : un seul, le juge coupé par la limite d'usage le 12/10 ; arrêt immédiat, ping Jarvis, reprise sur son
  feu vert (Matteo 12214). Ni plafond, ni erreurs techniques, ni écart d'empreinte.
- **P7** : non atteint.
- **P8** : publié ci-dessus ; la décision se prend sur les 79.
- **P9, lecture A** : G1 1/59, G2 4,24. Aucune carte périmée en P2, donc aucun désaccord à lister.

## Limites

- Une passe de juge, effort low, une génération : 1/59 a un intervalle de confiance large (0,3 à 9,0 %). Le gain sur le
  lot C se lit sur la même passe (P1 : le juge retrouve le lot C à 1 échec et 0,05 près), pas comme une mesure fine.
- Les lots 034 à 037 n'ont pas de ligne de compte rendu du juge ; leur complétude est établie par les fichiers.
