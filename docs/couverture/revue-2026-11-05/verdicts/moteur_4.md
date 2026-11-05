# Tranche moteur_4 (81 entrées), dépôt OrientIA, fichier backlog sur origin/main

## ligne 471 | section : Train P2, v2s (28/10)
- **#** : B217 (P2)
- **Sujet** : Insertion des doubles de L3, lien par lien (13693 b)
- **Mesure** : **Proposé le 28/10, en relecture** (section 3) : 164 liens ; 26 licences avec un DU nommé (reco valider : le diplôme national est celui de la ligne InserSup) ; 95 doubles licences et 43 doubles diplômes au second diplôme non nommé (reco garder caché).
- **Proposition** : Recopie dans `liens_releves.csv` après réponse.

## ligne 472 | section : Train P2, v2s (28/10)
- **#** : B262 (P2)
- **Sujet** : Table des campus à l'étranger
- **Mesure** : **Validée par Jarvis le 28/10** (sha et extraits revérifiés de son côté), recopiée (statut valide, relecteur) ; **Proposée le 28/10 à Jarvis** : `data/reference/domaines/campus_etranger.csv` (`b262_table_campus.py`, pages archivées et extraits relus) ; 8 reliés (ESSEC x3, EM Normandie, ESSCA x2, EIGSI x2), 10 non reliés avec leur raison (TBS sans Paysage en base, Y Schools sans page officielle, IFSI de Monaco, lycée français de Rabat x4, Papeete). La construction pose l'identifiant Paysage des lignes validées (`graphe_debouches.campus_etranger`).
- **Proposition** : Validation de Jarvis, reconstruction.

## ligne 473 | section : Train P2, v2s (28/10)
- **#** : B265
- **Sujet** : Papeete rangé « Etranger »
- **Mesure** : Base L4, 28/10 : psup:41055 (DN MADE, Centre des métiers d'art de Papeete) a son lieu en département 99 « Etranger » ; la Polynésie française est une collectivité française. Origine du lieu : à mesurer (brut Parcoursup ou géocodage).
- **Proposition** : Mesurer combien de fiches d'outre-mer sont en 99 ; corriger à la source du lieu.

## ligne 474 | section : Train P2, v2s (28/10)
- **#** : B232 (P2, fait)
- **Sujet** : Sortie de `metiers` bornée par construction
- **Mesure** : **Fait le 28/10** (forme validée par Jarvis) : les métiers des masters compatibles d'une licence regroupés par grand domaine du ROME 4.0 (France Travail, `src/v2/rome_familles.json`, 14 libellés tirés du brut verrouillé par `b232_rome_familles.py`), 3 représentants par famille, chacun avec un master qui y mène (couple citable), triés par le nombre de masters qui y mènent, puis métier direct de la licence d'abord, puis libellé ; paramètre `famille` (v2s seulement) pour la liste complète ; levier `metiers_non_regroupes`. Base P2 passe 2, en caractères : licence Mathématiques 6 750 -> 4 061 (8 familles), Informatique 11 750 -> 5 695 (11), Droit 9 722 -> 3 722 (9), Économie 16 134 -> 5 297 (12), Sciences de la vie 8 726 -> 4 686 (8). Témoin (`docs/couverture/p2/mesures/b232_temoin.json`) : 63 couples (licence, métier) nommés dans la recette P1, 41 visibles dans la sortie bornée, 63 atteignables en un appel avec `famille`. Jetons d'entrée : à l'éclaireur P2.
- **Proposition** : Fermé ; deux licences au-delà de 9 familles (Informatique 11, Économie 12) signalées à Jarvis.

## ligne 475 | section : Train P2, v2s (28/10)
- **#** : B232 (P2)
- **Sujet** : Longueur de la sortie `metiers` d'une licence
- **Mesure** : Mesure du 28/10 (`metiers`, mention) : licence Mathématiques 6 750 caractères, Informatique 11 750, Droit 9 722, identiques sur la base L4 et sur la base P2 passe 2 : la croissance vient de la base L4 (5 396 sur L3), pas du code de P2 ; au-dessus des 6 094 que la v0.4 jugeait trop longs. Le test du plafond (5 500) joue un autre décor (`outils_relus`).
- **Proposition** : Décision de Jarvis : couper la liste (changement de sortie, mesuré au banc) ou relever le plafond.

## ligne 476 | section : Train P2, v2s (28/10)
- **#** : B236 (P2)
- **Sujet** : Témoin négatif de la ligne de source Onisep
- **Mesure** : Base P2 passe 2, 28/10 (`docs/couverture/p1/temoins_b219.py`) : 0 des 748 mentions ne cite le ministère sans l'Onisep, comme sur L3. La moitié négative du test reste sans témoin possible sur la base servie.
- **Proposition** : Fermé pour P2 : décor de la base v2p gardé pour cette moitié (statu quo de P1) ; un décor construit si un jour la CI a une base.

## ligne 477 | section : Train P2, v2s (28/10)
- **#** : B219 (P2)
- **Sujet** : Tests qui lisent la base, ignorés en CI
- **Mesure** : 28/10 : une CI sur une petite base construite est impossible (bruts hors git) ; P2 a re-tiré ou ouvert ses propres tests sur la base (tests/test_v2s_p2.py, joués sur L4 et P2).
- **Proposition** : Fermé pour P2 : la suite complète locale, au tour, est un prérequis écrit de la recette (PLAN-recette-p2, section 1) ; les témoins figés restent B246.

## ligne 478 | section : Train P2, v2s (28/10)
- **#** : B263 (P2, recopie)
- **Sujet** : Les 459 dehors : réponse de Matteo
- **Mesure** : **Recopiée le 28/10** (13739, `docs/couverture/p2/recopier_relecture_13739.py`) : 75 lignes de `specifiques_nsf.csv` validées, dont les 28 choix de Jarvis ; 219 fiches avec un domaine (3 postes décidés, dont Droit pour les deux assistants juridiques), 240 « domaine non précisé » (nomenclature « aucun »). Mécanisme (précision de Matteo : étiquette INTERNE, jamais dite à l'élève) : raison d'inclusion « non_precise », aucun rangement, fiche marquée `domaine_non_precise` et exemptée de T-PRINCIPAL elle seule, écartée de la phrase de périmètre (`src/v2/perimetre.py`), domaine None dans les trames du front. Trouvé en régénérant la liste L4 : 4 fiches d'apprentissage sans ligne (une espace contre deux dans la spécialité) : espaces normés dans la clé (`specifiques.specialite`). Liste L4 : 3 437 fiches, seules les 394 « autres » restent dehors (B267).
- **Proposition** : Construction finale ; contrôles au vert.

## ligne 479 | section : Train P2, v2s (28/10)
- **#** : B268
- **Sujet** : Écoles d'ingénieurs sans métier relié
- **Mesure** : B225, 28/10 : les 545 fiches d'écoles d'ingénieurs n'ont aucune formation Onisep par la règle (diplôme d'école) : le plus gros trou des métiers du lot (Jarvis, 13739). Piste : métiers par la spécialité du diplôme d'ingénieur (relecture L4, section 4, `mesures/specialites_ingenieur.csv`).
- **Proposition** : P3, sauf mesure contraire.

## ligne 480 | section : Train P2, v2s (28/10)
- **#** : B225 (P2, textes)
- **Sujet** : « Aucun métier relié » jamais montré tel quel à l'élève (13739)
- **Mesure** : **Fait le 28/10** (textes validés par Jarvis, à valider par Matteo avec trois réponses rendues de la recette) : `metiers.PAS_DE_METIERS` côté formation, `METIER_SANS_FORMATION` côté métier : information interne et consigne (ce que la formation prépare, ses suites, fiche Onisep ou conseiller ; ni base, ni relecture, ni « relié »).
- **Proposition** : Validation de Matteo à la recette.

## ligne 481 | section : Train P2, v2s (28/10)
- **#** : B269
- **Sujet** : Liste des homonymes de `metiers` : « relié à ma base »
- **Mesure** : 28/10 : quand un nom désigne plusieurs fiches Onisep, la sortie listait « - X : relié à ma base » / « pas encore relié à ma base » (`metiers.vers_parcours`).
- **Proposition** : **Fait le 28/10** (textes validés par Jarvis) : « des formations y mènent dans les sources de Clairière (appelle metiers avec ce nom exact) » / « aucune formation dans les sources de Clairière pour ce métier (information interne ; pour l'élève, la fiche Onisep du métier ou un conseiller) ».

## ligne 482 | section : Train P2, v2s (28/10)
- **#** : B266
- **Sujet** : Fiches TBS Education en France sans identifiant Paysage
- **Mesure** : B262, 28/10 : les fiches de TBS en France (« TBS Education - Toulouse Business School », « Toulouse Business School - Campus de Paris ») ne portent aucun identifiant Paysage dans la base (cartographie Parcoursup) ; leurs campus de Barcelone et de Casablanca ne peuvent donc pas être reliés (cause du non-relié TBS, relu par Jarvis).
- **Proposition** : Mesurer la cartographie Parcoursup de ces fiches ; une source de l'identifiant (Paysage) ou une ligne relue, jamais un rapprochement par le nom.

## ligne 483 | section : Train P2, v2s (28/10)
- **#** : B267
- **Sujet** : Les 394 fiches « autres » encore dehors
- **Mesure** : Lot L4 (27/10) : 394 fiches hors des types du lot (mises à niveau, CPES, DU, CMI, architecture...), `dehors` de `ecrire_listes_l4.py` (« hors_lot:sans_ligne »). Jarvis (13736, 28/10) : elles suivront la même voie que B263.
- **Proposition** : Même mécanisme que B263 (rangement proposé par spécialité, « domaine non précisé » sans source), relecture groupée, puis reconstruction.

## ligne 484 | section : Train P2, v2s (28/10)
- **#** : B263
- **Sujet** : Les 459 fiches des types du lot laissées dehors
- **Mesure** : **28/10 : proposé, en relecture** (RELECTURE-p2, section 1 : un domaine pour 119 fiches, 100 à trancher, 240 « domaine non précisé », mécanisme soumis à Matteo). `docs/couverture/l4/mesures/specifiques_dehors.csv` (27/10) : 459 fiches (titres pro 202, FCIL 102, CS 86, DEUST 55, DSP 14), sans fiche RNCP de même intitulé ou aux groupes NSF différents. Décision de Matteo (13712, section 3) : elles ne restent pas dehors (couverture totale).
- **Proposition** : Un rangement proposé pour chacune, avec sa preuve (fiche RNCP proche relue, groupe NSF des fiches en présence, ou « domaine non précisé » pour une FCIL sans domaine sûr, jamais un domaine deviné) ; relecture groupée soumise à Matteo par Jarvis ; puis reconstruction.

## ligne 485 | section : Train P2, v2s (28/10)
- **#** : B261 (P2, code)
- **Sujet** : Compte de la fiche et fiches sans domaine
- **Mesure** : **28/10, accord de Jarvis** : `connaissance.compte_base` compte aussi les fiches à raison interne « non_precise » (servies, sans rangement) ; test avec témoin rouge par injection. Recopie dans la fiche, corpus et index : GO de Jarvis dès la base finale (plafond 0,05 USD).
- **Proposition** : Après la base finale.

## ligne 486 | section : Train P2, v2s (28/10)
- **#** : B261
- **Sujet** : La fiche « Comment je fonctionne » cite le compte de la base L3
- **Mesure** : 28/10, hors ligne, base L4 : `verifier_empreintes` refuse, « la fiche cite 29649 formations, la base en range 30110 » (contrôle de Matteo 12283). Rouges en local pour cette seule raison : `test_fiche_cite_le_compte_de_la_base_servie`, `test_demarrage_v2s_refuse_une_fiche_au_compte_faux`, `test_vraie_base_acceptee`, `test_seule_la_v2s_demarre_sur_ce_code` (ignorés en CI, base absente). Le compte bougera encore avec la relecture L4 (sections 1 et 2 : rangements des 2 977 fiches).
- **Proposition** : À la base finale de P2 : compte recopié dans la fiche par le script de P1 (`docs/couverture/p1/recopier_fiche_13687.py`), corpus et index recalculés (P1 : 0,0084 USD), donc sur go ; dans le plan de recette.

## ligne 487 | section : Train P2, v2s (28/10)
- **#** : B284
- **Sujet** : Libellé « Accès des terminales (general
- **Mesure** : techno
- **Proposition** : pro) » lu comme un taux par série
- (cellules en plus) : Jarvis, 28/10. Mesure qui l'établit : `docs/cerveau/etape4/CONTRAT-etape4.md` section 3.4 (26/09 : les trois parts somment à 100 sur 2 935 fiches Parcoursup sur 2 939, c'est une répartition des candidats en position de recevoir une proposition). La définition avait été corrigée (D4), pas le libellé. | **Fait le 29/10** dans `data/reference/champs_etape_c.csv` : « Part des terminales générales (technologiques, professionnelles) parmi les candidats pouvant recevoir une proposition ». Ces trois notions viennent de l'open data (pas d'une page) : le libellé n'entre que dans la table `champ`, à prouver par le diff de la reconstruction. Aucun test ne cite l'ancien libellé (grep du 28/10).

