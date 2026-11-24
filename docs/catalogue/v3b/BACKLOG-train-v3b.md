# Backlog du train V3b (écoles privées, couche 1, avec la PR B), par gravité

État au 19/11/2026, tête `feat/v3b-couche1-c3` ; B590 complété et B592 à B597 ajoutés le 21/11 (ordre 2026-11-21-1155).
Le détail de chaque entrée (mesure, sortie, citation) est dans
`docs/couverture/BACKLOG.md` sous le même numéro. « Élevée » : peut faire lire à l'élève un chiffre ou un fait faux, ou
aveugler un témoin de prod. « Moyenne » : lisibilité, confiance, donnée incomplète. « Basse » : forme. Les numéros B540 à
B547 sont ceux de Claudette 1 (PR B).

## Élevée

| # | Sujet | D'où |
|---|---|---|
| B589 | La couche 1 n'est pas mobilisée par une question générale : `chercher_connaissance` ne renvoie pas vers les fiches d'école et de concours (Q01, Q07, Q08, Q09 du banc « après » ; Q07 : « je n'ai pas de fiche vérifiée sur Passerelle, Tremplin » alors qu'elles existent) | banc « après » |
| B570 | Même diplôme, deux écoles, deux prix (11 000 et 12 000) | contre-relecture, S-07 ; **corrigé sur feat/fiches-justes** (bda73d24) : note « même diplôme » dans les listes ; D7 inchangé ; reste B692 ; **en prod le 24/11** (839ad821) |
| B571 | Fiche titrée HEC, diplôme délivré par Polytechnique | contre-relecture, S-32 ; **corrigé sur feat/fiches-justes** (3848c0b9) : marque « diplôme délivré par » (Claire) et bloc v3 du site ; reste B697 ; **en prod le 24/11** (839ad821) |
| B572 | Bachelor d'école privée sans prix, ni durée, ni valeur (« Formation Bac + 3 ») | contre-relecture, N-04 ; **corrigé en partie** (bda73d24) : titre lisible (52 fiches) et prix de la base en vue courte (1 128) ; valeur du diplôme au train, B693 ; **en prod le 24/11** (839ad821) |
| B573 | Fiche de concours : liste coupée, « (1072 places, total écrit de la ligne…) » sans dire que c'est emlyon ; « 5 994 places au total » (somme de la fiche, pas un total publié) | contre-relecture F-27, banc Q05 |
| B588 | Modules hors de `src/v2` qui décident de ce que l'élève lit, hors de l'empreinte (`format_d`, `base_c.outils`, `URGENT_RESPONSE`, `graphe_metiers`, `graphe_debouches`, `grille_d`, `battery.numbers`) ; en prod depuis toujours | mesure du 19/11, avec Claudette 1 après le train |
| B510 | « par an » restreint à certaines années rendu comme coût annuel : 4 fiches hors couche 1 (SKEMA x3, ESIEA) | mesure du 19/11 |
| B542 | Insertion d'un BUT ou d'une licence de composante (IUT) non rattachée à son université | PR B |
| B543 | Lignes d'insertion jumelles aux chiffres différents (InserJeunes, deux codes) | PR B |

## Moyenne

