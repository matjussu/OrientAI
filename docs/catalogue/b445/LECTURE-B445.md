# B445 : formations neuves du catalogue 2026 non classées (17/11/2026)

Ordre 2026-11-16-1340 (périmètre C avant le 18/01), demande de Matteo 15591 relayée par Jarvis : relire les 563
neuves que `session_catalogue` ne classait pas. Je tranche les lignes de table ; les choix produit remontent groupés.
Jarvis les a tranchés le 16/11 par délégation, signalés à Matteo au matin, renversables.

Lecture : `docs/catalogue/mesures/b445_non_classees.py` (rejoue le classement sur les bruts verrouillés, retrouve les
563 ids du fichier d'ids, écrit `b445_non_classees_2026.json`). Témoins sur 2025 : `docs/catalogue/mesures/b445_temoins.py`.

## 1. Ce qu'était le problème

Classer une neuve, c'est lui donner le triplet `fili`, `form_lib_voe_acc`, `fil_lib_voe_acc` que la chaîne lit pour son
type et son domaine. Le classeur l'apprenait par le `code_formation` sur les seules formations présentes les deux
années. 563 neuves sur 2 752 restaient dehors : 463 codes inconnus, 83 codes ambigus, 17 sans lieu.

## 2. Ce qui a été tranché (technique)

| Règle | Fiches 2026 | Mesure qui l'établit |
|---|---|---|
| Code appris aussi sur les formations de 2025 sorties du catalogue | 40 | code identique d'une année à l'autre pour 22 800 communes sur 23 012 |
| Licences à code ambigu, même filière et même mention : groupe le plus fréquent | 83 | 1 270 licences ambiguës de 2025 : groupe faux 156 fois, filière ou mention fausse 0 fois, et chaque lecteur du triplet dans la chaîne (règles de domaine de l'étape A, cascade vers l'inclusion directe, `type_l4`) lit la même chose 1 270 fois sur 1 270 (`b445_lecteurs_du_groupe.json`) |
| Table `data/reference/catalogue/classement_neuves.csv`, lignes par préfixe de nom (formations professionnelles, BPJEPS, DEJEPS, CS, CS agricoles, DEUST) | 384 avec les lignes par fiche | filière et groupe justes 100 % sur 2025, par ligne (`b445_temoin_table.json`) ; filière détaillée juste de 63 % (DEUST hors apprentissage) à 100 % ; l'écart est toujours un complément de nom (« - Option ... », « - Parcours ... », « - Entièrement en distanciel ») que 2025 retirait |
| Table, LPE (licence professorat des écoles, type neuf de 2026) | 126 | licence, mention « Professorat des écoles » ; groupe sans lecteur au-delà du préfixe « Licence » (mesure ci-dessus) |
| Table, lignes par fiche relues une à une : 8 CUPGE scientifiques, 1 double licence sociologie et science politique, 2 DSP | 11 | nom au catalogue, lu |
| Pas de commune déduite d'un nom ou de coordonnées arrondies | 17 restent dehors | 13 en France (Cannes, Toulon), 4 campus à l'étranger |

Un complément de nom gardé dans la filière détaillée fait manquer à la neuve la ligne de domaine de sa spécialité : elle
entre alors en « domaine non précisé » (P2). C'est le côté prudent. Je ne replie pas les options par heuristique, la
relecture groupée peut les rattacher.

Le témoin du classement sur 2025 (`temoin_classement_sur_2025` du manifeste) compte désormais `fausses_filiere`, la
seule faute que lit la chaîne pour une licence : 1 sur 3 473, la même qu'avant B445 (règle de l'accès santé).

## 3. Défaut trouvé : des « neuves » qui n'étaient pas nouvelles

