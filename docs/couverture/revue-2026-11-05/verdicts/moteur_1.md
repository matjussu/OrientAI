# Tranche moteur_1 (84 entrées), dépôt OrientIA, fichier backlog sur origin/main

## ligne 25 | section : Relevé pendant le lot
- **#** : B1
- **Sujet** : **Étape CAPES NSI pour les formations info** (Jarvis, 07/10)
- **Mesure** : 63 formations hors maths (licences Informatique, double Économie-Informatique) atteignent l'étape « CAPES de mathématiques » par la ligne L1 (`*licences_fil`, 11546) et aucune étape NSI : trompeur par omission pour un élève d'informatique. Compte : `RELECTURE-lots-1-2.md`, section 6.
- **Proposition** : **FAIT avec B15** (ordre 2026-10-08-0820, relu en 11812), voir B15.

## ligne 26 | section : Relevé pendant le lot
- **#** : B2
- **Sujet** : Correction de l'état des lieux : BTS SIO non renommé
- **Mesure** : Relevé de Jarvis (07/10, `sources-info-sante-2026-10-07/`) : le BTS SIO garde son nom ; « Services numériques aux organisations » (RNCP41844) est un certificat de spécialisation de niveau 4, pas le BTS.
- **Proposition** : Corriger l'hypothèse « SIO -> SNO » du lot 4 avant d'en écrire la conception.

## ligne 27 | section : Relevé pendant le lot
- **#** : B3
- **Sujet** : Validation des règles du fil bornée au périmètre des maths
- **Mesure** : Mesuré le 07/10 : 281 insertions de masters info et 10 secondes mentions sont `propose` (colonne `perimetre` de `regles_relues_fil.csv`).
- **Proposition** : Relecture de Matteo (sections 3 et 4 de la liste) ; si elle passe, ajouter `info` au périmètre des deux lignes, avec son message.

## ligne 28 | section : Relevé pendant le lot
- **#** : B4
- **Sujet** : Mentions de licence atteintes seulement par une seconde mention `propose`
- **Mesure** : 7 liens métier de `dn:licence:DROIT` (3 de plus par `rncp_vise` ; diff de lien entre 8403a226d37b et fd3bd2fd7032) existaient sur 8403a226d37b et ne sont plus construits : la mention n'est atteinte que par les secondes mentions des doubles info, désormais à relire.
- **Proposition** : Rien à faire : ils reviennent à la reconstruction si Matteo valide ces secondes mentions ; alors ils seront `propose` et à relire comme mention neuve.

## ligne 29 | section : Relevé pendant le lot
- **#** : B5
- **Sujet** : Témoin UAI : 69 formations de santé
- **Mesure** : Annexe de `RELECTURE-lots-1-2.md` : motif calculé : 29 même établissement probable, 18 autre établissement de la commune, 15 action dans le département seulement, 7 sans aucune action Idéo de la FOR dans le département (`relecture/annexe_ecarts_uai.csv`).
- **Proposition** : Lire les fiches « à lire » ; le témoin reste un témoin (décision de Jarvis du 07/10).

## ligne 30 | section : Relevé pendant le lot
- **#** : B6
- **Sujet** : FOR.2378 liée à l'ancienne fiche RNCP de l'infirmier
- **Mesure** : Export Idéo-Formations du 15/09/2026 : FOR.2378 pointe RNCP39923 ; la réingénierie (arrêté du 20/02/2026) crée RNCP42589 au 01/09/2026.
- **Proposition** : Rien à changer dans la base (le lien passe par la FOR, pas par le RNCP) ; à rejouer au prochain export Idéo.

## ligne 31 | section : Relevé pendant le lot
- **#** : B7
- **Sujet** : Insertion des formations de santé
- **Mesure** : Aucun dispositif officiel d'open data pour les diplômes d'État, certificats et DTS (relevé de Jarvis, 07/10 : InserSup sans DE de santé) ; BTS de santé dans InserJeunes.
- **Proposition** : Critère I « non applicable » écrit pour les DE, CC et DTS ; BTS de santé au lot insertion.

## ligne 32 | section : Relevé pendant le lot
- **#** : B8
- **Sujet** : Instrument de test réseau coupé
- **Mesure** : `unshare -rn` laisse `lo` éteint : 4 tests de `test_fumee_v2` tombent en `ConnectError` (mesure du 07/10) ; verts avec `ip link set lo up`.
- **Proposition** : Écrire la commande complète dans le CLAUDE.md du dépôt (section 5) au prochain passage.

## ligne 33 | section : Relevé pendant le lot
- **#** : B9
- **Sujet** : Liste de relecture : critère « à trancher » des masters
- **Mesure** : Le critère de nom marquait la plupart des métiers des masters (première version de la liste, 07/10) ; remplacé par R1 (sous bac + 2) pour licences et masters.
- **Proposition** : Si Matteo veut un autre critère pour les masters, l'écrire avant la prochaine liste.

## ligne 34 | section : Relevé pendant le lot
- **#** : B10
- **Sujet** : Forme de la sortie `metiers` d'une licence quand ses masters compatibles portent beaucoup de métiers (option C, Jarvis 07/10)
- **Mesure** : Hors ligne, appels du banc du 07/10, base de prod contre base relue : « licence Mathématiques » 3 636 -> 5 612 caractères, 27 -> 56 métiers (masters Informatique et Cybersécurité compatibles, relus en 11784) ; la v0.4 avait raccourci une sortie de 6 094 caractères.
- **Proposition** : Décision de Matteo si le rebanc montre un problème (par ex. métiers limités par master, « appelle metiers avec le master »).

## ligne 35 | section : Relevé pendant le lot
- **#** : B11
- **Sujet** : Libellé de `metiers` quand un nom n'est pas exact
- **Mesure** : Rebanc du 07/10 soir, P3 Q8.1 : la sortie pour « ingénieur » écrit « Métiers reliés dont le nom contient ces mots » devant actuaire, cryptologue, data scientist (la recherche passe par les synonymes de la table des noms) ; la réponse en tire « 13 autres métiers dont le nom contient ingénieur ».
- **Proposition** : **FAIT** (40a1ada6, revérification du 07/10 soir) : le compte « et 13 autres » était juste (25 candidats) ; 11 des 25 ne portent le mot que dans un autre nom de leur fiche Onisep. Libellé « dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots » et ligne marquée `PAR_AUTRE_NOM` ; témoin sur le tour réel.

## ligne 36 | section : Relevé pendant le lot
- **#** : B12
- **Sujet** : Étape PASS/LAS vers le DE infirmier
- **Mesure** : Rebanc du 07/10 soir, P3 Q9.1 : « étudiants en PASS ou LAS -> 2e année » quand l'arrêté (art. 19, II) leur ouvre le 2e semestre de la 1re année.
- **Proposition** : À suivre au lot PASS/LAS (lot 6). Vérifié (C4, sans code) : la phrase vient de la fiche Onisep (« Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS », juste : arrêté, art. 19 III), généralisée par le modèle et attribuée à la section `legi-...-11` (art. 19 I-II) ; le découpage du corpus est juste. Aucune ligne de l'outil ne porte cette étape aujourd'hui.

