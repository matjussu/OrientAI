# Tranche moteur_3 (84 entrées), dépôt OrientIA, fichier backlog sur origin/main

## ligne 294 | section : Mise en prod de la v2p (26/10)
- **#** : B162
- **Sujet** : Témoin de prod textuel sur un chiffre : faux rouge quand la réponse l'écrit en fraction
- **Mesure** : Témoins de prod de la v2p (26/10, `results/demo/2026-10-26-v2p-prod-temoins/tours.json`) : la 3e question (master MBFA à Nanterre) exigeait la chaîne « 70 » ; la réponse écrit « 7 diplômés sur 10 » (forme de la v2), chiffres tous justes contre la base (60,94, 70,31, 67,19, 64 sortants, 32 poursuivants, 2 760 €). ROUGE de l'instrument, retour arrière non joué (signalé à Jarvis).
- **Proposition** : Un témoin de chiffre accepte la valeur et ses formes rendues (pourcentage arrondi, fraction « n sur d » de la table de rendu) ; contrôle du contrôle : la réponse réelle du 26/10 verte, la même avec « 6 sur 10 » rouge.

## ligne 305 | section : Filets de fiabilité B172 et B174 (27/10)
- **#** : B175
- **Sujet** : La mémoire de la conversation garde le texte que la garde a refusé
- **Mesure** : `src/v2/pipeline.py` (`etat.historique`) enregistre la réponse du modèle avant le rendu : sur V-SAN-11.1 (banc v2q du 27/10), le tour suivant aurait relu le raisonnement et les liens inventés, que l'élève n'a pas vus. Non mesuré sur un 2e tour.
- **Proposition** : Enregistrer dans l'historique le texte servi, pas celui du modèle ; touche `src/v2`, donc avec la prochaine version.

## ligne 306 | section : Filets de fiabilité B172 et B174 (27/10)
- **#** : B176
- **Sujet** : Un bloc « Sources » écrit par le modèle, seul dans le texte, passe la garde
- **Mesure** : B174 n'arrête que plus d'un en-tête : sur les 2 336 réponses d'octobre, le code en écrit au plus un, en fin de texte ; un bloc du modèle sans bloc du code n'est pas distingué. Non observé.
- **Proposition** : Comparer chaque ligne du bloc aux sources rendues par les outils du tour (`sources_procedures`, `sources_metiers`) ; une ligne inconnue refuse le texte.

## ligne 307 | section : Filets de fiabilité B172 et B174 (27/10)
- **#** : B177
- **Sujet** : Les bancs ne passent pas par la garde de rendu
- **Mesure** : Le lanceur (`src/eval/multiversion`) lit la réponse du pipeline, pas celle de la route : un banc compte encore les balises que l'élève ne verrait pas (`docs/fiabilite/b174/MESURE.md`, limite 1).
- **Proposition** : Appliquer `garde_rendu.appliquer` dans le lanceur, et compter à part les tours remplacés.

## ligne 308 | section : Filets de fiabilité B172 et B174 (27/10)
- **#** : B178
- **Sujet** : Latence d'un vrai tour en flux non mesurée
- **Mesure** : B172 fait passer chaque appel à Scaleway en flux ; établi : même forme de réponse (sonde du 27/10, 2 appels) ; pas la durée d'un tour complet.
- **Proposition** : Témoins après déploiement (procédure, section 3.5), contre les témoins v2p du 26/10.

## ligne 309 | section : Filets de fiabilité B172 et B174 (27/10)
- **#** : B179
- **Sujet** : Arrêt de Scaleway en cours de flux : la demande est rejouée entière chez Mistral
- **Mesure** : `FournisseurMuet` vaut aussi après des octets ; les octets reçus sont perdus et Mistral repart de zéro avec le reste du délai. Une panne qui écrit plus d'un octet par 15 s n'est pas couverte (reste sous P1). Non observé.
- **Proposition** : Mesurer sur le journal par appel (`premier_octet_s`, `silence_max_s`, `echec`) après un mois de prod avant de changer quoi que ce soit.

## ligne 319 | section : Lot L0 de la couverture totale (27/10)
- **#** : B180
- **Sujet** : Bascule de src/v2 laissée au train P1
- **Mesure** : L0 ne touche pas src/v2 : tout octet changé change `src_v2_sha`, que `tests/test_metiers.py:376` et `tests/api/test_fiches_c5_base.py:219` lient à la v2p servie. Restent écrits dans src/v2 : `TypeFormationEco` (`outils.py`, l. 122), la table `inclusion` et les phrases de `perimetre.json`, `DomaineCle` (`outils.py`, l. 301, 12 clés, gardée par `tests/test_v2_fil.py:66` contre les clés atteintes en base). Une base qui porte les 4 domaines neufs n'ouvre pas avec le code v2p (mesuré le 27/10 : « libellé d'affichage sans forme de phrase [coiffure_esthetique, securite, tourisme_hotellerie, transport_logistique] »).
- **Proposition** : Dans la version de P1 : ces quatre endroits lus depuis les tables (types, inclusion, phrases, clés de domaine), et les 4 phrases. `test_affichages_sans_phrase_exactement_ceux_attendus_par_p1` rougira à ce moment-là : le mettre à jour.

## ligne 320 | section : Lot L0 de la couverture totale (27/10)
- **#** : B181
- **Sujet** : Rattachement InserSup ambigu : la construction lève hors périmètre
- **Mesure** : Construction à blanc de la base totale (27/10, `docs/couverture/l0/mesures/sonde_blocages_base_totale.txt`) : `graphe_debouches.insertion` lève sur 2 lignes InserSup brutes pour une même clé, code SISE `0000001`, BUT Carrières sociales (Grenoble Alpes : psup:5000, 5001, 5005 ; Le Havre : psup:9659, 9660).
- **Proposition** : Lot qui ouvre les BUT du social : lire les deux lignes, choisir une règle (agrégat, parcours) et la tester ; ne pas assouplir la levée sans règle.

## ligne 321 | section : Lot L0 de la couverture totale (27/10)
- **#** : B182
- **Sujet** : 261 doubles diplômes hors périmètre non classés
- **Mesure** : Même construction : 261 fiches dont l'intitulé est un double diplôme sont absentes de `doubles_licences.csv` (`graphe_domaines.principaux` lève).
- **Proposition** : À relire lot par lot, par la section « doubles » de la relecture générique (`src/eval/couverture/relecture.py`).

## ligne 322 | section : Lot L0 de la couverture totale (27/10)
- **#** : B183
- **Sujet** : Latence des recherches sur la base totale
- **Mesure** : `docs/couverture/l0/mesures/latence_outils_*.json`, 5 répétitions, médiane : `chercher_formations` licences à Lyon 31,9 ms (v2p) contre 479,8 ms (base totale, 33 955 formations), « droit » 53,8 contre 255,4, BTS « commerce » 10,4 contre 164,0 ; `trouver_formation` 11,5 contre 80,5 ; `lire_fiche` inchangé (0,7 contre 0,8). Un tour fait plusieurs recherches.
- **Proposition** : Profiler `chercher_formations` avant P1 (index, requêtes par fiche) ; témoin = même mesure.

## ligne 323 | section : Lot L0 de la couverture totale (27/10)
- **#** : B184
- **Sujet** : Mémoire et ouverture des outils sur la base totale
- **Mesure** : Même sonde : processus des outils 89,7 Mo (v2p) contre 259,5 Mo (base totale) ; ouverture 0,43 s contre 2,02 s ; base 103 Mo contre 394 Mo ; construction 62 s et 1,93 Go de pic contre 2 min 12 et 2,79 Go.
- **Proposition** : Vérifier la mémoire du service Railway et la taille du volume avant P1.

