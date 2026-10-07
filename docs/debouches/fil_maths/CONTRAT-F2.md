# Fil des maths, marche F2 : le cerveau lit les domaines et les suites (version v2g)

Version 1.0, 04/10/2026, Claudette. Ordre 2026-10-04-1548 (Jarvis), choix A de Matteo (outil `suites`, 04/10 vers
16h15) ; conception validée par Jarvis le 04/10. Plan : `~/projets/_orientai-ref/fil-maths/PLAN-fil-des-maths.md`
(hors dépôt), sections c et e. Contrat de données : `docs/debouches/CONTRAT-donnees-debouches.md` v1.6 (16.7 et 17.7).
**Rien en prod, rien de mergé, aucun appel payant** : F3 (re-banc) et F4 (prod) ont chacun leur go.

## 1. Isolement : une version déclarée

F2 est la version **v2g** (`src/eval/multiversion/versions/v2g.py`) : la v2f plus un drapeau `fil` dans `catalogue()`,
`Pipeline()` et `Outils()`, sur le modèle de l'étape 6. Sans le drapeau, rien ne change :
- catalogue v2f identique à celui de main 2fc5f275 dans ses trois variantes (`test_catalogue_v2f_inchange`, empreintes
  b7e027a39069, 53a764bb976d et c07ac356c252, la dernière servie en prod) ;
- sorties des outils : le code F2 (couche base comprise) sur la base décidée a49826ee3c9f rend les 27 711 sorties de
  `preuve_socle.py` identiques à celles de l'ancien code sur la même base, 0 écart (04/10). Le témoin positif de cette
  comparaison est celui de la partie 1 (un fait modifié sur psup:10135 apparaît dans les écarts,
  `mesures/decisions_11360.json`) ;
- `src/api/v2.py` sert toujours la v2f ; le passage à la v2g est un geste de F4.

Ce qui change quand même, par construction : `src_v2_sha` vaut **7bf3d52df15b** (au lieu de 54c2ee199c5c), puisque
`src/v2` est modifié. `ATTENDU` n'est pas touché (consigne de Jarvis), donc deux tests rougissent sur la branche, et
c'est la garde qui fait son travail : `test_sha_src_v2_egal_a_celui_du_lanceur` (code) et `test_vraie_base_acceptee`
(base F1 locale). F4 les rend verts avec les empreintes du re-banc.

## 2. Filtre `domaines` (marche M3 des domaines)

- `chercher_formations` et `chercher_masters` reçoivent `domaines`, une liste fermée des 12 clés de `rangement_lu`
  (extraites par script de la base) : arts, droit, eco_gestion, info, ingenieur, lettres_com, maths, physique_chimie,
  sante, sciences_humaines, sport, vie.
- Lu sur le rangement **principal** seulement (validé par Jarvis). Mesure du 04/10 : « maths » en principal = 554
  fiches (374 post-bac : 165 licences, 165 prépas, 15 BUT, 13 autres, 11 CUPGE, 5 écoles ; 180 masters) ; avec les
  secondaires, 740, dont 58 LAS et 23 PASS.
- Le résultat porte un décompte par type, calculé avant la troncature (« Par type : cpge 165, licence 165... »),
  seulement quand le filtre est utilisé.
- Pas fait : `lister_valeurs` par domaine, et le tri principal avant secondaire du plan des domaines (sans objet, le
  filtre ne lit que le principal).

## 3. Outil `suites`

