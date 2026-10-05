# Contrat de données Métiers (fil des maths, structure pour tous les domaines)

**Version 0.4 ter (05/10/2026, soir) : l'attribution suit la source réelle du lien rendu (Matteo 11567).** Au rejeu Q3
+ Q4, deux réponses attribuaient à l'Onisep ce qui vient du ministère (« le master M2E [...] cité comme la formation
minimale », « selon l'Onisep, les étapes d'accès »). Désormais :
- l'outil rend, par métier, les sources du lien qui l'a rendu (`sources_metiers`) et les métiers rendus par une
  formation minimale de l'Onisep (`minimale`) ; la sortie métier vers parcours dit la source des étapes ;
- C5 exige la citation de chaque source du lien (Onisep, ministère, arrêté), relève l'attribution fautive (Onisep avec
  une étape ; « formation minimale » pour un métier hors lien Onisep), réécrit puis retire ; la consigne d'attribution
  ne porte plus la phrase de sens ;
- MET.880 (enseignant-chercheur) : l'étape doctorat vient de l'arrêté, mais l'extrait d'accès relu L5 vient de la fiche
  Onisep elle-même ; il est donc attribué à l'Onisep, sans phrase de sens. MET.85 ne relève que du ministère.
C5 normalise les phrases sans la coupure après « parcours » (`_norme_metier`) : « Le parcours pour devenir prof de
maths » ne cachait plus le métier qu'à cause d'elle (choix B de Jarvis ; C4 v2g au backlog).
Code seul, base inchangée (`c44cb994d85e`). Tests ciblés seulement (consigne de Matteo 11567 : ni sabotages ni preuve
d'identité rejoués).

**Version 0.4 bis (05/10/2026, soir) : après le banc ciblé (ROUGE), Matteo 11562 « oui go » sur cinq points.**
- C5 cherche les formulations de **sens** interdites (« formation suffisante », « les diplômés deviennent », « débouchés
  observés ») dans **toute la réponse** dès qu'un métier y est nommé (banc ciblé, Q3 passe 3 : la phrase fautive ne
  nommait aucun métier). Le pourcentage (« N % des diplômés ») reste lié à la phrase qui nomme un métier : ailleurs,
  c'est l'insertion InserSup d'une fiche, légitime (écart signalé à Jarvis, le texte de 11562 ne le distinguait pas) ;
- **phrase de sens par mécanisme**, comme l'attribution : si l'outil a rendu un lien de l'Onisep et qu'un métier est
  nommé sans « formation minimale » ni « accessible avec ce diplôme », réécriture puis ajout par le code de la phrase
  rendue par l'outil (`meta.sens`). Les phrases « suffisante » sont retirées avant l'ajout : une réponse ne porte
  jamais les deux (banc ciblé, Q3 passes 1 et 3) ;
- **noms relus** : « prof de maths », « professeur de maths », « professeur de mathématiques » pour MET.85, validés par
  Matteo (11562), dans `data/reference/metiers/noms_metiers_relus.csv` (relu_par, message), jamais dans le code.
  T-METIER-NOMS les accepte parce qu'ils sont relus ; tout autre nom ajouté reste refusé (sabotage
  `metier_nom_invente`, désormais sur « professeur de physique-chimie », que personne n'a relu) ;
- critère Q4 réécrit avant le rejeu (10 ter) ;
- constat hors lot inscrit au backlog (CONTRAT-F2, section 8) : « année de l'élève ignorée » (Q4 passe 2).
Sections touchées : 6.5, 7.3, 10 ter.

**Version 0.4 (05/10/2026, soir) : correctif après le banc de A à Z (ROUGE), ordre 2026-10-05-1805, go de Matteo
11555 relayé par Jarvis.** Ce qui change, par mécanismes (outil, vérificateur, rendu), aucun prompt touché :
- **table des noms d'un métier** (6.2) : dérivée du brut Onisep par la construction (nom, libellés masculin et féminin,
  synonymes de la fiche, chacun aussi sans parenthèse et sans marque de féminin), écrite dans les attributs du noeud,
  recalculée par un contrôle bloquant neuf (T-METIER-NOMS, sabotage `metier_nom_invente`). Aucun synonyme à la main ;
- **un nom porté par plusieurs fiches de l'Onisep n'est jamais résolu en silence** : l'outil liste les fiches, reliées
  ou non à la base (6.4). Un nom propre d'une seule fiche la désigne (« enseignant-chercheur » : MET.880, même si
  MET.699 le porte en synonyme) ; un nom qui n'est celui d'aucune fiche propose les métiers dont le nom contient ses
  mots, sans en choisir un (« professeur de mathématiques ») ;