## ligne 324 | section : Lot L0 de la couverture totale (27/10)
- **#** : B185
- **Sujet** : Relevé des pages publiques pour toutes les fiches
- **Mesure** : Cache actuel : 3 465 pages Parcoursup pour 320 Mo, soit 92 Ko par page ; gzip 4,7 fois plus petit (200 pages mesurées) ; relevé du 25/09 : 3 465 pages de 13h26 à 15h01, soit 1,6 s par page. Pour 25 793 lignes du catalogue 2026 : environ 2,4 Go brut, 0,5 Go en gzip, 11 à 12 h de relevé au même rythme (extrapolation linéaire, supposée). Ce que la page apporte : la session en cours (places, vœux confirmés, existence de la fiche), le bloc d'accès santé, et pour MonMaster la capacité, le rang du dernier appelé, les taux affichés. Sur 30 fiches tirées au hasard (graine 20261027), la page et l'open data 2025 concordent pour « ont postulé » 22 fois sur 30, « classés » 18 sur 20, « proposition » 0 sur 30, « ont intégré » 7 sur 30 : définitions différentes, supposé, non lues.
- **Proposition** : Relevé compressé, par lots, après la publication du catalogue 2027 ; lire les deux définitions avant de choisir le chiffre montré.

## ligne 325 | section : Lot L0 de la couverture totale (27/10)
- **#** : B186
- **Sujet** : Fenêtre du catalogue 2027
- **Mesure** : Calendrier officiel Parcoursup 2026-2027 (`docs/couverture/l0/sources/calendrier-parcoursup-2027.pdf`, sha 9f7b7878ae35, téléchargé le 27/10 depuis parcoursup.gouv.fr) : carte des formations 2027 ouverte le jeudi 17/12/2026, vœux du lundi 18/01 au jeudi 11/03/2027. Le jeu ouvert de la cartographie 2026 porte une date de modification du 17/12/2025 ; celle du jeu 2027 n'est pas connue.
- **Proposition** : Train P3 dans la fenêtre du 17/12 au 18/01 (32 jours, fêtes comprises) ; prévoir le relevé des fiches publiques si le jeu ouvert tarde.

## ligne 326 | section : Lot L0 de la couverture totale (27/10)
- **#** : B187
- **Sujet** : Apprentissage hors table A : aucun domaine
- **Mesure** : Étape B rejouée avec tous les domaines (27/10) : 11 536 fiches d'apprentissage, dont 10 823 sans règle de la table A (`alternance.DOMAINE_HORS_TABLE`) ; les fiches scolaires ont un repli « anterieur », pas celles d'apprentissage.
- **Proposition** : Lot BTS (L1) : règles de domaine par spécialité ou par groupe NSF, qui valent pour le scolaire et l'apprentissage.

## ligne 327 | section : Lot L0 de la couverture totale (27/10)
- **#** : B188
- **Sujet** : Contrôles du lot éco sur une base totale
- **Mesure** : Même construction : T-ECO-RECOUVREMENT et T-ECO-AFFICHAGE refusent la base à blanc (masters rangés `hors_table`, fiches éco hors de la liste attendue). Attendu : la liste du lot 1 ne connaît pas les fiches des autres lots.
- **Proposition** : Chaque lot ajoute sa ligne à `controles_lots.csv` ; la liste attendue de l'éco s'étendra avec son lot 2 (BTS).

## ligne 336 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B190
- **Sujet** : Rangement NSF des BTS en attente de relecture
- **Mesure** : `docs/couverture/l1/RELECTURE-bts.md` (27/10) : 99 lignes de groupe NSF proposées, dont 27 groupes à donner (aucun lu, ou plusieurs) ; 7 lignes d'affichage proposées gouvernent 3 502 BTS ; tant que les lignes ne sont pas validées, 11 796 BTS neufs n'ont aucun bloc de domaine affiché (`src/api/domaines.lire`) et le filtre `domaines` les ignore (test d'accès : « BTS en économie-gestion » rend 0).
- **Proposition** : Relecture groupée de Matteo, recopiée avec son numéro ; puis rejouer le test d'accès BTS.

## ligne 337 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B191
- **Sujet** : Groupes NSF sans domaine d'affichage
- **Mesure** : Même relecture, section 3 : groupe 343 (eau, environnement, nucléaire, 111 formations) et 345 (notariat, 145) ; ces BTS restent dehors, comptés (`exclues:BTS:sans_affichage` = 256 à la construction).
- **Proposition** : Une ligne `affiche_comme.csv` par groupe sur décision de Matteo, ou « dehors » écrit.

## ligne 338 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B192
- **Sujet** : Insertion des BTS en apprentissage
- **Mesure** : Base BTS (27/10) : 1 322 des 8 059 BTS neufs en apprentissage ont une insertion (scolaires : 2 543 sur 3 946) ; raison dominante, 5 120 fiches : « InserJeunes n'a aucune ligne d'apprentissage sous l'identifiant (UAI) de cet établissement » (l'UAI de Parcoursup désigne le lieu de formation, InserJeunes publie le CFA).
- **Proposition** : Repli sur le chiffre national de la spécialité en apprentissage (comme le chiffre national InserSup du lot insertion), portée « nationale » écrite ; à mesurer avant.

## ligne 339 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B193
- **Sujet** : Suites d'études des BTS : aucune source en base
- **Mesure** : 0 lien de suite pour les 12 992 BTS de la base BTS (`mesures/completude_bts.json`). Sonde du 27/10 (`mesures/SONDE-ideo-formations.md`) : les poursuites sont dans Onisep « Idéo-Fiches formations » (ODbL), en libellés sans identifiant FOR ; copies archivées (fiches 2021) : 101 BTS sur 110 en citent, médiane 4 ; cibles : 41 % licences pro (33 dans Parcoursup 2025), 33 % cycles ingénieurs, 10 % prépas ATS (0 dans Parcoursup), 21 % hors de nos jeux. Onisep répond 403 à cette machine (curl et urllib), y compris pour le zip téléchargé le 05/10.
- **Proposition** : Récupérer le zip courant (téléchargement par Matteo ou autre réseau), remesurer sur 2026, puis choisir entre fiches cibles et mention sourcée « l'Onisep cite ». Sous-lot décidé par Jarvis sur cette mesure.

## ligne 340 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B194
- **Sujet** : Sigles des BTS inconnus des outils
- **Mesure** : Test d'accès BTS (27/10, `mesures/ACCES-bts.md`) : `trouver_formation` sur un sigle (« BTS MCO », « BTS NDRC »...) rend 0 fiche du type visé dans 8 cas ; `metiers` sur « BTS MCO » répond « précise le niveau et la mention » dans 10 cas. `src/v2/sigles_base.json` n'est pas régénéré (B138).
- **Proposition** : Dans la version de P1 : régénérer les sigles depuis la base BTS, rejouer le test d'accès.

## ligne 341 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B195
- **Sujet** : Recherches par domaine : une requête par fiche dans src/v2
- **Mesure** : Profil du 27/10 sur la v2p : `_las_secondaires` (`src/v2/outils.py`) prend 83 ms des 121 ms d'une recherche éco à Paris (426 appels SQL pour 3 recherches) ; sur la base BTS, les recherches par domaine restent à 138 et 184 ms après B183 (`mesures/b183_recherches_apres_base_bts.json`).
- **Proposition** : Dans la version de P1 : une requête pour toutes les fiches, sorties comparées à l'identique.

## ligne 342 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B196
- **Sujet** : Métiers des BTS : filières sans formation Onisep, R1 à confirmer
- **Mesure** : `python -m src.collect.correspondance_lot4` (27/10) : 5 filières de BTS sans FOR unique (438 fiches) ; relecture section 4 : 339 métiers pour 71 formations Onisep, dont 128 sous bac + 2, marqués par analogie avec R1 (règle des licences et masters).
- **Proposition** : Matteo dit si R1 vaut pour un BTS ; les 5 filières par la relecture ou une règle d'option.