106 neuves de la première passe (64 classées, 42 non classées) avaient déjà leur `gta` au catalogue 2025 : la formation
existait, Parcoursup n'a pas publié ses chiffres de la session 2025. La base leur écrivait « nouvelle au catalogue 2026,
les chiffres de sa première session ne sont pas encore publiés » : faux. Correctif : la raison suit le cas (« chiffres
non publiés par Parcoursup pour cette formation »), et le contrôle bloquant T-CATALOGUE-RAISON la relit sur le
catalogue 2025 brut, pas sur la liste que le correctif écrit (un défaut de la liste ne le rend pas aveugle ; une preuve
sur zéro fiche échoue). Après B445 : 76 neuves classées sont dans ce cas.

## 4. Choix produit (Jarvis, 16/11, par délégation)

- **P1** formations au catalogue sans chiffres publiés : oui, en fiches sans chiffres, avec la raison exacte. Fait pour
  celles qui se classent. Les 34 diplômes du spectacle vivant (DNSP musicien, danseur, comédien, cirque ; DE professeur
  de musique, de danse, de théâtre) n'ont aucun triplet en 2025 (jamais en session) : il leur faut un type neuf. Pas
  fait cette nuit.
- **P2** spécialités neuves sans ligne de domaine : « domaine non précisé » en attendant. 82 lignes `aucun` ajoutées à
  `specifiques_nsf.csv` par `docs/catalogue/b445/specialites_neuves.py` (278 fiches) ; propositions pour la relecture
  groupée de Matteo dans `docs/catalogue/b445/propositions_nsf.csv` (52 avec une fiche RNCP de même intitulé et un
  groupe NSF unique, 30 sans).
- **P3** 4 campus à l'étranger (ESSCA Shanghai et Luxembourg, EM Normandie Dubaï, école d'art de Monaco) : oui, par le
  mécanisme `campus_etranger`, lignes relues. Pas fait cette nuit.
- **P4** D.E infirmier en apprentissage (1) et 2 CMI : dehors faute de triplet établi.

LPE : domaine enseignement (décision Jarvis). Ligne de `mention_decidee.csv` vers le groupe NSF 333 « Enseignement,
formation », déjà affiché « enseignement » (Matteo 13712), lue par la construction et par le graphe des domaines.

## 5. Doubles diplômes neufs

La première construction sur le catalogue a été refusée par T-ECO-AFFICHAGE : psup:50550 « Double licence - Droit /
Economie », classée par la règle des licences ambiguës, était rangée sous sa seule mention Droit alors que E01 la met en
éco-gestion. Cause : les doubles diplômes neufs de 2026 n'étaient pas dans `doubles_licences.csv` (60 fiches). Correctif :
60 lignes relues une à une selon le critère de Matteo 13655 (`docs/catalogue/b445/doubles_2026.py`, liste dans
`doubles_2026.csv`) : 24 `double_licence` (deux mentions nationales nommées), 36 `licence_plus_autre`.

## 6. Construction du 17/11 (catalogue 2026, branche feat/v2-milieu-des-etudes avec B445)

Dossier `~/projets/_orientai-ref/catalogue-2026-11-17-b445/`. Session 5 s ; A 22 s, B 35 s, B2 40 s ; C 303 s sans
contrôles (pic 3,0 Go), contrôles 93 s (171 Mo). Refusée par le seul T-DERIVE (8 003 faits sur 48 967 hors référence,
geste du train). Comptes relus dans la base refusée : 34 895 formations ; 2 645 des 2 696 neuves classées en base ;
les 126 LPE en enseignement (`MENTION:nsf:grp:333`) ; 282 neuves en domaine non précisé ; 59 fiches portent « chiffres
non publiés par Parcoursup » et T-CATALOGUE-RAISON passe.

## 7. Reste non classé

56 sur 2 752 : 34 diplômes du spectacle vivant (P1, type neuf), 2 CMI, 1 IFSI en apprentissage, 2 licences Acoustique
(mention hors liste nationale, sans secteur SISE), 17 sans lieu. À refaire sur le catalogue 2027 du 17/12 : relancer
`b445_non_classees.py`, puis `specialites_neuves.py`.