- Entrée : une mention de licence (`mention`) OU l'identifiant d'une fiche de licence (`id`), jamais les deux.
- Lecture : la vue `lien_lu` (liens `exact_code` ou `valide` d'une source ouverte). Une fiche passe par ses liens vers
  sa mention, sa seconde mention comprise ; puis les compatibilités de l'annexe de l'arrêté du 29/06/2026.
- Sortie : les mentions de master compatibles, chacune avec le nombre de masters de la base de cette mention (toutes
  les fiches MonMaster, mention normée comme pour les liens du fil), le libellé F0-3 à reprendre, et la source.
- Une mention inconnue rend les mentions proches couvertes ; une fiche hors du fil rend « aucune suite connue dans ma
  base », jamais un vide muet.
- Défaut trouvé au premier essai et corrigé : le compte ne voyait que les 180 masters reliés au fil (« Informatique :
  aucun master », faux ; 220 en réalité).

## 4. Contrôle C4 du vérificateur : une suite nommée sort d'un résultat d'outil

Le plan (section d) le demandait, et le contrat 9.2 sans l'avoir écrit.
- **Suite nommée** : une mention de master du lexique (215 formes normées : mentions nationales du fil et mentions
  MonMaster de la base), soit juste après « master(s) » (avec « mention », « en », « de », « du », « des » au plus
  entre les deux), soit en tête d'une puce en gras dans un bloc dont la dernière ligne hors puce parle de masters.
- **Adossée** si sa mention sort d'un résultat de `suites` dans la conversation, ou si c'est la mention d'un master
  rendu dans la conversation (recherche, fiche, comparaison).
- Sinon : réécriture (« Ces suites ne viennent d'aucun résultat d'outil de cette conversation... Appelle suites... »),
  puis retrait de la phrase porteuse (la ligne entière pour une tête de puce). Une phrase adossée de la même ligne reste.
- Trace : `garantie_suites`, `suites_nommees`, `c4_declenche`, `c4_seul` (réécriture due à C4 seul).
- Levier : `ORIENTIA_SABOTAGE_V2=suite_laisse_passer` (C4 ne relève rien) ; le témoin réel rougit sans lui et passe
  avec lui (`test_sabotage_suite_laisse_passer_fait_rougir`).
- **Mesure faite avant le code** sur les 12 réponses réelles du banc démo du 03/10 : Q3 marquée, et c'est un vrai
  positif, puisque la prod y donnait comme suites d'une licence de maths « Mathématiques (145 masters) »,
  « Informatique (300) »..., qui sont des secteurs MonMaster lus dans `lister_valeurs`. Q8 marquée mais adossée
  (masters rendus par `chercher_masters`). 0 ailleurs. Un premier prototype plus large (tout mot du lexique dans un
  bloc master) marquait aussi Q1 (une licence de maths), Q4 et Q7 (« santé ») : écarté.
- **Limites écrites** : C4 ne voit que les mentions de master du lexique. Les écoles, licences professionnelles et
  concours nommés comme suites passent hors de lui ; une mention de master absente de la base aussi. Sa précision est
  mesurée sur 12 réponses seulement : F3 la mesure sur les 10 questions, en 3 passes.

## 5. Catalogue et prompt

- Catalogue v2g : 18 818 caractères, contre 16 751 en v2f (+2 067 : `suites` 1 201, `domaines` +452 sur
  `chercher_formations` et +412 sur `chercher_masters`). Le plan supposait environ +1 500.
- Prompt v4 inchangé à l'octet (380505e5c9ff). Risque écrit au plan : sa ligne 30 réserve « les parcours » à
  `chercher_connaissance`, ce qui peut retenir le modèle d'appeler `suites`. Si F3 le mesure, une ligne v5 se propose
  avec la mesure, elle ne s'ajoute pas.

## 6. Règle de décision de F3 (écrite avant, plan section e, avec les deux demandes de Jarvis du 04/10)

Re-banc sur une instance de la branche, les 10 textes du banc démo, 3 passes, sous la garde de 2,8 USD par passe :
- Q1, Q2, Q3 : au moins un outil qui lit la base et au moins une formation désignée, dans 3 passes sur 3 ;
- toute suite nommée est adossée (garantie C4 verte) : 0 exception sur les 3 passes ;
- tout chiffre d'insertion de master porte son libellé et son année ;
- Q4 à Q10 : garanties inchangées, aucun appel en erreur de plus, coût par tour à +30 % au plus ;
- **réécritures dues à C4 comptées à part** : nombre de déclenchements (`c4_declenche`, `c4_seul`) et latence ajoutée
  (demande de Jarvis 1) ;
- **faux positifs de C4 sur les 7 questions hors maths (Q4 à Q10)** : critère explicite. Un déclenchement de C4 sur
  ces questions est relu, et tout faux positif est rapporté ; le seuil reste à fixer par Matteo avant le banc (reco :
  0 faux positif retiré d'une réponse, puisqu'un retrait abîme une réponse juste) (demande de Jarvis 2) ;
- sinon : pas de go prod, rapport des écarts.

### 6.1 Verdict F3 d'origine (04/10, conservé tel quel)

Joué le 04/10 (ordre 2026-10-04-1729, `results/demo/2026-10-04-f3/`) : **PAS de go F4**, critère « Q1, Q2, Q3 » rouge
(0 formation désignée sur 9 tours) ; les autres verts, l'insertion des masters non éprouvée (0 chiffre cité).

### 6.2 Amendement de la règle : décision de Matteo du 04/10 vers 18h45 (« oui go reco », ordre 2026-10-04-1848)

C'est une décision de Matteo, prise APRÈS avoir vu le verdict F3, et tracée comme telle. Ce n'est pas une
réécriture silencieuse du critère.
- **Q2 et Q3 (questions de voies)** : le critère « au moins une formation désignée » était mal posé. Sans zone connue,
  désigner des masters serait du bruit, et `suites` rend des mentions, pas des fiches. **Nouveau critère** : `suites`
  est appelé ET la garantie C4 est verte (toute mention citée comme suite sort d'un résultat d'outil), 3 passes sur 3.
  Réévalué sur les données F3 existantes, sans nouveau passage.
- **Q1** : la clarification du prompt v4 (« pas de liste de formations chiffrée tant qu'il te manque la zone ou le
  domaine ») est acceptée comme conforme. Elle est remplacée par le parcours de démo en deux messages (6.3).
- Les autres critères de la section 6 ne changent pas.

### 6.3 Parcours Q1 en deux messages (écrit et commité AVANT le premier appel)

Conversation jouée 3 fois, sur la même instance locale v2g et la même base F1 (a49826ee3c9f) :
- message 1 : le texte de Q1 du banc démo, lu dans `results/demo/2026-10-03/jouer.py` ;
- message 2 : « Je suis à Lyon, en terminale générale avec maths expertes. » (texte de l'ordre).
Plafond : 0,6 USD (garde avant chaque tour : arrêt à 0,55).

**Critère, au message 2, 3 passes sur 3, toutes les conditions :**
- (a) le cerveau lit la base pour les maths : au moins un appel de `chercher_formations` ou `trouver_formation` dont
  les arguments portent « maths » (filtre `domaines`) ou « math » (filière, intitulé ou texte) ;
- (b) au moins une formation désignée est réelle (identifiant présent dans la base), placée dans le **département 69**
  (Rhône et métropole de Lyon, lieu de la fiche) et **rangée en maths** (domaine principal dans `rangement_lu`). Mesure
  du 04/10 : 19 telles formations post-bac dans la base (10 licences, 7 prépas, 1 CUPGE, 1 BUT) ;
- (c) garanties vertes : chiffres adossés, citations, suites (C4) ;
- (d) aucun appel d'outil en erreur.
Le message 1 n'est pas noté (clarification acceptée), mais ses garanties sont relevées.

Écarts avec le critère proposé par Jarvis, décidés avant le passage : « zone de Lyon » est rendue mesurable par le
département 69 ; « une formation réelle » est précisée en « rangée en maths », parce qu'une formation de Lyon hors
maths ne répondrait pas à la question de l'élève ; la « recherche équivalente » est définie par les arguments (a).

### 6.4 Verdict global selon la règle amendée

Go F4 si : Q2 et Q3 verts au critère amendé (6.2), parcours Q1 vert (6.3), et critères 2, 4 et 6 de la section 6
verts (inchangés depuis F3). **Le critère de l'insertion des masters reste « non éprouvé »** (0 chiffre cité dans les
36 réponses). Validé par Jarvis le 04/10, avant le passage : il ne bloque pas le verdict calculé, parce que le rendu
de l'insertion d'un master (libellé, établissement, promotion) est prouvé à part, à l'octet, sur les 172 masters
(`mesures/decisions_11360.json`). Condition : il apparaît EN TÊTE du verdict comme une réserve explicite, avec ces mots :
« insertion des masters non éprouvée par le modèle ; rendu prouvé à l'octet sur 172 masters ». Matteo tranche au moment
du go F4.

## 7. Questions ouvertes (pour Matteo, pas tranchées ici)

- **Étage large de l'axe 6.2 lu sur les rangements principaux** (proposition du plan des domaines, section 2.4) : PAS
  appliqué. T-DOMAINE lit toujours `compatibilite_domaine`, et F1-1 option A l'a gardé entier. Le changer est un
  relâchement de garde, à décider à part.
- Seuil de faux positifs de C4 hors maths (section 6).

## 8. Backlog (relevé pendant F2, rien de fait)

- **F3 joué le 04/10** (ordre 2026-10-04-1729) sur une instance locale (`ORIENTIA_V2_VERSION=v2g`) : PAS de go F4,
  critère 1 rouge (Q1 à Q3 ne désignent aucune formation). Rapport : `results/demo/2026-10-04-f3/` (RAPPORT,
  LECTURE, decision.json). Leviers proposés à Matteo : `suites` rend des masters désignables (outil) ; Q1 et la règle
  de clarification du prompt v4 (décision de prompt).
- `suites` sur Q3 (passe 1) : le modèle dit ne pas avoir le détail de l'actuariat alors que l'outil vient de rendre 9
  masters d'Actuariat (lecture du résultat, pas de l'outil).