## ligne 343 | section : Lot L1 de la couverture totale : les BTS (27/10)
- **#** : B197
- **Sujet** : Construction et tests : coût disque
- **Mesure** : 27/10 : une série ciblée de 289 tests (dont `test_domaines.py` et `test_socle_debouches.py`, qui construisent des bases) a écrit environ 11 Go dans son `--basetemp` ; C: est tombé à 12 Go et le banc de Claudette 2 s'est arrêté (relevé de Jarvis).
- **Proposition** : Tests qui construisent des bases : un par un, `df` avant, `du -sh` du basetemp, vidé ; une suite ou une construction à la fois sur la machine.

## ligne 355 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B200
- **Sujet** : Insertion des masters neufs en attente d'une décision
- **Mesure** : `docs/couverture/l2/mesures/completude_masters.json` (27/10) : rattachements InserSup construits pour 4 932 des 6 440 masters neufs, montrés pour 93 seulement. Ces 93 sont des masters rangés « Maths » par leur secteur (pluridisciplinaire sciences fondamentales), qui lisent la validation 11360 du périmètre maths sans avoir été relus.
- **Proposition** : Une décision pour tous les domaines neufs (relecture, section 1), et la confirmation des 93.

## ligne 356 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B201
- **Sujet** : Mentions de master sans métier
- **Mesure** : Même base : 98 des 242 mentions atteintes par les masters neufs n'ont aucune formation Onisep trouvée par libellé exact, soit 2 203 masters (MEEF 2nd degré 856, LLCER 260, MEEF 1er degré 169, STAPS APAS 53).
- **Proposition** : Alias mention par mention, relus (comme `alias_mention_master.csv`), ou fiche métier Onisep lue par la formation ; à mesurer avant.

## ligne 357 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B202
- **Sujet** : Mentions hors de l'annexe 2026 : noeud tiré de MonMaster
- **Mesure** : Règle `mention_master_monmaster_2025` (27/10) : 18 mentions reliées par leur libellé MonMaster exact. Risque mesuré à la lecture : « STAPS:ACTIVITE PHYSIQUE ADAPTEE ET SANTE » (MonMaster) peut doubler une graphie de l'annexe sous un autre identifiant de noeud.
- **Proposition** : Validation de la règle (relecture, section 2) ; contrôle des doublons de noeud entre annexe et MonMaster par la mention normée.

## ligne 358 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B203
- **Sujet** : Frontières des masters
- **Mesure** : Relecture, section 3 : MEEF 1 121 masters rangés en sciences humaines (discipline SISE 06) ; mentions de santé rangées par leur discipline (273 en sciences de la vie, 53 en sport, 35 en sciences humaines, 28 en droit, 3 en maths) ; théologie 13 ; AEI 10, exclue (13369).
- **Proposition** : Décisions de Matteo ; une ligne `affiche_comme.csv` ou une règle par mention selon la réponse.

## ligne 359 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B204
- **Sujet** : 170 masters dans des affichages proposés
- **Mesure** : `mm_perimetre.csv` (statut_affichage `propose`) : 64 Technologie et sciences industrielles, 34 Pluridisciplinaire sciences, 34 Génie civil, 28 Génie des procédés, 10 Théologie ; non montrés et hors du fil licence-master (ni mention, ni insertion), d'où 6 270 masters neufs reliés à une mention sur 6 440.
- **Proposition** : Valider les lignes SISE (relecture, section 3), puis reconstruire.

## ligne 360 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B205
- **Sujet** : Recherches par domaine sur la base P1
- **Mesure** : `mesures/recherches_base_p1.json` (27/10, médiane de 5) : domaine santé en Bretagne 204,7 ms, domaine éco des licences à Paris 275,3 ms (166,9 et 183,7 ms sur la base BTS) ; la recherche par lieu reste à 2,2 ms. Le coût est dans `src/v2` (`_las_secondaires`, B195).
- **Proposition** : B195 dans la version de P1, avant la recette.

## ligne 361 | section : Lot L2 de la couverture totale : les masters (27/10)
- **#** : B206
- **Sujet** : Compatibilités secteur vers domaine écrites par règle
- **Mesure** : `docs/couverture/l2/ecrire_compat_sise.py` : 41 lignes `insersup_sectdis` (secteur SISE vers sa clé d'affichage) ajoutées pour que T-DOMAINE accepte l'insertion des masters neufs de leur propre secteur ; un rattachement d'un autre secteur reste refusé.
- **Proposition** : Les relire avec la section 3 si une frontière change de domaine (la ligne suit).

## ligne 374 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B210
- **Sujet** : Licences et BUT laissés dehors
- **Mesure** : `docs/couverture/l3/mesures/l3_exclues.csv` (27/10) : 76 formations dont la mention ne donne pas un secteur SISE unique dans InserSup : BUT Carrières sociales 47 (4 secteurs : 28, 34, 35, 39), licences Sciences et technologies 16 (16, 68), Sciences de la transition écologique 4 (68, 70), 9 licences sans secteur (Droit français - droit étranger 6...). Comptées dans le manifeste (`exclues:BUT:secteur_4`...).
- **Proposition** : Décision par ligne (relecture, section 2) ; une ligne de domaine par mention, relue.

## ligne 375 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B211
- **Sujet** : CPGE littéraires : aucune suite en base
- **Mesure** : `mesures/completude_l3.json` : S = 0 pour les 136 CPGE littéraires (A/L 99, B/L 31, Saint-Cyr et Chartes 6) ; le lot prépas du 09/10 n'a relevé que les voies scientifiques (SCEI).
- **Proposition** : Relever les débouchés des prépas littéraires (BEL, ENS, écoles de commerce par la BCE, licences par équivalence) sur sources officielles, comme le lot prépas.

## ligne 376 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B212
- **Sujet** : Une CPGE littéraire reçoit la chaîne des voies scientifiques
- **Mesure** : Test d'accès L3 (27/10, `mesures/ACCES-l3.md`) : `metiers` sur psup:10024 (CPGE Lettres) et psup:11017 (B/L) rend les classes étoilées MP*, PSI* et les banques de concours scientifiques (X-ENS, Mines-Ponts...). Rien d'exposé en prod : aucune CPGE littéraire dans la base v2p. Le code est dans `src/v2`.
- **Proposition** : Dans la version P1 : la chaîne des prépas réservée aux voies scientifiques ; pour une autre voie, « pas encore relue » sans contenu scientifique. Bloquant avant recette.

## ligne 377 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B213
- **Sujet** : Suites des licences : graphies de l'annexe 2026
- **Mesure** : Relecture, section 4 : 570 licences simples sans mention reliée à l'annexe (LLCER 444 : « civilisation » au singulier dans l'annexe ; STAPS 80 : une graphie par parcours ; information-communication 42 : « Information- communication » ; « Lettres, langues » 4 : aucune). Aucun mécanisme d'alias côté licence (`alias_mention_master.csv` ne sert que les masters).
- **Proposition** : Table d'alias de licence relue, sur le modèle des masters (11360), puis reconstruire.