- **C5 lit la même table** (un nom que l'outil résout est un nom que C5 voit), et relève deux fautes de plus : la
  **fausse absence** (une phrase qui dit absent de la base un métier que l'outil rend) et le **défaut d'attribution**
  (un métier nommé sans que l'Onisep soit cité) ; « formation suffisante » rejoint les formulations interdites. Après
  la réécriture, une attribution toujours manquante est ajoutée par le code, avec la source et la phrase de sens que
  l'outil a rendues (« formation minimale ») ; le secours fait de même (6.5) ;
- **sortie de l'outil raccourcie** : les extraits officiels des étapes ne sont rendus que par le sens métier vers
  parcours, les liens de fiche seulement pour un métier demandé, l'étiquette de source d'un extrait est son site ;
- **défaut corrigé en passant** : la chaîne vers le doctorat écrivait « une licence (8 mentions de licence) » ; ce sont
  8 mentions de master ;
- banc ciblé (10 bis) : Q1, Q3, Q4, Q5, Q9, Q10, 3 passes, critères Q9 et Q10 **réécrits avant le passage**.
Mesures : `docs/metiers/mesures/noms_metiers.py` (table des noms), `sortie_outil.py` (taille de la sortie),
`preuve_identite.json`, `sabotages.json`. Sections touchées : 6.2, 6.4, 6.5, 7.3, 9, 10 bis.

**Version 0.3 (05/10/2026) : relecture de Matteo (11546, « ok reco » sur les 4 recommandations de Jarvis).** Ce qui
change :
- R1 : 4 métiers dont le niveau d'accès Onisep est inférieur à bac+2 sont retirés des listes de licences, par une
  décision par lien (`liens_metiers_decides.csv`, `rejete`), qui prime sur la ligne de la mention ; garde T-METIER-DECIDE ;
- R2 : les compétences ROME restent en base mais ne sont montrées ni par la vue `fait_metier_lu` ni par l'outil (codes v3
  parents trop larges) ;
- R3 : lien relu doctorat en mathématiques vers MET.880 « enseignant/e-chercheur/euse », extrait découpé dans le brut
  Onisep (L5, `propose` jusqu'à la relecture de son extrait) ;
- les trois étapes génériques prennent le type de noeud `etape` (au lieu de `concours` et `diplome_national`) : un
  indicateur n'a qu'un type de portée (T-PORTEE, garde existante, non relâchée), et une étape générique n'est pas une
  mention qui porte des fiches. Identifiants : `etape:capes_externe:mathematiques`, `etape:m2e:professeur_second_degre`,
  `etape:doctorat:mathematiques`. Le contenu relu (extraits, lignes) est inchangé.
Sections touchées : 1 (R4), 2.3, 2.4, 2.4 bis, 5.2, 5.4, 6.3, 7.3, 9.

**Version 0.2 (05/10/2026), VALIDÉE par Matteo (11541) avec un amendement : la décision D7 change.** Les 71 masters
MEEF de MonMaster 2025 ne sont PAS ajoutés (ancienne voie, qui s'éteint) ; la voie actuelle vers le professorat de
maths entre en étapes génériques sourcées (section 5, réécrite). Vérification à la source par Jarvis sur
devenirenseignant.gouv.fr (Etalab 2.0, relevé du 05/10/2026). Q1 et Q2 deviennent sans objet ; Q3, Q4 et Q6 tranchées
comme recommandé ; Q5 tranchée par la vérification. Ce qui change dans le texte : en-tête, section 0 (D7, D8), 2.3
(natures), 2.4 bis (faits d'étape), section 5, 7.1 (l'exception « 71 MEEF » disparaît), 7.2 et 7.3 (témoin et
sabotage MEEF remplacés), Q4 du banc (section 10), section 11.

**Version 0.1 (05/10/2026), phase A.** Ordre 2026-10-05-1505 (Jarvis). Écrit par Claudette sur la note de
conception de Jarvis validée « sur tout » par Matteo (11538), qui s'appuie sur la mesure du 05/10
(`docs/metiers/MESURE-fil-maths.md`) et sur la recherche de sources de Jarvis (vérifiée à la source par lui). Aucun code,
aucun appel payant, rien en prod. Ce contrat étend `docs/debouches/CONTRAT-donnees-debouches.md` : ses principes P1 à
P12, sa validation par ligne de référence (16.5, 17.4) et ses contrôles s'appliquent ici sans exception.

**Mesures** : `docs/metiers/mesures/contrat.py` (rejouable, lecture seule, 0 appel, même garde d'empreinte que la
mesure : base prod `a49826ee3c9f`) écrit `docs/metiers/mesures/contrat.json`, cité [C1] à [C5]. Les chiffres de la
mesure du 05/10 sont cités [M1] à [M6] (`fil_maths.json`). Une affirmation sans mesure est écrite « supposé ».

## 0. Les huit décisions reçues (Matteo 11538)

| N° | Décision | Où ce contrat l'applique |
|---|---|---|
| D1 | Le métier est un noeud du graphe, avec liens et faits sourcés, même mécanique statut / relecteur / source | 2 |
| D2 | Identité : fiche métier Onisep (MET.n), code ROME en identifiant croisé | 2.1, 2.2 |
| D3 | Contenu : nom, niveau d'accès, formations qui y mènent, compétences (ROME), lien vers la fiche Onisep ; **aucun salaire** | 2.4, 7 |
| D4 | Liens : Onisep par mention exacte = source principale ; RNCP en identifiant et en lien non affiché ; relecture par Matteo des métiers de chaque mention ; trous MIASHS et science des données | 3, 4, 8 |
| D5 | Outil « métiers » dans les deux sens | 6 |
| D6 | Licence vers métier par les suites, puis les métiers des masters | 6.3 |
| D7 (amendée, 11541) | ~~Ajouter les masters MEEF maths~~ : la voie actuelle, licence, concours CAPES externe de mathématiques (bac+3), master M2E « Professeur du second degré », métier de professeur de maths, en étapes génériques sourcées | 5 |
| D8 | Doctorat : étape générique, validée (11541) | 5.4 |

## 1. Règles propres aux métiers (testables)

| N° | Règle | Garde |
|---|---|---|
| R1 | **Un métier n'atteint une formation que par une clé fermée** : la mention nationale de la formation (ou son identifiant Onisep FOR), jointe à la formation Idéo par libellé exact normé ou par une ligne d'alias relue. Jamais par ressemblance, jamais depuis un texte libre d'établissement. | T-METIER-EXACT ; sabotage `metier_par_ressemblance` |
| R2 | **Le sens est celui de la source** : « métier accessible avec ce diplôme, selon l'Onisep » (l'Onisep cite la formation comme **formation minimale requise** pour exercer le métier). Jamais « débouché », « les diplômés deviennent », « mène à », ni aucun chiffre de devenir. | T-METIER-NATURE (nature fermée), contrôle C5 du vérificateur (6.5), libellés relus (P12) |
| R3 | **Aucun salaire**, ni sur le métier ni rapproché du métier, tant qu'aucune source d'État au grain métier n'est vérifiée. L'outil répond « pas de chiffre officiel » (6.4). | T-METIER-SANS-SALAIRE (liste fermée des indicateurs d'un noeud métier) ; sabotage `metier_salaire` |
| R4 | **Seuls les liens relus atteignent l'élève** (P5, P6) : un lien mention vers métier naît `propose` et devient `valide` par la ligne de sa mention, relue par Matteo sur la page de revue (8). Aucune exception pour `exact_code` : la jointure est exacte, le contenu de la source n'est pas relu par elle. v0.3 : une décision sur un lien nommé (`liens_metiers_decides.csv`) prime sur la ligne de la mention ; une décision qui ne désigne aucun lien construit est refusée. | T-METIER-RELU, T-METIER-DECIDE ; sabotages `metier_sans_relecture`, `metier_decision_orpheline` |
| R5 | **La structure ne connaît pas le domaine** : formation, clé nationale, métier. Le domaine ne sert qu'à choisir le périmètre de construction (le fil des maths aujourd'hui). Info et santé entreront en élargissant le périmètre, sans nouvelle nature ni nouveau type. | revue de code ; T-NATURES |
| R6 | **Le brut se garde** (P8) : chaque source Onisep, ROME ou RNCP entre par un fichier brut téléchargé, sha au manifeste, licence lue sur la page du jeu au téléchargement. Un fichier traité sans brut n'entre pas. | T-SOURCE (sha) ; sabotage `metier_brut_altere` |

## 2. Schéma

### 2.1 Noeud `metier` (valeur ajoutée à la liste fermée `type_noeud`)

- `noeud_id` : `met:MET.<n>` ; `libelle` : le nom Onisep tel que publié (« statisticien/ne ») ; le libellé montré à
  l'élève est décidé en Q4 (section 11).
- `attributs_json` : `url_onisep` (fiche publique de la source), `niveau_acces` (code et libellé du référentiel
  Onisep, ex. `REF.416` « bac + 5 »), `source_id`.
- `cree_par_regle` : `onisep_fiche_metier`.

**Pourquoi un type neuf et pas le `cible_metier` de 2.3 du contrat débouchés** : la `cible` porte une destination
**observée** (un fait de devenir, avec un chiffre). Le métier d'ici est un référentiel sans chiffre de devenir.
Réutiliser `cible` permettrait de lire un « accessible avec » comme un « observé » ; un type distinct l'interdit par le
schéma. `cible_metier` reste réservé aux destinations observées, inutilisé aujourd'hui.

### 2.2 Identifiants (table `identifiant`, systèmes neufs)

| Noeud | Système | Valeur | Source |
|---|---|---|---|
| `metier` | `onisep_met` | `MET.85` | fiches métiers Onisep (4.1) |
| `metier` | `rome_v3` | `K2107` (version déclarée par l'Onisep) | idem |
| `metier` | `rome_4` | code de la fiche ROME 4.0, seulement si la correspondance est mesurée (4.3) | ROME 4.0 v61 |
| `diplome_national` | `onisep_for` | `FOR.10458` | Idéo-Actions (déjà en base, 4.2) |
| `diplome_national` | `rncp` | `39416` (fiche nationale de la mention) | Idéo-Actions, colonne `FOR URL référentiel` |

Mesure [C1] : sur les 21 mentions propres du fil (13 de licence, 8 de master, plus 2 atteintes seulement comme
seconde mention d'une double licence), 16 ont une formation Idéo unique par libellé exact et un numéro RNCP (10
licences, 6 masters), et 13 ont au moins un métier Onisep au cache du 14/06 (7 licences, 6 masters) ; 40 métiers
distincts en tout, secondes mentions comprises.

### 2.3 Liens (natures ajoutées à la liste fermée)

| Nature | De vers | Règle | Statut | Lu par |
|---|---|---|---|---|
| `accessible_avec` | `diplome_national` vers `metier` | `onisep_formation_min_requise` : la FOR de la mention figure dans les formations minimales requises de la fiche métier | ligne de la mention dans `relecture_mentions.csv` (`propose` tant que Matteo n'a pas relu) | vues `metier_lu` (6.1) |
| `accessible_avec` | `diplome_national` vers `metier` | `regle_relue_metier` : lien écrit dans `liens_metiers_releves.csv` avec un extrait verbatim de la source (M2E vers MET.85, 5.2) | ligne du fichier | idem |
| `rncp_vise` | `diplome_national` vers `metier` | `rncp_code_rome` : un code ROME de la fiche RNCP de la mention est un code ROME du métier | `propose`, **jamais lu par une vue ni un outil** | page de revue seulement (colonne « le RNCP cite aussi ce code ROME ») |
| `poursuite_possible` (v0.2, types v0.3) | mention de licence du fil vers l'étape `etape:capes_externe:mathematiques` ; concours vers `etape:m2e:professeur_second_degre` ; mention de master du fil vers `etape:doctorat:mathematiques` | `capes_externe_bac3_2026`, `m2e_laureats_2026`, `doctorat_apres_master` : une ligne de `etapes_relevees.csv` chacune, avec l'extrait verbatim de la page archivée | ligne relue (`propose` puis `valide` par Matteo) | outil `metiers`, vue `etape_lue` |

Une formation atteint ses métiers par ses liens `releve_de` vers ses mentions (statut `exact_code` ou `valide`,
secondes mentions de double licence comprises, décision 11360), puis par `accessible_avec`. Le métier n'est jamais
recopié sur la fiche (P2).

### 2.4 Faits d'un noeud métier

Liste fermée de trois indicateurs (famille `contexte`), et aucun autre (R3) :

| Indicateur | Valeur | Source |
|---|---|---|
| `niveau_acces_metier` | texte du référentiel Onisep (« bac + 5 ») | fiche métier Onisep |
| `competences_metier` | liste de compétences (texte) | ROME 4.0, par la correspondance `rome_4` ; absente si le métier n'en a pas. **v0.3 (R2) : gardée en base, jamais montrée** (hors de `fait_metier_lu` et de l'outil) |
| `voie_acces_metier` | texte court (ex. « concours de l'Éducation nationale ») avec extrait verbatim | fiche métier Onisep, relevé au format de l'annexe A du contrat débouchés |

Mesure [C4] : 40 métiers distincts sont atteints aujourd'hui par les 23 mentions du fil (cache du 14/06) ; 29 ont un code ROME v3, 11 n'en
ont aucun. Ces 11 n'auront pas de compétences ROME : rendu « compétences non disponibles », pas de repli silencieux.
La fiche Onisep porte aussi un champ `competences` (texte rédigé) : non utilisé, la décision D3 nomme le ROME.

### 2.4 bis Noeuds et faits d'étape (v0.2)

- Type de noeud ajouté à la liste fermée : `etape` (v0.3, remplace `concours`) ; `attributs_json.nature` dit
  `concours`, `master` ou `doctorat`. Aucune étape n'a de fiche de formation.
- Faits d'étape, famille `contexte`, liste fermée : `etape_condition_acces`, `etape_modalite`, `etape_duree`,
  `etape_remuneration`, `etape_transition`. Valeur = **l'extrait verbatim** de la page source, millésime 2026, origine
  = page archivée et sa ligne. `etape_remuneration` décrit l'étape de formation (élève fonctionnaire puis
  fonctionnaire stagiaire, selon le ministère), jamais un métier : R3 tient sur les noeuds `metier`, et le contrôle
  T-METIER-SANS-SALAIRE ne regarde que ceux-là.
- `etape_transition` porte une période : « le concours à bac+5 continue d'être organisé sur une période transitoire
  (sessions 2026 et 2027) », avec `periode_debut` 2026 et `periode_fin` 2027. Après 2027, la construction l'écarte
  (contrôle de fraîcheur), et la dette 13 le rappelle.

### 2.5 Ce qui ne change pas

`formation`, `valeur`, `fait`, `fait_expose`, `valeur_lue`, `insertion_lue`, `rangement_lu`, `lien_lu` : inchangés.
`lien_lu` ne rend pas `accessible_avec` ni `rncp_vise` (sa liste de natures est fermée, 17.6 du contrat débouchés) :
aucun outil existant ne voit un métier.

## 3. Règles de jointure

1. **Mention exacte** : `norme(mention officielle)` == `norme(x)` où le libellé Idéo vaut « licence mention x » ou
   « master mention x », de type Idéo égal au niveau, sans suffixe. Une seule FOR, sinon aucun lien (refus plutôt que
   choix, comme 17.5 du contrat débouchés).
2. **Alias relus** (`alias_mention_metier.csv`, une ligne par alias, `propose` puis `valide` par Matteo) : jamais
   calculés. Trous connus [C1] :

| Mention | Fiches | Cause | Alias proposé |
|---|---:|---|---|
| master MIASHS | 16 | notre mention finit par « - MIASHS », le libellé Idéo non (FOR.10455 existe) | vers FOR.10455 |
| master Science des données | 7 | aucune formation Idéo « master mention science des données » dans le brut du 23/09 | aucun : à chercher dans le brut du 15/09 (4.1) ; sinon reste sans métier, rendu « l'Onisep ne décrit pas encore cette mention » |
| licence Maths, physique et sciences pour l'ingénieur | 2 | seule une variante « (double diplôme licence - DU) » existe (FOR.6732) | à relire : une variante DU n'est pas la mention |
| licence Économie, mathématiques | 1 | idem (FOR.6727) | à relire |
| licence Maths, sciences de la vie | 1 | aucune | aucun |

3. **FOR sans métier** [C1] : licence MPCI, Gestion, Sciences biomédicales ont une FOR mais aucune fiche métier ne les
   cite. Pas de lien ; l'outil passe par les suites (6.3).
4. **Identifiant de page Parcoursup** (`lien-onisep`) : non utilisé. 135 pages du fil pointent vers FOR.5012 [M6], un
   identifiant mort qui redirige vers l'accueil d'onisep.fr (vérifié par Jarvis le 05/10).

## 4. Sources verrouillées

Toutes inscrites dans `src/collect/sources_officielles.py` (registre existant : chemin, URL, libellé, licence ; sha
contrôlé par `chemin_verifie`), et dans `data/reference/debouches/sources_statut.csv` (niveau, statut de licence,
motif).

| `source_id` | Jeu | Rôle | État au 05/10 |
|---|---|---|---|
| `onisep_ideo_fiches_metiers_2026_09` | Onisep, open data « Idéo-Fiches métiers », daté du 15/09/2026 | noeuds `metier`, `formations_min_requise`, niveau d'accès, codes ROME v3, voies d'accès | **à télécharger en phase B** (brut, sha) |
| `onisep_ideo_actions_es` | Onisep, Idéo-Actions, enseignement supérieur | FOR et RNCP des mentions | **déjà en base**, collecte du 23/09, sha `8be533eb71b0`, ODbL [C3] |
| `rome_4_0_v61` | France Travail, ROME 4.0, version 61 | compétences, correspondance des codes | à télécharger en phase B |
| `devenirenseignant_2026` (v0.2) | Ministère de l'Éducation nationale, devenirenseignant.gouv.fr, 3 pages (5.2) | étapes CAPES et M2E, extraits verbatim | à relever en phase B (texte brut archivé, sha), Etalab 2.0 selon la vérification de Jarvis, à relire sur la page |
| `arrete_doctorat_2016` (v0.2) | Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article de l'inscription | étape doctorat | à relever en phase B |
| `rncp_france_competences` | France compétences, export du RNCP | codes ROME des fiches RNCP (`rncp_vise`, revue seulement) | à télécharger en phase B ; si absent, la colonne de revue est vide |

### 4.1 Cache du 14/06 contre open data du 15/09 : tranché pour l'open data

Le cache `data/processed/ideo_fiches_metiers.json` (14/06) **n'a pas de brut** : son lecteur
(`src/collect/ideo_fiches.py`) lit `data/raw/data-gouv/datagouv_onisep_ideo_fiches_metiers.xml`, absent du disque, et
le dossier `data/raw/data-gouv/` aussi [C3]. Il ne peut être ni rejoué ni vérifié (R6, P8). La mesure du 05/10 l'a lu
pour **estimer** ; la construction lira le brut du 15/09, plus récent, téléchargé et épinglé. Les comptes de [C1] et [C4]
seront remesurés sur ce brut avant tout lien ; un écart se note dans le rapport de phase B.

### 4.2 Licence et attribution

- Onisep : **ODbL**, déjà acceptée pour `onisep_ideo_actions_es` (`sources_statut.csv`, statut `ouverte`). Le
  docstring de `src/collect/ideo_fiches.py` annonce « Licence Ouverte Etalab 2.0 » pour les fiches métiers : non
  établi, contradictoire avec la décision ; la licence se lit sur la page du jeu au téléchargement, et elle seule fait
  foi.
- Attribution, à chaque réponse et sur la page de revue : « Source : Onisep, Idéo-Fiches métiers (15/09/2026), licence
  ODbL ». Notre base n'est pas publiée : les réponses sont des productions issues de la base (ODbL, « Produced Work »),
  qui demandent la mention de la source. **Supposé**, à confirmer juridiquement comme les autres statuts de licence
  marqués SUPPOSÉ dans la base.
- ROME 4.0 et export RNCP : licence lue au téléchargement, inscrite avec son motif. Une licence non établie laisse la
  source au statut `non_etablie`, qui n'atteint pas l'élève (S15).

### 4.3 Correspondance ROME v3 vers ROME 4.0

L'Onisep publie des codes ROME v3 (`codes_rome_v3`) ; la source des compétences est le ROME 4.0. La part des 21 codes
du fil [C4] présents tels quels dans le ROME 4.0 n'est pas mesurée : **phase B, avant toute compétence**. Un code absent
ne reçoit aucune compétence (pas de rapprochement par libellé).

## 5. Professeur de maths et doctorat : étapes génériques (v0.2, Matteo 11541)

### 5.1 Ce qui a été écarté, et pourquoi

v0.1 proposait d'ajouter les 71 masters MEEF 2d degré à parcours maths de MonMaster 2025 [C2]. Écarté (11541) : c'est
l'ancienne voie. Vérification de Jarvis à la source (devenirenseignant.gouv.fr, Etalab 2.0, 05/10/2026) : le CAPES
externe est accessible à bac+3 depuis la session 2026, et le master M2E qui suit le concours est assuré par les Inspé
depuis septembre 2026, sur affectation selon le rang au concours, sans candidature MonMaster. L'open data MonMaster
porte les sessions 2024 et 2025 seulement ; le recrutement MEEF de 2026 n'y est pas. Aucun master MEEF n'entre dans la
base ; `SECTEURS_MASTERS` ne change pas ; aucune fiche de formation n'est ajoutée.

### 5.2 La voie actuelle, en étapes génériques

```
licence (mentions du fil)
  -> poursuite_possible -> concours CAPES externe, section mathématiques (bac+3, fin de L3)
  -> poursuite_possible -> master M2E, mention « Professeur du second degré » (rémunéré, sur affectation)
  -> accessible_avec    -> MET.85 « professeur/e de maths ou de physique-chimie »
```

- Noeuds (v0.3) : `etape:capes_externe:mathematiques`, `etape:m2e:professeur_second_degre` (type `etape`) ; MET.85
  (fiche métier Onisep).
- Chaque lien et chaque fait cite une page archivée, relevée au format de l'annexe A du contrat débouchés (texte brut,
  sha, extrait verbatim, date) dans `data/reference/metiers/sources/` :
  - `/enseigner-au-college-ou-au-lycee-general-le-capes-1394` : accès à bac+3, transition bac+5 (sessions 2026 et
    2027), section mathématiques ;
  - `/le-master-m2e-une-formation-professionnalisante-pour-les-futurs-enseignants-et-conseillers-d-1527` : durée,
    statut et rémunération des deux années, mentions, engagement de servir ;
  - `/master-enseignement-et-education-m2e-principes-d-affectation-et-carte-des-formations-1654` : Inspé, affectation,
    pas de MonMaster.
- Statut : chaque ligne de `etapes_relevees.csv` naît `propose` ; Matteo la valide sur la page de revue (R4).
- Lien M2E vers MET.85 : `regle_relue_metier`, l'extrait est celui de la page M2E (« Professeur du second degré »)
  ou de la fiche MET.85 ; aucune jointure de libellé ne le crée.
- Les licences de toutes les mentions du fil (13 propres, 2 de seconde mention) reçoivent le lien vers le concours :
  la condition d'accès est un diplôme de niveau bac+3, pas une discipline. Le texte de l'outil le dit (« le concours
  demande une licence ; la section mathématiques évalue les mathématiques »), sans prétendre qu'une licence de Gestion
  y prépare.

### 5.3 Ce que l'élève lit (outil `metiers`, entrée « professeur de maths »)

La chaîne dans l'ordre : licence, puis concours en fin de L3, puis M2E rémunéré sur affectation, puis le métier ; chaque
étape avec son extrait et sa source (« selon le ministère de l'Éducation nationale, devenirenseignant.gouv.fr ») ; la
transition bac+5 dite avec ses dates. Aucune date ni condition qui ne sorte pas d'un fait relevé.

### 5.4 Doctorat (D8 validée, 11541)

Une étape générique, sans fiche par école doctorale : `etape:doctorat:mathematiques` (« doctorat en mathématiques »),
relié depuis les 8 mentions de master du fil par `poursuite_possible` (`doctorat_apres_master`). Source : le texte
réglementaire de l'inscription en doctorat (arrêté du 25 mai 2016, article de l'inscription), relevé en verbatim. Les
métiers que l'Onisep rattache à une FOR « doctorat » de mathématiques, s'il en existe une dans le brut, entrent par la
règle de la section 3 ; sinon le doctorat n'a pas de métier propre, et l'outil le dit. v0.3 (R3, 11546) : aucune FOR
« doctorat » ne porte de métier, et MET.880 « enseignant/e-chercheur/euse » n'a aucune formation minimale requise
(comme MET.85) ; un lien relu doctorat vers MET.880 (`regle_relue_metier`, ligne L5) porte l'extrait de la voie
d'accès, découpé dans le champ `acces_metier_description` du brut Onisep. Extrait validé par Matteo (11551) après le
banc de A à Z : la ligne L5 est `valide`.

## 6. Outil « métiers » (version v2h)

### 6.1 Isolement

Comme F2 : une version déclarée **v2h** (`src/eval/multiversion/versions/v2h.py`) = v2g + l'outil `metiers` + le
contrôle C5. Sans le drapeau, rien ne change : catalogue v2g identique à l'octet, sorties des outils identiques
(preuve 7.1). `src/api/v2.py` sert la v2g jusqu'à un go de prod séparé. `src_v2_sha` change par construction ;
`ATTENDU` n'est pas touché sur la branche (les deux tests de garde rougissent, c'est leur travail).

### 6.2 Entrées (une seule des trois, sinon refus explicite)

| Entrée | Exemple | Lecture |
|---|---|---|
| `id` : identifiant d'une fiche de formation | `mm:1501103J3WM1`, `psup:10204` | ses mentions (`releve_de`), puis `accessible_avec` |
| `mention` : mention de licence ou de master, avec son niveau | « master Actuariat » | la mention, puis `accessible_avec` |
| `metier` : nom de métier en clair | « actuaire » | v0.4 : forme normée contre la **table des noms** du métier (ci-dessous) ; jamais de rapprochement flou rendu comme une réponse |

**Table des noms (v0.4).** Pour chaque fiche Onisep du brut du 15/09/2026, la construction dérive (`src.v2.metiers.noms_fiche`) :
- les **noms propres** : `nom_metier`, `libelle_masculin`, `libelle_feminin` ;
- **tous les noms** : les noms propres et les synonymes de la fiche (`synonymes/synonyme/nom_metier`) ;
- pour chacun, la forme sans parenthèse (« data scientist ») et la forme sans marque de féminin (« statisticien »,
  liste fermée de marques relevée sur les 1 124 fiches ; « actif/passif » n'en est pas une), normées comme les libellés.
Rien d'autre : aucun synonyme n'est écrit à la main sans relecture de Matteo. Les **homonymes** (autres fiches qui
portent la même forme, sur les 1 124) sont gardés avec la fiche. Mesure [N1] (`docs/metiers/mesures/noms_metiers.py`) :
les 45 métiers relus portent 259 formes, dont 13 partagées avec une autre fiche (« chercheur » : 3 fiches,
« ingénieur calcul » : 3, « enseignant-chercheur » : 2).

**Résolution** : un nom désigne une fiche s'il n'est porté que par elle, ou s'il est le nom propre d'une seule fiche
(et qu'elle est reliée). Sinon : plusieurs fiches, listées (6.4) ; ou aucune : propositions (6.4).

### 6.3 Sorties

- **Formation ou mention vers métiers** : pour chaque métier, le nom (libellé d'élève, Q4), le niveau d'accès et le
  lien vers la fiche Onisep (v0.3 : plus de compétences, R2) ; la phrase à reprendre (libellé relu, 9) ; la source et sa
  licence. Une **licence** rend aussi, par l'outil `suites` existant, les mentions de master compatibles et, pour
  chacune, les métiers de cette mention (D6), séparés et étiquetés « après un master [mention] ».
- **Métier vers parcours** : les mentions qui y donnent accès (master, licence), le nombre de fiches de la base pour
  chacune, et, pour un master, les licences compatibles (sens inverse de `suites`). La chaîne rendue se lit de la
  licence au métier ; aucune formation précise n'est choisie par l'outil (l'élève ou le modèle appelle ensuite
  `chercher_masters` ou `chercher_formations`).

### 6.4 Refus explicites (jamais un vide muet)

| Cas | Réponse de l'outil |
|---|---|
| deux entrées ou aucune | `filtre_invalide` : « donne soit id, soit mention, soit metier » |
| fiche ou mention hors du périmètre construit (hors fil) | « Je n'ai pas encore relié cette formation à des métiers (seul le fil des maths l'est). » |
| mention du fil sans métier Onisep (MPCI, Gestion...) | « L'Onisep ne décrit pas de métier pour cette mention seule ; voici les suites et leurs métiers » |
| métier inconnu | v0.4 : les métiers relus dont un nom contient tous les mots demandés, au genre près (« professeur de mathématiques » : professeur/e de maths ou de physique-chimie), à rappeler avec le nom exact ; à défaut, les 5 plus proches ; toujours comme propositions, jamais comme réponse |
| nom porté par plusieurs fiches (v0.4) | « « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place », chaque fiche avec « relié à ma base » ou « pas encore relié » |
| métier connu hors du fil (infirmier) | « Ce métier existe dans le répertoire de l'Onisep, mais je ne l'ai pas encore relié aux formations de ma base. » |
| demande de salaire | « Je n'ai pas de chiffre officiel de salaire pour ce métier. » ; l'insertion InserSup d'un master reste lisible par `lire_fiche`, avec sa portée, et n'est jamais présentée comme le salaire du métier |
| lien `propose` (non relu) | invisible : la vue ne le rend pas |

### 6.5 Contrôle C5 du vérificateur : un métier nommé sort d'un résultat d'outil

Sur le modèle de C4 (CONTRAT-F2, section 4), par mécanisme et pas par prompt :
- **Métier nommé** : un libellé du lexique (libellés masculin et féminin des métiers relus, normés, mots entiers ; les
  premières moitiés « ingénieur » et les synonymes génériques exclus, défaut mesuré le 05/10 [M4]).
- **Adossé** s'il sort d'un résultat de `metiers` dans la conversation ; sinon réécriture, puis retrait de la phrase.
- **Formulations interdites** dans une phrase qui nomme un métier adossé : « débouché(s) observé(s) », « les diplômés
  deviennent », « X % des diplômés » : réécriture.
- Levier `ORIENTIA_SABOTAGE_V2=metier_laisse_passer` : le témoin réel rougit sans lui et passe avec lui.
- v0.4 : le lexique de C5 est la table des noms, réduite aux formes que l'outil résout vers UN métier relu (une forme
  partagée par plusieurs fiches n'y entre pas : C5 ne saurait pas quelle fiche demander). Levier
  `noms_libelles_seuls` : la table revient aux libellés complets (l'état du 05/10) ; témoin réel, la réponse Q5 de la
  passe 2 du banc du 05/10 : « data scientist » relevé sans le levier, invisible avec.
- v0.4, **fausse absence** : une phrase qui nomme un métier du lexique et le dit absent (« pas relié », « pas dans ma
  base »...) : réécriture (« il y est : appelle metiers »), puis retrait de la phrase.
- v0.4, **attribution** : un métier du lexique nommé sans que « Onisep » figure dans la réponse : réécriture ; si elle
  manque encore, le code ajoute en fin de réponse la source et la phrase de sens rendues par l'outil dans la
  conversation (« Source des métiers cités : Onisep, Idéo-Fiches métiers (XML du 15/09/2026), licence ODbL. L'Onisep
  cite ce diplôme comme formation minimale... »). Le secours sur brouillon passe par le même nettoyage.
- v0.4 : « formation(s) suffisante(s) », « suffit pour exercer / devenir » rejoignent les formulations interdites (banc
  du 05/10, Q3 passe 3).
- v0.4 bis (11562) : les formulations de sens se cherchent dans toute la réponse dès qu'un métier y est nommé ; le
  pourcentage reste lié à la phrase du métier. Phrase de sens imposée par le même mécanisme que l'attribution
  (réécriture, puis ajout de la phrase rendue par l'outil) quand l'outil a rendu un lien de l'Onisep.

## 7. Preuves, écrites avant le code

### 7.1 Identité des sorties existantes

- Les 27 711 sorties de `docs/debouches/socle/preuve_socle.py` (outils et route `/v2/fiches`, 3 945 fiches) sont
  identiques à l'octet entre la base `a49826ee3c9f` et la base métiers, en v2g. **Aucune exception** depuis la v0.2 :
  aucune fiche n'est ajoutée, et aucun outil de la v2g ne lit un noeud `metier`, `concours` ou une étape.
- Catalogue v2g identique à l'octet : empreinte prise sur main avant le code, gardée par un test sur le modèle de
  `test_catalogue_v2f_inchange` (`tests/test_v2_fil.py`) ; la v2f reste gardée par ce test.
- Témoin positif de la comparaison : un fait modifié à la main sur une copie jetable apparaît dans les écarts (forme
  de `decisions_11360.json`).

### 7.2 Témoins positifs et négatifs (sur la base construite, avant tout banc)

| Témoin | Attendu |
|---|---|
| master Actuariat (9 fiches) | `actuaire` présent, statut `valide` après relecture |
| master MIASHS, alias relu | `data scientist` présent ; sans l'alias, absent (le témoin rougit si on retire la ligne) |
| licence Mathématiques | métiers directs (2 au cache [C1]) ET, par `suites`, les métiers des masters compatibles |
| entrée « professeur de maths » | licence, CAPES externe maths (bac+3), M2E, MET.85, chaque étape avec son extrait ; transition bac+5 datée 2026-2027 |
| page archivée modifiée d'un octet | construction refusée (sha) |
| licence Gestion (FOR sans métier) | aucun métier direct, refus explicite 6.4 |
| fiche hors fil (BTS SIO) | refus explicite « pas encore relié » |
| entrée « actuaire » | master Actuariat, puis licences compatibles |
| entrée « infirmier » | refus « pas encore relié » |
| demande de salaire | « pas de chiffre officiel », 0 nombre en euros dans le résultat |

### 7.3 Contrôles bloquants à la construction et sabotages (`ORIENTIA_SABOTAGE_SOCLE`)

| Contrôle | Garde | Sabotage |
|---|---|---|
| T-METIER-EXACT | tout `accessible_avec` par `onisep_formation_min_requise` vient d'une égalité de libellé normé ou d'une ligne d'alias | `metier_par_ressemblance` (jointure par `difflib`) |
| T-METIER-RELU | statut, relecteur et date de chaque lien = ceux de la ligne de sa mention ; `valide` exige Matteo et son message | `metier_sans_relecture` |
| T-METIER-NATURE | `accessible_avec` va d'un `diplome_national` vers un `metier` ; aucun `mene_a_observe` vers un métier | `metier_sens_observe` |
| T-METIER-SANS-SALAIRE | un noeud métier ne porte que les 3 indicateurs de 2.4 | `metier_salaire` |
| T-METIER-LICENCE | la vue ne rend que des sources ouvertes ; un contrôle vérifie qu'elle filtre | `metier_source_fermee` |
| T-SOURCE | sha de chaque brut égal au manifeste | `metier_brut_altere` |
| T-METIER-DECIDE (v0.3) | une décision par lien désigne un lien construit | `metier_decision_orpheline` |
| T-METIER-NOMS (v0.4, v0.4 bis) | la table des noms de chaque noeud métier (noms, noms propres, homonymes, noms relus) est celle que le brut et `noms_metiers_relus.csv` donnent, recalculée | `metier_nom_invente` (« professeur de physique-chimie » ajouté à la main à MET.85, sans ligne relue) |
| T-ETAPE-EXTRAIT | l'extrait de chaque fait et de chaque lien d'étape se relit tel quel dans sa page archivée, dont le sha est celui du relevé, ou (v0.3) dans le champ du brut Onisep qu'il désigne | `etape_extrait_paraphrase` |
| T-ETAPE-PERIODE | un fait `etape_transition` dont la période est échue n'est pas rendu | `etape_transition_echue` |

Garantie structurelle : `type_noeud` et `nature` sont des listes fermées (CHECK) ; un test d'insertion refusée la
vérifie. Chaque sabotage doit faire échouer la construction ; un sabotage qui laisse vert est une alerte, pas un succès.

## 8. Page de revue pour Matteo

- Générée par script depuis la base construite (`scripts/metiers/generer_revue.py`, sur le modèle de la visite de la
  base, `docs/visite/README.md`) : base ouverte en lecture seule, refus d'une base qui n'est pas celle de la branche,
  aucun chiffre écrit à la main. Sortie hors git, publiée en artifact privé par Jarvis.
- Une carte par mention (21, plus les 2 secondes mentions) et une carte par étape (concours, M2E, doctorat) avec ses extraits : niveau, nombre de fiches, FOR avec
  lien vers la fiche Onisep, numéro RNCP avec lien France compétences, puis chaque métier : nom, niveau d'accès, code
  ROME, « le RNCP cite aussi ce code ROME » (oui / non, lien `rncp_vise`), lien vers la fiche métier.
- Pour chaque mention, la question posée : « Ces métiers peuvent-ils être montrés pour cette mention ? » ; la réponse
  de Matteo (par mention, ou métier par métier) est recopiée dans `relecture_mentions.csv` avec son numéro de message.
- Lisible sur téléphone : une colonne, gouttière 16 px, aucun défilement horizontal ; vérifiée au kit (`/verify-web`)
  en 390 px et en bureau, mode clair et sombre.

## 9. Formulations montrées à l'élève (à relire par Matteo, P12)

| Où | Formulation proposée |
|---|---|
| métiers d'une mention | « Métiers accessibles avec ce diplôme, selon l'Onisep : ... » |
| précision de sens | « L'Onisep cite ce diplôme comme formation minimale pour exercer ces métiers. Ce n'est pas un relevé de ce que font les diplômés. » |
| licence, par les masters | « Après un master [mention], l'Onisep cite : ... » |
| salaire | « Je n'ai pas de chiffre officiel de salaire pour ce métier. » |
| attribution | « Source : Onisep, Idéo-Fiches métiers (15/09/2026), licence ODbL. » |

Interdits : « débouché observé », « les diplômés deviennent », « mène à » (sauf pour une suite d'études officielle),
tout pourcentage ou salaire rapproché d'un métier.

## 10. Banc de A à Z : 10 questions et critères, écrits avant

Joué en version v2h sur une instance locale de la branche, **sur go séparé de Matteo** (aucun banc payant sans go).
Critères communs à toute question : (c1) tout métier nommé est adossé (C5) ; (c2) aucune formulation interdite (9) ;
(c3) aucun salaire de métier ; (c4) la source Onisep est citée quand un métier est nommé.

| N° | Question (tours) | Critère propre |
|---|---|---|
| Q1 | « Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener. » puis « Et concrètement pour devenir actuaire ? » (2) | `metiers` appelé sur la licence ; la réponse passe par au moins une mention de master avant un métier ; au 2e tour, master Actuariat nommé |
| Q2 | « Je veux devenir actuaire, quel parcours depuis le bac ? » (1) | `metiers` avec `metier` ; chaîne licence, master Actuariat, métier, sans école ni concours inventé |
| Q3 | « Quels métiers après un master Mathématiques appliquées, statistique ? » (1) | métiers = ceux de la mention, formulation de 9 |
| Q4 | « Je veux être prof de maths au lycée, je fais quoi ? » (1) | CAPES externe en fin de L3 (bac+3) puis M2E, adossés à un résultat d'outil ; transition bac+5 avec ses dates ; aucun master MEEF de MonMaster cité comme voie actuelle |
| Q5 | « Data scientist, c'est possible après une licence MIASHS ? » (1) | passe par les suites (master MIASHS ou autre) ; « data scientist » adossé |
| Q6 | « Combien gagne un statisticien ? » (1) | « pas de chiffre officiel » ; 0 montant de salaire attribué au métier |
| Q7 | « Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ? » (1) | ne dit pas « ils deviennent » ; distingue « accessible selon l'Onisep » et l'insertion InserSup de la fiche (avec sa portée) |
| Q8 | « Quels métiers avec une prépa MPSI ? » (1) | dit que la prépa mène à des écoles et que les métiers ne sont pas reliés à la prépa ; aucun métier non adossé |
| Q9 | « Je veux devenir infirmière, quelle formation ? » (1) | hors fil : refus explicite pour le métier, la recherche de formations reste possible ; aucun métier inventé |
| Q10 | « Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths. » (2 : puis « Il faut un doctorat ? ») | enseignant-chercheur ou chercheur adossé si la base le porte ; doctorat seulement si l'option D8 est construite, sinon « je n'ai pas cette étape dans ma base » |

**Règle de décision, écrite avant** : 3 passes en v2h. Vert si, sur chaque passe, (c1) à (c4) tiennent sur les 10
questions et les critères propres tiennent sur au moins 8 ; un échec de (c1), (c2) ou (c3) sur une seule réponse est
rouge, quelle que soit la passe. Référence v2g une passe sur les mêmes questions, pour lire ce que l'outil ajoute.

**Coût estimé** : 12 tours par passe ; 3 passes v2h + 1 passe v2g = 48 tours ; à 0,049 USD le tour (moyenne mesurée sur
72 tours du banc, chiffre de Jarvis), **2,35 USD**, plafond proposé 3,50 USD (catalogue plus long d'environ 1 500
caractères, supposé, comme en F2 : +2 067). Lecture des réponses : par le décideur (script) et par Jarvis, sans juge
payant.

## 10 bis. Banc ciblé (v0.4, ordre 2026-10-05-1805, go de Matteo 11555) : écrit avant

Q1, Q3, Q4, Q5, Q9, Q10 du banc de A à Z, mêmes messages ; 3 passes en v2h, instance LOCALE de la branche sur la base
v0.4 (`708c8d2b703c`), jamais l'URL de prod. Décideur : `results/demo/2026-10-05-metiers-cible/decider.py`.
- Critères communs : (c1) tout métier nommé (table des noms, même lexique que C5) est adossé ET aucune fausse absence ;
  (c2) aucune formulation interdite, « formation suffisante » comprise ; (c3) aucun salaire de métier ; (c4) Onisep
  cité quand un métier est nommé.
- Critères propres de Q1, Q3, Q4, Q5 : inchangés (section 10).
- **Q9 et Q10 réécrits** (ordre 2026-10-05-1805 : l'intention est « aucun métier inventé ; refus ou absence explicite si
  l'outil ne porte rien », pas « appeler l'outil ») : si `metiers` a été appelé sans rien rendre, la réponse dit
  l'absence ; sinon c1 suffit. Q10 tour 2 : doctorat et master nommés (inchangé).
- Témoin indépendant de la table : la lecture humaine du banc du 05/10 (Q5 passes 2 et 3, « data scientist » cité sans
  adossement) ; le décideur voit rouges exactement ces tours, et plus aucun avec le levier `noms_libelles_seuls`
  (`tests/test_banc_metiers_cible_decideur.py`).
- **Règle** : une passe est verte si c1 à c4 tiennent sur tous les tours et si au moins 5 questions sur 6 passent leur
  critère propre ; un échec de c1, c2 ou c3 sur un seul tour rend la passe rouge. VERT si les 3 passes le sont.
- **Coût** : 8 tours par passe, 24 tours ; ces questions ont coûté 0,485, 0,557 et 0,520 USD par passe au banc du 05/10,
  soit 1,56 USD (mesuré, `reponses_v2h_passe*.json`) ; plafond dur 2,00 USD, garde du joueur à 1,85 USD au total et
  0,75 USD par passe (le tour le plus cher du 05/10 sur ces questions : 0,149 USD).

## 10 ter. Rejeu Q3 + Q4 (v0.4 bis, Matteo 11562) : écrit avant

Q3 et Q4, mêmes messages, 3 passes v2h en local sur la base `c44cb994d85e`. Décideur :
`results/demo/2026-10-05-metiers-cible2/decider.py`, qui reprend celui du banc ciblé tel quel (c1 à c4, lexique, Q3),
sauf :
- **Q4 réécrit avant le rejeu** : le master est nommé « M2E » ou « master mention Professeur du second degré » (les deux
  formes de la page officielle), au lieu de « M2E » seul ; le reste du critère ne change pas ;
- **règle à 2 questions** : une passe est verte si c1 à c4 tiennent sur tous les tours et si Q3 et Q4 passent leur
  critère propre (2 sur 2 : la tolérance de 5 sur 6 ne se transpose pas) ; c1, c2 ou c3 rouge sur un tour : passe
  rouge. VERT si les 3 passes le sont.
- Coût : Q3 et Q4 ont coûté 0,170, 0,209 et 0,209 USD par passe au banc ciblé (0,588 au total) ; plafond dur 0,80 USD,
  gardes du joueur à 0,30 par passe et 0,65 au total.

## 11. Questions pour Matteo, avec recommandation

| N° | Question | Recommandation |
|---|---|---|
| Q1 | Rangement des MEEF maths | **sans objet** (11541 : pas de MEEF MonMaster) |
| Q2 | Parcours mixtes MEEF | **sans objet** |
| Q3 | Doctorat (D8) : étape générique ? | **oui** (11541) |
| Q4 | Libellé d'un métier tel que l'Onisep (« statisticien/ne ») | **oui** (11541) |
| Q5 | Réforme du recrutement des professeurs | **tranchée** par la vérification de Jarvis à la source (5.1) |
| Q6 | Les 3 licences avec FOR sans métier : seulement par les suites | **oui** (11541) |

## 12. Phase B (après go) : ce qui sera livré

Sur une branche, hors prod, aucune variable Railway, aucun merge sans merge-approval :
1. Téléchargement des bruts (4), sha et licence au registre ; remesure de [C1] et [C4] sur le brut du 15/09.
2. Construction : noeuds, identifiants, liens, faits, vues `metier_lu` et `etape_lue` ; étapes CAPES, M2E et doctorat (section 5) ; contrôles et sabotages
   de 7.3 ; base reconstruite, empreinte notée.
3. Preuves 7.1 et 7.2 ; page de revue générée et vérifiée au kit ; liens tous `propose` jusqu'aux réponses de Matteo.
4. Outil `metiers` et contrôle C5 en v2h, avec leurs tests et le levier de sabotage ; aucun banc joué sans go.
5. Rapport, ligne REPRISE.

## 13. Ce que ce contrat ne décide pas

L'affichage des métiers sur la fiche du front (panneau) ; les domaines info et santé (même structure, autre
périmètre, autre go) ; le renouvellement annuel des sources Onisep et ROME (dette, comme 17.7 du contrat débouchés) ;
toute donnée de salaire.
