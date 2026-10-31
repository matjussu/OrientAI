# Recette v2t : D1 après le juge (30/10/2026), avant décision

Juge : Sonnet 5.5 medium, 192 verdicts sur 192 (v2t 79, v2s 79, ChatGPT 34), réponses figées (`GEL_JUGE.json`).
Interruption mesurée : lot 027 en exit 127 à 18:23:15, le paquet Claude Code réinstallé entre 18:23:11 et 18:23:15 par
une mise à jour automatique d'une autre session (2.1.312 vers 2.1.314 selon Jarvis ; la version d'avant n'a pas été relevée
ici) ; outil seulement, modèle juge inchangé. Reprise sur go de Jarvis (17h23Z) : lots 027 à 032 seulement, 26 lots déjà
jugés sautés, **aucun rejugement** (`judge/lancement_passe1.log`, `judge/lancement_reprise.log`). Calcul :
`rapport_d1_v2t.py` (copie de celui de P2, versions décalées) -> `rapport_d1_v2t.json`.

| Mesure | v2t | v2s | Lecture |
|---|---|---|---|
| Note sur les 79 | 3,88 | 4,13 | |
| Dérive (v2s rejugée contre P2, 4,12) | | 4,13 | pas de dérive |
| D1a, erreurs de fait du juge, hors recouvrement (59) | 2 | 2 | |
| D1a, lecture prudente (+ secours vides) | 5 | 3 | **non tenu** ; l'écart = 3 secours vides v2t (échéances : V-INF-18.0, V-MAT-10.0, V-MAT-14.1) contre 1 v2s (V-SAN-05.1) |
| D1b, « références », v2t moins v2s, 79 tours | -0,241 | | **échec** au texte |
| D1b sur les 63 tours sans échéance d'aucun côté | -0,063 | | zone « non concluant » |
| D1b sur les 16 tours avec une échéance | -0,938 | | |

Les 6 plus fortes baisses de « références » sont toutes des tours en échéance v2t (V-MAT-10.0 -4, V-MAT-14.1 -3,
V-INF-05.0, V-INF-18.0, V-MAT-15.0, V-SAN-11.0 -2). Au rejeu R3 (`rejeu_r3.json`), ces échéances ne sont pas imputables
à la v2t (vertical : 4 contre 5 sur les mêmes 25 tours, le même jour).

## Les 2 erreurs de fait v2t, relues et classées à la main

- **V-SAN-11.1** (« je peux faire une LAS maths à Nancy ? ») : « la seule LAS de Nancy est ... MIASHS ». La v2t cherche
  `chercher_formations(communes=["Nancy"], types=["las"])`, qui ne rend que psup:26957 ; la LAS maths est à
  Vandœuvre-lès-Nancy (commune voisine), que la v2s avait trouvée par le département 54. **Erreur du modèle**
  (généralisation d'une recherche par commune), hors du lot : le lot ne touche ni le type `las`, ni la recherche par
  commune (le grade par libellé ne s'applique qu'à `licence`).
- **V-SAN-15.0** (BTS diététique, Montpellier) : le juge dit « la fiche indique insertion non disponible » ; la fiche
  servie porte l'insertion InserJeunes du BTS diététique **prédécesseur** (80 % à 12 mois, 29 % de poursuite), arrivée
  avec le lot insertion du 12/10, après les cartes S figées du 26/09 que lit le juge. **Faux positif du juge sur le
  chiffre** ; omission réelle : la réponse ne dit pas que le taux est celui de l'ancien BTS (règle B17). Hors du lot.

## Ce qui attend un go

La règle (section 5, texte de P2 ; P1 section 7) : « si D1 ou un K tombe sur des délais, rejeu ciblé avant le verdict ».
Le rejeu existe déjà (R3 : les 15 conversations aux échéances, v2s et v2t alternées le même jour). Proposition, lecture
écrite AVANT de juger : juger les 50 tours de R3 (25 par version, même juge, mêmes cartes, 0 USD) et lire D1 sur les 79
tours où les 25 tours de ces conversations sont remplacés, DES DEUX CÔTÉS, par leur rejeu R3 ; mêmes seuils (D1a : v2t au
plus v2s en lecture prudente ; D1b : 0 ou plus tenu, jusqu'à -0,14 non concluant, au-delà échec).

## Lecture du second passage (go de Jarvis 17h27Z), écrite et commitée AVANT ce passage

- Juge : même modèle (Sonnet 5.5 medium), même lanceur, mêmes cartes S du 26/09 ; tâches : les 25 tours v2t et les 25
  tours v2s de R3 (`../2026-10-30_r3_v2t/`), réponses figées (`GEL_JUGE_R3.json`) ; dossier du passage
  `../2026-10-30_r3_v2t/judge` ; aucun rejugement des 192 verdicts du premier passage.
- Lecture (`rapport_d1_v2t_r3.py`) : pour chaque version, les verdicts des 79 tours du premier passage, où les 25 tours
  des 15 conversations de R3 (V-INF-04, 05, 12, 14, 18, 19 ; V-MAT-10, 14, 15 ; V-SAN-01, 05, 07, 11, 15, 20) sont
  remplacés par leurs verdicts de R3, des deux côtés ; les secours vides (échecs hors juge) suivent la même substitution
  (traces de R3 pour ces 25 tours).
- Seuils inchangés : D1a, erreurs de fait hors recouvrement (59), lecture prudente : v2t au plus v2s ; D1b, « références »
  sur les 79 : v2t moins v2s, 0 ou plus tenu, jusqu'à -0,14 non concluant, au-delà échec.
- Publié à côté : la même lecture sur les seuls 25 tours de R3, et la note de la v2s sur ces 25 tours au premier passage
  et au second (stabilité du juge sur la v2s).