## ligne 378 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B214
- **Sujet** : Doubles diplômes (suite de B182)
- **Mesure** : `doubles_licences.csv` (27/10) : 258 doubles neufs, 137 « double_licence » lus par le script, 121 « a_relire », tous proposés : ni bloc de domaine, ni mention, ni insertion montrée (164 rattachements d'établissement proposés). Le domaine d'inclusion vient de la mention de la filière (« Chimie, Sciences de la vie » : secteur 70, Maths) et le rangement des deux mentions (physique-chimie, vie) : à aligner à la recopie.
- **Proposition** : Relecture, section 3 ; puis domaine d'inclusion d'un double relu = celui de sa première mention.

## ligne 379 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B215
- **Sujet** : Lignes de `perimetre.json` pour la version P1
- **Mesure** : `tests/test_inclusion_l0.py` (27/10) : `lettres_com` et `sciences_humaines` (CPGE littéraires, lignes L10 à L12) absents de la table `inclusion` ; « enseignement » sans phrase de périmètre ; « enseignement » et « droit » (lignes de mention) posés par `affiche_comme.csv`. Une base L3 n'ouvre pas avec le code v2p tant qu'ils manquent.
- **Proposition** : Avec B180, dans la version P1 : les lignes et la phrase de « Enseignement et éducation », que l'élève peut demander directement (13645).

## ligne 380 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B216
- **Sujet** : Métiers des diplômes neufs du lot
- **Mesure** : Relecture, section 5 : 91 diplômes (20 mentions de licence, 54 parcours de BUT, 17 BTS nouvellement rangés), 397 métiers proposés, 82 d'accès inférieur à bac + 2 (R1). BUT : 535 fiches avec un métier construit, 0 exposé avant relecture.
- **Proposition** : Relecture, section 5 ; R1 appliquée.

## ligne 381 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B217
- **Sujet** : Insertion des licences et BUT
- **Mesure** : `mesures/completude_l3.json` : insertion montrée pour 1 208 des 2 479 licences et 156 des 535 BUT. Causes mesurées sur les 1 271 licences sans : 245 établissement non identifié dans la cartographie Parcoursup, 204 diplôme absent d'InserSup pour l'établissement, 164 rattachement en relecture (doubles, B214), 658 aucun taux diffusé (effectif trop faible).
- **Proposition** : Chiffre national de la mention (déjà construit pour les licences d'avant) à mesurer sur les neuves ; aucun rapprochement par ressemblance.

## ligne 382 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B218
- **Sujet** : Taille et latence de la base L3
- **Mesure** : Base L3 (27/10) : 363 Mo, 30 043 formations (P1 : 288 Mo, 24 975). `mesures/recherches_base_l3.json`, médiane de 5 : domaine éco des licences à Paris 333,7 ms (275,3 sur P1), santé en Bretagne 256,1 ms (204,7), `trouver_formation` « BTS MCO » 171,6 ms (57,1).
- **Proposition** : B195 dans la version P1 ; mesurer `trouver_formation` avant la recette.

## ligne 383 | section : Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (27/10)
- **#** : B219
- **Sujet** : Tests qui lisent la base : ignorés en CI, décor changé par L3
- **Mesure** : Ignorés en CI (base absente), joués en local le 27/10. `test_controles_domaine` (registre) attendait deux lots depuis L2 : corrigé. Comptes remesurés et corrigés : `test_socle_debouches`, `test_domaines`, `test_fil_maths`, `test_metiers` (liens lus 597 -> 1 398). Restent rouges sur la base L3, verts sur la v2p : 7 tests du rendu de `src/v2` dont le témoin a été choisi sur la v2p (`test_metiers_v05` 4, `test_couverture_correctifs_rebanc` 2, `test_metiers_v06_correctif` 1 : mention « sans lien Onisep » qui en a un, réponse « data scientist » jugée fautive, comptes de masters dans le texte) et le plafond de longueur de `test_licence_maths_passe_par_les_masters_et_le_concours` (5 396 caractères pour 5 000, métiers de master relus en 13645). Rouges dès P1 : `test_double_llcer_hors_annexe_reste_en_alarme` (584 alarmes pour 1), `test_doctorat_part_de_masters_pas_de_licences`. `test_eco_gestion_lot1` : 7 erreurs, le code v2p refuse une base aux domaines absents de `perimetre.json` (B180, B215).
- **Proposition** : Dans la version P1 : témoins re-tirés de la base L3 (jamais tapés), plafond de longueur décidé (couper la liste ou relever, sur mesure) ; un test du registre qui ne lit pas la base, ou un job de CI sur une petite base construite.

## ligne 392 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B220
- **Sujet** : Chaînes de procédure du lot pour la version P1
- **Mesure** : Ordre 2026-10-27-1555 et Jarvis (27/10) : chaînes droit, travail social, écoles d'art, IEP écrites en données du lot (`docs/couverture/l4/chaines/`), au format de `src/v2/sante_chaine.json` et `prepas_chaine.json`, pas dans `src/v2` (consigne du lot).
- **Proposition** : Dans la version P1 : les poser dans `src/v2` sous `src_v2_sha`, avec leur lecteur, leurs tests de citation et la recette.

## ligne 393 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B221
- **Sujet** : Types neufs inconnus de `src/v2`
- **Mesure** : Table des types T15 à T25 (27/10) : efts, deust, dn_made, dna, ecole_art, bpjeps, dejeps, fcil, iep, dsp. `outils.verifier_types` refuse d'ouvrir une base qui les porte ; le test d'accès L4 les joue avec le levier `types_figes` (`"types_neufs": true`). Les domaines d'affichage tourisme_hotellerie, transport_logistique, securite sont refusés par le schéma des outils (test d'accès : `domaines.0 : Input should be ...`).
- **Proposition** : Avec B180 et B215, dans la version P1 : TypeFormation et TYPES_PHRASE, domaines d'affichage et phrases de périmètre.

## ligne 394 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B222
- **Sujet** : Rangements spécifiques proposés
- **Mesure** : `specifiques_nsf.csv` (27/10) : 5 types d'un bloc (1 018 formations) et 137 spécialités rapprochées du RNCP (1 960) ; tous proposés : ni bloc de domaine, ni filtre par domaine avant relecture (test d'accès : les six filtres par domaine ne rendent pas les fiches du lot).
- **Proposition** : Relecture L4, sections 1 et 2.

## ligne 395 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B223
- **Sujet** : Formations du lot laissées dehors
- **Mesure** : `mesures/specifiques_dehors.csv` (27/10) : 459 fiches des types du lot (titres pro 202, FCIL 102, CS 86, DEUST 55, DSP 14), sans fiche RNCP de même intitulé ou aux groupes NSF différents ; et 394 « autres » sans type du lot (mise à niveau, CPES, DU, CMI, architecture...).
- **Proposition** : Relecture L4, section 3 ; architecture (ENSA) : domaine d'affichage à décider.

## ligne 396 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B224
- **Sujet** : Insertion des écoles d'ingénieurs : règle du diplôme unique
- **Mesure** : 140 fiches reliées au seul diplôme d'ingénieur InserSup de leur établissement (`diplome_unique_ecole_ingenieur`, proposée, contrôle T-INGENIEUR-UNIQUE) ; 121 sans établissement identifié dans la cartographie, 52 et plus avec plusieurs diplômes d'ingénieur.
- **Proposition** : Relecture L4, section 5.

## ligne 397 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B225
- **Sujet** : Suite et métiers des formations spécifiques
- **Mesure** : `mesures/completude_l4.json` (27/10) : S = 0 et M = 0 pour les 2 977 fiches ; aucune n'est reliée à un diplôme qui porte des métiers (le type calculé `cs` exige un lien `dn:cs`, d'où 0 CS neuf filtrable par `cs`).
- **Proposition** : Table de correspondance Onisep par spécialité (comme `correspondance_for_lot4.csv`), relue ; chaînes (B220) pour les suites.

## ligne 398 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B226
- **Sujet** : Insertion absente des sources ouvertes
- **Mesure** : `mesures/completude_l4.json` : aucune insertion exposée ; EFTS, DN MADE, DNA, écoles d'art, IEP, BPJEPS sans source par formation ; apprentissage (CS, titres pro, DEUST, EFTS) absent des jeux utilisés (InserJeunes local : BTS seuls). La raison écrite est générique (« aucune source d'insertion par formation rattachée pour ce type de formation »).
- **Proposition** : Raison par type (comme `insertion.SANS_SOURCE`) ; mesurer InserJeunes CFA complet pour les CS et titres pro, sans rien combler.

## ligne 399 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B227
- **Sujet** : Recherche : noms et sigles des formations spécifiques
- **Mesure** : Test d'accès L4 (`mesures/ACCES-l4.md`) : sigles DEES, DEASS, DEEJE, DN MADE, BPJEPS, DEUST non reconnus par `trouver_formation` ; « Sciences Po » par `chercher_formations` rend d'abord des « Portail Sciences... » (521 résultats) ; « Responsable en logistique » noyé parmi 119 titres pro.
- **Proposition** : Avec B194 (sigles) dans la version P1 ; mesurer le classement de `chercher_formations` sur ces cas.