## ligne 488 | section : Train P2, v2s (28/10)
- **#** : B270
- **Sujet** : `metiers` refusait d'ouvrir sur la base P2 : étape-concours reliée sans type de formation
- **Mesure** : Suite du 29/10 sur la base P2 (7bcdbbe0b031, déjà sur 80174b854543) : 30 fichiers rouges, dont la plupart à l'ouverture, « types reliés sans libellé ([None]) ». Cause : `etape:crpe_externe` (B201, nature concours, type None) relié à MET.557 par L10, relu en 13739 ; `phrase_relies` lisait tout `de` de `metier_lu` comme un type de formation.
- **Proposition** : **Fait le 29/10** : une étape sans type n'entre pas dans la phrase, une formation sans type reste refusée (`src/v2/metiers.py`) ; tests `test_b270_*` (rouges avant, verts après). Rejeu des 30 fichiers : 11 verts.

## ligne 489 | section : Train P2, v2s (28/10)
- **#** : B271
- **Sujet** : Lien de seconde mention qui cite la relecture de la règle, pas celle qui fait entrer la fiche
- **Mesure** : 29/10, base P2 : psup:19206 et psup:28459 (doubles Sciences et technologies / Musicologie, classés `double_licence` par 13712) ont leur lien de seconde mention « valide, Matteo (13655), 27/10 » : le statut vient de la règle relue (`_relue`), la décision 13712 n'est citée que par la ligne de `doubles_licences.csv` donnée en preuve. 217 secondes mentions lues (126 + 2 au titre de 13655).
- **Proposition** : P3 (accord de Jarvis, 29/10) : citer les deux décisions, ou la décision de la ligne quand elle est plus récente.