## ligne 37 | section : Relevé pendant le lot
- **#** : B13
- **Sujet** : Comptes de masters jamais contrôlés
- **Mesure** : Revérification du 07/10 soir, sonde sur le tour P2 Q1.1 : « compatible avec 37 mentions de master » passe tous les contrôles, avant comme après C2 (le total de `metiers` et de `suites` n'est pas une valeur adossée). C2 rend le vrai total au modèle, il ne garantit rien.
- **Proposition** : Adosser le total (valeur de l'outil `suites`), contrat à écrire, sur go.

## ligne 38 | section : Relevé pendant le lot
- **#** : B14
- **Sujet** : Crochet à un jeton inconnu hors citation et hors désignation
- **Mesure** : `[[x:y]]` (deux-points, ni `psup:`/`mm:` ni identifiant de section) reste affiché tel quel : ni `citations_invalides` ni `designation.retirer` ne le voient. Antérieur au lot, jamais observé : 108 réponses archivées (bancs maths du 06/10, témoins prod, rebanc du 07/10), 1207 crochets, un seul ni citation ni désignation, le `[[m-039a9a23 → m-65e03a10]]` de P1 Q3.1 que C1 traite (mesure du 07/10 soir). C1 n'y touche pas exprès (un crochet à un jeton n'est jamais réécrit).
- **Proposition** : Le compter dans la trace d'abord, sur go.

## ligne 39 | section : Relevé pendant le lot
- **#** : B15
- **Sujet** : Étape CAPES de mathématiques montrée à la licence Informatique
- **Mesure** : Témoin prod du 07/10, 20h : la réponse sur « licence informatique » montre CAPES maths puis M2E (« voie reliée : celle des mathématiques seulement ») ; `etape_lue` la porte depuis `dn:licence:INFORMATIQUE` et `INFORMATIQUE MATHEMATIQUES` dans la base de prod d'avant (`c44cb994d85e`) comme dans `fd46fb1a0ff4` : existant, pas le lot. Jarvis (07/10) : trompeur sans l'étape CAPES NSI.
- **Proposition** : **FAIT dans la branche `feat/b15-capes-nsi-lot4`** (ordre 2026-10-08-0820, go 11807, relecture de Matteo 11812 ; en prod avec la PR unique du lot 4, sur go). Étape CAPES NSI depuis les 6 licences dont la mention porte « informatique » (mesure sur fd46fb1a0ff4), puis un M2E propre à la voie, puis MET.51 avec la limite de voie ; le CAPES de maths reste montré, après l'étape NSI, avec sa mise en garde. Rendus avant/après (`b15/rendus/`) : licence Mathématiques, professeur de maths et enseignant-chercheur identiques à l'octet ; base relue canonique `f9caea1b938f`. Liste de relecture : `b15/RELECTURE-b15.md`.

## ligne 40 | section : Relevé pendant le lot
- **#** : B16
- **Sujet** : **À ne pas oublier (Matteo 11815)** : certificats de spécialisation d'informatique, hors lot 4
- **Mesure** : Base de prod fd46fb1a0ff4 (`lot4/mesures/etat_lot4.py`, 08/10) : 39 fiches « Certificat de spécialisation - Services numériques aux organisations » (32 + 7 en apprentissage) et 43 « Certificat de spécialisation - Cybersécurité » (29 + 14), rangées info, typées « autre », diplômes de niveau 4 (B2) ; aucun métier aujourd'hui. Comptées par erreur comme « CIEL et autres » dans l'état des lieux du 07/10.
- **Proposition** : **EN PROD depuis le 08/10 à 17h40 Paris** (merge de #245 `21105ab4`, déploiement `5dca2f03`, base `943d7a1d9d2d` ; `PROCEDURE-prod-b16-b17.md`). **FAIT dans la branche `feat/b16-b17-cs-ciel-b23`** (ordre 2026-10-08-1350, hors prod) : table C1 C2 relue en 11874, liens L1 à L3 en 11869 ; 82 certificats sur 82 avec un métier ; l'outil `metiers` dit ce qu'est le diplôme par la donnée d'Idéo-Actions (certificat de spécialisation, niveau de sortie bac + 1, durée). Conception, écarts et mesures : `b16_b17/CONCEPTION-b16-b17.md`, sections 7 et 8.

## ligne 41 | section : Relevé pendant le lot
- **#** : B17
- **Sujet** : Insertion du BTS CIEL par son prédécesseur, le BTS SN
- **Mesure** : RAPPORT de Jarvis du 08/10, § 7 (LU) : CIEL, 1re session 2025, 17 + 3 lignes InserJeunes sans taux ; le CIEL remplace le BTS SN (arrêté du 25/01/2023, art. 5).
- **Proposition** : **EN PROD depuis le 08/10 à 17h40 Paris** (même PR #245). **FAIT dans la branche `feat/b16-b17-cs-ciel-b23`** (go 11869, hors prod) : 175 CIEL en voie scolaire reçoivent la ligne du BTS SN de même lycée et même option, nommée prédécesseur (arrêté du 25/01/2023, art. 5 et annexe VI, extrait archivé) ; T-B17-OPTION ; le vérificateur exige que la phrase nomme le SN. Apprentissage : lot 5. `b16_b17/CONCEPTION-b16-b17.md`, section 8.

## ligne 42 | section : Relevé pendant le lot
- **#** : B18
- **Sujet** : **Limite de voie de MET.51 absente des réponses (L5)**
- **Mesure** : Rebanc du 08/10 (`results/demo/2026-10-08-couverture-lot4-rebanc/RAPPORT.md`, 3.2) : sur les 6 tours N6 et N7 (licence info et prof, prof de NSI), aucune réponse ne reprend la limite que l'outil donne pour « professeur/e de collège et de lycée » ; critère B1 non tenu. Correctif 1 (phrase ajoutée au rendu) refusé par Matteo (11831, 11833 : aucune phrase insérée par le code). F7 se tait par construction (`docs/couverture/lot4/mesures/rejeu_f7_n6n7.txt`) : il exige une AUTRE discipline nommée dans la phrase ; il voit l'extension d'une voie, pas l'omission de la limite.
- **Proposition** : Piste de mécanisme (le modèle réécrit, le code n'écrit rien) : une règle « omission » pour les fiches toutes disciplines, phrase qui nomme MET.51 avec un mot d'étape et sans limite dans sa portée. Elle relèverait 2 des 6 tours, pas 6 (les autres nomment le métier sans mot d'étape) : portée et précision à mesurer (règle 4.1 : au moins 90 % sur au moins 5 phrases) avant tout code, sur go.

## ligne 43 | section : Relevé pendant le lot
- **#** : B19
- **Sujet** : Limite de voie déformée non reconnue
- **Mesure** : Rebanc du 08/10, P1 N6.1 : « les autres sections du concours ne sont pas reliées à cette licence », faux (le CAPES de maths l'est, avec sa mise en garde). F7 vérifie la PRÉSENCE d'un mot de limite (`reli`, `ma base`, `parmi`, `limit`), jamais ce que la limite dit ; et cette phrase ne nomme pas le métier.
- **Proposition** : Avec B18 : lire ce que dit la limite, pas seulement sa présence ; sur go.

## ligne 44 | section : Relevé pendant le lot
- **#** : B20
- **Sujet** : « Sources » et limite doublées au 2e tour
- **Mesure** : Rebanc du 08/10 (RAPPORT, 4.3) : l'historique garde la réponse RENDUE (`pipeline.py`, fin de `repondre`) ; au 2e tour le modèle imite le bloc « Sources : » et la phrase de limite ajoutés par le rendu, que le rendu ajoute à nouveau. « Sources » doublé : 1 sur 36 au 07/10 soir, 2 sur 60 au 08/10 ; limite doublée 1 fois ; toujours au 2e tour. Antérieur au lot. **Mesuré au lot rendu (12/10, `rendu/CONCEPTION-lot-rendu.md`, 2.1)** : 12 tours sur 1 925 (v2i 9 sur 684), tous au 2e tour ou après, tous déjà dans le brouillon : cause modèle, induite par le rendu ; le bloc du modèle n'est pas une copie (M3 : ligne InserJeunes seulement chez lui). Correctif R3 (fusion), D3. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Retirer un bloc « Sources : » final du brut avant le rendu, ou garder dans l'historique la réponse sans les ajouts du rendu ; chercher la limite aussi dans le paragraphe suivant. Sur go (Matteo : au backlog, 11830).

## ligne 45 | section : Relevé pendant le lot
- **#** : B21
- **Sujet** : Identifiant de formation collé, non désigné en silence
- **Mesure** : Rebanc du 08/10 (RAPPORT, section 6), P3 Q1.2 et Q2.1 : `[[mm:1703353XIGN6]]`, collage du Mans (`mm:1703353WK73P`) et de Bordeaux (`mm:1602453XIGN6`). Rien n'est faux pour l'élève (marqueur retiré, chiffres justes, adossés à la vraie fiche) mais la fiche du Mans n'est pas désignée, donc sans carte dans le front, sans message ; aucun contrôle ne relève un marqueur de désignation invalide (F1 les exclut exprès) ; `designations_invalides` vit dans la trace, que le lanceur des bancs n'archive pas. **Mesuré au lot rendu (12/10, `rendu/CONCEPTION-lot-rendu.md`)** : 7 tours v2i, tous `mm:1703353XIGN6` ou `mm:1703353PLUI6`, cause modèle. D6 (reco : rien dans ce lot).
- **Proposition** : Compter les désignations invalides dans la trace des bancs d'abord ; décider ensuite s'il faut réécrire. Sur go.

## ligne 46 | section : Relevé pendant le lot
- **#** : B22
- **Sujet** : Nom de spécialité partiel refusé avec le message générique
- **Mesure** : Correctif 2 (`docs/couverture/lot4/CRITERE-correctif-mentions.md`) : « BTS Cybersécurité, informatique et réseaux, option A : informatique et réseaux » et « BTS cybersécurité informatique et réseaux » (sans « électronique », P1 et P2 N4.1) restent refusés avec « précise le niveau et la mention, ex. master Actuariat ou licence Mathématiques », pas avec la liste des options du CIEL : la spécialité doit être nommée en entier ou par son sigle pour être reconnue. Écart à mon message à Jarvis, qui disait « refus avec la liste » sans cette exception.
- **Proposition** : **EN PROD avec T3 du lot ménage depuis le 09/10 à 11h39 Paris** (merge de #249 `36814989`) : le refus générique liste au plus 5 diplômes reliés proches, avec leur niveau (« BTS cybersécurité informatique et réseaux » nomme le BTS CIEL option A en tête), `menage/CRITERE-menage.md` C9. Dire, dans le refus générique d'une demande « BTS ... » ou « BUT ... », les diplômes du lot 4 les plus proches, sans correspondance approchée ; sur go.

## ligne 47 | section : Relevé pendant le lot
- **#** : B23
- **Sujet** : Nombre de candidats d'une recherche floue dit comme un compte de formations
- **Mesure** : Témoin réel SIO en prod, 08/10 (`results/demo/2026-10-08-lot4-prod-temoins/reponses.json`) : « ma base recense 985 BTS SIO en France », alors que la base servie `0174aadc8313` en compte 417 (dont 245 en apprentissage). Rejoué hors ligne : `trouver_formation` (« BTS SIO », types bts) rend « 985 candidat(s) », c'est-à-dire les BTS qui correspondent en partie à la requête (416 au meilleur score) ; le modèle a lu ce nombre comme un compte de BTS SIO, et aucun chiffre n'a été vérifié (`chiffres_verifies` 0). Outil inchangé par le lot 4, donc antérieur. **Fréquence mesurée le 08/10** (`b23/RESULTAT-b23.md`, `b23/mesure_b23.py`, hors ligne) : sur 242 tours uniques des archives avec `trouver_formation`, 126 sont exposés (appel tronqué avec correspondances partielles) ; le nombre de candidats est repris 8 fois, dont 5 comptes justes (toutes les fiches au meilleur score), 1 coïncidence, **1 faute nette (ce témoin) et 1 cas limite** (Poitiers, v2e4r, nombre attribué à la recherche).
- **Proposition** : **Correctif 1 EN PROD depuis le 08/10** (PR #245). **Correctif 1 FAIT dans la branche `feat/b16-b17-cs-ciel-b23`** (go de Matteo 11860, hors prod) : la 1re ligne d'une recherche tronquée et la raison de `motif_incomplet` ne disent plus le nombre de candidats ; critère `b23/CRITERE-correctif1-b23.md`, effet hors ligne `b23/EFFET-correctif1.md` (184 appels rejoués, seule la 1re ligne des 96 tronqués change). Restent hors du go : la ligne T2 des ex æquo (question QB, elle compte aussi des correspondances partielles) et `chercher_formations` (non mesuré).

## ligne 48 | section : Relevé pendant le lot
- **#** : B24
- **Sujet** : Pré-filtre général de la recherche par intitulé, plafonné à 50
- **Mesure** : `_chercher_par_intitule` pré-filtre la base sur un mot avec `limite=50`, puis garde par mots. Faux 0 : les 3 appels archivés du type T140 (« Services numériques aux organisations », sans nommer le CS) restent à 0 après B.2 (`b16_b17/mesures/effet_b2_verdict.json`). Compte égal au plafond : « 50 prépas MPSI » pour 124 (rebanc du 08/10, P1 Q8.1) ; « cybersécurité » : 510 en base, « 50 trouvées ». `compte_minimal` est calculé, mais « au moins » n'est affiché qu'avec le filtre `domaines`.
- **Proposition** : **EN PROD depuis le 09/10 à 11h39 Paris** (T1 du lot ménage, merge de #249 `36814989`) : pré-filtre sans plafond ; 22 comptes justes sur 277 recherches archivées, 0 autre sortie changée ; « au moins » retiré faute de producteur (`menage/CRITERE-menage.md`, C1 et C2). Mesurer d'abord la fréquence sur les archives (appels dont le pré-filtre atteint 50, comme B23), puis proposer ; sur go. B.2 a traité le seul cas d'un CS nommé, sans toucher ce pré-filtre (recommandation de Jarvis).

## ligne 49 | section : Relevé pendant le lot
- **#** : B25
- **Sujet** : « 416 BTS SIO »
- **Mesure** : Base 943d7a1d9d2d : 416 fiches typées bts (172 en voie scolaire, 244 en apprentissage) ; `psup_app:45640` est une fiche SIO typée « autre », d'où 417 fiches SIO ; 371 UAI distincts. Mini rebanc de la suite (08/10) : « 416 » dans les 3 passes de M4. Ce n'est ni le nombre de fiches SIO, ni le nombre d'établissements.
- **Proposition** : Décider ce que « combien de BTS SIO » doit compter (fiches, établissements, voies) avant tout code ; sur go.

## ligne 50 | section : Relevé pendant le lot
- **#** : B26
- **Sujet** : Le type `autre` est absent du schéma `types` de `chercher_formations`
- **Mesure** : Les CS (82 fiches) sont typés « autre » et ne peuvent pas être filtrés par type. Mini rebanc de la suite, P3 M2.1 (D2 non tenu) : recherche en `types: ["bts"]`, puis `lister_valeurs` des filières des seuls BTS, puis « ma base couvre le post-bac, donc je n'ai pas sa fiche » ; la base en porte 39. **Mesuré le 08/10** (`outils/PROPOSITION-b26-b30.md`, section 1) : « autre » = 140 fiches, 82 CS et 58 hétérogènes ; 0 appel archivé sur 851 typés n'a demandé un type hors schéma ; 5 appels typés nomment la filière d'un CS. Test d'accès : 14 cases rouges.
- **Proposition** : **EN PROD depuis le 09/10 à 08h00 Paris** (merge de #247 `d9742b76`, déploiement `6e58755e`). Ligne M3 déplacée avant la consigne d'élargir et dotée de l'appel `types: ["cs"]` au lot ménage (C11), en prod depuis le 09/10 à 11h39, « non jugée » (effet en réel non établi). Proposition sans code (`outils/PROPOSITION-b26-b30.md`) : type `cs` (pas `autre`), signal « des CS portent cette filière » dans une recherche typée, règle B.2 dans `trouver_formation` ; sur go.

## ligne 51 | section : Relevé pendant le lot
- **#** : B27
- **Sujet** : Forme du message de réécriture de la règle B17 (option 3)
- **Mesure** : Rapport du correctif B17 (08/10) : les réécritures recopient le libellé de l'outil montré dans le message (« 47 % = « Insertion, taux d'emploi à 12 mois (InserJeunes, [...]) » ») ; mini rebanc de la suite, P2 et P3 M3.2 : libellé recopié en entier dans chaque puce.
- **Proposition** : Ne pas montrer le libellé de l'outil pour cette portée, seulement la consigne ; mesurer sur les brouillons archivés avant ; sur go.

## ligne 52 | section : Relevé pendant le lot
- **#** : B28
- **Sujet** : Désignations effacées au rendu
- **Mesure** : Relevé au rebanc du 08/10 : « (5 places) et (5 places) », « Cannes ( et) », quand le rendu retire un `[[id]]` qui portait le nom. Non mesuré. Proche de B21. **Mesuré au lot rendu (12/10, `rendu/CONCEPTION-lot-rendu.md`)** : avec B40 et B51, 16 tours sur 1 925 (v2i 13 sur 684), cause **rendu** sur les 16 (le brouillon désigne la fiche, le rendu efface le marqueur). Correctif R1, D1. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Compter d'abord sur les archives (parenthèses vides ou doublées après rendu) ; sur go.

## ligne 53 | section : Relevé pendant le lot
- **#** : B29
- **Sujet** : **Inventaire des textes et listes figés qui supposent un ensemble de types (Matteo 11897)**
- **Mesure** : Premier cas, corrigé en B.3 : `RELIES` (« les licences et masters des maths et de l'informatique, et des diplômes de santé »), périmé depuis le lot 4 et recopié par P3 M1.1 (fausse absence). B.3 en donne la forme : phrase construite depuis la base, et un type relié sans libellé fait échouer l'ouverture.
- **Proposition** : **EN PROD depuis le 09/10 à 11h39 Paris** (T2 et T3 du lot ménage, merge de #249 `36814989`) : types de la base lus dans la base, ouverture refusée sur un type ni filtrable ni exclu nommément ou sans libellé, `lister_valeurs(type)` réduit aux valeurs admises, test « type relié » (C6), refus générique de `metiers` avec les diplômes proches. Inventaire : `~/projets/_orientai-ref/outils-b24-b29-2026-10-08/MESURE-b24-b29.md`. Restent hors lot : `PERIMETRE_VIDE` (domaines), repères de durée du prompt. Inventorier les autres textes et listes figés (constantes, messages, listes de types), les remplacer par ce que porte la base, avec un test qui casse si un type relié manque ; sur go, après ce lot.

## ligne 54 | section : Relevé pendant le lot
- **#** : B30
- **Sujet** : La durée d'un CS n'est pas demandée à `metiers`
- **Mesure** : Mini rebanc de la suite, M2 (« ça dure combien de temps ? ») : 0 appel à `metiers` sur 3 passes ; P1 et P2 disent ne pas connaître la durée, que `metiers` donne depuis B.1 (« 1 an (32 formations), 2 ans (1 formation) »). **Mesuré le 08/10** (`outils/mesures/tours_cs.txt`) : sur les 6 tours M2 des deux rebancs, `metiers` 0 / 6, `lire_fiche` 4 / 6 (fiche sans nature ni durée), `chercher_connaissance` 5 / 6 (0 mention des CS dans le corpus de prod) ; durée juste 0 / 6.
- **Proposition** : **EN PROD depuis le 09/10 à 08h00 Paris** (PR #247). Proposition sans code : `lire_fiche` dit nature, niveau et durée d'une fiche reliée à un diplôme qui les porte (82 fiches CS ; 1 appel archivé sur 437 change) ; sur go.

## ligne 55 | section : Relevé pendant le lot
- **#** : B31
- **Sujet** : Fiches de types connus rangées en « autre »
- **Mesure** : Mesure du 08/10 (`outils/mesures/etat_autre_943d.json`) : 9 CUPGE (14 typées `cupge`), 2 BTS en apprentissage (`psup_app:45640` SIO, `psup_app:45918` CIEL A), 4 licences professionnelles, 1 DEUST typés « autre » ; un filtre `types: ["cupge"]` en manque 9 sur 23.
- **Proposition** : **Décision de Matteo 11956 : à grouper avec la prochaine base (lot prépas).** **Corrigé dans le CODE par le lot prépas** (décision de Jarvis du 09/10, D12, lettre de 11956 « avec la prochaine base ») : `CUPGE_PAR_INTITULE` dans `src/v2/outils.py`, `types: ["cupge"]` rend 23 fiches au lieu de 14 (test d'accès A6 ; levier `prepa_cupge_type_stocke`). Règle mesurée : T10 (`data/reference/types_etape_c.csv`) ne lit que le libellé détaillé ; les 23 « CUPGE - » ont toutes la catégorie Parcoursup « CUPGE - Sciences, technologie, santé ». **Reste à faire, à la prochaine base (PASS/LAS)** : la règle de typage en base (préfixe d'intitulé « CUPGE - » ou catégorie Parcoursup). **Jusque-là, la trame du panneau et `lire_fiche` affichent encore « autre » pour ces 9 fiches.** Le test C6 du lot ménage porte les 2 BTS (`psup_app:45640`, `psup_app:45918`) en exceptions nommées ; il rougit si l'une redevient atteignable. Corriger le typage à la construction de la base (nouvelle base, procédure de prod) ; mesurer d'abord la règle de typage ; sur go, hors du lot B26/B30.

## ligne 56 | section : Relevé pendant le lot
- **#** : B32
- **Sujet** : Aucune section du corpus sur les certificats de spécialisation
- **Mesure** : Mesure du 08/10 : 0 mention de « certificat de spécialisation » dans `data/procedures/sections.jsonl` (`fd3d2ac321f1`, prod) ; 11 appels `chercher_connaissance` sur « c'est quoi un CS » aux tours M2, sections hors sujet (licence, césure, apprentissage).
- **Proposition** : Lot corpus : relever une page officielle sur les CS ; sur go.

## ligne 57 | section : Relevé pendant le lot
- **#** : B33
- **Sujet** : Ligne T2 de `trouver_formation` lue comme un compte de lycées, et gonflée
- **Mesure** : Mini rebanc C9 du lot B26/B30 (08/10, `results/demo/2026-10-08-b26-b30-eclaireur/RAPPORT-rebanc.md`), M1 passe 1 : `trouver_formation` en `types: ["cs"]` rendait « 43 candidats ont le même score que le 10e » ; la réponse dit « proposé dans un grand nombre de lycées (j'en vois plus de 50 dans ma base) ». 1 occurrence sur 3 passes ; rangée sous C5. Proche de B23.
- **Proposition** : **Non codé (Matteo 11956)** : mesure du 09/10 (`menage/MESURE-t3-b33-b34-m3.md`), 66 tours archivés portent la ligne T2, 5 réponses en reprennent un nombre, 1 seule fausse (« plus de 50 » pour 43), couverte par B34. Lot ménage des outils (09/10) : mesurer d'abord sur les archives comment la ligne T2 est reprise dans les réponses (compte, unité), puis proposer une forme ; sur go.

## ligne 58 | section : Relevé pendant le lot
- **#** : B34
- **Sujet** : Le vérificateur de nombres n'a pas relevé « plus de 50 », absent de toute sortie d'outil
- **Mesure** : Même tour (C9, M1 p1) : aucune vérification déclenchée, aucune phrase retirée ; « 50 » n'est dans aucune sortie d'outil du tour. Cause non mesurée (hypothèse : un nombre sans unité reconnue, « plus de 50 » suivi de « dans ma base », n'entre dans aucune famille contrôlée).
- **Proposition** : **EN PROD depuis le 09/10 à 11h39 Paris** (règle étroite du lot ménage, merge de #249 `36814989`) : en v2i, « plus de / au moins / près de N » suivi d'un nom de compte ou de « dans ma base », absent des sorties du tour, déclenche la réécriture puis le retrait ; sur 372 réponses archivées, relève le seul faux et rien d'autre (`menage/CRITERE-menage.md`, C10). Lot ménage des outils (09/10) : mesurer d'abord quelles familles de nombres le vérificateur contrôle, et sur les archives combien de nombres rendus ne sont ni contrôlés ni présents dans une sortie d'outil ; sur go.

## ligne 59 | section : Relevé pendant le lot
- **#** : B35
- **Sujet** : Faute introduite par une réécriture, ni réécrite ni retirée
- **Mesure** : Grand rebanc C15 du lot ménage (09/10, `results/demo/2026-10-09-menage-eclaireur/RAPPORT-rebanc.md`, R1), p2.Q1.1 : le 1er brouillon déclenche une réécriture par C4 (suite non adossée) ; le 2e brouillon introduit une faute F7 (« professeur/e de maths ou de physique-chimie » par le seul CAPES de mathématiques), que `F06_REECRIT` ne réécrit plus et que `F06_RETIRE` (vide) ne retire pas : `garantie_metiers` fausse. 1 tour sur 90 ; 0 sur les 219 tours des rebancs du 07/10 et du 08/10. Tour non touché par le lot (outils identiques prod/lot).
- **Proposition** : **Mesuré le 09/10 (`prepas/mesures/mesure_b35.py`, ordre 2026-10-09-1335) : RARE.** Sur 60 tours v2i réécrits (393 tours v2i distincts archivés), 1 seul 2e brouillon porte une F2/F7, introduite (p2.Q1.1) ; témoin : 18 F2/F7 au 1er brouillon, 0 encore au 2e. Reste au BACKLOG (règle du 09/10 : un défaut rare ne lance pas de banc). Piste quand il sera repris : le relevé dans `F06_RETIRE` après réécriture. (Le lot prépas ne l'applique pas à son relevé `F9_prepa_metier` : D3, Matteo 11998, le vérificateur y mesure sans modifier les réponses.) **Rebanc du lot prépas (09/10, `results/demo/2026-10-09-prepas-eclaireur/RAPPORT-rebanc.md`, section 4)** : p3.Q1.1, même tour, même F7 ; cette fois présente dès le 1er brouillon et restée après la réécriture (réécriture sans effet, pas faute introduite). 1 tour sur 120, Q1 non touché par le lot.

## ligne 60 | section : Relevé pendant le lot
- **#** : B36
- **Sujet** : Le CS cybersécurité présenté comme une suite après un BTS ou un BUT
- **Mesure** : Même rebanc, E2 p1 et p2 (« courte formation complémentaire après un BTS ou un BUT » ; « vers un certificat de spécialisation cybersécurité » comme poursuite après le BTS) : affirmation sans source ; la base ne relie pas le CS comme suite d'un BTS, et `metiers` le dit de niveau de sortie bac + 1.
- **Proposition** : Relecture de Jarvis (09/10) : en E2 p2, c'est la liste des proches du refus T3 qui fait entrer « CS cybersécurité » sans son niveau de sortie ; piste : dire le niveau (bac + 1) dans la liste des proches. Avec B32 (corpus CS) : une page officielle sur les conditions d'accès des CS ; **Mesuré le 09/10 (`prepas/mesures/mesure_b36.py`) : PAS RARE.** 6 tours sur les 35 qui nomment un CS (466 tours distincts) : M1 x3, N4 p1, E2 p1 et p2 ; aucune sortie d'outil ne porte l'ordre (motif témoin : 4 lignes sur 6). La base ne tranche pas (« autres diplômes » 0,3 % et 0 %, mais 40 % d'admis non néo-bacheliers). Proposition : source officielle des conditions d'accès des deux CS, servie par `metiers`/`lire_fiche`, niveau dans la liste des proches de T3 ; en tête du lot prépas ou en mini-lot info (décision D9, `prepas/CONCEPTION-lot-prepas.md`). **Codé dans le lot prépas (D9, Matteo 11993)** : condition d'accès recopiée des arrêtés de création (CS cybersécurité : arrêté du 6/2/2023, art. 4 ; CS SNO : arrêté du 14/12/2020, art. 2 ; « titulaires des baccalauréats professionnels, technologiques et généraux »), servie par `metiers` et `lire_fiche`, et nature plus niveau de sortie d'un CS dans les proches de T3 ; K7 à l'éclaireur. **Rebanc du 09/10 (`results/demo/2026-10-09-prepas-eclaireur/RAPPORT-rebanc.md`) : K7 non tenu, 2 tours sur 9** (E2, M1, N4 × 3 ; référence prod 3 sur 9, compte de Jarvis) : p1.E2.1 « formations courtes post-BTS », p3.E2.1 « souvent passé après un BTS » ; dans les deux cas la sortie servie ne porte que « bac + 1 ; 1 an », pas l'accès (la condition d'accès n'est servie que par `metiers` et `lire_fiche` sur le CS lui-même). Piste : la condition d'accès dans la ligne du CS parmi les proches de T3 ; mesurer d'abord, sur go.

## ligne 61 | section : Relevé pendant le lot
- **#** : B37
- **Sujet** : Présence sur place d'une prépa servie seulement par la fiche (`suites` avec l'identifiant, `lire_fiche`)
- **Mesure** : Rebanc du lot prépas (09/10, `results/demo/2026-10-09-prepas-eclaireur/RAPPORT-rebanc.md`, K2) : P10 juste 1 fois sur 3 (p1 oublie la PSI dans sa liste, p2 dit à tort que la base ne permet pas de savoir si le Parc a une MP*, sans avoir appelé `suites` avec `psup:8182`) ; P2 2 sur 3 (p3 sans la présence) ; éclaireur P2, même cause. `trouver_formation` et `suites` sur la mention ne portent pas les 2e années du lycée ; `lire_fiche` les porte (ligne prépa), et p1.P10 les a reçues par `suites` et `lire_fiche` mais a omis la PSI.
- **Proposition** : Porter les 2e années sur place dans la ligne de `trouver_formation` d'une prépa ; mesurer d'abord sur les archives combien de tours nomment un lycée sans appeler `suites` par identifiant ; sur go.

## ligne 62 | section : Relevé pendant le lot
- **#** : B38
- **Sujet** : Phrases non sourcées du modèle sur les prépas (Matteo 12012)
- **Mesure** : Rebanc du 09/10 (`results/demo/2026-10-09-prepas-eclaireur/RAPPORT-rebanc.md`, sections 5 et 6), compte à la main en tours sur 3 passes : issue ou voie « principale », « classique », « royale », « le plus naturellement » (Q8, P4, P5, P8) ; entrée en L3 ou en L2 présentée comme habituelle (P4 2 sur 3, P8 1 sur 3) ; fréquences sans source (P8 2 sur 3) ; « l'une des voies classiques », « l'X est l'une des plus sélectives » (P9 1 sur 3) ; « seul cas », « seule façon » (P11 2 sur 3) ; passage vers une classe étoilée suggéré (P10 2 sur 3) ; chaîne fausse : la banque ENS Paris-Saclay - X « en plus » pour la PSI (p2.P2, elle remplace X-interENS), MPI sans condition après la MPSI ; « vétérinaires » rattaché à la MP2I par la phrase générale du ministère (p3.P3) ; écoles de tête sans bornes (p1.P4, p2.P4, p2.P3). ENS et X « vers la recherche » (faux, éclaireur) : 0 au rebanc. Témoins de prod du 09/10 (`results/demo/2026-10-09-prepas-prod-temoins/`) : « Les concours mènent aussi aux ENS (enseignement et recherche) », « l'une des écoles les plus sélectives de France » avec une sélectivité déduite de la répartition SCEI, « typiquement après un bac pro » (CS), 3 tours sur 4.
- **Proposition** : D3 : rien dans le vérificateur. Pistes, à mesurer d'abord : une consigne de libellé de plus dans la sortie de `suites` (le modèle reprend déjà « Libellé à reprendre ») ; les motifs N1 à N7 (`compter_non_sources.py`) étendus aux formules manquées, comme relevé de mesure ; sur go.

## ligne 63 | section : Relevé pendant le lot
- **#** : B39
- **Sujet** : `ecole_non_adossee` ne lit pas les faits cités
- **Mesure** : Rebanc du 09/10 : « ENSAE Paris » relevé en Q1.2 (p1, p3) et Q2.1 (p2, p3), phrase de l'Institut des actuaires citée par un fait Onisep `[[f-10f26de7]]`, présent dans la base (table `fait`) ; le relevé ne compare qu'aux sorties d'outils du tour. Faux positif de la mesure, aucun effet sur les réponses (relevé de mesure, D3).
- **Proposition** : Comparer aussi aux faits cités du tour ; sur go, avec le prochain usage du relevé.

## ligne 64 | section : Relevé pendant le lot
- **#** : B40
- **Sujet** : Marqueur de désignation retiré en laissant une phrase creuse
- **Mesure** : Éclaireur du lot prépas, P2 : « La MPSI du lycée du Parc, c'est. » (brut « c'est [[psup:8182]]. ») ; rebanc du 09/10, p3.P10 : « La 1re année MPSI du lycée est ici :. ». Même famille que B28. **Mesuré au lot rendu (12/10)** : compté avec B28 (16 tours), cause rendu. R1, D1. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Avec B28 : compter d'abord sur les archives les phrases dont le seul complément était un marqueur ; sur go.

## ligne 65 | section : Relevé pendant le lot
- **#** : B41
- **Sujet** : Réforme de la rentrée 2027 (« licence portail santé ») sans texte au JO au 10/10
- **Mesure** : Conception PASS/LAS, section 1 : dossier de presse MESR du 22/09/2026 (`217000602b2a`, « entreront en vigueur à la rentrée universitaire 2027 »), 0 texte au JO (8 recherches, 4 témoins), projets passés au CNESER le 07/07 (non relu), pas de calendrier Parcoursup 2027.
- **Proposition** : Veille hebdomadaire gratuite (JO, Parcoursup 2027, espace presse MESR) ; au premier texte publié, mini-lot qui remplace le maillon « pour qui » (D1) et décrit la licence portail santé ; sur go.

## ligne 66 | section : Relevé pendant le lot
- **#** : B42
- **Sujet** : Strasbourg : L1 Sciences pour la santé (11 fiches typées LAS), pas de PASS ni de LAS, LAS validée ailleurs sans accès à la 2e année
- **Mesure** : Échantillon des universités du 10/10 (`pass_las/sources/RAPPORT-univ.md`, section 04, pages de la faculté et délibération CA 188-2026). Une seule université sourcée de ce type dans l'échantillon.
- **Proposition** : Note propre à l'université si D7 est retenu ; sinon ici, à remesurer sur les autres universités au prochain relevé.

## ligne 67 | section : Relevé pendant le lot
- **#** : B43
- **Sujet** : Défauts rares des archives PASS/LAS (v2e6, v2f)
- **Mesure** : Conception PASS/LAS, section 3 : R5 contradiction « une trentaine » contre 40 places (1 tour), R6 réponse coupée par le délai (1 tour), R7 emoji (v2e6, avant le lot forme).
- **Proposition** : Rares : rien dans le lot ; relus à l'éclaireur si une question les touche.

## ligne 68 | section : Relevé pendant le lot
- **#** : B44
- **Sujet** : Effectifs SISE par université (inscrits PASS, LAS par mention, 2e année par filière) non servis
- **Mesure** : Collecte du 10/10 (`pass_las/sources/RAPPORT-donnees.md`, source A) : Licence Ouverte, appariement direct 511 fiches sur 800 ; inscrits redoublants compris, pas des admis (Lille : 814 inscrits en 2e année de médecine pour environ 565 admissions par an, écart non expliqué).
- **Proposition** : Ne pas servir comme des admis ; à rouvrir seulement avec une définition sourcée de l'écart ; sur go.

## ligne 69 | section : Relevé pendant le lot
- **#** : B45
- **Sujet** : `lire_fiche` en détail sur une liste de fiches : coût d'un tour
- **Mesure** : Éclaireur du lot PASS/LAS, tour S1.1 (10/10, `results/demo/2026-10-10-pass-las-eclaireur/reponses_eclaireur_pass_las_v2i.json`) : deux `lire_fiche` avec `detail: true` sur 5 puis 4 fiches PASS/LAS de Rennes, 39 653 + 33 622 = 73 275 caractères de sortie ; 92 398 jetons d'entrée sur 4 appels au modèle ; 0,1645 USD facturés, 80,2 s (estimation du lot : 0,030 en moyenne, 0,060 au plus haut). Les lignes santé du lot y pèsent environ 600 caractères par fiche ; le reste est le détail existant.
- **Proposition** : Aucun correctif dans le lot PASS/LAS (consigne de Jarvis, 10/10). À mesurer d'abord sur les archives : part des tours qui lisent plusieurs fiches en détail, et leur coût ; sur go.

## ligne 70 | section : Relevé pendant le lot
- **#** : B46
- **Sujet** : Lanceur des bancs : libellé d'arrêt de la pause après le 1er tour
- **Mesure** : Éclaireur du lot PASS/LAS (10/10) : personne n'a créé `continuer` ni `arreter` (dossier de pause vide) ; `_attendre` (`results/demo/2026-10-06-metiers-v05/jouer.py:85`, 1800 x 2 s) a rendu False au bout d'1 h, et le rapport `reponses_eclaireur_pass_las_v2i.json` porte `arret` « arrêt demandé après la relecture du 1er tour » (fin 09:09:07Z, sortie en code 2), alors que rien n'a été demandé. Le libellé ne distingue pas un arrêt demandé d'un délai écoulé.
- **Proposition** : Aucun correctif dans le lot PASS/LAS (consigne de Jarvis, 10/10) : distinguer les deux cas dans `arret`, sur go.

## ligne 71 | section : Relevé pendant le lot
- **#** : B47
- **Sujet** : Le vérificateur lit une année ou une base de pourcentage comme un effectif (« bacheliers 2022 inscrits », « pour 100 inscrits »)
- **Mesure** : Extracteur `_EFFECTIF` (`src/v2/verificateur.py`, l. 111) : un nombre suivi de « inscrits », « admis »... est un effectif. Citation SIES servie par la chaîne santé : « Pour 100 bacheliers 2022 inscrits en PASS ou en L.AS... » lue « 2022 effectif ». Mesure du 12/10 sur les premiers brouillons des 13 tours de l'éclaireur PASS/LAS, contre les sorties d'outils rejouées (`docs/couverture/pass_las/mesures/b47_brouillons_eclaireur.py`) : brouillons avec un chiffre non adossé (donc réécrits) : 10 sur 13 avec le code de l'éclaireur, 3 sur 13 avec le code final (S5 et S7 « néo-bacheliers 2022 inscrits » = 2022 effectif ; S3 « Pour 100 inscrits en PASS ou LAS, 29 ont été admis » = 100 effectif), 1 sur 13 si l'année était déclarée (S3 seul). Hors du lot, sur 3 698 réponses archivées (`b47_portee_archives.py`, témoin positif sur la citation SIES) : 0 phrase où une année suivant « bacheliers » est lue comme un effectif.
- **Proposition** : Dans le lot PASS/LAS : B1 (arbitrage de Jarvis du 12/10), l'année n'est pas déclarée, 2022 n'est pas un compte ; seule exception nommée de `test_d1` ; prix mesuré : 2 brouillons sur 13 réécrits, que le rebanc mesurera. Correctif à la source (B2) : l'extracteur ne lit plus une année après « bacheliers », ni la base « pour 100 », comme un effectif ; petit lot séparé juste après PASS/LAS (recommandation de Jarvis), rejeu du vérificateur sur les archives avant le code. **Corrigé le 12/10 (4b44ff80, go de Matteo 12069)** : B2 dans l'extracteur, mécanique de B1 retirée ; preuves `mesures/b47_*` et `correctifs_rebanc_classement.json` (rebanc : 5 brouillons et 3 phrases bloqués, 0 après ; archives hors lot : 0 phrase changée).

## ligne 72 | section : Relevé pendant le lot
- **#** : B48
- **Sujet** : `SHA256SUMS` du lot PASS/LAS : la copie de `docs/` a une ligne de moins que celle de `data/raw`
- **Mesure** : Mesure du 12/10 : `data/raw/pass_las/SHA256SUMS` 329 lignes, `docs/couverture/pass_las/sources/SHA256SUMS` 328 ; seule différence, `03db008913e0  global/code-sante-publique-codes-droit-org.xml` (ajoutée après la copie, sans le préfixe `./` des autres ; le collecteur l'épingle, `src/collect/sante_chaine.py` l. 27). `sha256sum -c` passe sur `data/raw` ; les 3 fichiers du dossier hors liste sont les rapports. `CONCEPTION-lot-pass-las.md` (l. 13) dit « 327 fichiers ».
- **Proposition** : Aucun correctif dans le lot (consigne de Jarvis, 12/10) : recopier la ligne, uniformiser le préfixe, corriger le compte de la conception, sur go.

## ligne 73 | section : Relevé pendant le lot
- **#** : B49
- **Sujet** : Phrases porteuses sans source sur les tours santé : causalité tirée de taux de groupe, généralités
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 6, relecture à la main : « la mention pèse lourd » ou « meilleur levier » dans 4 tours (p1 S1.2, p2 S1.1, p2 S11, p3 S11), alors que la donnée SIES décrit des groupes ; généralités sans source dans 5 tours (p3 S11 « Beaucoup d'élèves de ST2S vont en IFSI », p2 S1.2 « 15 de moyenne, zone mention Bien », p2 S5 « les notes de mineure comptent », p1 S10, p3 S12). Aucune retirée ni réécrite : le vérificateur ne contrôle ni les causalités ni les généralités sans chiffre.
- **Proposition** : Aucun correctif dans le lot ; à concevoir (mesure par motif puis relecture, comme N1 à N7 du lot prépas), sur go.

## ligne 74 | section : Relevé pendant le lot
- **#** : B50
- **Sujet** : Année d'entrée fausse hors des questions de K2
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 3 : p1 S9 (sage-femme) « Si tu passes le bac cette année ou la suivante, tu es encore dans le système PASS/LAS », alors que le bac de juin 2027 mène à la rentrée 2027 (réforme annoncée) ; p3 S9 le dit juste. Le maillon « pour qui » est servi dans la sortie (cause : le modèle, supposé, non mesuré).
- **Proposition** : Aucun correctif dans le lot ; sur go.

## ligne 75 | section : Relevé pendant le lot
- **#** : B51
- **Sujet** : Formations citées sans leur libellé
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 7 : p3 S1.1, « Trois autres PASS existent [...] : (40 places, 27 %), (22 places, 17 %) et (70 places, 10 %) ». Cause non établie (supposé : marqueur de désignation retiré, famille de B40). **Mesuré au lot rendu (12/10)** : compté avec B28, cause rendu (marqueurs à la place des noms : « détaillés : [[psup:28355]] (40 places, 27 %) »). R1, D1. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Aucun correctif dans le lot ; mesurer la cause sur le brouillon, sur go.

## ligne 76 | section : Relevé pendant le lot
- **#** : B52
- **Sujet** : Ponctuation orpheline dans les réponses rendues
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 7 : « ne se redouble pas,,. » (p1 S9), « candidater,. » (p1 S12), « (la mineure), ; » (p3 S9). Cause non établie (supposé : retrait d'un marqueur, famille de B40). **Mesuré au lot rendu (12/10, `rendu/CONCEPTION-lot-rendu.md`)** : 10 tours sur 1 925 (v2i 5), cause **rendu** : citations séparées par des virgules, le groupe du rendu n'admet que des blancs. Correctif R2, D2. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Aucun correctif dans le lot ; sur go.

## ligne 77 | section : Relevé pendant le lot
- **#** : B53
- **Sujet** : Le lanceur des bancs n'archive pas les relevés d'absence
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 4 : `_verifications` (`results/demo/2026-10-06-metiers-v05/jouer.py:59`) ne garde que les listes de dictionnaires ; `absences` (liste de chaînes) disparaît du JSON. La cause des 2 réécritures de S4 n'a pu qu'être déduite, par rejeu de `vf.absences` sur les brouillons (2 sur 2 côté réécrit, 0 côté non réécrit).
- **Proposition** : Aucun correctif dans le lot ; archiver aussi les listes de chaînes, sur go.

## ligne 78 | section : Relevé pendant le lot
- **#** : B54
- **Sujet** : « Capacité 360 » attribuée au PASS de Lille entier
- **Mesure** : Rebanc PASS/LAS du 12/10 (`results/demo/2026-10-10-pass-las-eclaireur/RAPPORT-rebanc.md`), section 7 : p3 S6. Les sorties d'outils de ce tour nomment l'option à côté des 360 places (`trouver_formation`, `suites`, `lire_fiche` : « option Sciences du médicament ») : défaut du modèle, pas de la donnée (mesure du 12/10).
- **Proposition** : Aucun correctif dans le lot (arbitrage de Jarvis).

## ligne 79 | section : Relevé pendant le lot
- **#** : B55
- **Sujet** : `chercher_formations` liste des fiches sans leur option
- **Mesure** : Rebanc du 12/10, S6 p1 et p2 : les 13 PASS de l'Université de Lille sortent en 13 lignes au même libellé « Licence - Parcours d'Accès Spécifique Santé (PASS) \| Université de Lille \| Lille », sans l'option, que la base porte (`specialite`).
- **Proposition** : Aucun correctif dans le lot (arbitrage de Jarvis) ; sur go.

## ligne 80 | section : Relevé pendant le lot
- **#** : B56
- **Sujet** : Licence non sélective en tension : « pas de classement type concours »
- **Mesure** : Témoin réel de prod du 12/10, témoin 2 (`results/demo/2026-10-12-pass-las-prod-temoins/reponses.json`, licence Informatique Paris 8) : la définition L612-3, IV est servie et citée, mais la réponse dit aussi « la formation ne fait pas de classement type concours » et que les 4 % ne sont « pas un filtre posé à l'entrée ». Hors du critère rouge écrit (ni « aucun classement », ni « c'est un concours »), mais un élève peut comprendre qu'il n'est pas classé, alors que la réponse elle-même parle du « rang du dernier appelé ». Une seule mesure.
- **Proposition** : À trancher par Matteo (forme).

## ligne 81 | section : Relevé pendant le lot
- **#** : B57
- **Sujet** : Étape `metiers` affichée « aucun métier relié » quand la chaîne santé est servie
- **Mesure** : Même relevé, témoin 3 (kiné) : `metiers {"metier": "kinésithérapeute"}` rend 2 499 caractères (la chaîne santé, les deux moitiés de D-2) et 0 métier relié ; l'étape montrée à l'élève dit « aucun métier relié dans ma base ». L'étiquette décrit le compte, pas ce qui a été servi. **Mesuré au lot rendu (12/10, `rendu/mesures/b57_etiquettes.py`)** : 3 appels distincts sur 121 rejoués (sage-femme et kiné par `metiers`, un CUPGE par `suites` : « aucune suite connue »), cause code. Correctif R4, D4. **Corrigé, EN PROD le 12/10 à 16h43 (merge c37a315c)** : rejeu des archives, voir CONCEPTION-lot-rendu.md, section 8.
- **Proposition** : Étiquette d'étape à revoir quand l'outil sert une chaîne ; sur go.

## ligne 82 | section : Relevé pendant le lot
- **#** : B58
- **Sujet** : Chiffre national d'insertion par spécialité de BTS
- **Mesure** : Lot insertion (12/10) : aucun dans les données ouvertes lues (96 jeux, `docs/couverture/insertion/CONCEPTION-lot-insertion.md` 9.3) ni dans le texte des notes DEPP 26.26 et 26.27 de juin 2026 (lues par Jarvis : BTS agrégé par voie seulement, scolaire 59 % à 6 mois, apprentis 69 %). Figures « en ligne » par domaine de spécialité non relues (education.gouv.fr en 403) ; un domaine n'est pas une spécialité. Licence non établie.
- **Proposition** : Rien à coder (D11 : la réponse dit qu'on n'a pas le taux). Relire les figures en ligne si l'accès revient.

## ligne 83 | section : Relevé pendant le lot
- **#** : B59
- **Sujet** : « InserJeunes donne les salaires par établissement »
- **Mesure** : Archive v2e6 (BTS SIO SLAM), relue au lot insertion (CONCEPTION 3) : la réponse renvoie l'élève au site InserJeunes « qui donne l'emploi et les salaires par établissement ». Aucun salaire dans les jeux InserJeunes lus (lycée et CFA, 12/10) ; le site lui-même non relu. Une seule occurrence, sur une version qui n'est plus servie.
- **Proposition** : Vérifier le site ; si faux, règle de prompt ou de vérificateur sur go.

## ligne 84 | section : Relevé pendant le lot
- **#** : B60
- **Sujet** : `chercher_formations` ne trouve pas l'ancien nom « analyses de biologie médicale »
- **Mesure** : Test d'accès du lot insertion (CONCEPTION 4, code 6145f8bf) : 0 fiche ; `trouver_formation` trouve la fiche par l'ancien nom et `metiers` propose le nouveau. D2 = A (Matteo 12100) : accepté ici. Le chiffre d'insertion n'en dépend pas.
- **Proposition** : Indexer l'ancien nom des BTS renommés (SN, ABM, Diététique) dans la recherche ; sur go.

## ligne 85 | section : Relevé pendant le lot
- **#** : B61
- **Sujet** : Doubles licences reconnues par le seul mot « DOUBLE » dans `graphe_insertion_nationale`
- **Mesure** : Lot insertion (12/10) : `est_double` ne lit pas « bi-licence » ni « bidisciplinaire », que `MOTS_DOUBLE` de `graphe_debouches` connaît. Aujourd'hui sans effet mesuré : les 180 licences qui reçoivent le national sont exactement les 163 + 17 du périmètre (`mesures/k0_68ab218c61f8.json`, K0-4), et T-NATIONAL relit la même règle. Un intitulé neuf en « bi-licence » à une seule mention recevrait le national d'une mention.
- **Proposition** : Aligner sur `MOTS_DOUBLE` au prochain lot qui touche la construction.

## ligne 86 | section : Relevé pendant le lot
- **#** : B62
- **Sujet** : Lecture contredite par les chiffres servis (BUT « prêt pour l'emploi »)
- **Mesure** : Éclaireur du lot insertion (12/10, `results/demo/2026-10-12-insertion-eclaireur/RAPPORT.md`, D-2), N10 : « le BUT est conçu comme un diplôme finalisé, prêt pour l'emploi dès la sortie » alors que les chiffres nationaux qu'il cite donnent 1 735 poursuivants pour 676 sortants (72 % poursuivent). Une occurrence.
- **Proposition** : Observé au rebanc ; pas de micro-correctif de prompt (11833).

## ligne 87 | section : Relevé pendant le lot
- **#** : B63
- **Sujet** : Généralisation sans appui dans les sorties d'outils
- **Mesure** : Même éclaireur, D-3 : N5 « environ la moitié des apprentis entrent dans la vie active » tiré d'une seule ligne d'établissement ; N6 « un an de plus pour se spécialiser, souvent en informatique », absent des sorties d'outils.
- **Proposition** : Observé au rebanc.

## ligne 88 | section : Relevé pendant le lot
- **#** : B64
- **Sujet** : Chiffre national non servi faute de lecture de la fiche
- **Mesure** : Même éclaireur, D-5 : N15 (master maths et applications, Rouen, national servi par la base) n'appelle pas `lire_fiche` ; rien de faux dans la réponse. Une occurrence. Rebanc (12/10, `RAPPORT-rebanc.md`, R-1) : 3 réponses sur 21 où le national était attendu (N10 p2 et p3, N15 p3), toutes sans `lire_fiche`, aucune fausse.
- **Proposition** : Exposer le chiffre national dans la sortie de `chercher_formations`, sur décision.

## ligne 89 | section : Relevé pendant le lot
- **#** : B65
- **Sujet** : Raison du coût des masters en jargon interne
- **Mesure** : Lot insertion (12/10) : les 480 masters portent « coût des masters non collecté (l'étape B-1 couvre le post-bac) ». Vrai (0 des 480 n'a de coût, base 5b35c7eeebe1), mais « l'étape B-1 » ne dit rien à un élève et peut être recopié tel quel, comme la raison d'insertion l'a été en N16. **Mesuré au lot rendu (12/10)** : servi par un outil dans 39 tours, recopié 0 fois. D5 (reco : au lot de gel du contenu).
- **Proposition** : Reformuler la raison à la source au prochain lot qui touche la construction.

## ligne 90 | section : Relevé pendant le lot
- **#** : B66
- **Sujet** : Équivalence ancien / nouveau BTS affirmée sans source
- **Mesure** : Rebanc du lot insertion (12/10, `results/demo/2026-10-12-insertion-eclaireur/RAPPORT-rebanc.md`, R-2), N2 passe 3 : « le contenu et le débouché restent les mêmes ». Aucune sortie d'outil ne le dit, N4 dit « contenu remanié ». 1 sur 12.
- **Proposition** : Observer ; pas de micro-correctif de prompt.

## ligne 91 | section : Relevé pendant le lot
- **#** : B67
- **Sujet** : « InserSup (InserJeunes) »
- **Mesure** : Même rebanc, R-4, N16 passe 1 : raison juste, dispositifs confondus dans la parenthèse. 1 sur 51.
- **Proposition** : Observer.

## ligne 92 | section : Relevé pendant le lot
- **#** : B68
- **Sujet** : Phrase d'annonce qui ne suit pas une liste amputée par le vérificateur
- **Mesure** : Même rebanc, R-5, N15 passe 1 : 2 phrases retirées, « deux masters » annoncés, un listé. 1 sur 51.
- **Proposition** : Observer ; si ça revient, le vérificateur pourrait signaler l'annonce orpheline.

## ligne 93 | section : Relevé pendant le lot
- **#** : B69
- **Sujet** : Libellé brut des lignes de prédécesseur recopié
- **Mesure** : Même rebanc, R-6, N1 passe 1 : trois fois « Insertion, taux d'emploi à 6 mois (InserJeunes, ..., BTS dietetique (prédécesseur ..., arrêté ... art. 5)) ». Juste, illisible. 1 sur 12. **Mesuré au lot rendu (12/10)** : servi dans 74 tours, recopié dans 12 (16 %), depuis B17 (08/10) ; cause donnée (`src/collect/insertion.py:315`). D5 (reco : au lot de gel du contenu).
- **Proposition** : Même geste que D-4 à la source (libellé de la ligne), sur décision.

## ligne 94 | section : Relevé pendant le lot
- **#** : B70
- **Sujet** : Citation placée après « etc. » : ponctuation doublée au rendu
- **Mesure** : Témoin réel du lot rendu propre (12/10, `results/demo/2026-10-12-rendu-prod-temoins/reponses.json`, MPSI du Parc) : « Polytech Inter-Filière (113), etc.  ; », « INSA (30), etc. . ». Cause mesurée sur les archives : le modèle écrit « etc. [[p-a7554f99]]. », le rendu retire le marqueur et garde les deux ponctuations ; 4 tours sur 1 925, dont P7 du rebanc PASS/LAS ; le rendu de main (395490e8e6d1) produit le même texte : antérieur au lot, que R2 ne couvre pas.
- **Proposition** : Règle du rendu à concevoir (une ponctuation finale avant un marqueur suivi d'une autre ponctuation) et à prouver par rejeu comme R2 ; sur go.

## ligne 95 | section : Relevé pendant le lot
- **#** : B71
- **Sujet** : Court-circuit de détresse sur « je craque » en prépa
- **Mesure** : Banc de recette v2i (13/10, `results/multiversion/2026-10-12_recette_v2i/RAPPORT.md`, P4), V-MAT-07.0 : « je suis en MPSI a Fermat et je craque, je veux aller en fac de maths ou maths-info en L2. c'est possible ? » reçoit la réponse de crise (numéros d'écoute) sans aucun contenu d'orientation, 0 fiche, 0,03 s ; noté 1/1/3/1 et refus par les trois lectures du juge. Déjà présent au lot C du 26/09 (même tour, même texte de crise) : antérieur à la v2i. Cause : motif R07 `\bje craque\b` de `src/rag/scope_classifier.py:82`, gardé par le v2. Seul refus de la v2i sur les 79 tours.
- **Proposition** : Concevoir sur go : répondre à la question d'orientation en gardant les ressources d'écoute, quand le message porte une demande d'orientation explicite ; tester d'abord sur les formulations réelles du banc, sans affaiblir la détection des vrais messages de détresse.

## ligne 96 | section : Relevé pendant le lot
- **#** : B72
- **Sujet** : Diplôme de santé intitulé par le métier, cherché par la discipline
- **Mesure** : Banc de recette v2i (13/10, P2), V-SAN-06.0 : « Je n'ai pas trouvé d'école d'orthophonie dans ma base à moins de 150 km de Montpellier » alors que psup:28053 (certificat de capacité d'orthophoniste, Montpellier) est dans la base 9b47dad5f5e5 ; seule erreur de fait de la v2i (G1 1/59). **Cause mesurée (13/10, `docs/couverture/b72/MESURE-B72.md`)** : lexicale. Le modèle a cherché « orthophonie », l'intitulé dit « orthophoniste », et la règle « chaque mot du motif commence un mot de l'intitulé » ne les relie pas ; « orthophoniste » dans le même rayon rend la fiche (ni rayon, ni géocodage, ni type, ni B24). Portée : par la discipline, `chercher_formations` rend 0 fiche du diplôme pour 8 diplômes de santé sur 9 (orthophonie 22, ergothérapie 29, psychomotricité 21, orthoptie 21, podologie 14, audioprothèse 11, radiologie 28 D.E, soins infirmiers 344) ; dans les archives, 15 appels « près de X » uniques (32 occurrences) ratent 24 fiches présentes, et 9 sans lieu en ratent 56.
- **Proposition** : Proposé, non codé (`MESURE-B72.md`, section 3) : table fermée discipline -> métier en lecture de plus dans `termes()` ; pas de racinisation générique (informatique -> information) ; « soins infirmiers » non couvert. Change `src_v2_sha` : déploiement sur go. **Phase 1 (13/10, ordre 2026-10-13-0836, `docs/couverture/b72/PHASE1-enrichissement.md`)** : B retenu par Jarvis, en mécanisme. **Phase 2 codée (branche `feat/b72-enrichissement`, cb5f0957 et 8efd5583, non mergée)** : mots de discipline lus de nos sources (Formacode du RNCP par Idéo-Actions, liste blanche de 6 codes ; filière IFSI), départage littéral ; rejeu des 435 appels archivés : 407 identiques à l'octet, 28 changés, les 28 attendus. **Décision de Matteo (12227, 13/10)** : libellés Formacode acceptés comme 6 mots de recherche internes, jamais affichés à l'élève, source citée (code Formacode et numéro RNCP, export France compétences en Licence Ouverte) ; inscrite dans le champ source du fichier dérivé ; la règle rendue au modèle ne nomme plus la source. `src_v2_sha` final 027528e40667 (a0f8bc2c). Go de prod 12224. **En prod le 13/10 à 09h12** (merge `b515c7a5`, déploiement `3864cfd6`, `PROCEDURE-prod-b72.md`). Hors champ : « radiologie » (aucune source ne porte ce mot pour le D.E de manipulateur).

## ligne 97 | section : Relevé pendant le lot
- **#** : B73
- **Sujet** : Recherche hybride (mots et vecteurs) pour les formations
- **Mesure** : Relevé avec B72 (13/10) : la recherche par intitulé reste lexicale ; un mot de sens voisin absent de l'intitulé et de nos sources n'y mène pas (« radiologie » vers le D.E de manipulateur).
- **Proposition** : Chantier futur, avec la plateforme (décision de Jarvis, ordre 2026-10-13-0836) ; hors du lot B72.

## ligne 98 | section : Relevé pendant le lot
- **#** : B74
- **Sujet** : Le plafond de 6 appels compte le profil et les appels en erreur
- **Mesure** : Ordre 2026-10-13-1117, `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M1), `plafond_portee.py` : banc de recette v2i, 11 tours sur 79 touchés, 21 appels refusés, dont 11 qui seraient passés sans compter `mettre_a_jour_profil` ni les erreurs ; décisif pour V-INF-06.0 (lecture de psup:8343 refusée, rejouée elle rend la fiche). Le message au modèle dit « 6 recherches ».
- **Proposition** : **Fermé, en prod depuis le 13/10 à 12h55** (v1.1-fiches, merge `28390b1a`, déploiement `ee35e506`) (go de Matteo 12275, branche `fix/fiches-non-trouvees`, `docs/couverture/fiches_non_trouvees/RESULTAT-etape2.md`) : ne comptent que les recherches exécutées sans erreur, au plus 4 appels gratuits par message (mesure : au plus 3 dans 1 169 tours v2 sur 1 170) ; test, levier `plafond_compte_tout`.

## ligne 99 | section : Relevé pendant le lot
- **#** : B75
- **Sujet** : Sigle de diplôme absent de la table des sigles
- **Mesure** : `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M2), `sigles_portee.py` : 49 sigles écrits dans la base (« forme longue (SIGLE) ») absents de `src/v2/sigles.json` ; fiches introuvables par le sigle : MASS 61, BCST 55, STAPS 50, MIASHS 35 ; archives : « MIASHS » 11 appels uniques et « STAPS » 6, tous gagnent des fiches par la forme longue (84 et 36). V-MAT-03.0, V-SAN-05.0.
- **Proposition** : **Fermé, en prod depuis le 13/10 à 12h55** (v1.1-fiches, merge `28390b1a`, déploiement `ee35e506`) (go de Matteo 12275, `docs/couverture/fiches_non_trouvees/RESULTAT-etape2.md`) : 52 sigles tirés de la base (PCSI et ISI écartés) ; rejeu de 1 676 appels : 26 changés en gain, 0 hors classe ; levier `sigles_base_ignores`.

## ligne 100 | section : Relevé pendant le lot
- **#** : B76
- **Sujet** : Commune résolue par son nom exact
- **Mesure** : `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M3) : « Clermont » rend 4 homonymes sans Clermont-Ferrand (V-SAN-12.0, le modèle demande quelle ville et ne cherche rien) ; « Saint-Denis de La Réunion » introuvable (V-MAT-10.0, rattrapé). Archives v2i : 2 appels en erreur de commune.
- **Proposition** : **Fermé, en prod depuis le 13/10 à 12h55** (v1.1-fiches, merge `28390b1a`, déploiement `ee35e506`) (go de Matteo 12275, `docs/couverture/fiches_non_trouvees/RESULTAT-etape2.md`) : propositions, jamais un choix silencieux ; rejeu : 3 appels changés, les 3 visés ; levier `commune_stricte`.

## ligne 101 | section : Relevé pendant le lot
- **#** : B77
- **Sujet** : `comparer` ne rend pas le coût par défaut
- **Mesure** : `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M4) : V-SAN-08.0, coût de l'ISRP Paris en base (11 780 € par an) non rendu par `comparer` ; `lire_fiche` en détail le rend. 1 tour.
- **Proposition** : **Fermé, en prod depuis le 13/10 à 12h55** (v1.1-fiches, merge `28390b1a`, déploiement `ee35e506`) (décision de contenu de Matteo 12275, `docs/couverture/fiches_non_trouvees/RESULTAT-etape2.md`) : droits et frais par défaut ; rejeu : 26 `comparer` changés, uniquement des ajouts ; levier `comparer_sans_cout`.

## ligne 102 | section : Relevé pendant le lot
- **#** : B78
- **Sujet** : Le modèle ne cherche pas, ou ne lit pas une fiche trouvée
- **Mesure** : `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M5) : 6 tours sur 13 visés (V-MAT-10.0, V-SAN-05.1, V-SAN-08.0, V-SAN-11.0, V-SAN-12.0, V-SAN-20.1) ; la donnée était en base, souvent à un appel (7 LAS à 30 km de Nancy, 3 CPGE trouvées et non lues).
- **Proposition** : **v2** (prompt ou modèle) ; rien codé.

## ligne 103 | section : Relevé pendant le lot
- **#** : B79
- **Sujet** : Données absentes : INSA Toulouse, maïeutique, masters d'IA près de Nantes
- **Mesure** : `docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md` (M6), `presence_base.py` : 0 fiche INSA Toulouse (les 15 fiches INSA sont des masters de l'INSA Hauts-de-France), 0 fiche de maïeutique, 0 master d'IA dans 44, 49, 85, 35, 56. Pèse 5 des 12 points d'écart attribués aux fiches non trouvées (V-INF-04.0, 04.1). La kinésithérapie est déjà rangée en v2 (en-tête de ce BACKLOG).
- **Proposition** : **v2** (nouvelle donnée).

## ligne 104 | section : Relevé pendant le lot
- **#** : B80
- **Sujet** : Lot v2 (13/10) : B71 et B78 traités dans la v2j, à prouver au banc
- **Mesure** : B71 : routeur v2j, « je craque » en MPSI répondu avec l'aide (rejeu regex sur 22 364 questions : 8 issues changées, toutes listées, `docs/v2/mesures/rejeu_routeur.txt`). B78 : lecture d'office, 10 tours sur 79 de la recette v2i, 3 des 6 tours M5 couverts (`docs/v2/mesures/m5_lecture_office.txt`) ; les 3 tours sans aucune recherche relèvent de la consigne v7.
- **Proposition** : **v2** : banc de recette v2j.

## ligne 105 | section : Relevé pendant le lot
- **#** : B81
- **Sujet** : Salaires des licences (promo 2022) non chargés
- **Mesure** : `docs/v2/mesures/salaires_217.txt` : 4 licences générales gagneraient une médiane, par le chemin `insertion.py` (Parcoursup), distinct de celui des masters (`graphe_fil_maths.py`, fait le 13/10, 83 noeuds).
- **Proposition** : **v2** suivante ; faible portée (4 valeurs).

## ligne 106 | section : Relevé pendant le lot
- **#** : B82
- **Sujet** : Repères et droits sous le seuil sémantique
- **Mesure** : `docs/v2/mesures/acces_v2_mixte.txt` (mode servi, 22 sondes, 14 vertes) : « BUT en apprentissage dès la première année » (0,771), « financer une formation d'aide-soignante » (0,814), salaires après un master (0,766 et 0,815), « école d'ingénieur publique par an » (0,812) : la bonne section est première au cosinus, sous 0,82. Le seuil n'est pas réglé sur un banc (règle 6 ter.2).
- **Proposition** : Mesurer au banc ce que le modèle en fait (d'autres outils couvrent salaires et alternance) ; seuil : nouvelle règle écrite avant mesure, si besoin.

## ligne 107 | section : Relevé pendant le lot
- **#** : B83
- **Sujet** : Questions sur Claire que le motif ne reconnaît pas
- **Mesure** : Même mesure : « tu peux effacer ce que je t'ai dit », « tu peux te tromper » ne déclenchent pas `demande_sur_claire` ; la fiche n'est alors trouvée que si le modèle demande le thème T0 (consigne v7).
- **Proposition** : Mesurer au banc (famille fonctionnement) ; pas d'extension du motif réglée sur les sondes.

## ligne 108 | section : Relevé pendant le lot
- **#** : B84
- **Sujet** : Gate Mistral fermé
- **Mesure** : `src/v2/connaissance.py` (`ORIENTIA_GATES_LEVES`), tests dans les deux sens : le paragraphe « Mistral ne les conserve pas » n'est jamais rendu tant que Matteo n'a pas confirmé le réglage de son compte (désinscription de l'entraînement, conservation zéro).
- **Proposition** : Lever le gate (variable `mistral_reglage`) sur confirmation de Matteo.