## ligne 400 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B228
- **Sujet** : Fiches de type « autre » que les types neufs désignent
- **Mesure** : 13 fiches déjà en base (FCIL de secrétariat médical 7...) gardent leur type et leur rangement validé pour « autre » ; 5 écoles d'ingénieurs en apprentissage et 4 DSP restent « autre » (filière « Autre formation » du jeu apprentissage, préfixe d'intitulé non lu).
- **Proposition** : Relecture L4, section 6 ; retypage avec la version P1.

## ligne 401 | section : Lot L4 de la couverture totale : formations spécifiques (27/10)
- **#** : B229
- **Sujet** : « Droit et maths » (13655)
- **Mesure** : Mesure du 27/10 : aucune double licence Droit-Mathématiques dans Parcoursup 2025 (0 intitulé). `chercher_formations` (licences, domaines droit et maths, « double ») : 0 ; `trouver_formation` « double licence droit mathématiques » : Économie-Mathématiques, Droit-LEA. Doubles voisines : « Droit, Sciences et Innovation » (Paris-Saclay, rangée en maths), « Sciences - Droit » (Sorbonne Université, fiche Chimie, Chimie et Droit après 13655).
- **Proposition** : À dire à Matteo : la double demandée n'existe pas dans les données 2025 ; décider ce que l'outil doit rendre (doubles voisines, ou les deux licences séparées).

## ligne 417 | section : Version P1, v2r (27/10)
- **#** : B230
- **Sujet** : Ouverture du périmètre : une requête par formation sur une vue récursive
- **Mesure** : Base L3, 27/10 : `Perimetre.depuis_base` prenait 175 s (requête par fiche sur `rangement_lu`), la vue entière se lit en 0,9 s ; avec le code v2p, le service aurait mis environ 3 min à démarrer. Corrigé dans le lot (ouverture complète 3,0 s, `mesures/b195_avant_apres_base_l3.json`), test `test_perimetre_s_ouvre_vite`.
- **Proposition** : Fermé. Pour la suite : toute lecture de `rangement_lu` par fiche est à proscrire (vue récursive) ; un contrôle de durée d'ouverture dans la procédure de prod (témoin : `/health` sous 60 s après le démarrage).

## ligne 418 | section : Version P1, v2r (27/10)
- **#** : B231
- **Sujet** : C5 ne lisait plus une énumération de masters quand le vocabulaire des métiers change
- **Mesure** : Base L3, 27/10 : « application » entre dans le vocabulaire des métiers, le texte est mis au singulier et la forme « MATHEMATIQUES ET APPLICATIONS » ne s'y lisait plus ; C5 ne voyait plus la fausse « formation minimale » du master Informatique dans la réponse de prod data scientist (`test_metiers_v05`). Corrigé : formes de diplôme et textes de l'outil au même singulier, levier `diplomes_au_pluriel` ; 71 sur 71 sur la base v2p, 70 et 1 ignoré sur L3.
- **Proposition** : Fermé. Le même défaut peut toucher toute forme lue à travers `_norme_c5` : un test par lexique tiré de la base à chaque base neuve.

## ligne 419 | section : Version P1, v2r (27/10)
- **#** : B232
- **Sujet** : Longueur de la sortie `metiers` d'une licence
- **Mesure** : Base L3 : « licence Mathématiques » 5 396 caractères (moins de 5 000 en v2p), par les métiers des masters relus en 13645. Plafond du test relevé à 5 500 (la v0.4 jugeait 6 094 trop long).
- **Proposition** : Décidé (13687) : plafond relevé à 5 500.

## ligne 420 | section : Version P1, v2r (27/10)
- **#** : B233
- **Sujet** : Sigles qui se coupent à la normalisation
- **Mesure** : `normaliser` sépare lettres et chiffres et retire « & » : « SP3S », « MT2E », « R&T » deviennent plusieurs mots, qu'aucune table de sigles ne lit d'un bloc (relevé en écrivant la table B194, 27/10).
- **Proposition** : Lire un sigle avant la normalisation (forme brute), à mesurer sur le test d'accès ; T11 de la recette (« BTS SP3S ou BTS ESF ») le montrera.

## ligne 421 | section : Version P1, v2r (27/10)
- **#** : B234
- **Sujet** : `metiers` refuse les BTSA par leur nom
- **Mesure** : « BTSA ACSE », « BTSA Analyse, conduite et stratégie de l'entreprise agricole » et la même mention précédée de « BTS » rendent « précise le niveau et la mention » (27/10, base L3) : antérieur au dépliage des sigles, qui n'y change rien.
- **Proposition** : Mesurer quels noeuds `dn:bts:` portent les BTSA et leur libellé ; même mécanisme que le lot 4 si besoin.