## ligne 490 | section : Train P2, v2s (28/10)
- **#** : B272
- **Sujet** : Le regroupement B232 perd le total des masters compatibles
- **Mesure** : 29/10, `test_couverture_correctifs_rebanc` rouge : la sortie regroupée de « licence Mathématiques » ne disait plus que « 68 métiers par 11 masters », sans les 25 masters compatibles, ligne ajoutée au rebanc contre « compatible avec 8 mentions de master ».
- **Proposition** : **Fait le 29/10**, texte validé par Jarvis : `V06_FAMILLES_TOTAL` avant les familles quand seule une partie des masters mène à des métiers (« 25 dans les sources de Clairière, tous dans l'outil suites ; 11 d'entre eux... ») ; « ma base » retiré aussi de la ligne B232 (seule occurrence neuve de P2 ; 20 autres en prod depuis la v2r, signalées à Jarvis) ; levier `liste_complete` (la ligne disparaît). 25 recoupé par `suites`.

## ligne 491 | section : Train P2, v2s (28/10)
- **#** : B273
- **Sujet** : C5 relève à tort un diplôme écrit dans la voie d'accès citée
- **Mesure** : 29/10, `test_f3_diplome_ecrit_dans_le_texte_cite` (rouge depuis la base L3, B246) : la phrase est singularisée par le vocabulaire des métiers (B231, « MATHEMATIQUES ET APPLICATION »), pas le texte de l'enregistrement cité (« ...APPLICATIONS ») ; l'exemption « diplôme écrit dans la voie d'accès » ne jouait plus. Présent dans la v2r en prod.
- **Proposition** : **Fait le 29/10** (`couples_cites_v06`) : le texte cité passe par la même singularisation ; le test redevient vert, sa seconde assertion (master Actuariat absent de la voie, relevé) garde le contrôle discriminant ; levier `diplomes_au_pluriel` inchangé.

## ligne 492 | section : Train P2, v2s (28/10)
- **#** : B246 (P2, fait)
- **Sujet** : Témoins figés re-tirés sur la base P2
- **Mesure** : **Fait le 29/10** (base 7bcdbbe0b031), chaque valeur recomptée et citée dans son test, avec sa décomposition ou la décision qui l'explique : CS 82 -> 568 (24 filières), phrase des types reliés (types L4, sans le CRPE), double LLCER relié par 13655, 86 licences hors annexe, voie CRPE partant du seul MEEF 1er degré, types admis (+ TYPES_L4), C6 sur les types de la v2s (0 hors d'atteinte ; 940 avec ceux de la v2n), C9 au texte de B225, 33 547 fiches (G7), masters sans ligne 1 590 et 71 (= L3), 1 824 liens métier (+110 B225, +1 B201), Actuariat 8 sur 10 (+ Droit, économie, 13655), 6 653 identifiants, INSA 974, licences maths 199 (3 non décomposées), 217 secondes mentions (B271), compte de la fiche 33 501, CIEL (doubles 13712 sans principal supplémentaire). Régénérés par leur script : `src/v2/sigles_base.json` (apt, fifa, fife entrent ; bim, sti, stl écartés par la règle de B75) et `src/v2/metiers_pages.json` (2 pages du CRPE, B201). Restent : `test_visite_de_la_base` (plafond 16 Mo sans mesure qui le fonde, décision à Jarvis) et les empreintes (relevé final).
- **Proposition** : Relevé des empreintes ; décision sur le plafond de la visite.

## ligne 493 | section : Train P2, v2s (28/10)
- **#** : B274
- **Sujet** : « ma base » dans les sorties de `metiers`
- **Mesure** : 29/10 : 20 occurrences dans les textes de `src/v2/metiers.py` servis depuis la v2r (« dont 4 dans ma base », « inconnue de ma base »...) ; mesure de Jarvis (29/10) : « ma base » dans 1 réponse servie sur 1 486 des bancs d'octobre (réponses rendues seulement). La seule occurrence neuve de P2 (ligne B232) est corrigée (B272).
- **Proposition** : P3 (Jarvis, 29/10) : reformuler d'un bloc, avec les tests figés qui citent ces textes.

## ligne 494 | section : Train P2, v2s (28/10)
- **#** : B275
- **Sujet** : Sortie de la visite de la base au-delà du plafond
- **Mesure** : `test_visite_de_la_base` exige moins de 16 Mo par sortie, sans mesure écrite qui fonde ce plafond ; `visite-valeurs.json` faisait 31,8 Mo sur la base L3. Page hors git, non servie, pour Matteo.
- **Proposition** : Décision de Jarvis (29/10) : plafond relevé sur la mesure P2, citée dans le test ; découpe de la sortie en P3.

## ligne 495 | section : Train P2, v2s (28/10)
- **#** : B276
- **Sujet** : Libellé de la source devenirenseignant écrit en dur
- **Mesure** : Éclaireur P2 (29/10), L9 et P5 : les faits du CRPE (pages du 28/10, B201) cités sous « CAPES et master M2E (3 pages, relevé du 05/10/2026) », libellé fixe de `src/collect/graphe_metiers.py`.
- **Proposition** : **Code fait le 29/10** : nombre de pages et dates tirés des relevés (« CAPES, master M2E et CRPE (5 pages, relevés du 05/10/2026 au 28/10/2026) ») ; test `test_b276_*` (témoin par une page injectée). Reconstruction de la base au tour de Jarvis.