| # | Sujet |
|---|---|
| B590 | Mots du modèle que rien ne retire : « reconnu par l'État » repris de la question (Q02), tirets longs du modèle (Q04, Q07, Q08, Q09) ; en prod le 20/11 (3e tour des témoins) : un tiret long et « l'école publie son propre rapport d'insertion… », qu'aucune sortie ne porte |
| B593 | Titre de la fiche = libellé Parcoursup : 130 fiches Parcoursup d'école sur 225 sans « Bachelor » ni « BBA » (lot « fiche d'école sur le site ») |
| B594 | « (RNCPnnnnn) » dans une phrase lue par l'élève : 379 fiches sur 379 (même lot) |
| B595 | Section de l'école en bloc de texte dense : 216 fiches sur 379 au-delà de 1 000 caractères (même lot) |
| B596 | Devenir d'une école sans forme structurée dans `/v2/fiches` (suite propre de B592, moteur : 186 fiches avec devenir, 193 sans) |
| B597 | Nœud de concours : 60 places BCE pour Clermont School of Business = 40 à Clermont + 20 au campus de Marrakech, sans fiche, sans le dire (1 cas sur 18 banques) |
| B591 | Faux voisin du bloc des écoles par l'expansion d'un sigle de diplôme national : « DCG » rend HEC « diplôme en comptabilité et gestion financière » dans le bloc des écoles (suite du 20/11) |
| B574 | Cases « Internationaux », « Formation continue »… rangées sous « concours propre de l'école » (566 cases, 181 fiches ; l'en-tête du document dit « Admissions sur titres (concours propre) ») : à trancher |
| B575 | Emploi « tous campus confondus » à côté de places sans campus |
| B576 | Insertion absente d'un bachelor expliquée par InserJeunes lycée |
| B577 | Pourcentages sur une poignée de candidats ; 6 classés pour au moins 7 admis |
| B578 | « Autre situation » entre 40 et 50 % sans avertissement : tranché, seuil à 50 % (Matteo 15892, 21/11 ; B632) |
| B579 | Jargon et identifiants restants (sha256, fiches en base, XML du, relevé du, dans ma base, « (relecture de la prod, M5) ») |
| B580 | Fiche FCIL vide |
| B581 | Homonymes sans mention ; licence portée par une marque sans prix |
| B530 | Mots d'élève absents de toute source (stylisme, styliste, écoresponsable) : table relue à proposer |
| B535 | Bloc des écoles limité aux recherches sans filtre de type |
| B537 | `metiers` ne relie pas les fiches d'école |
| B516, B520, B534 | Diplômes indiscernables, visés sans RNCP lisible, lignes non départagées des tables |
| B518 | Suite d'une prépa ECG vers les écoles de commerce : avec le lot « après prépa » |
| B545, B546, B544, B541 | Places « autres publics », 68 liens métier à relire, CS agricoles, CS typés titre pro (PR B) |
| B547 | InserJeunes en trois parts : train du catalogue 2027 |
| B532, B522 | Vœux du catalogue 2026 absents de la base (464), dont les écoles de cuisine |

## Basse

| # | Sujet |
|---|---|
| B582 | Ordre et mots des chiffres d'insertion (national avant la formation, « mention » pour un BUT…) |
| B583 | Prix des listes sans total ni durée |
| B584 | Coquilles et casse (« Businessà », « 1200 », « Concours Propre », « de Université ») |
| B526 | Groupe NSF 242 affiché en « ingenieur » |
| B529 | Un test rouge sur une base locale ancienne |

## Interne (rien de vu par l'élève)

| # | Sujet |
|---|---|
| B586 | Séparateur de milliers appliqué à une phrase entière dans les corpus du v1 (`build_dares_corpus.py:235`, libellé libre) |
| B587 | 112 fiches portent en base la raison générique d'insertion à côté du devenir de leur école (masquée au rendu) |
| B540 | Description des types recopiée trois fois dans le catalogue (coût) |

## En attente d'une décision ou d'une source

| # | Sujet |
|---|---|
| B531 | Épreuves et dates des concours communs : après l'avis de l'avocat |
| B533 | Couche 2, titres RNCP des écoles : à cadrer avec Matteo |
| B500 à B508 | Faits de source du cadrage (grade, visas, RNCP échus, certificateur, INF, admission, CTI, coûts, places) |

## Traité pendant le train

- B592 (après le train, recette du 20/11) : « Pas encore de chiffres d'insertion » sous le devenir de l'école, 186 fiches ;
  corrigé côté front, OrientAI_Platform #192 en brouillon, mise en ligne sur go de Matteo.
- B585 : rendu des fiches d'école déplacé dans `src/v2`, sous l'empreinte (04040c59, témoin d'un caractère).
- B509, B511, B512, B513, B517, B521, B536 : traités par la couche 1 (C2 à C5) et la PR du front ; à revérifier dans
  `docs/couverture/BACKLOG.md` avant de les clore.
- B515, B523 : tranchés par Matteo (15698, 15724).
- B527, B528 : faits (dossiers de relecture sans coupe, extracteur des places corrigé).