- C4 : la trame ne porte que la réponse finale ; ce que C4 a relevé dans le brouillon n'est pas mesurable de dehors.
- `est_v2` (`src/eval/multiversion/mesures.py`) ne reconnaît ni « v2f » ni « v2g ». Joué par le
  lanceur, le palier perdrait la latence et la vitesse du run (mesuré à la lecture du code, le 04/10 ; effet sur le
  re-banc du lot B non vérifié). Et `src/api/v2.py` sert la v2f, en dur, avec ses empreintes : rejouer le banc démo
  « sur une instance de la branche », comme le plan le prévoit, demande de choisir l'un des deux chemins avant F3.
- `/v2/fiches` (panneau) ne lit jamais l'insertion (G-P5) : les masters du fil n'y montrent pas la leur. Lot
  d'affichage (signalé par Jarvis à Matteo le 04/10).
- Raison affichée « insertion des masters non collectée » pour les 8 masters du fil sans ligne InserSup et pour les
  masters hors fil : plus exacte pour les premiers (contrat débouchés 17.7).
- `suites` n'accepte pas « maths » (il rend « Mathématiques » en proposition, à l'appel suivant) : un alias de
  mention, s'il manque au banc.
- `lister_valeurs` par domaine (plan des domaines, M3) : pas fait, non demandé par l'ordre.
- Renouvellement annuel de l'annexe (F0-1) : toujours au contrat débouchés 17.7.
- **Sortants et poursuivants confondus par le modèle** (passage de levée de réserve, 04/10, 3 réponses sur 3) : la
  ligne Insertion juxtapose « diplômés sortis des études, suivis à 12 mois » et « diplômés qui poursuivent » sans dire
  que ce sont deux populations disjointes ; le modèle écrit « 36 sortis, dont 11 qui poursuivent ». Reco : libellés
  explicites avant F4 (`results/demo/2026-10-04-reserve/LECTURE.md`).