## ligne 496 | section : Train P2, v2s (28/10)
- **#** : B277
- **Sujet** : Chaînes de B220 hors de portée du modèle (K-P2f rouge à l'éclaireur)
- **Mesure** : Éclaireur P2 (29/10) : S1, S3, S4, S5, S7 sans règle de chaîne ; les chaînes ne sortaient que par `suites` ou `metiers` sur l'id d'une fiche, le modèle appelait `chercher_connaissance`.
- **Proposition** : **Fait le 29/10** (option a, décision de Jarvis) : 16 sections au corpus (`docs/couverture/p2/b277_chaines_corpus.py`) : Code de l'éducation (9), CASF (4), page du ministère de la Justice (3, ENM : bac + 4, premier concours, 31 mois) ; CNB et ENM écartés (« citation courte, lien », hors licences du corpus). Témoin lexical gratuit : une section de chaîne en tête pour les 5 requêtes réelles des tours rouges. Index à recalculer (Jarvis), puis éclaireur court sur les 5 tours.

## ligne 497 | section : Train P2, v2s (28/10)
- **#** : B278
- **Sujet** : Chaînes de B220 par nom de métier et par `lire_fiche` (option b de K-P2f)
- **Mesure** : Décision de Matteo 13784 (29/10) : en plus du corpus (B277).
- **Proposition** : **Fait le 29/10** : table métier -> chaîne tirée de la base (`b278_metiers_chaines.py`, 38 lignes : travail social 5, écoles d'art 33 ; droit et IEP dehors, faute de lien de donnée), relue et validée par Jarvis (recopiée par `recopier_b278_jarvis.py`) ; `metiers` par nom rend la chaîne APRÈS ses formations, comme « une des voies [...] pas la seule » (condition de Jarvis) ; `lire_fiche` la rend une fois par chaîne et par appel (pas le droit). Tests `test_b278_*` (levier `chaines_l4_ignorees`, nom ambigu). Test d'accès (`mesures/acces_b278.py`, sonde sur les enregistrements) : 0 sur 43 avant, 43 sur 43 après.

## ligne 498 | section : Train P2, v2s (28/10)
- **#** : B279
- **Sujet** : Fourchette plus étroite que l'ensemble rendu, en prose (défaut résiduel de B241)
- **Mesure** : Recette v2s (29/10), K-P2b : V-SAN-13.0 « tourne autour de 35 à 58 % sur ces IFSI » quand la recherche du même tour rend 11 à 58 % ; sur 199 tours communs rejoués, v2s 1 faute, v2r 2 (V-SAN-20.0, V-SAN-06.0). B241 informe le modèle des bornes, il ne contrôle pas la prose.
- **Proposition** : Lot du vérificateur des chiffres (décision de Jarvis, 29/10) : un contrôle d'une fourchette dite d'un ensemble contre ses bornes rendues ; témoin : V-SAN-13.0, V-SAN-06.0 de la v2r.

## ligne 511 | section : Lot vitesse 2, éclaireur et banc de la piste 1 (27/10) : CLOS
- **#** : B170
- **Sujet** : Sans réflexion au premier appel, le profil n'est pas enregistré quand le modèle répond sans chercher
- **Mesure** : Éclaireur du 27/10 (`RAPPORT.md`, section 4) : sur 4 questions sur 12 (V-INF-18, V-MAT-12, V-MAT-11, V-SAN-17), la v2p enregistre le profil (statut parent, intérêt, « à éviter : médecin ») et la v2q non : son premier et unique appel répond sans `mettre_a_jour_profil`. La v2p ne l'oublie qu'une fois sur 12, la v2q 5 fois. Conversations à un tour : rien de perdu dans l'éclaireur.
- **Proposition** : Point dur du banc vertical de la v2q, écrit avant lui : profil enregistré au 1er tour et repris au 2e, sur ses 21 conversations à plusieurs tours ; s'il manque, « none » seulement quand le tour a déjà un profil, ou le profil par le code (B120).

## ligne 512 | section : Lot vitesse 2, éclaireur et banc de la piste 1 (27/10) : CLOS
- **#** : B171
- **Sujet** : Coût des appels coupés à l'échéance non compté
- **Mesure** : Éclaireur du 27/10 : 5 appels coupés à l'échéance en v2p, 1 en v2q ; un appel coupé ne rend pas d'usage, le registre de la garde ne le compte pas (V-INF-07 en v2p : 122,9 s pour 0,045 USD). Déjà vu au 26/10 (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 1 : 5 appels, 146 s de production absents du coût journalisé). Facturation de ces jetons par Scaleway : non vérifiée.
- **Proposition** : Rapprocher la facture Scaleway d'une journée de banc du coût recompté ; si l'écart est réel, compter dans la garde une réserve par appel coupé (durée de l'appel au débit médian).

## ligne 513 | section : Lot vitesse 2, éclaireur et banc de la piste 1 (27/10) : CLOS
- **#** : B172
- **Sujet** : Un délai dépassé ne déclenche jamais la bascule Mistral : une panne qui pend coupe tout pendant 120 s
- **Mesure** : Incident du 27/10, banc vertical v2q (`results/multiversion/2026-10-27_banc_v2q/AVENANT-reprise.md`, section 1) : d'environ 11h00 à 11h34, aucun appel au cerveau n'aboutit chez Scaleway ; les tours attendent l'échéance (`ReadTimeout`) et rendent le secours vide (125 caractères) : 6 tours de la v2p et 8 de la v2q sans aucun appel abouti (V-SAN-01.1 à V-SAN-07.0, archive `panne_scaleway_2026-10-27/`). La bascule (`src/api/cerveau.py`, `doit_basculer`) exclut le dépassement de temps par la règle P1 du lot C (même demande, même emballement) : rien n'a protégé ces tours. À partir de 11h36, Scaleway rend 502 en moins de 0,2 s (sonde de Jarvis, 11h45) et la bascule sert tout chez Mistral. Prod : aucun élève touché (aucun tour visiteur depuis le 26/10 à 22h43). Lié à B110 (bascule sur débit lent).
- **Proposition** : Distinguer « le fournisseur ne répond pas » (aucun octet, panne) de « le modèle s'emballe » (raisonnement long) : par exemple un délai court au premier octet chez Scaleway, puis la bascule ; ou, après N dépassements consécutifs chez Scaleway, basculer les appels suivants chez Mistral pendant un temps. À mesurer sur les traces (dépassements de ce matin contre ceux des bancs Mistral) avant de coder ; touche la règle P1, donc contrat et go. **Livré par #294** (ordre 2026-10-27-1515, `docs/fiabilite/b172/MESURE.md`).

## ligne 514 | section : Lot vitesse 2, éclaireur et banc de la piste 1 (27/10) : CLOS
- **#** : B173
- **Sujet** : Sans réflexion, le premier appel répond tout de suite sans chercher, et sert parfois son raisonnement en clair
- **Mesure** : Banc vertical v2q du 27/10 chez Scaleway (`results/multiversion/2026-10-27_banc_v2q/RAPPORT.md`, section 3) : le premier appel en « none » répond aussitôt (fin « stop ») sur 6 des 57 premiers tours et 14 des 22 tours suivants, contre 0 en v2p ; 11 tours sans aucune recherche contre 3 ; 3 textes servis contiennent le raisonnement du modèle jusqu'à « </think> » (V-INF-10.1, V-INF-14.1, V-SAN-11.1 ; 0 en v2p, à l'éclaireur et dans les bancs du 20 au 26/10). Les 3 erreurs de fait de la v2q relèvent de ce mécanisme (`classement_p2.json`). Verdict du banc : échec sur D1b (-0,152), « dépend du débit » (-0,02 sur les 50 paires à débit normal).
- **Proposition** : La piste 1 ne part pas telle quelle. Variante proposée (« none » seulement si le premier appel est obligé de chercher, ou seulement au 1er tour) : **abandonnée par décision de Matteo (13651)**, avec les réglages du modèle pour la vitesse. Clos.

## ligne 515 | section : Lot vitesse 2, éclaireur et banc de la piste 1 (27/10) : CLOS
- **#** : B174
- **Sujet** : Garde de rendu : ne jamais servir « </think> », ni un bloc « Sources » écrit par le modèle
- **Mesure** : Même banc : sur V-SAN-11.1, le brouillon servi en secours (réécriture coupée par l'échéance) portait un raisonnement en clair, du texte dégénéré (« scournité », « pélèvementsup.fr ») et des sources inventées, avec des relevés datés de 2027 ; rien dans le rendu ne l'a arrêté. Aucun cas en v2p sur ces bancs.
- **Proposition** : Avant de servir une réponse (finale ou de secours) : retirer ce qui précède « </think> », ou servir le secours « fiches » à la place ; refuser un bloc « Sources : » écrit par le modèle (les sources sont rendues par le code). Avec un test de falsification ; vaut pour toutes les versions. **Livré par #294** (ordre 2026-10-27-1515, `docs/fiabilite/b174/MESURE.md`).

## ligne 523 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U1
- **Sujet** : Garde-fous du collecteur au moment de la requête (Jarvis, 22/10)
- **Mesure** : Deux écarts le 22/10. (1) 212 requêtes dans une zone interdite par robots.txt : `urllib.robotparser` ignore le joker `*`. (2) 589 pages redemandées sous http:// : l'essai à blanc ne voit que les liens déjà en cache. Rapport, section 12.
- **Proposition** : **FAIT** dans la branche `docs/cartographie-dauphine`. Analyseur RFC 9309, normalisation de l'URL avant le cache, budget par passe (1,2 fois les URL du sitemap). Chaque garde a son test et son levier `ORIENTIA_SABOTAGE_COLLECTE` (24 tests).

## ligne 524 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U2
- **Sujet** : **Décision de Matteo** : une fiche peut-elle naître d'un site d'établissement seul ?
- **Mesure** : Sur 155 formations Dauphine absentes de la base : 13 ont une clé de fiche (psup, mm), 117 seulement une clé de diplôme (ligne InserSup de la mention), 25 aucune clé nationale. Un M2 sans clé a presque toujours un M1 avec clé (rapport, 4.3). Rejoint la Q6 du contrat éco-gestion.
- **Proposition** : Trancher avant toute intégration. Option intermédiaire : la fiche naît du site et se rattache par la clé du M1 de sa mention.

## ligne 525 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U3
- **Sujet** : Provenance par page dans le schéma de la base
- **Mesure** : L'URL vit dans `source`, une ligne par document (8f1827b322de). Matteo veut l'URL exacte de chaque donnée, environ 1 000 pages pour Dauphine.
- **Proposition** : Choisir entre une source par page et une colonne d'URL par valeur ; contrat avant code.

## ligne 526 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U4
- **Sujet** : Frais par formation
- **Mesure** : 148 sections frais sur 154 renvoient à `/formations/scolarite/droits-et-tarifs`, et 0 montant figure sur une fiche. Cette page donne des tarifs par groupe de programmes et des droits modulés selon les revenus (L1 Madrid 9 787 €, diplômes nationaux 255 €).
- **Proposition** : Extraire le tableau et relier chaque formation à son groupe, si Matteo veut le coût dans les fiches.

## ligne 527 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U5
- **Sujet** : Métiers du site absents d'Onisep
- **Mesure** : Sur les 375 métiers en texte libre des onglets carrières : 353 sans nom exact dans les 132 métiers de la base. Sur les 63 fiches métier : 56 absentes.
- **Proposition** : Nœuds métier « selon l'université », ou correspondance relue à la main : décision.

## ligne 528 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U6
- **Sujet** : Seuil d'appariement par intitulé (0,6)
- **Mesure** : Calibré sur Dauphine : les 5 appariements à 0,5 étaient faux, tous ceux à 0,67 et plus justes (19 relus).
- **Proposition** : Revalider sur la prochaine université avant de s'y fier.

## ligne 529 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U7
- **Sujet** : Capacité du M1 MIAGE
- **Mesure** : Site : 80. MonMaster 2026 : 48 + 24 = 72 (initiale et alternance). Écart non expliqué ; les autres écarts s'expliquent par un découpage différent (majeures, fiche Talents qui couvre deux vœux).
- **Proposition** : Lire la page MonMaster et la fiche avant d'afficher l'une ou l'autre.

## ligne 530 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U8
- **Sujet** : Licence des pages d'université
- **Mesure** : Même statut SUPPOSÉ que les 9 sources `etablissement` (CRPA, décision Jarvis 02/10, D3).
- **Proposition** : Confirmation juridique avant d'afficher des données de site.

## ligne 531 | section : Sites d'université : cartographie de Dauphine (22/10)
- **#** : U9
- **Sujet** : Vœu Parcoursup Londres sans fiche
- **Mesure** : 25819 (UAI 1320021F) est lié depuis les pages de liste, mais n'a aucune fiche L1 dans `/formations` (sitemap du 22/10).
- **Proposition** : Chercher le site du campus de Londres si ce vœu doit avoir une fiche.

## ligne 541 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B320
- **Sujet** : Disciplines hors base écrites en dur dans `dauphine_rattacher.py`
- **Mesure** : Liste du 22/10 (droit, éco-gestion-AES, SHS, lettres) : sur la v2s, les 19 lignes MonMaster de Dauphine sont dans la base, la liste aurait classé « hors domaine » des formations présentes si l'une manquait.
- **Proposition** : **FAIT** (30/10) : mesurée sur la base passée, écrite dans `reference.disciplines_monmaster_hors_base`.

## ligne 542 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B321
- **Sujet** : Témoin « L1 MIDO » aveugle aux poursuites de la v2s
- **Mesure** : Il ne comptait que `poursuite_possible` (49 liens) ; la v2s porte `compatible_reglementaire` (3 465). Contrôle : psup:10001 donnait 0, en a 59.
- **Proposition** : **FAIT** (30/10) : les deux natures comptées ; psup:10001 59 suites et 7 métiers, psup:25821 et 25822 toujours 0 et 0.

## ligne 543 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B322
- **Sujet** : `suites` sans réponse pour les L1 de Dauphine
- **Mesure** : Les 6 fiches L1 sont des « formations valant grade de licence » de type `autre`, sans `releve_de` vers une licence nationale : `suites` rend « aucune suite connue » (lecture de `src/v2/outils.py`).
- **Proposition** : Cœur du lot : nature `poursuite_site`, lue par `suites` (zone `src/v2`, annonce à Claudette 2 via Jarvis).

## ligne 544 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B323
- **Sujet** : 23 M1 de Dauphine sans ligne MonMaster
- **Mesure** : Diplômes d'établissement valant grade de master (Finance, Journalisme, Marketing...). Meilleur score contre les 25 lignes MonMaster de PSL hors Dauphine : 0,25. InserSup les porte en « DIPLOME DE PARIS-DAUPHINE, MENTION ... ».
- **Proposition** : Dépend de U2 (option C : clé InserSup).

## ligne 545 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B324
- **Sujet** : Témoin de `suites` au niveau de l'outil
- **Mesure** : **JOUÉ ROUGE le 30/10** (tour de Jarvis, 5,7 s, 241 Mo ; `scripts/universites/temoin_suites_l1.py`, sortie `docs/universites/dauphine/lot/temoins/b324_rouge_v2s_2026-10-30.json`) : outils construits comme le serveur v2s ; `suites` psup:25821 et 25822 : 0 ; contrôle psup:10001 : 59 ; `metiers` psup:25821 : 0, psup:10001 : 78.
- **Proposition** : Rejouer après le lot : vert si les 2 L2 et 3 L3 sortent sous leurs intitulés, contrôle à 59.

## ligne 546 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B325
- **Sujet** : Après une L1, les outils ne connaissent que masters et métiers
- **Mesure** : `suites` sur une licence rend les mentions de master compatibles (saute L2 et L3) ; `metiers` sur une fiche de licence rend les métiers du diplôme (78 par l'outil pour psup:10001, témoin B324 du 30/10 ; 7 liens directs en SQL) ; aucune donnée de L2 ni de L3 pour une licence nationale ; le prompt v8 ne dit pas qu'après une année intermédiaire la suite est l'année suivante. Comportement du modèle non mesuré (30/10). Signalé à la demande de Matteo (13835 : « après une première année de licence on ne peut pas vraiment faire de métier »).
- **Proposition** : Mesurer à l'éclaireur du lot Dauphine (R1 : question Dauphine et même question sur une L1 nationale). Correctif hors lot, à décider après la mesure.

## ligne 547 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B326
- **Sujet** : Message trompeur de `suites` pour une L1 de Dauphine
- **Mesure** : Témoin B324 : « aucune suite connue dans ma base (seules les licences rangées en maths, en informatique ou en économie et gestion sont reliées à la liste officielle 2026) », alors que psup:25821 est rangée en informatique. La vraie raison : pas de diplôme national (formation valant grade de licence).
- **Proposition** : Dans le lot (`suites` est touché) : dire la vraie raison, puis rendre les suites du site.

## ligne 548 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B327
- **Sujet** : Type des fiches neuves de Dauphine pour le panneau (F1)
- **Mesure** : Choix du 30/10, accordé par Jarvis : le type suit le précédent de la base (la L1 « valant grade de licence » est `autre`, psup:25821), d'où 31 `master` (diplômes nationaux) et 99 `autre` (diplômes de grand établissement valant grade de licence ou de master, magistères). Un filtre `type = licence` ou `master` ne trouve donc pas les L2, L3 et M de grade ; `type_libelle` garde le libellé exact du site.
- **Proposition** : Au lot F1 (panneau des fiches d'université) : décider l'affichage et le filtrage du « grade de » (type calculé, comme `dcg`, ou libellé seul).

## ligne 549 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B328
- **Sujet** : Fiches de la base alimentées par plusieurs pages du site
- **Mesure** : M1 Mathématiques appliquées (mm:1900199SKANG) : 3 majeures sur le site, une ligne MonMaster. Choix accordé par Jarvis le 30/10 : aucune valeur `site_*` plutôt qu'une choisie ; compté dans le manifeste (`site_dauphine.comptes.valeurs_ambigues:*`).
- **Proposition** : Si une majeure doit se lire : fiche par majeure (clé de majeure côté MonMaster absente), à décider.

## ligne 550 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B329
- **Sujet** : Fiches d'université hors des recherches par domaine
- **Mesure** : Conception B (Jarvis, 30/10) : `formation.domaine = 'site_universite'`, aucun `rangee_dans`, après le refus de la première construction par T-FIL-PERIMETRE et T-ECO-PERIMETRE. Les 130 fiches `univ:` ne sortent pas d'une recherche par domaine ; elles ne sont pas dans le compte « Je connais N formations » (`connaissance.compte_base`). Le domaine de leur clé est dans `domaine_regle`.
- **Proposition** : Au lot F1 : un périmètre et un contrat propres pour la recherche des fiches d'université (nature de rangement à part, contrôle à part), et la phrase du compte.

## ligne 551 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B330
- **Sujet** : Affichage des fiches d'université à décider
- **Mesure** : Branche `dom:site` (accord de Jarvis du 30/10, après T-PRINCIPAL) : libellé `dom:aff:site_universite` « a_relire », lien `affiche_comme` « propose » ; la construction lève l'alarme non bloquante « libellés d'affichage à relire : 1 ». Tant qu'il n'est pas relu, les fiches `univ:` restent hors de `rangement_lu`.
- **Proposition** : Au lot F1, avec B329 : relire le libellé et la place de la branche, ou décider qu'elle reste hors des recherches par domaine.

## ligne 552 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B331
- **Sujet** : Alarmes de licence SUPPOSÉE, une par page
- **Mesure** : Construction v2t du 30/10 : 532 alarmes « source au statut de licence SUPPOSÉ : site:dauphine:... », une par page du site (U8 = A, honnête), qui noient les autres alarmes du relevé (533 de plus en tout).
- **Proposition** : Regrouper par famille dans `graphe_debouches` (une ligne « site_dauphine : 532 pages, SUPPOSÉ ») ; hors du lot Dauphine (accord de Jarvis, 30/10).

## ligne 553 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B332
- **Sujet** : Le sigle MIDO ne trouve pas les fiches Mathématiques-Informatique de Dauphine
- **Mesure** : R0 du 30/10 : « L2 MIDO Dauphine », « c'est quoi le L2 MIDO », « L2 MIDO ça mène où » : 0 sur 3. Le sigle est l'usage de Matteo et de la question témoin (« L1 MIDO ») ; sur le site lu, il n'apparaît qu'en passant (« département MIDO », « licence MIDO » sur la page d'admission du M2 ISF), jamais sur la fiche.
- **Proposition** : À décider : alias de recherche « MIDO » sur les fiches Mathématiques-Informatique (L1 psup:25821, 25822, L2), consigné comme une relecture avec sa page de preuve ; ou rien, Claire résolvant le sigle elle-même (mesuré à l'éclaireur).

## ligne 554 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B333
- **Sujet** : Les 2 fiches de Dauphine Tunis nées du site sont hors du signal « campus à l'étranger » (B240)
- **Mesure** : v2t du 30/10 : le signal suit `Outils.etranger_paysage` (fiches à l'étranger qui portent un établissement Paysage) ; les fiches `univ:` n'ont pas d'identifiant Paysage. Un élève qui cherche Dauphine à Paris ne voit donc pas les deux masters Finance de Tunis (relu par Jarvis le 30/10, `test_v2s_p2` E12).
- **Proposition** : Après la recette de F1 : donner aux fiches du site l'établissement Paysage de leur UAI (celui de psup:25821), en vérifiant d'abord ce que d'autres lecteurs de `paysage` en feraient (rattachements d'insertion « même établissement »).

## ligne 555 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B334
- **Sujet** : Le compte des fiches du site dans une recherche par domaine n'est pas adossé
- **Mesure** : Recette v2t, R1 et R1bis du 30/10, Q7 : « 108 masters ... dans MonMaster, plus 67 formations de Paris Dauphine portées par le site » est retiré par `suites_non_adossees` aux deux passages ; la sortie de `chercher_masters` ne rend pas ce compte sous une forme que le vérificateur lit. Le vérificateur fait son travail (arbitrage de Jarvis, 30/10) ; la réponse cite quand même les masters de Dauphine.
- **Proposition** : Si le compte est voulu : le rendre dans la sortie de recherche (« N fiches lues sur le site d'une université »), sous une forme adossable ; sinon rien. Hors du lot.

## ligne 556 | section : Lot Dauphine, phase 0 (30/10)
- **#** : B335
- **Sujet** : Une recherche par commune fait dire « la seule » à Claire
- **Mesure** : Recette v2t, juge du 30/10, V-SAN-11.1 (« je peux faire une LAS maths à Nancy ? ») : `chercher_formations(communes=["Nancy"], types=["las"])` ne rend que le portail MIASHS ; la LAS maths est à Vandœuvre-lès-Nancy (commune voisine) ; la réponse dit « la seule LAS de Nancy ». La v2s avait cherché par le département 54. Hors du lot Dauphine (accord de Jarvis, 30/10).
- **Proposition** : Avec la recherche par commune (B76) : rendre les communes de l'agglomération ou du rayon quand une commune ne rend que peu de fiches, ou dire dans la sortie que la recherche est limitée à la commune.

## ligne 565 | section : Mise en prod de la v2t (30/10)
- **#** : B336
- **Sujet** : Un identifiant recopié à UN crochet n'est pas désigné : pas de carte, et l'id reste au texte
- **Mesure** : Prod v2t du 30/10, tour 2e125c84 (18:14Z, clairiere.eu, témoin de Jarvis) : « Mathématiques-Informatique [univ:df136697919] », aucune carte du site, fond juste. Les outils présentent les fiches en `[id]` (`src/v2/outils.py` 1036, 1213, 1354, 2149) ; `designation.MARQUEUR` ne lit que `[[...]]`. Le front retirait le reste pour psup et mm, pas univ (corrigé : OrientAI_Platform #120). Fréquence : 1 tour sur 326 réponses rendues relues (recette v2t et références v2s : V-INF-07, v2s, psup et mm), plus ce tour.
- **Proposition** : Lot à part (décision de Jarvis, 30/10) : avant `designer()`, ramener à `[[id]]` un `[id]` dont l'id est connu de la conversation (tous les espaces), avec test sur le texte réel et levier ; les cartes sont alors retrouvées. Mesurer d'abord le rôle du secours brouillon (le tour 2e125c84 y est passé).

## ligne 566 | section : Mise en prod de la v2t (30/10)
- **#** : B337
- **Sujet** : La L2 « Mathématiques-Économie » de Dauphine porte le lien de la page « l2-mathematiques-appliquees »
- **Mesure** : Prod v2t, 30/10 : `univ:d01537c23db` dans la trame `formations` de Q1 ; la page vient de la lecture à la profondeur 1 depuis la L1 MIDO (`docs/universites/dauphine/question_type_l1_mido.json`). Non établi : renommage du site ou rattachement faux.
- **Proposition** : Ouvrir la page et comparer son titre au nom de la fiche ; si le rattachement est faux, le corriger dans `src/collect/sites_universite.py` au prochain lot du site.

## ligne 567 | section : Mise en prod de la v2t (30/10)
- **#** : B338
- **Sujet** : Un tour qui s'emballe après son brouillon met 119 s et sert le brouillon
- **Mesure** : Rejeu court v2t chez Scaleway, Q8 rejoué (30/10) : 4e appel fini (brouillon), 5e reparti sur un outil (30,5 s de raisonnement), 6e coupé à 72 s par l'échéance (`ReadTimeout`, flux qui écrit encore, règle P1) ; réponse juste et désignée, servie par le secours « brouillon ». Le tour de prod 2e125c84 est aussi passé par ce secours. Mécanisme inchangé depuis la v2s.
- **Proposition** : Avec le lot vitesse : compter les secours « brouillon » en prod sur une semaine (lignes de journal) avant de décider s'il faut couper plus tôt un tour qui a déjà un brouillon.

## ligne 568 | section : Mise en prod de la v2t (30/10)
- **#** : B339
- **Sujet** : Claire présente « MIDO » comme le nom de la L3
- **Mesure** : Prod v2t, témoin Chrome de Jarvis du 30/10 après #120 : « MIDO (Informatique et Mathématiques pour la Décision et les Données) est le nom de la L3 », alors que MIDO est le département (B332 : le sigle n'apparaît sur le site qu'en passant). Cause non établie : alias de recherche MIDO (B332) ou raisonnement du modèle.
- **Proposition** : À regarder avec B336 à B338 : relire la sortie de `trouver_formation` sur « MIDO » (ce que l'alias fait dire de la fiche L3), puis décider si l'alias doit porter le sens « département » dans son libellé.

## ligne 578 | section : Vérificateur en observation, v2v (02/11)
- **#** : B360
- **Sujet** : **Le vérificateur passe en observation seule** (v2v)
- **Mesure** : Recette v2t du 30/10 : 23 réécritures pour rien sur 28 (360 s sur 460) ; bancs v2s, v2t, v2u : 72 sur 97 (1 212 s), 4 vrais défauts arrêtés en 382 tours (`_orientai-ref/seance-moteur-2026-11-02/etude-architecture/sorties/bilan_v.json`).
- **Proposition** : **FAIT dans la branche `feat/verificateur-observation`, hors prod** : interrupteur `ORIENTIA_VERIFICATEUR` (actif par défaut, observation), lu au démarrage ; en observation, ni réécriture, ni retrait, ni lecture d'office, et ce qui aurait été fait noté dans la trace et le journal du tour. Témoins hors ligne joués (suite, 3 brouillons réels de la recette, démarrage). **En prod le 02/11 à 19h39** (`26e15aad`, go 14073). Rend sans objet, tant que le mode tient, B35 (faute introduite par une réécriture) et le cas de B338 (emballement pendant la réécriture, servi par le secours « brouillon »).

## ligne 579 | section : Vérificateur en observation, v2v (02/11)
- **#** : B361
- **Sujet** : Juger le mode observation sur la prod
- **Mesure** : Rien de mesuré en prod : le temps gagné est estimé par les bancs (environ 17 s par tour réécrit pour rien).
- **Proposition** : Après quelques jours de prod, `docs/verificateur/releve_journaux.py` sur `railway logs --json` : part des tours qui auraient été réécrits, motifs, phrases qui auraient été retirées, **citations invalides servies** (motif compté à part, demande de Jarvis du 02/11), latence médiane comparée à la v2t. Décider alors : rester en observation, revenir en actif (variable), ou remplacer par le contrôle de paire du prototype B (B111).

## ligne 580 | section : Vérificateur en observation, v2v (02/11)
- **#** : B363
- **Sujet** : Limite du tour à 210 s
- **Mesure** : Éclaireur A : 3 échéances sur 12, aucune due à une réécriture ; recette v2t : 14 sur 143. Chaîne mesurée le 02/11 : Railway et Vercel tiennent 280 s, Vercel coupe avant 320 s.
- **Proposition** : **FAIT, en prod le 02/11 à 19h39** (`26e15aad`, site `dafafff6` d'abord ; chaîne non mesurée au-delà de 43 s sur un vrai tour) : `ORIENTIA_ECHEANCE_S` (`docs/verificateur/CONCEPTION-limite-tour.md`), site #121.

## ligne 581 | section : Vérificateur en observation, v2v (02/11)
- **#** : B364
- **Sujet** : Attente silencieuse jusqu'à 210 s
- **Mesure** : Lu dans `use-tour.ts` (02/11) : après la dernière étape, rien de neuf jusqu'à la réponse ; le keepalive est ignoré. Plus long appel de chaque tour : recette v2t, 118 tours, médiane 18,4 s, 90e centile 54,7 s, maximum 69,9 s ; rejeu à 210 s, 14 tours parmi les pires, médiane 26,0 s, maximum 78,0 s.
- **Proposition** : **FAIT, en prod le 02/11** (OrientAI_Platform #121, `dafafff6`) (décision de Matteo 14073) : une phrase après 20 s puis 60 s sans nouvelle étape, sans progression (`src/lib/clairiere/attente-tour.ts`). Effet sur l'élève non mesuré.

## ligne 582 | section : Vérificateur en observation, v2v (02/11)
- **#** : B365
- **Sujet** : Arrêter puis renvoyer : 409 jusqu'à 210 s
- **Mesure** : Rejoué le 02/11 sur la vraie route, pipeline doublé : 409 pendant tout le tour abandonné, puis 200. Avant : ligne « Claire ne répond pas », et Réessayer rendait encore 409. Le journal porte `flux_quitte_avant_la_fin_du_tour` : la fréquence se relève en prod.
- **Proposition** : **FAIT, en prod le 02/11** (OrientAI_Platform #121, `dafafff6`) (décision de Matteo 14073) : le site attend le verrou et renvoie seul, une tentative toutes les 15 s, plafond 250 s. Aucun changement du moteur. Suite : B367, B368.

## ligne 583 | section : Vérificateur en observation, v2v (02/11)
- **#** : B366
- **Sujet** : Emballement jusqu'au plafond de sortie du fournisseur
- **Mesure** : Rejeu à 210 s du 02/11 (`results/demo/2026-11-02-v2v-rejeu-210/RAPPORT.md`) : 16 384 jetons de réflexion sans texte, raison `length`, 76 à 94 s par appel, V-INF-04.1 (deux fois) et V-INF-14.0, 2 tours sur 19, choisis parmi les pires. Aucun dans les recettes v2s et v2t ni au bras prod de l'éclaireur (relevé le 02/11). La limite de temps ne le soigne pas.
- **Proposition** : Panne vide corrigée (secours). Reste la cause : compter `fin` = `length` au journal de prod, puis rejuger un plafond de sortie chez Scaleway (L3, échec chez Mistral le 26/10, B149), sur go.

## ligne 584 | section : Vérificateur en observation, v2v (02/11)
- **#** : B362
- **Sujet** : Lecture d'office (N3) éteinte en observation
- **Mesure** : Recette v2t : 2 tours réécrits par elle seule (57 s) ; bancs v2s, v2t, v2u : 8 sur 382 (201 s) ; audit N3 : présente dans 15 réécritures sur 117. Perte : le texte n'a pas les chiffres de la fiche désignée non lue (coût, alternance) ; la fiche reste ouverte dans le panneau.
- **Proposition** : Compter au journal (`lecture_office`) les tours où elle aurait lu ; si la perte compte, lire avant la rédaction (prototype A) plutôt que réécrire. Lien : B158.

## ligne 585 | section : Vérificateur en observation, v2v (02/11)
- **#** : B367
- **Sujet** : Le tour abandonné reste dans la mémoire du moteur
- **Mesure** : Lu dans `pipeline.py` `_fin` (02/11) : le fil écrit question et réponse dans `etat.historique`, le profil et les fiches lues gardent ce qu'il a noté, sans savoir que l'élève est parti. Rejeu du 02/11, pipeline doublé : le tour renvoyé voit la réponse abandonnée dans son historique. L'élève, lui, ne l'a jamais lue et le site ne l'enregistre pas. **Effet sur la réponse du modèle non mesuré** (par exemple « comme je te le disais », ou une réponse plus courte à la même question relancée).
- **Proposition** : Mesurer d'abord : rejouer quelques tours arrêter puis relancer, avec go de dépense. Si le défaut existe : retirer le tour abandonné de l'historique envoyé au modèle, en gardant le profil.

## ligne 586 | section : Vérificateur en observation, v2v (02/11)
- **#** : B373
- **Sujet** : Aucun plafond de dépense en prod
- **Mesure** : Lu le 03/11, relu le 05/11 sur `fd17205a` : `budget` dans `server.py` et `v2.py` désigne un temps. Plafond théorique 2 880 USD par jour (étude du 03/11, section 6.5).
- **Proposition** : **FAIT sur `lot/l1-plafond`, pas en prod** (ordre 2026-11-05-0135) : `src/api/budget.py`, 30 USD par jour, pause par classe, écrit sur le volume. Prod : `docs/comptes/PROCEDURE-prod-L1.md`, geste de Matteo. Non établi : le plafond de Scaleway et son code d'erreur (`docs/comptes/MESURES-L0.md`).

## ligne 587 | section : Vérificateur en observation, v2v (02/11)
- **#** : B374
- **Sujet** : La bonne clé donne un accès illimité au cerveau
- **Mesure** : `verify_bearer` seul, lu le 03/11.
- **Proposition** : **FAIT sur `lot/l1-plafond`, pas en prod** : billet signé, une fois, 300 s (`src/api/billet.py`), verrou par sujet, `ORIENTIA_BILLET`.

## ligne 588 | section : Vérificateur en observation, v2v (02/11)
- **#** : B375
- **Sujet** : Titre et résumé hors de toute limite
- **Mesure** : Site, `route.ts`, lu le 03/11 : Mistral en direct, sans identité ni limite.
- **Proposition** : **FAIT sur `lot/l1-plafond` et `lot/l1-plafond-site`, pas en prod** : `POST /v2/court`, un titre par tour lancé, 5 résumés par jour et par sujet, comptés au budget.

## ligne 589 | section : Vérificateur en observation, v2v (02/11)
- **#** : B376
- **Sujet** : Historique client : 54 000 caractères par appel
- **Mesure** : `schemas.py` : 6 messages de 9 000 caractères, lu le 03/11.
- **Proposition** : **FAIT sur `lot/l1-plafond`, pas en prod** : 9 000 caractères au total à la reprise (`borner_historique`). Non mesuré : effet sur une reprise après perte d'état avec de longues réponses, le contexte ancien est coupé.

## ligne 590 | section : Vérificateur en observation, v2v (02/11)
- **#** : B378
- **Sujet** : Revue à froid des comptes : mémoire d'une conversation lisible par `conversation_id` seul, détresse perdue de l'avis sur une exception, filtre muet écrit en base, signalement d'une détresse gardé 12 mois
- **Mesure** : Ordre 2026-11-05-0415, `tests/api/test_revue_froid.py`, 13 rouges sur 920cba3b
- **Proposition** : **FAIT sur `lot/revue-froid`, pas en prod.** Non établi : l'état reste en mémoire jusqu'à 2 h après un effacement, lisible par son seul sujet (`CONTRACT.md`, section 11).

## ligne 591 | section : Vérificateur en observation, v2v (02/11)
- **#** : B377
- **Sujet** : Une présentation compte comme une question
- **Mesure** : Filtre réel, 05/11 (`docs/comptes/mesures/filtre-reel-2026-11-05.json`) : « Bonjour, je m'appelle Inès, je suis en première à Béziers et j'adore les maths » est `in_scope`, conforme à la décision 12275. Donc elle consomme une question, et reçoit le mur à quota vide.
- **Proposition** : Question à Matteo (`QUESTIONS-MATTEO.md`), option par défaut : garder, le filtre ne change pas.

## ligne 592 | section : Vérificateur en observation, v2v (02/11)
- **#** : B368
- **Sujet** : Le quota du moteur semble partagé par tous les élèves
- **Mesure** : **Rendu sans objet par L1 une fois le billet en service** : le quota compte par sujet, sans jamais avoir été mesuré (`docs/comptes/MESURES-L0.md`). Lu dans le code (02/11) : `_check_rate_limit` compte par `x-forwarded-for` (10 par minute), et le relais du site ne transmet pas l'adresse de l'élève. Le moteur verrait donc l'adresse de sortie de Vercel pour tout le monde (supposé, non mesuré). Un 429 du moteur devient 502 au relais, donc la ligne « Claire ne répond pas ». Les tentatives de B365 comptent dans ce quota (4 par minute au plus par élève en attente).
- **Proposition** : Mesurer avant d'ouvrir le site à plus de monde : journaliser la clé du quota. Si c'est confirmé : transmettre l'adresse de l'élève par le relais, ou un quota par conversation.

## ligne 593 | section : Vérificateur en observation, v2v (02/11)
- **#** : B369
- **Sujet** : Frais de scolarité des écoles privées et de leurs cycles ingénieur
- **Mesure** : V-INF-05, rejeu du 02/11 : « je n'ai pas leurs frais de scolarité dans mes sources » pour EPITA et l'Efrei. ChatGPT les donne (`results/multiversion/2026-10-30_recette_v2t/chatgpt_web__vertical.jsonl`, V-INF-05, relu le 02/11) : EPITA, 10 350 € la 1re année de cycle préparatoire, d'après le site de l'école ; Efrei, 17 450 € pour les 2 ans de prépa, d'après l'Onisep (**montants à vérifier, cités par un concurrent**).
- **Proposition** : Décision de Jarvis du 02/11 : item seulement, aucun travail. À instruire : source officielle réutilisable, millésime, couverture des écoles et des cycles.

## ligne 594 | section : Vérificateur en observation, v2v (02/11)
- **#** : B370
- **Sujet** : Titre généré à côté de la question
- **Mesure** : Témoin Chrome de Jarvis, 02/11 : « Prépa ou fac à Créteil » pour V-INF-05, question sur Epita et Efrei. Un cas.
- **Proposition** : Piste de Jarvis, aucun travail : relire ce que `/api/v1/titre` reçoit et son prompt.

## ligne 595 | section : Vérificateur en observation, v2v (02/11)
- **#** : B371
- **Sujet** : Le compte du badge dit-il ce qu'il promet ?
- **Mesure** : Prod v2v, 02/11 : l1_mido `fiches` 15, `chiffres_verifies` 0 ; V-INF-05 18 fiches pour 7 formations affichées. Pas nouveau : v2t, l1_mido 14 et 0 (`results/demo/2026-10-30-v2t-prod-temoins/tours.json`). Ce que `fiches` compte exactement : non relu.
- **Proposition** : Lire `forme.verification`, comparer aux fiches réellement citées, puis arbitrer le libellé avec Matteo (décision 14059).

## ligne 596 | section : Vérificateur en observation, v2v (02/11)
- **#** : B372
- **Sujet** : Ancien domaine dans les scripts de vérification du site
- **Mesure** : `orientai-platform.fr` ne répond plus (02/11, connexion refusée) ; la prod est `clairiere.eu`. `verify/v2-prod.verif.mjs` et `verify/finitions-prod.verif.mjs` l'ont encore par défaut.
- **Proposition** : Changer le défaut, ou le lire d'une seule constante. Autres scripts non recensés.