## ligne 422 | section : Version P1, v2r (27/10)
- **#** : B235
- **Sujet** : « en détail » pour les 17 domaines
- **Mesure** : Phrase de périmètre sur la base L3 (relecture P1, section 2) : tous les domaines couverts « en détail », alors que les types du lot L4 (écoles spécifiques, DN MADE, écoles d'art) arrivent en P2.
- **Proposition** : Décidé (13687) : phrase fixe « Les écoles spécifiques (art, architecture, et d'autres écoles post-bac) ne sont pas encore toutes dans tes sources » (`perimetre.json`, `fixe_p1`), **à retirer en P2** quand les types du lot L4 entrent.

## ligne 423 | section : Version P1, v2r (27/10)
- **#** : B236
- **Sujet** : Témoin négatif de la ligne de source Onisep
- **Mesure** : Aucune des 659 mentions de la base L3 ne cite le ministère sans l'Onisep (`docs/couverture/p1/temoins_b219.py`, 27/10) ; « licence Sciences biomédicales » est reliée depuis 13645. La moitié négative du test est ignorée sur L3, jouée sur la base v2p.
- **Proposition** : Garder la base v2p comme décor de ce test, ou un décor construit (petite base) dans la CI, avec B219.

## ligne 424 | section : Version P1, v2r (27/10)
- **#** : B237
- **Sujet** : 584 licences sans mention de l'annexe, 570 dans le rapport L3
- **Mesure** : Compte `licences_sans_mention_annexe` de la construction L3 : 584 ; RAPPORT-L3 (section 3) mesure 570 licences simples sans graphie de l'annexe. Les alarmes ne sont pas gardées dans la base : l'écart de 14 n'est pas expliqué.
- **Proposition** : À rapprocher à la reconstruction (B213), en gardant la liste des alarmes dans le manifeste.

## ligne 425 | section : Version P1, v2r (27/10)
- **#** : B238
- **Sujet** : Mécanismes devenus muets sur la base L3
- **Mesure** : Aucun domaine non couvert : la note de R3 et les exemples de formations rattachées (B132) ne peuvent plus se produire ; le levier `perimetre_sans_rattaches` n'a plus rien à retirer, son témoin est retiré de `test_eco_gestion_lot1` (il serait vert sans rien prouver) ; la note et la phrase restent gardées par un test sur un périmètre construit.
- **Proposition** : Rien à faire tant que tous les domaines sont couverts ; les rallumer si un domaine redevient non couvert (P2 pour les types neufs).

## ligne 426 | section : Version P1, v2r (27/10)
- **#** : B239
- **Sujet** : La fiche « Comment je fonctionne » bloque le démarrage sur la base L3
- **Mesure** : 27/10, hors ligne : `verifier_empreintes` refuse la base L3, « la fiche cite 3345 formations, la base en range 4002 » (contrôle de Matteo 12283 : fiches distinctes rangées en principal en maths, info et santé). La fiche dit aussi « trois domaines : les maths, l'informatique et la santé » (01, faux depuis la v2p) et, hors P1, « tes messages sont transmis au modèle par Mistral » (05) alors que le cerveau est chez Scaleway depuis le 20/10. Sur L3 : 29 649 fiches distinctes rangées en principal dans les 17 domaines, 30 043 formations. Tests rouges en local pour cette seule raison : `test_vraie_base_acceptee`, `test_seule_la_v2r_demarre_sur_ce_code`, `test_fiche_cite_le_compte_de_la_base_servie`, `test_demarrage_v2r_refuse_une_fiche_au_compte_faux`, `test_empreintes_de_la_v2r_egales_a_attendu`.
- **Proposition** : Réponses de Jarvis du 27/10 : compte de la fiche sur les 17 domaines, fait (29 649 sur la base L3, `src/v2/connaissance.py`, tests `test_compte_de_la_fiche_*`) ; 01, 02 et 05 en brouillon dans `docs/couverture/p1/RELECTURE-p1.md` (05 corrigé avec P1 : Scaleway principal, Mistral en secours, info fausse sur le traitement des données sinon) ; index recalculé sur le go de Matteo, commande et coût (0,013 USD au plus) dans la même relecture. Bloquant avant l'éclaireur. **Fait le 28/10 (13687)** : textes 01, 02, 05 recopiés (`docs/couverture/p1/recopier_fiche_13687.py`) ; 05 cite la doc officielle de Scaleway (https://raw.githubusercontent.com/scaleway/docs-content/main/pages/generative-apis/reference-content/data-privacy.mdx, validation du 03/10/2025 : rétention zéro par défaut, pas d'entraînement, jusqu'à deux semaines en cas d'erreur 500 ou d'abus) ; index recalculé (84 394 jetons, 0,0084 USD) ; corpus 7854a6a1a048 ; rappel G6 servi 18/25 inchangé, hors corpus 5/5, seuil 0,82 ; repli lexical 15/25 -> 14/25 (G6-ADM-04, section attendue de la 4e à la 5e place).

## ligne 427 | section : Version P1, v2r (27/10)
- **#** : B201 (suite)
- **Sujet** : Priorité haute pour P2 (Jarvis, 28/10) : MEEF 1er degré vers professeur des écoles
- **Mesure** : **P2, 28/10 : proposé, en relecture.** Deux pages officielles relevées (devenirenseignant.gouv.fr, 28/10 : CRPE, professeur des écoles ; sha dans `releves.json`), voie posée sur le modèle du CAPES (11546) par `docs/couverture/p2/b201_releve_crpe.py` : masters MEEF 1er degré (une mention, 169 masters) -> concours externe CRPE (bac+5 en 2026 et 2027) -> professeur/e des écoles (MET.557, Onisep), et faits d'accès du CRPE (bac+3 depuis 2026) ; tout au statut « propose » (rien de montré avant Matteo). Licences non reliées (reco de Jarvis : la règle « le CRPE est ouvert à tout titulaire d'une licence » dans la fiche du concours, pas le métier sur chaque licence).
- **Proposition** : Relecture groupée P2.

## ligne 428 | section : Version P1, v2r (27/10)
- **#** : B201 (suite, avant P2)
- **Sujet** : Priorité haute pour P2 (Jarvis, 28/10) : MEEF 1er degré vers professeur des écoles
- **Mesure** : Éclaireur P1 du 28/10 (`results/demo/2026-10-28-p1-eclaireur/RAPPORT.md`) : à « je veux devenir prof des écoles », `metiers` rend « pas encore relié » et la réponse ne cite pas les masters MEEF 1er degré (K6 des questions L3 lu « cause hors de P1 »). Question très fréquente.
- **Proposition** : Rapprochement des 98 mentions de master sans métier (B201), à commencer par MEEF 1er degré vers professeur des écoles, relu par Matteo.

## ligne 433 | section : Version P1, v2r (27/10)
- **#** : #
- **Sujet** : Sujet
- **Mesure** : Mesure
- **Proposition** : Proposition

## ligne 435 | section : Version P1, v2r (27/10)
- **#** : B240
- **Sujet** : **Priorité haute pour P2 (Jarvis, 28/10)** : la recherche par commune exclut les campus à l'étranger d'un établissement nommé
- **Mesure** : Banc éco, E12 (Dauphine) : le modèle appelle `trouver_formation` avec `commune: Paris` ; rejoué hors ligne (`diag_e12_hors_ligne.json`), la v2p comme la v2r rendent alors les 4 voies parisiennes sans psup:25818 ni psup:25819 (Londres, Madrid) ; sans commune, les deux les rendent. Même rouge au banc v2p du 26/10. K7 inscrit « rouge, cause hors P1, mesurée » (avenant 13). Dauphine passe avant janvier.
- **Proposition** : Quand un établissement est nommé, rendre aussi ses fiches hors de la commune demandée (ou signaler qu'il en a ailleurs) ; témoin : E12 hors ligne, Londres et Madrid rendus.

## ligne 436 | section : Version P1, v2r (27/10)
- **#** : B241
- **Sujet** : Coût généralisé depuis quelques fiches
- **Mesure** : Vertical, V-SAN-20.0 (erreur de fait classée, D1a) : « les formations paramédicales publiques coûtent entre 0 et 175 € par an », tiré de 3 fiches lues ; psup:26013 (ergothérapie, Université Paris 12, publique) est à 1 709 € par an dans la base L3. Le vérificateur ne voit pas une fourchette généralisée (chaque nombre est adossé).
- **Proposition** : Un contrôle de généralisation (« les formations X coûtent entre a et b ») contre l'ensemble interrogé, ou une consigne ; à mesurer sur ce tour. Même famille (décision de Jarvis, 28/10) : en tête d'une réponse, une borne fausse au regard de la liste qui suit (BTS électrotechnique à Marseille : « 2 sur 3 dans le meilleur des cas » au rejeu court, « 5 à 7 sur 10 à 6 mois » au témoin de prod, alors que le CFA de la bourse du travail est à 3 sur 4 ; `results/demo/2026-10-28-v2r-rejeu-fusion/RAPPORT.md`, `results/demo/2026-10-28-v2r-prod-temoins/RAPPORT.md`).

## ligne 437 | section : Version P1, v2r (27/10)
- **#** : B242
- **Sujet** : Doubles licences en rangement proposé invisibles au filtre par domaine
- **Mesure** : Questions neuves, L2 : « une seule double licence droit-LEA dans mes sources » ; la base L3 en porte 13 (filière LEA, trouvées à l'éclaireur sans filtre de domaine). Les doubles proposés (B214) n'ont pas de rangement principal relu, donc pas de domaine. Erreur de fait, lue à côté (le banc des questions neuves n'est pas jugé).
- **Proposition** : Avec B214 : domaine des doubles relus ; en attendant, une note de recherche « des doubles licences peuvent manquer à un filtre par domaine ».

## ligne 438 | section : Version P1, v2r (27/10)
- **#** : B243
- **Sujet** : Identifiant brut dans le texte rendu
- **Mesure** : Questions neuves, M7 : « [[mm:1406214EXJZQ] » et « [[mm:1502587X3DJZ] » (crochet fermant manquant) laissés dans la réponse ; même forme au vertical de la v2p le 26/10 (V-SAN-05, « [psup:48327] »).
- **Proposition** : La garde de rendu (B174) retire aussi un marqueur de citation mal fermé ; témoin : M7.

## ligne 439 | section : Version P1, v2r (27/10)
- **#** : B244
- **Sujet** : Fausse alerte de C5 sur « analyste »
- **Mesure** : Banc éco, E8 : `garantie_metiers` fausse, C5 lit « analyste » comme le métier « psychanalyste » (lexique des métiers de la base L3) ; phrase gardée, aucun chiffre en cause.
- **Proposition** : Forme exclue du lexique de C5 (`metiers_formes_exclues.json`, liste relue) ou correspondance au mot entier ; à mesurer.

## ligne 440 | section : Version P1, v2r (27/10)
- **#** : B245
- **Sujet** : Sigles de B194 : une lecture égale au sigle ne rencontre aucune formation
- **Mesure** : Suite du 28/10 sur l'arbre fusionné (`results/demo/2026-10-28-v2r-rejeu-fusion/SUITE.md`) : `test_v2::test_chaque_lecture_de_sigle_rencontre_la_base` rouge sur la base L3 comme sur la v2p, avant et après la fusion de `main` ; 29 des sigles de `src/v2/sigles.json` gardent une lecture égale au sigle (« mco », « ndrc », « geii », « gmp »...), aucune fiche de la base n'a ce mot (elles portent le nom long, que l'autre lecture trouve). Effet sur une recherche : non mesuré.
- **Proposition** : Lire comment `trouver_formation` combine les lectures (une lecture vide est-elle inerte ?), puis retirer la lecture égale au sigle ou exclure ce cas du test, avec la raison ; P2.

## ligne 441 | section : Version P1, v2r (27/10)
- **#** : B246
- **Sujet** : Témoins figés sur les comptes de la base v2p
- **Mesure** : Même suite : 5 tests rouges sur la base L3 au chemin par défaut, verts sur la v2p (`test_forme_pipeline` g7 : 6 530 formations ; `test_lot_insertion` d1 : 142 et 11 masters sans ligne ; `test_metiers_v06_prototype` : 1 560 + 880 + 37 identifiants, et un couple C5 « master Mathématiques et applications » ; `test_visite_de_la_base` : plafond de 16 Mo pour 31,8 Mo). La CI, sans base, les ignore.
- **Proposition** : Re-tirer chaque témoin sur la base servie (compte recompté et cité, comme en P1, `RAPPORT-P1.md` section 4) ; lire le couple C5 avant de le classer décor.  P2 (28/10, base L4) : même famille, 4 de plus, rouges en local et étrangers à B240 (rouges aussi sous `ailleurs_ignore`) : `test_c3_types_lus_dans_la_base` (8 types du lot L4 en plus), `test_c5_levier_types_figes` (autre 1 452 pour 599), `test_ex_aequo_caches_signales_et_options_montrees` (964 pour 881), `test_m2_table_reproductible_depuis_la_base` (`src/v2/sigles_base.json` à régénérer sur la base P2 : apt, fifa... en plus) ; et `test_domaines_filtre_le_principal_et_decompte_par_type` (201 licences pour 182 ; rouge aussi avec le code de la fusion 78426391 sur la même base, levier `types_figes`) ; et `test_double_llcer_hors_annexe_reste_en_alarme` (psup:24026 relié depuis la recopie de 13655 sur la base L4 ; base non modifiée par P2).

## ligne 457 | section : Train P2, v2s (28/10)
- **#** : B221 (P2)
- **Sujet** : Types neufs inconnus de `src/v2`
- **Mesure** : **Fait le 28/10** : `TypeFormationL4` (v2s seulement, `Outils(l4=True)`, `avec_l4`), libellés dans `TYPES_PHRASE`, trois schémas à leur place ; catalogue de la v2r inchangé à l'octet (e302e7365452, relevé sur `git archive` de 78426391). Test d'accès P2 sans levier (`docs/couverture/p2/spec_acces_p2.json`) : la base L4 ouvre (4,4 s), 99 cas, 53 VERT, 46 PRÉ-EXISTANT, 0 ROUGE neuf ; les 8 filtres par type rendent toutes les fiches du type (efts 450 ... dejeps 3). Domaines tourisme_hotellerie, transport_logistique, securite : déjà ouverts par P1 (596, 256 et 122 BTS). « fcil » et « dsp » : aucune fiche sur la base L4, hors de l'énumération (`tests/test_v2s_p2.py`). Les filtres par domaine rendent 0 fiche du lot : B222 (rangements proposés, relecture L4 sections 1 et 2 chez Matteo).
- **Proposition** : Fermé pour les types.

## ligne 458 | section : Train P2, v2s (28/10)
- **#** : B260
- **Sujet** : Note PASS-LAS malgré un filtre de types qui les écarte
- **Mesure** : Test d'accès P2 du 28/10 : `chercher_formations` « pharmacie » avec types ["deust"] rendait les DEUST préparateur en pharmacie précédés de « Lu comme une demande de PASS ou LAS : on n'entre pas directement en médecine, pharmacie [...] après le bac ».
- **Proposition** : **Fait le 28/10** : la note ne part plus quand le filtre de types ne contient ni PASS ni LAS ; levier `note_sante_sur_types`, test `test_deust_pharmacie_sans_note_pass_las` (et la note reste sans filtre).

## ligne 459 | section : Train P2, v2s (28/10)
- **#** : B240 (P2)
- **Sujet** : Recherche par commune : campus à l'étranger du même établissement
- **Mesure** : **Fait le 28/10** (`trouver_formation`) : avec une commune, les fiches à l'étranger (lieu en département 99) du même établissement Paysage qu'une fiche montrée, toutes deux au score plein, sont signalées en une ligne et rendues (ids citables) ; levier `ailleurs_ignore`. E12 hors ligne (base L4) : psup:25818 et psup:25819 rendus, absents sous le levier. Sur 171 appels réels avec commune des bancs d'octobre : 2 reçoivent la ligne (les deux Dauphine), médiane 10,1 ms contre 9,9 (`docs/couverture/p2/mesures/b240_appels_reels.json`). Variante écartée sur mesure : le signal étendu à toute commune hors de la demande partait sur 30 appels sur 171 (« BUT informatique » à Montreuil : Orsay, Cergy, Fontainebleau). Témoin positif sur le banc : E12 à la recette P2.
- **Proposition** : Fermé côté outil ; reste B262.

## ligne 460 | section : Train P2, v2s (28/10)
- **#** : B212 (P2)
- **Sujet** : CPGE littéraire et chaîne scientifique
- **Mesure** : Vérifié le 28/10 sur la branche (main fusionné) : traité en P1 (`docs/couverture/p1/RAPPORT-P1.md`, section 1), tests `tests/test_v2r_p1.py::test_cpge_litteraire_sans_chaine_scientifique` et `test_cpge_scientifique_garde_sa_chaine`.
- **Proposition** : Fermé (P1).

## ligne 461 | section : Train P2, v2s (28/10)
- **#** : B229 (P2)
- **Sujet** : « Droit et maths »
- **Mesure** : Relecture L4, 13693 a : « constat compris » (la double Droit-Mathématiques n'existe pas dans Parcoursup 2025). L'outil rend les doubles voisines et les deux licences séparées, sans rien inventer (test d'accès L4).
- **Proposition** : Fermé : rien à changer dans l'outil.

## ligne 462 | section : Train P2, v2s (28/10)
- **#** : B262
- **Sujet** : Campus à l'étranger sans clé d'établissement, et `chercher_formations`
- **Mesure** : 28/10, base L4 : 21 fiches à l'étranger, 3 seulement ont un identifiant Paysage (Dauphine Londres et Madrid, EM Normandie Oxford) ; ESSEC Singapour et Rabat, TBS Barcelone et Casablanca, ESSCA Budapest et Malaga... n'ont aucune clé qui les relie à leur établissement en France (UAI et nom différents). `chercher_formations` avec `communes` n'a pas le signal de B240 : 1 appel réel sur 150 relève du même trou (« écoles de commerce », Paris).
- **Proposition** : Une clé relue (table établissement -> campus à l'étranger, ~18 lignes), jamais un rapprochement par le nom ; puis le même signal dans `chercher_formations`. Décision de Jarvis (28/10) : dans P2, en fin de liste après les bugs de recette ; chaque ligne avec sa source (page officielle de l'école), relue par Jarvis.

## ligne 463 | section : Train P2, v2s (28/10)
- **#** : B242 (P2)
- **Sujet** : Doubles licences invisibles au filtre par domaine
- **Mesure** : **Réglé par les données, 28/10** : sur la base L4 (relecture 13655 recopiée), l'appel du modèle de L2 (`chercher_formations`, domaines droit, « LEA », licences) rend les 13 doubles droit-LEA de la base, et « langues » aussi (script `docs/couverture/p2/mesures/b242_rejouer.py`). Doubles encore en rangement proposé sur L4 : 2 (psup:19206, psup:28459), tranchées en 13712 (6 bis).
- **Proposition** : Fermé ; témoin à la recette (L2).

## ligne 464 | section : Train P2, v2s (28/10)
- **#** : B243 (P2)
- **Sujet** : Marqueur `[[id]` mal fermé laissé dans la réponse
- **Mesure** : Recette P1, M7 : le modèle écrit « [[mm:1406214EXJZQ] » (un seul crochet fermant), la désignation ne lit que « [[id]] » et le marqueur reste dans `reponse_rendue`. Le mécanisme est dans la lecture des marqueurs (`src/v2/designation.py`), que Claudette 2 édite pour le vérificateur des chiffres.
- **Proposition** : Lire « [[id] » comme un marqueur (même id valide, même rendu) ; à placer avec Claudette 2 (arbitrage de Jarvis demandé le 28/10).

## ligne 465 | section : Train P2, v2s (28/10)
- **#** : B241 (P2)
- **Sujet** : Fourchettes et bornes généralisées depuis quelques fiches
- **Mesure** : **Fait le 28/10** (décision de Jarvis : informer le modèle de l'ensemble, pas de contrôle de prose) : `chercher_formations` rend, sur TOUTES les fiches de la recherche (pas seulement les listées), min, max et nombre de fiches renseignées du coût de scolarité annuel et du taux d'accès 2025, avec la fiche de chaque borne ; `lire_fiche` à plusieurs fiches rend les bornes des fiches lues (coût, taux d'accès, taux d'emploi à 6 et 12 mois). Valeurs structurées : ensemble `ens:<8 hex>` (clés `champ:min`, `champ:max`, `champ:n`, portée « ensemble : sur les N formations de cette recherche, n renseignées ») et les fiches aux bornes (leur id, leur clé). Levier `bornes_ignorees`. Témoins hors ligne, base L4 : V-SAN-20.0 (diplômes paramédicaux publics) de 150 à 4 500 € sur 37 fiches renseignées, psup:26013 à 1 709 € dans l'ensemble (contredit « 0 à 175 € ») ; BTS de Marseille, taux d'emploi à 12 mois de 58 à 73 %, la borne haute est le CFA (psup_app:18218). Recherche : 59 à 262 ms. Constat de données : un IFSI public à 8 200 € par an (psup:23245), rendu tel quel.
- **Proposition** : Fermé côté outil ; témoins au banc (V-SAN-20, T9) ; format transmis à Claudette 2 pour la désignation.

## ligne 466 | section : Train P2, v2s (28/10)
- **#** : B220 (P2)
- **Sujet** : Chaînes de procédure du lot L4
- **Mesure** : **Fait le 28/10** : les quatre chaînes (travail social, écoles d'art, IEP, droit) déplacées dans `src/v2` (régénérées à l'octet par `construire_chaines.py` depuis les bruts), lues par `src/v2/chaines_l4.py` ; `suites` d'une fiche EFTS, DN MADE, DNA, école d'art ou IEP rend sa chaîne ; `metiers` l'ajoute après sa sortie ; `suites` d'une licence Droit (fiche ou mention) garde les suites officielles et ajoute la chaîne du droit (CRFPA, ENM). Chaque règle est un enregistrement citable `[[l-...]]` (citation verbatim, source, article), rendu par `rendre_citations_v06`. Levier `chaines_l4_ignorees`.
- **Proposition** : Fermé ; à jouer au banc (questions L4).

## ligne 467 | section : Train P2, v2s (28/10)
- **#** : B244 (P2)
- **Sujet** : C5 lit « analyste » comme psychanalyste
- **Mesure** : Base L4, 28/10 : la forme « ANALYSTE » du lexique de C5 résout vers MET.279 (psychanalyste), synonyme Onisep ; correspondance au mot entier, ce n'est pas un défaut de découpage. Réponses de la recette P1 : 4 sur 91 emploient « analyste » au sens courant (analyste de crédit, financier), aucune ne parle de psychanalyste.
- **Proposition** : **Fait le 28/10** (validé par Jarvis, contrat M5) : « ANALYSTE » dans `src/v2/metiers_formes_exclues.json`, motif et mesure écrits ; test `test_c5_ne_lit_plus_analyste_comme_psychanalyste` (le levier `pluriels_et_formes` le fait revenir).

## ligne 468 | section : Train P2, v2s (28/10)
- **#** : B245 (P2)
- **Sujet** : Sigles : lecture égale au sigle sans fiche
- **Mesure** : **Fait le 28/10** (test seul, aucun changement de code) : la lecture égale au sigle est le mot de l'élève, gardée pour les fiches qui l'écrivent (16 des 45 sigles qui la portent en rencontrent : IUT, INSA, PASS, LAS...) ; pour les 29 autres elle est inerte, les lectures d'un terme se combinant par OU. `test_chaque_lecture_de_sigle_rencontre_la_base` l'exclut avec sa raison ; `test_lecture_egale_au_sigle_inerte_quand_aucune_fiche_ne_l_ecrit` le prouve (mêmes candidats sans elle sur les 29), avec un contrôle positif tiré de la base (un sigle dont la lecture littérale trouve des fiches que les autres lectures ne trouvent pas : le retrait s'y voit).
- **Proposition** : Fermé.

## ligne 469 | section : Train P2, v2s (28/10)
- **#** : B264
- **Sujet** : Règle de type T25 (DSP) inerte : caractère de retour arrière dans son motif
- **Mesure** : Diff de la base P2 du 28/10 : 11 fiches retypées sur les 13 de 13712 (section 6), les 2 DSP (psup:32300, psup_app:49935) restées « autre ». Cause : le motif de T25 dans `data/reference/types_etape_c.csv` portait l'octet 0x08 au lieu de « \b » (écrit au lot L4 sans chaîne brute) ; la règle n'a jamais rien typé, aucune fiche « dsp » sur la base L4. Seule table touchée (recherche des octets de contrôle dans `data/reference`, 28/10).
- **Proposition** : **Réparé le 28/10** (« ^DSP\b ») ; test `test_aucun_caractere_de_controle_dans_les_tables_de_reference` ; « fcil » et « dsp » filtrables en v2s.

## ligne 470 | section : Train P2, v2s (28/10)
- **#** : B225 (P2)
- **Sujet** : Suite et métiers des formations spécifiques
- **Mesure** : **Proposé le 28/10, en relecture** (`docs/couverture/p2/RELECTURE-p2.md`, section 2) : formation Onisep par filière (`b225_mesure_for.py`) : par le libellé pour un diplôme national (EFTS 450 fiches, DN MADE 329, CS 486, DEUST 100, titres pro 71, DEJEPS 3), par l'UAI pour un diplôme d'école (IEP 23 unanimes) ; DNA : les 3 options, aucune choisie ; sans formation Onisep : BPJEPS (absent du fichier Onisep de l'enseignement supérieur), écoles d'art, écoles d'ingénieurs (spécialité : 13712 section 4, autre table), 367 CS. 1 400 fiches proposées avec des métiers Onisep. 69 filières versées dans `correspondance_for_lot4.csv` au statut « propose » (`b225_ecrire_table.py`), types ajoutés à `TYPES_LOT4` et à `LIBELLES_RELIES`. Première passe écartée sur mesure : la règle du lot L4 rattachait des BPJEPS à des FOR de DEJEPS (même type Onisep).
- **Proposition** : Recopie de la réponse de Matteo (R1 comprise), reconstruction, puis témoins au banc.