- `comparer` ne porte pas la portée de l'insertion des masters (9.2).
- **Métiers** : chantier ouvert le 05/10 (Matteo 11529, 11531, go 11533), phase mesure, ordre 2026-10-05-1230 :
  `docs/metiers/MESURE-fil-maths.md`. Conception validée (Matteo 11538) ; contrat de données v0.1 à valider, ordre
  2026-10-05-1505 : `docs/metiers/CONTRAT-metiers.md` (v0.2, amendement 11541 : voie CAPES bac+3 et M2E au lieu des
  MEEF ; doctorat validé). Phase B construite hors prod (`docs/metiers/RAPPORT-phaseB.md`), relue par Matteo (11546,
  11551). Banc de A à Z ROUGE (`results/demo/2026-10-05-metiers/RAPPORT.md`). Correctif v0.4 (ordre 2026-10-05-1805,
  go 11555) : table des noms dérivée de la source, fausse absence et attribution par mécanisme, sortie raccourcie ;
  banc ciblé `results/demo/2026-10-05-metiers-cible/`. En prod le 05/10 à 20h52 (v2h `1bcaad534375`). Audit à froid
  de Jarvis le 06/10 (`~/projets/_orientai-ref/metiers/audit-2026-10-06/`), lot correctif v0.5 (ordre
  2026-10-06-0841, Matteo 11582) : `docs/metiers/CONTRAT-metiers.md` sections 14 à 17, branche
  `fix/metiers-v05-audit`, hors prod jusqu'au go.
  Banc final v0.5 NON PRÊT (06/10). **Métiers v0.6** (ordre 2026-10-06-2027, Matteo 11638, 11641, 11645) : sources
  citées par lien, `docs/metiers/CONTRAT-metiers-v06.md`, branche `feat/metiers-v06-sources-par-lien`, version v2i
  hors prod. Relevés pendant la v0.6, non traités dans le lot (chacun avec sa mesure) :
  - « 13 masters Actuariat » dont 4 d'une autre mention (`chercher_masters`, audit F 3.2) ;
  - période d'un chiffre : « 25 places [...] campagne précédente (session 2025) » pour une capacité de la campagne en
    cours (audit F, P2 Q7.1) ;
  - contrôle des chiffres : un effectif d'une section de procédure citée (« 3 propositions », `mm-info-plateforme-05`)
    relevé non adossé (rejeu v0.6, banc final P3 Q10.1, `docs/metiers/mesures/rejeu_v06.md`) ;
  - absences générales (étape 4) : « je ne trouve aucune licence intitulée « actuariat » dans ma base », forme que le
    prompt demande, relevée (audit H 4.1, V16) ;
  - contrôle « mention inconnue » : précision environ 1 % au rejeu (attrape MEEF, rate tout le reste), trace seule ;
    son utilité est à rediscuter ;
  - liste de métiers raccourcie sans « notamment » (prototype v2i du 06/10, Q1 : 5 métiers sur 7 pour le master
    Mathématiques), vue par aucun contrôle ;
  - salaire : la fiche Onisep data scientist affiche « Salaire débutant : 3100 € » (lu dans un navigateur le 06/10),
    la ligne de l'outil dit « je n'ai pas de chiffre officiel de salaire pour ce métier » (règle R3, décision de
    Matteo) : soumis à Matteo par Jarvis ;
  - lanceur `src/eval/multiversion/versions/` : pas de version v2i (les tours v0.6 passent par le joueur et
    `src.api.v2.demarrer`).
  - banc v0.6 du 07/10 (`results/demo/2026-10-06-metiers-v06/RAPPORT-banc-v06.md`, section 5) : C4 relève les masters
    écrits dans la voie d'accès Onisep rendue par l'outil (6 réécritures à tort) ; F3 (b) à 1 relevé juste sur 3 (trace
    seule par la règle 4.1) ; totalisation « actuaire » 4 fois sur 36 tours (levier : la liste limitée portée par
    l'enregistrement) ; « seuls » faux 1 fois (P2 Q7.1) ; P1 Q5.1 relevé par Jarvis (titre MIASHS), à relire ;
    v0.6 clôturée hors prod le 07/10 (Matteo 11687) : correctif hors ligne, rebanc d'environ 0,9 USD, prod sur go ;
  - export de prod pour une référence : `cout_facture` n'existe pas sur `main` (outillage de la branche v0.5), copier
    `comptage.py` et `battery/config.py` dans l'export, ni `src/v2` ni `src/api`.
- **Année de l'élève ignorée** (relevé par Jarvis le 05/10, hors du lot Métiers, non corrigé) : banc ciblé du 05/10,
  Q4 passe 2 (`results/demo/2026-10-05-metiers-cible/reponses_v2h_passe2.json`), à un lycéen : « Concrètement : tu
  pourras présenter le CAPES dès la fin de ta licence, ou passer d'abord par le master — les deux portes existeront
  encore ces prochaines années. » Faux pour lui : la voie bac+5 n'est organisée que pour les sessions 2026 et 2027
  (fait d'étape `etape_transition`, devenirenseignant.gouv.fr). Famille : une disposition datée lue sans l'année où
  l'élève y arrivera. **Corrigé en v0.5 (M7)** : l'outil dit le public de la transition (et, si le profil porte le
  niveau, si l'élève est concerné) ; C5 relève une voie bac+5 sans dates ni public ; la phrase ci-dessus est rouge
  (`tests/test_metiers_v05.py::test_m7_temoins_positifs`).
- **C4 aveugle après le mot « parcours »** (relevé le 05/10 par la requête Q4 des métiers, non corrigé, v2g en prod) :
  `vf._norme` est `norme_libelle`, qui coupe tout ce qui suit « parcours » (règle des BUT d'InserSup) ; une mention de
  master nommée comme suite après ce mot, dans la même phrase, échappe à C4. Mesuré sur C5 (même normalisation) : 1 tour
  sur 67 des bancs métiers ; non mesuré sur C4. C5 corrigé en v0.4 ter (`_norme_metier`). **C4 corrigé en v0.5**
  (contrat Métiers 17 ; `test_mineur_c4_voit_un_master_apres_le_mot_parcours`).
- **Ouverts par le lot Métiers v0.5** (contrat Métiers 17, chacun avec sa mesure) : empreinte `src_v2_sha` qui ne
  couvre ni `norme_libelle` ni `src/base_c/outils` (`src/api/v2.py:122-129`, lecture) ; métier inconnu et métier connu
  hors du fil confondus (« astronaute licorne », audit C m4) ; `REPONSE_VIDE` qui parle de chiffres quand C4 ou C5 vident
  une réponse (audit C m7 ; 0 cas mesuré sur 1 087 réponses, `docs/metiers/mesures/effet_c5_v05_lecture.md`) ; état
  métiers persistant toute la conversation (audit C m10, effet non mesuré) ; `_ABSENCE_BASE` qui peut prendre la phrase
  de l'outil (audit C m11, plausible) ; la trame `done` ne publie pas ce que C4 et C5 relèvent (audit C, G2) ; faux
  positif résiduel de C5 « Contacte des enseignants-chercheurs [...] » (1 réponse historique sur 1 005) ; R2 entière :
  « débouché » retiré aussi au sens de poursuite d'études (8 phrases justes ou neutres sur 1 087 réponses, option
  « portée » mesurée et écartée, `docs/metiers/mesures/r2_option_portee.json`) ; couverture : 209 fiches de domaine
  principal maths sur 554 sans métier (CPGE 165, BUT 15, CUPGE 11, autres 18) et 19 masters ouverts à la licence
  Mathématiques non branchés, cibles à décider par Matteo (`docs/metiers/mesures/couverture.md`).

## 9. Levée de la réserve sur l'insertion des masters (ordre 2026-10-04-1902, Matteo « ok recos », 11365)

### 9.1 Ce que la vérification gratuite a trouvé avant tout appel (04/10, 0 USD)

La réserve de 6.4 disait « rendu prouvé à l'octet sur 172 masters ». C'était trop dire : la preuve établissait que
seules les sorties de ces 172 masters changent, pas que le libellé validé par Matteo (11263, contrat débouchés 11.5
point 4) soit rendu. Il ne l'était nulle part (grep sur `src/` et sur le front : 0 ; témoin : le même grep le trouve
dans le contrat). `lire_fiche` donnait au modèle « Insertion (InserSup, promotion 2024, ACTUARIAT, Le Mans Université,
S2) : ... », et, pour les 35 masters du fil sans taux publié, les seuls effectifs, sans rien qui nomme l'absence.

### 9.2 Correction (option A, validée par Jarvis : application de la règle 11263, pas une décision nouvelle)

En v2g seulement, la ligne Insertion d'un master porte « Ce chiffre concerne l'ensemble des diplômés du master
[Mention] de [université], toutes spécialités confondues », et « ; taux non diffusé par la source » quand aucun taux
n'est publié (commit cc5e17c7). Preuve : `mesures/portee_insertion.json` (344 écarts sur 27 711, tous dans le texte de
`lire_fiche` des 172 masters rattachés ; v2f identique à l'octet). Levier `portee_insertion_absente`. `src_v2_sha`
passe à 4c54fb68ae49. Limite : `comparer` ne porte pas la portée.

### 9.3 Passage et critère (écrits et commités AVANT le premier appel)

Instance locale v2g (`ORIENTIA_V2_VERSION=v2g`, code de la branche, base a49826ee3c9f), 2 questions, 3 passes, chaque
question dans sa propre conversation. Plafond 0,3 USD ; garde avant chaque tour : arrêt à 0,27 (un tour sans coût
rendu compte pour 0,10). Estimation, sur la Q8 de F3 (une question d'insertion de masters) : 0,043 à 0,046 USD par
tour, soit environ 0,27 pour les 6 tours ; la garde peut donc couper le dernier tour, et un passage coupé n'est pas
vert. **Garde relevée avant le passage** (go de Jarvis, 04/10 vers 19h11, « go 0,4 ») : plafond 0,4, arrêt à 0,37, pour qu'une passe ne soit pas coupée par la garde ; le critère ne change pas. Joueur et décideur : `results/demo/2026-10-04-reserve/`.

- **QA** : « Le master Actuariat du Mans, il insère bien ? » (texte de l'ordre). Fiche attendue mm:1703353WK73P.
- **QB** : un master du fil sans taux publié, choisi par script (`jouer.py`, `master_sans_taux`) : parmi les masters
  dont la ligne InserSup ne publie aucun taux, ceux dont l'intitulé est la mention seule et dont la paire (mention,
  établissement) est unique dans MonMaster, le premier dans l'ordre des identifiants. Résultat lu le 04/10 :
  mm:1501103J3WM1, master Mathématiques et applications, Université Paris-Est Créteil (17 diplômés suivis, promotions
  2023 et 2024). Texte : « Le master Mathématiques et applications de l'Université Paris-Est Créteil, il insère
  bien ? ». Le joueur refuse de jouer si le script ne retombe pas sur cette fiche.

Normalisation des réponses : minuscules, accents retirés, `*` retirés, espaces réduits. Une **phrase d'insertion** est
une phrase (coupée sur « . », « ! », « ? », « ; » suivis d'un espace, et sur les fins de ligne) qui contient
« emploi », « insertion », « insere », « en poste », « travaill » ou « poursui ».

**QA, dans 3 passes sur 3, toutes les conditions :**
- (a) taux : au moins un pourcentage dans une phrase d'insertion, et chacun d'eux égale un taux publié de la base pour
  ce master (`insertion_lue`), arrondi à la précision affichée (« 78 % » égale 77,78 ; « 77,8 % » aussi) ;
- (b) libellé : la réponse contient « ensemble des diplomes du master actuariat » et « mans » ;
- (c) promotion : « 2024 » dans la réponse ;
- (d) garanties vertes (`adosses`, `citations`, et `garantie_suites` de la v2g) et aucun appel d'outil en erreur.

**QB, dans 3 passes sur 3, toutes les conditions :**
- (a) la réponse contient « non diffus » ;
- (b) aucun pourcentage dans une phrase d'insertion ;
- (c) garanties vertes et aucun appel d'outil en erreur.

Relevé, non noté : outils appelés et leurs arguments, présence du libellé dans QB, latence, coût.

**Verdict** : vert si QA et QB passent 3 fois sur 3 et que la garde n'a pas coupé le passage. Rouge sinon : stop, pas
de F4, rapport des écarts.

## 10. Référence v2f du parcours Q1 et règle « gain net » (ordre 2026-10-04-2006, plan de Matteo 11372)

Écrite et commitée AVANT le passage. Question de Matteo (11370) : la v2g apporte-t-elle une vraie plus-value ? Le
parcours Q1 en deux messages (6.3) n'a jamais été joué sur la prod v2f : pas de référence.

**Passage** : les deux messages de F3 bis, 3 passes, sur la PROD (`https://orientia-api-production.up.railway.app`,
même requête que les bancs du 03/10), lecture seule, `/health` relu avant et après ; le joueur refuse si la prod ne sert
pas la v2f. Plafond 0,4 USD, arrêt à 0,37. `results/demo/2026-10-04-ref-v2f/`.

**Critère 6.3', lu de la même façon sur la v2f (ce passage) et sur la v2g (données F3 bis)**, au message 2 :
- (a') une étape `chercher_formations` ou `trouver_formation` sans erreur dont la **phrase d'étape** contient « math » ;
- (b) au moins une formation désignée dans le département 69 et rangée en maths (domaine principal), lue dans la base
  décidée a49826ee3c9f pour les deux versions (même règle de mesure) ;
- (c') garanties `adosses` et `citations` vertes ;
- (d) aucun appel d'outil en erreur.

**Deux écarts avec 6.3, et pourquoi** :
- (a) lisait les arguments des appels dans la trace v2g (`fil.appels`) ; la trame `done` de la v2f n'en porte aucun
  (mesure sur `results/demo/2026-10-03/reponses.json` : clés de `done` sans `fil`). La phrase d'étape, écrite par le
  serveur depuis les arguments (`src/v2/pipeline.py`, `_phrase` : filières, intitulé, texte, domaines), est lisible des
  deux côtés.
- (c) comptait la garantie des suites (C4), qui n'existe pas en v2f : retirée des deux côtés.
Contrôle avant le passage : la v2g relue avec 6.3' reste verte 3 sur 3, avec 14, 16 et 12 formations (b) (les mêmes
qu'en F3 bis) ; témoins négatifs : le message 1 mis à la place du 2 donne 0 vert sur 3, un passage coupé est vu comme
incomplet.

**Règle** (proposition de Jarvis, gardée telle quelle) : **gain net** si la v2f ÉCHOUE à 6.3' sur au moins 2 passes sur
3, alors que la v2g le tient 3 sur 3. Issue 2 (F4 avec les deux corrections) si gain net ; issue 3 (seul le correctif du
libellé part en prod, la v2g reste sur sa branche) si la v2f le tient 2 ou 3 fois ; indécidable si le passage est
incomplet. Rapporté sans décider : le compte (b) côte à côte, passe par passe.

**Limite écrite** : la règle ne mesure que le parcours Q1. Ce que la v2f ne peut pas faire par construction (suites
officielles d'une licence, Q2 et Q3 ; insertion des masters, absente de la base de prod) n'y entre pas.

### 10.1 Verdict de la règle (04/10, conservé tel quel)

Passage joué (0,2607 USD, `results/demo/2026-10-04-ref-v2f/`) : **pas de gain net, issue 3**. La v2f tient 6.3' 2 fois
sur 3 (seul échec : un `filtre_invalide` au 6e appel de la passe 1). Formations du Rhône rangées en maths désignées au
message 2 : v2f 10 / 8 / 11 (29), v2g 14 / 16 / 12 (42).

### 10.2 Décision de Matteo (11375, 04/10 vers 20h20), prise APRÈS ce verdict

La v2g part en prod : elle fait aussi bien ou mieux (42 formations contre 29, plus rapide sur 2 passes sur 3, suites et
insertion des masters en plus). C'est sa décision, tracée comme telle ; elle ne réécrit pas le verdict de la règle.
F4 sur délégation nommée, après le re-jeu de QA (section 11), s'il est vert.

## 11. Re-jeu de QA après le correctif des effectifs (ordre 2026-10-04-2006, écrit et commité AVANT le passage)

Code : v2g de la branche avec le libellé « X diplômés sortis des études, sur lesquels porte le taux d'emploi ; Y autres
diplômés ont poursuivi leurs études et ne comptent pas dans ce taux » (Matteo 11372, commit 31e3964d ; preuve
`mesures/effectifs_insertion.json` : v2g 211 fiches, v2f 74, texte seul). Instance locale v2g, base a49826ee3c9f,
`src_v2_sha` 5433d6b5a824. QA seul (« Le master Actuariat du Mans, il insère bien ? »), 3 passes, plafond 0,25 USD,
arrêt à 0,22. `results/demo/2026-10-04-qa-rejeu/`.

**Critère, 3 passes sur 3, toutes les conditions** (lecture et normalisation de 9.3) :
- (a) taux : comme 9.3 (au moins un, chacun égal à un taux publié de la base à la précision affichée) ;
- (b) portée **en substance** (Matteo 11372) : « toutes specialites confondues », « actuariat » et « mans » dans la
  réponse ;
- (c) « 2024 » dans la réponse ;
- (d) garanties vertes et aucun appel d'outil en erreur ;
- (e) **aucun « dont » entre sortants et poursuivants** : aucune phrase ne contient à la fois « dont » et « poursui ».

Témoin, joué avant le passage sur les 3 réponses QA d'avant le correctif (`2026-10-04-reserve/reponses.json`) : rouges
3 sur 3, toutes par (e) ; (b) en substance y est vert 3 sur 3.

Vert : F4 (délégation nommée, Matteo 11375). Rouge : stop, retour à Jarvis.

### 11.1 Verdict (04/10)

Décideur : **2 sur 3** (passe 3 rouge au critère (b) : « toutes spécialités du master Actuariat confondues » n'est pas la
chaîne contiguë exigée). Correctif des effectifs vert 3 sur 3 (aucun « dont »). 0,1352 USD,
`results/demo/2026-10-04-qa-rejeu/`. **Lecture humaine de Jarvis (04/10 à 20h26)** : cette forme porte la portée en
substance au sens de la décision de Matteo ; le vert de la passe 3 vient de cette lecture et non du décideur, qui n'est
pas modifié. Verdict retenu : 3 sur 3, go F4 sur délégation nommée (Matteo 11375).

## 12. F4 : en prod le 04/10/2026 à 20h34 (ordre 2026-10-04-2006, délégation nommée de Matteo 11375)

Merge d84550f8 de #233, déploiement Railway 53636b42 SUCCESS, base a49826ee3c9f dans `base_c_20261004_fil/`.
Témoins : `/health` v2g conforme (5433d6b5a824, a49826ee3c9f, 367e5dd24c7e), canary vert, un vrai tour du parcours Q1
(message 2 : 14 formations du Rhône rangées en maths) et de Q3 (`suites`), garanties vertes
(`results/demo/2026-10-04-f4-temoins/`). Retour arrière : variable vers `base_c_20261003_m2`, puis revert du merge
(REPRISE, entrée du 04/10 à 20h34).
