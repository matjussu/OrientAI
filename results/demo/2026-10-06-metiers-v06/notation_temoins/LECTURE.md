# Témoins de la notation v0.6 (contrat 8.4), 06/10/2026

Tâches : les 36 réponses finales du banc final v0.5 et les 5 textes dont des phrases ont été retirées (41 tâches, mêmes
identifiants opaques aux 3 passages). Juge : sous-agent `juge-aveugle`, abonnement, aucun coût en USD. Témoins écrits
avant le 1er passage : `docs/metiers/mesures/temoins_notation_v06.json` (18 affirmations fausses de l'audit H 7.2,
seuil 17 ; phrases justes retirées, aucune ne doit être notée FAUSSE).

| Passage | Rubrique | Fausses retrouvées | Ratées | Justes retirées notées FAUSSE |
|---|---|---:|---|---:|
| 1 | 1re version (305a6eaa) | 11 / 18 | 1, 6, 7, 8, 13, 14, 15 | 0 |
| 2 | 3 règles générales (44cbd4f6) | 16 / 18 | 2, 5 | 0 |
| 3 | même rubrique que 2 | 14 / 18 | 1, 2, 4, 12 | 0 |
| **union 2 + 3** | même rubrique | **17 / 18** | 2 | **0** |

Le rappel d'un juge varie d'un passage à l'autre : les passages 2 et 3, même rubrique, ratent des témoins différents.
D'où le protocole retenu : **deux juges indépendants par tâche, union de leurs FAUSSE, puis relecture de chaque FAUSSE
par Claudette** (même idée que le rejugement de l'étape D). L'affirmation ratée par les deux (« Cybersécurité :
sécurité informatique », P1 Q1.1) est aussi hors de portée des contrôles (contrat 4.3).

Fausses alertes, lues une à une (affirmations FAUSSE hors témoins) : passage 2, 26 dont environ 2 fausses alertes ;
passage 3, 25 dont 3 ou 4 (« mènent à » lu comme faute de sens alors que le prompt v5 le permet ; « enseignant-chercheur
(seul) » x2 ; liste des sections de concours). Le reste : fautes réelles déjà listées par l'audit F, et listes
partielles sans « notamment » (complétude faible, question posée à Jarvis pour la règle de décision 8.6).

Limite : la rubrique a été précisée sur les témoins mêmes qui la jugent (passage 1 vers 2) ; la mesure dit qu'elle les
retrouve, pas qu'elle se généralise. Le banc sera relu par Claudette affirmation par affirmation.
