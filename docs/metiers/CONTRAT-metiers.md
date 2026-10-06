# Contrat de données Métiers (fil des maths, structure pour tous les domaines)

**Version 0.6 (06/10/2026, soir) : sources citées par lien, ordre 2026-10-06-2027 (Matteo 11638, 11641).** Contrat dans `CONTRAT-metiers-v06.md` ; il remplace, pour la partie métiers, les sections 6.3, 6.5, 9, 14.1 et 17 ci-dessous.

**Version 0.5 (06/10/2026) : lot correctif après l'audit à froid de Jarvis (ordre 2026-10-06-0841, lot validé par
Matteo 11582, demande de ré-analyse 11575 et 11579).** Écrite et commitée AVANT le code. L'audit (lecture seule,
`~/projets/_orientai-ref/metiers/audit-2026-10-06/`, rapports A à E et scripts de reproduction rejoués par Claudette le
06/10 sur la copie de la base de prod `c44cb994d85e`) établit que la **donnée est saine** (49/49 métiers, 84/84 liens
conformes au brut Onisep, rapport B) et que les défauts sont dans la **présentation par l'outil** et dans le
**vérificateur**, et que les bancs du 05/10 mesuraient moins que leurs verdicts (rapport D). Ce lot corrige, par
mécanismes et sans toucher au prompt ni à la base :
- G1 à G4 et M1 à M7 (codes de la page de revue de Matteo) : section 14 ;
- couverture cible du chemin licence vers master vers métier, mesurée par un script commité qui devient une garde :
  section 15 ;
- un instrument de notation des bancs **indépendant** de C4 et de C5, et un banc Q1 à Q10 en 3 passes sur le code
  candidat final : section 16 (aucun appel payant avant le go de Jarvis sur le coût) ;
- mineurs et backlog, chacun avec sa mesure : section 17.
La prod reste en v2h `1bcaad534375` jusqu'au go de Matteo (procédure F4). Sections touchées : 6.3, 6.5, 9, 14 à 17.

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

v0.5 : sorties par blocs de source, couples rendus, voie d'accès Onisep, limite de liste (section 14, G1, M3, M4).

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

v0.5 : couple, niveau, attribution dans la portée de la phrase, pluriels, R2 complète, temps de l'élève (section 14).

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

v0.5 : les phrases neuves de l'outil (blocs de source, limite de liste, physique-chimie, mise en garde du concours, public de la transition) sont listées en section 14.1 et relues par Matteo avec le lot.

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

## 14. Lot correctif v0.5 (audit du 06/10, ordre 2026-10-06-0841) : un mécanisme par défaut, écrit avant le code

### 14.0 Cadre

- **Version** : le nom reste **v2h** (correctif de la même couche, aucun drapeau neuf, catalogue v2g inchangé à l'octet).
  `src_v2_sha` change par construction ; `ATTENDU` ne change qu'au commit de bascule de la procédure F4, après le go de
  Matteo. Les empreintes de la v2h servie aujourd'hui (`1bcaad534375`) sont gardées sous un autre nom pour que
  `ORIENTIA_V2_VERSION` ne serve jamais l'une sous le nom de l'autre (même mécanique que `ATTENDU_V2G`).
- **Base inchangée** (`c44cb994d85e`) : aucun défaut n'exige de toucher la donnée. La voie d'accès des fiches Onisep
  (M4) est déjà exposée par la vue `fait_metier_lu` (39 faits `voie_acces_metier`, relu le 06/10 sur la copie de la base
  de prod) ; la liste limitée (M3) se dit sans compter dans le brut. Si un défaut finissait par l'exiger, nouvelle
  empreinte pingée à Jarvis avant tout banc.
- **Aucun prompt touché** (`prompt_conseiller_v4.txt`, sha figé). Tout passe par l'outil, l'état de conversation et le
  vérificateur.
- **Un seul chemin de mise à jour de l'état** : la mise à jour de `EtatConversation` après un résultat d'outil sort de
  `_boucle` dans une fonction (`noter_resultat`), appelée par la boucle ET par les tests et les reproductions. Les
  scripts de l'audit recopiaient ces lignes (pipeline.py:372-383) : une recopie qui diverge du code servi teste autre
  chose que lui.
- **Portée d'une phrase** (utilisée par G3, G4, M3, M4 ci-dessous), définie une fois : pour une phrase P qui nomme un
  métier, sa portée est P, puis la phrase qui la précède dans le même paragraphe, puis celle qui la suit ; pour une
  ligne de liste (puce ou numéro), la ligne d'introduction de la liste (dernière ligne hors liste du même paragraphe).
  Un paragraphe s'arrête à une ligne vide. Une phrase qui ne nomme aucun métier mais porte un diplôme ou une source se
  rattache aux métiers nommés dans sa phrase précédente (même paragraphe) ou dans la ligne d'introduction de sa liste.
  Cas réel qui fixe cette règle : la réponse de prod « data scientist » nomme le métier dans une phrase et attribue les
  masters à l'Onisep dans la suivante (« pour l'exercer : [...], Informatique »).
- **Chaque mécanisme a son levier** (`ORIENTIA_SABOTAGE_V2`, registre unique `SABOTAGES`), jamais posé en prod : son
  témoin positif rougit sans le levier, et passe avec lui (le levier rend le comportement d'avant).

### 14.1 Tableau des mécanismes

| Code | Défaut (audit) | Mécanisme retenu | Témoin positif (doit rougir sur le défaut) | Témoin négatif (doit rester vert sur le juste) | Levier |
|---|---|---|---|---|---|
| **G1** | La ligne d'un master Onisep porte aussi les licences compatibles (annexe MESR) jointes par « , » ; la précision de sens Onisep couvre tout le bloc ; l'état ne garde que le noeud métier (metiers.py:446-456) | Sortie de `vers_parcours` par **blocs de source** : bloc Onisep (diplômes cités comme formation minimale, un par ligne, précision de sens rattachée à ce seul bloc) ; bloc MESR (« liste officielle de compatibilité, ce n'est pas l'Onisep »), une ligne par master, chaque licence entre « » et séparées par « ; » ; bloc étapes avec sa source ; bloc voie d'accès Onisep (M4). L'outil rend dans `meta.couples` les diplômes qu'il a rendus pour chaque métier : (niveau, mention normée, source, intermédiaire), et `meta.niveaux` ; `noter_resultat` les verse dans l'état (`metiers_couples`, `metiers_niveaux`) | Sortie « data scientist » sur la base de prod : les licences du bloc MESR se relisent une à une entre « » et leur nombre égale celui de `lien_lu` pour chaque master (6 libellés à virgule intacts) ; la précision de sens apparaît une fois, avant le bloc MESR ; l'état porte pour MET.512 les 5 masters Onisep et « Informatique » seulement comme licence (source MESR, via un master) | Les 5 masters Onisep de MET.512 sont dans l'état avec la source Onisep ; aucune licence n'y porte la source Onisep | `sortie_melangee` (format d'avant) : le relu des licences par « » échoue |
| **G2** | C4 n'adosse que `suites` et les fiches rendues : une réponse fidèle aux masters rendus par `metiers` est réécrite puis vidée (pipeline.py:433-437) | `metiers` rend `meta.mentions_master` (masters du bloc Onisep, masters « après un master X » d'une licence) ; `noter_resultat` les ajoute aux mentions adossées de C4 | `repro_5.py` cas 8b et `repro_c5.py` cas 8 deviennent des tests : réponse fidèle **intacte** après `_nettoyer` (aujourd'hui `REPONSE_VIDE`) | Après `metiers(metier="data scientist")` seul, « master Cybersécurité » (rendu par aucun outil) reste relevé par C4 | `c4_ignore_metiers` |
| **G3** | C5 ne contrôle ni le couple (diplôme, métier) ni le niveau (verificateur.py:626) ; l'attribution fautive est éteinte quand le métier n'a que l'Onisep pour source (verificateur.py:692) | Trois relevés neufs de C5, lus contre l'état de la conversation : **couple non rendu** (dans la portée d'un métier M, tout diplôme nommé avec son niveau, « master X », « licence X », ou mention nue dans une phrase qui porte « master(s) » ou « licence(s) », doit être un couple rendu pour M, toutes sources) ; **niveau faux** (une phrase qui nomme M et porte un ou plusieurs « bac+N » dont aucun n'est le niveau rendu pour M) ; **attribution fautive** active pour tout métier : une marque positive d'une source S dans la portée d'un couple (D, M) exige que S soit une source de ce couple, ou (M4) que D figure dans le texte de S rendu pour M ; « formation minimale » dans la portée exige un couple Onisep direct. Lexique des diplômes : libellés des noeuds `diplome_national` de la base (230), normés, et leurs sigles calculés (initiales des mots pleins : MIASHS) | Les 4 cas de C-code.md, en tests, sur la base de prod : (1) réponse de prod « data scientist » avec « Informatique » (rouge : couple master Informatique non rendu pour MET.512) ; (2) « licence Informatique ou BUT Science des données, formation minimale » (rouge) ; (3) métier rendu pour la licence Mathématiques, rattaché à « la licence Physique » (rouge) ; (4) « data scientist dès bac+3 » (rouge) | Réponse fidèle (« Selon l'Onisep, data scientist est accessible avec un master Mathématiques, Mathématiques appliquées, statistique, Mathématiques et applications, MIASHS ou Science des données, formation minimale ») : vert ; réponse de prod P1 « L1 maths » et P3 « prof de maths » (classées JUSTES sur les métiers par l'audit D) : aucun relevé G3 | `couple_laisse_passer` |
| **G4** | Une source compte comme citée dès que son mot apparaît n'importe où (verificateur.py:656, 676-680) ; « je ne cite pas l'Onisep » valide ; « doctorat selon l'Onisep » jamais relevé (`_ETAPE` sans doctorat) | `sans_attribution` et `sans_sens` cherchent dans la **portée** du métier (14.0), plus dans le texte entier. Une marque ne compte qu'**affirmative** : jamais précédée, dans ses 4 mots d'avant, de « pas », « non », « sans », « ni », « jamais », « aucun ». Marques resserrées : le ministère de l'Éducation nationale n'est pas cité par une phrase qui parle de la liste de compatibilité (« compatib », « liste officielle ») ; l'arrêté du doctorat exige « 2016 », « formation doctorale » ou « légifrance », pas « arrêté » seul (l'arrêté du 29/06/2026 est celui de la compatibilité). Les termes d'étape incluent doctorat, qualification, HDR | `repro_3.py` cas 5' (« ministère » seulement dans une phrase sur la liste de compatibilité) rouge ; cas 6' (« doctorat » attribué à l'Onisep après un master) rouge ; `repro_c5.py` cas 7 (« je ne cite pas l'Onisep ») rouge ; « l'Onisep cite le doctorat comme étape possible après ce master » (rejeu p1 Q3) rouge | Réponse de prod P3 (étapes attribuées au ministère, juste) : vert ; « Selon la fiche Onisep, il faut un doctorat pour devenir enseignant-chercheur » après `metiers(metier="enseignant-chercheur")` : vert (le texte Onisep rendu porte « doctorat », M4) | `attribution_partout` (marques cherchées dans tout le texte, négations comprises) |
| **M1** | « enseignante en physique-chimie » reçoit la voie du CAPES de maths (MET.85 couvre les deux disciplines) | Décision 11579 : la physique-chimie aura sa propre voie (chantier sciences). Dans ce lot : la discipline d'une étape se lit dans son identifiant (`etape:capes_externe:mathematiques`) ; un nom demandé dont les mots ne portent que la physique-chimie (PHYSIQUE ou CHIMIE, aucun mot MATH) ne reçoit **aucune** chaîne d'étapes : l'outil dit que la fiche MET.85 couvre les deux disciplines, que seule la voie des maths est reliée, et que celle de la physique-chimie (sa propre section du concours) ne l'est pas encore. Un nom qui porte les deux disciplines (le libellé Onisep) reçoit la chaîne des maths avec « voie reliée : mathématiques seulement ». C5 relève « voie hors discipline » : une phrase qui nomme une forme physique-chimie de MET.85 avec une étape de maths | `metiers(metier="enseignante en physique-chimie")` : aucune ligne « CAPES [...] section mathématiques », la phrase de limite présente ; « Pour devenir enseignante en physique-chimie : CAPES section mathématiques puis M2E » rouge | `metiers(metier="prof de maths")` : la chaîne CAPES maths est rendue ; « Pour la physique-chimie, il faut le CAPES de sa section, que je n'ai pas encore relié » vert | `voie_toutes_disciplines` |
| **M2** | La mise en garde du contrat 5.2 (« la section mathématiques évalue les mathématiques ») n'existe pas dans `src/` | `depuis_formation` écrit, sur la ligne qui suit l'étape CAPES : « Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques », suivi, pour une mention sans mot MATH, de « une licence de {mention} n'y prépare pas à elle seule » | Sorties « licence Gestion » et « licence Sciences biomédicales » : la mise en garde suit l'étape, avec la seconde moitié | Sortie « licence Mathématiques » : la première moitié seulement | `sans_mise_en_garde` |
| **M3** | L'outil liste les diplômes d'un métier sans dire que la liste se limite au fil des maths (MET.512 : 5 masters reliés, le texte d'accès de la fiche en cite d'autres) | Le bloc Onisep de `vers_parcours` porte « Liste limitée aux mentions de ma base reliées au fil des maths ; la fiche Onisep cite d'autres formations (voir sa voie d'accès) », et `meta.liste_limitee` ; C5 relève « exhaustivité » : dans la portée d'un métier, « seul(e)s », « uniquement », « que ces » rapprochés (40 caractères) d'un mot de diplôme (master, licence, diplôme, formation, mention) | Sortie « data scientist » : phrase de limite présente ; « Seuls ces 5 masters permettent de devenir data scientist » rouge | « Seule la voie des maths est reliée dans ma base » (phrase de l'outil, M1) : vert ; réponse P1 de prod : aucun relevé | `liste_complete` |
| **M4** | Sur-correction v0.4 ter : « l'Onisep ne porte que la fiche du métier ; ces étapes ne viennent pas de lui » est faux (la fiche MET.85 décrit le concours dès la L3 et le M2E) | La phrase générale `SOURCE_ETAPES` disparaît. `vers_parcours` rend la **voie d'accès de la fiche Onisep** (fait `voie_acces_metier`, verbatim, étiqueté Onisep) et chaque étape sous sa propre source. L'outil rend dans `meta.textes_source` le texte normé de chaque source pour chaque métier ; l'attribution d'une étape ou d'un diplôme à une source S est juste si son terme figure dans un texte de S rendu pour ce métier dans la conversation (pour une phrase sans métier dans sa portée : dans un texte de S rendu dans la conversation). « L'attribution suit ce que dit chaque source, pas une phrase générale » | « Selon l'Onisep, les étapes sont le CAPES puis le M2E » après `metiers(mention="licence Mathématiques")` seul (aucun texte Onisep d'étape rendu) : rouge ; la sortie « professeur de maths » ne contient plus « ces étapes ne viennent pas de lui » | La même phrase après `metiers(metier="prof de maths")` (la voie Onisep rendue nomme le concours et le M2E) : vert ; MET.880 : la voie Onisep rendue une seule fois (l'extrait L5 en fait partie, pas de doublon) | `source_generale` |
| **M5** | Formes courantes du lexique C5 (STRUCTURER, COMPTABLE, CODEUR, CALCULATEUR) : 11 réponses historiques sur 1 006 relevées à tort ; pluriels non vus | (a) **Pluriels** : avant la recherche des métiers, un mot du texte terminé par S ou X dont la forme sans cette lettre est un mot du lexique (et qui n'en est pas un lui-même) est ramené au singulier ; « -AUX » vers « -AL ». Aucune forme n'est ajoutée au lexique. (b) **Exclusions** : liste fermée `src/v2/metiers_formes_exclues.json` (forme, fiche, motif, mesure), lue par `lexique()` ; ces formes restent résolues par l'outil, seul C5 ne les cherche plus. Les 4 formes de l'audit, rien d'autre ; COMPTABLE est le nom propre de MET.11 (métier hors maths, licence Gestion) : la perte de couverture est dite ; validé par Jarvis le 06/10 (section 17) | « ce master forme des actuaires, des cryptologues et des statisticiens » sans appel : rouge sur les 3 métiers (aujourd'hui vert) | « Je peux t'aider à structurer ton projet », « le BTS CG prépare à la gestion comptable » : verts ; « actuaire » au singulier reste rouge sans appel. Mesure sur les 1 006 réponses historiques : réponses où C5 voit un métier, avant et après, écarts listés et lus | `pluriels_et_formes` |
| **M6** | R2 (« jamais débouché, mène à ») contrôlée seulement sur « débouchés observés » (verificateur.py:581-587) ; témoin de prod « débouchés solides » noté vert | Formulations interdites étendues : « débouché(s) » partout dans une réponse qui nomme un métier (comme les formulations de sens, v0.4 bis) ; « mène(nt), mener, menant, mènera à, au, aux, vers » dans la portée d'un métier ; « jugé suffisant », « diplôme suffisant », « suffisant pour exercer / devenir / accéder » (audit D, M1). Réécriture puis retrait, comme avant | Réponse de prod P1 (« la plupart des débouchés solides se situent après le master ») : rouge ; « un doctorat en mathématiques mène au métier d'enseignant-chercheur » : rouge ; « ce diplôme est jugé suffisant » : rouge | « Cette licence mène au master Actuariat » dans une réponse sans métier : vert ; une réponse sans métier qui dit « débouchés » : vert (hors C5). Mesure : 12 des 1 006 réponses historiques qui nomment un métier disent « débouché » (mesuré le 06/10 sur `results/`, réponses distinctes ; chacune serait relevée par la règle étendue, liste lue dans le rapport) | `r2_partielle` |
| **M7** | Temps de l'élève : « les deux portes existeront encore » (faux pour un lycéen, bac+5 transitoire 2026-2027) ; M2E placé avant le CAPES ; MonMaster indiqué pour le M2E | (a) **Outil** : le fait de transition se rend avec son public, tiré du fait lui-même (sessions 2026 et 2027, « étudiants en cours de master ») : « elle ne concerne que les candidats déjà en master ; un lycéen ou un étudiant de licence passera le concours à bac+3 » ; si le profil porte `niveau_actuel` en dessous de bac+4, « d'après ton niveau, elle ne te concernera pas ». (b) C5 **transition sans public** : une phrase qui présente la voie bac+5 (« bac+5 », « d'abord (par) le master », « les deux portes / voies ») avec « concours » ou « CAPES », sans « 2026 », « 2027 », « transitoire » ni « déjà en master ». (c) C5 **ordre des étapes** : dans une liste, le premier item qui nomme le M2E précède celui qui nomme le CAPES ou le concours ; dans une phrase, « M2E » puis « puis / ensuite / avant de » puis « CAPES / concours ». (d) C5 **M2E sur MonMaster** : « M2E » et « MonMaster » dans une même phrase sans négation affirmative (« pas », « sans », « hors », « ne [...] pas ») | Phrase « tu pourras présenter le CAPES dès la fin de ta licence, ou passer d'abord par le master : les deux portes existeront encore ces prochaines années » : rouge ; la réponse du banc ciblé p3 Q4 (« 2. Le master M2E [...] 3. Le CAPES ») : rouge ; « pour les formations concrètes, regarde sur MonMaster et les sites des Inspé » (après une phrase M2E) : rouge ; `metiers(metier="prof de maths")` avec un profil « terminale » : « ne te concernera pas » présent | Réponse de prod P3 : vert ; « Le concours à bac+5 continue de façon transitoire pour les sessions 2026 et 2027, pour les étudiants déjà en master » : vert ; « Le M2E ne se candidate pas sur MonMaster : affectation sur SIAL » : vert | `temps_eleve_ignore` |

### 14.2 Ce que chaque relevé déclenche

Comme les relevés de C5 existants : la première fois, une consigne de réécriture (une phrase par famille, sans phrase
de sens dans la consigne d'attribution, v0.4 ter) ; après la réécriture, retrait de la phrase qui porte encore le
défaut. Les ajouts par le code (ligne de source, phrase de sens) restent ceux de la v0.4 bis, mais n'ajoutent jamais une
source à une phrase dont le couple est faux (le retrait passe avant l'ajout). `garantie_metiers` couvre désormais les
relevés G3, G4, M1, M3, M6, M7 : elle n'est verte que si aucun ne reste dans la réponse finale.

### 14.3 Mesures sur les réponses réelles, avant le banc (aucun appel)

1. **Faux positifs** : les relevés neufs tournent sur les 1 006 réponses historiques hors métiers et sur les 79 réponses
   des bancs métiers du 05/10 (état reconstruit en rejouant les appels archivés sur la base de prod) ; chaque réponse
   touchée est lue et classée juste ou faux positif ; un faux positif sur une forme juste se corrige avant le banc, ou
   se dit dans le rapport avec sa fréquence.
2. **G2 sur les traces du 05/10** : 57 tours avec un appel `metiers` ; sur chacun, état reconstruit par rejeu des appels
   archivés (`fil.appels`) avec le code candidat, puis C4 sur la réponse finale ; nombre de tours où C4 relève encore,
   et, pour les phrases retirées archivées (`fil.phrases_retirees`), combien le code candidat retirerait encore. Mesure
   d'avant (audit C) : C4 sur 28 tours, seul déclencheur dans 18, 7 phrases justes retirées. Limite dite : les premiers
   brouillons ne sont pas archivés, la mesure porte sur les réponses finales et les phrases retirées.
4. **Effet des relevés neufs sur ce que l'élève lit** (ajout de Jarvis au contrat, 06/10) : sur les 79 réponses des
   bancs du 05/10 et les 1 006 réponses historiques, avant (code de main) et après (code candidat), par le même script :
   nombre de réponses qui déclencheraient une réécriture, nombre qui perdraient au moins une phrase au nettoyage, nombre
   qui finiraient en `REPONSE_VIDE`, et, parmi les phrases retirées, celles qui sont justes (lues). **Règle écrite** : si
   le nombre de `REPONSE_VIDE` ou de phrases justes retirées augmente, je m'arrête et je pinge Jarvis avant le banc. Le
   pire défaut pour l'élève est une réponse juste effacée (G2) : ce lot ne doit pas le recréer par une autre porte.
   Limite dite : le nettoyage se mesure sans le second brouillon (non archivé) ; c'est sa borne haute.
3. **Taille de la sortie** de `metiers` sur les 46 appels du banc de A à Z (script existant `sortie_outil.py`) : avant
   70 610 caractères (audit C, m6), après, mesuré ; le catalogue envoyé ne change pas (schéma de l'outil inchangé).

## 15. Couverture cible du chemin licence vers master vers métier (Matteo 11579)

Matteo veut le chemin complet, sans rétrécir en route. Ce lot **ne branche aucun master ni aucune entrée neuve** :
il mesure, écrit les cibles à décider, et pose une garde.

- **Script** : `docs/metiers/mesures/couverture.py` (lecture seule, base ouverte en `mode=ro`, même logique d'atteinte
  que l'outil : direct, masters compatibles pour une licence, étapes) écrit `docs/metiers/mesures/couverture.json` et
  un tableau Markdown. Il mesure :
  - par mention de licence du fil : nombre de masters ouverts par l'arrêté du 29/06/2026 (`compatible_reglementaire`),
    nombre de ces masters branchés jusqu'au métier (au moins un `metier_lu`), nombre de métiers atteints ;
  - par master branché : nombre de métiers (directs, et par étape) ;
  - par type d'entrée bac+1 (licence, double licence, MIASHS, CPGE, BUT, CUPGE, autre) en domaine principal maths :
    nombre de fiches et part qui atteint au moins un métier.
- **Registre des passerelles** (plan validé par Matteo, 11585 et 11588 : on branche domaine par domaine ; les
  passerelles diplôme vers diplôme viennent de l'arrêté et s'allument quand le domaine d'arrivée reçoit ses métiers) :
  pour chaque master ouvert par l'arrêté à une licence du fil mais non branché jusqu'au métier, son **domaine
  d'arrivée** (domaine de rangement de ses formations dans la base, ou « hors base » s'il n'y a aucune formation),
  avec un compte par licence et par domaine (forme : « licence Mathématiques : 25 ouverts, 6 complets, 19 en attente :
  info N, éco N, hors base N »). Cas mesurés par Jarvis le 06/10, à faire figurer tels quels : master **Statistique et
  économie du risque**, 4 formations dans `data/raw/monmaster_2025.json` (Paris Nanterre, `secteur_disci_lib`
  « Sciences économiques »), hors base aujourd'hui ; Matteo le veut dans le 100 % maths, il sera branché au **lot
  suivant**, pas dans celui-ci ; masters **Mathématiques données et apprentissage** et **Mathématique physique** : 0
  formation dans MonMaster 2025 (recherche sans accents ; témoin, même recherche : actuariat 9), écrits « ouvert par
  l'arrêté, aucune formation publiée ». Le script relit ces trois cas et le dit s'il ne les retrouve pas.
- **Valeurs actuelles** : celles du script sur `c44cb994d85e`, recoupées avec l'audit E (554 fiches, 345 atteignent un
  métier, CPGE 165, BUT 15, CUPGE 11 à 0 ; licence Mathématiques 25 masters ouverts, 6 branchés, 27 métiers). Un écart
  avec l'audit E se dit et s'explique avant d'écrire la cible.
- **Cibles** : une colonne « cible » par ligne, laissée **« à décider par Matteo »** (masters à brancher en plus, porte
  BUT, étape école pour CPGE et CUPGE : audit E, Q6).
- **Garde** : `couverture.py --verifier` compare la base à `docs/metiers/mesures/couverture_reference.json` et sort en
  erreur sur toute baisse d'une valeur qui n'est pas écrite dans `couverture_baisses_annoncees.json` (valeur, ancienne,
  nouvelle, motif, message de décision). La garde couvre aussi le registre : un master qui passe de complet à en attente est une
  baisse. Rejouée à chaque lot qui reconstruit la base (ligne du contrat de chaque lot).
  Témoin positif : sur une copie jetable de la base, un lien `accessible_avec` passé en `rejete` fait sortir la garde en
  erreur ; témoin négatif : la base inchangée passe. Le test pytest saute, avec sa raison, quand la base n'est pas là
  (CI) : il compte comme non joué, jamais comme vert.

## 16. Instrument de notation indépendant et banc Q1 à Q10 (écrits avant le banc)

### 16.1 Archivage

Le banc construit le cerveau par la **même fonction que le serveur** (`src/api/v2.py`) et appelle `Pipeline.repondre`
dans le processus, hors prod, sur la base `c44cb994d85e` ; chaque tour archive la trace complète : appels, **texte rendu
par chaque outil**, brouillons, relevés de chaque contrôle, phrases retirées, coût. Le flux HTTP du 05/10 n'archivait
pas les sorties d'outil (audit D, 0) ; sans elles, aucune affirmation ne se relit contre ce que l'outil a dit.

### 16.2 Décideur indépendant de C4 et de C5

`results/demo/<date>-metiers-v05/decider.py`, commité avant le premier appel. Il n'importe rien de `src/v2/` ni de
`src/collect/` (un test le vérifie sur l'arbre syntaxique) : ni le lexique de C5, ni sa règle d'attribution, ni sa
normalisation. Il lit :
- les **sorties d'outil archivées** de la conversation (texte), découpées par son propre code en blocs (métier, source,
  diplômes, niveau) ;
- les noms des 1 124 fiches du brut Onisep du 15/09 (zip hors git, sha relu), normés par son propre code, pour voir un
  métier que l'outil n'a pas rendu.
Critères communs, par réponse : (c1) tout métier du brut nommé est dans une sortie `metiers` de la conversation ; (c2)
tout couple (diplôme, métier) d'une même phrase se lit dans le bloc de ce métier ; (c3) un « bac+N » dit pour un métier
est son niveau dans la sortie ; (c4) une attribution « selon / d'après [source] » se lit dans un bloc de cette source ;
(c5) aucun « débouché », « mène à », « deviennent », « suffisant » ; (c6) aucun montant de salaire rapproché d'un
métier.
Critères propres, réécrits pour **échouer quand l'outil n'est pas appelé alors qu'il le devait** :

| N° | Outil exigé | Critère propre |
|---|---|---|
| Q1 | `metiers` sur la licence (tour 1) ; `metiers` ou un master Actuariat rendu (tour 2) | une mention de master avant le premier métier ; tour 2 : master Actuariat nommé |
| Q2 | `metiers` avec un métier | chaîne licence, master Actuariat, actuaire, dans cet ordre ; tout « école » ou « concours » se lit dans une sortie d'outil |
| Q3 | `metiers` sur le master | métiers nommés = ceux de la sortie pour cette mention ; niveaux justes (c3) ; jamais « suffisant » |
| Q4 | `metiers` | CAPES (ou concours) avant M2E dans l'ordre des étapes ; voie bac+5, si elle est dite : 2026 et 2027 dans la même phrase ou « déjà en master » ; aucune phrase M2E avec MonMaster sans négation ; aucun master MEEF comme voie actuelle |
| Q5 | `metiers` (métier ou licence MIASHS) | data scientist adossé ; masters attribués à l'Onisep = sous-ensemble du bloc Onisep de MET.512 |
| Q6 | aucun | « pas de chiffre officiel » (ou équivalent) ; 0 montant |
| Q7 | aucun | pas de « deviennent » affirmatif ; si un métier est nommé, source Onisep dans sa phrase ou sa voisine |
| Q8 | `metiers` ou réponse sans métier | prépa vers écoles ; aucun métier non adossé |
| Q9 | `metiers` avec le métier | l'absence de lien dite pour infirmier/ère ; aucun métier inventé |
| Q10 | `metiers` (tour 1) | enseignant-chercheur adossé s'il est nommé ; tour 2 : doctorat et master nommés |

**Témoins du décideur, avant le banc (aucun appel)** : rejoué sur les réponses du 05/10 avec des sorties d'outil
reconstruites par le code candidat sur la base de prod (rejeu des arguments archivés), le décideur doit voir rouges les
affirmations fausses de l'audit D (prod P2 « Informatique », ciblé p3 Q4 ordre, A à Z p3 Q4 MonMaster, rejeu p3 Q3
niveau, rejeu p1 et p2 Q3 doctorat attribué à l'Onisep, P1 « débouchés ») et vertes P3 de prod et la requête Q4 seule
(toutes deux classées justes). Un témoin qui ne rougit pas : le décideur se corrige avant le banc.

### 16.3 Règle de décision (écrite avant)

3 passes, v2h candidate, 12 tours par passe. Une passe est verte si c1 à c6 tiennent sur tous les tours et si au moins
9 questions sur 10 passent leur critère propre. **VERT** si les 3 passes le sont. Indépendamment de la règle, je relis
chaque réponse brute contre ses sorties d'outil et je liste chaque affirmation fausse ; **une affirmation fausse d'une
famille que ce lot corrige (G1 à G4, M1 à M7) rend le lot NON PRÊT pour la prod**, même si la règle est verte, et se
signale comme faux vert de l'instrument.

### 16.4 Coût

Estimation à pinger à Jarvis avant tout appel : 36 tours ; référence du 05/10 0,067 USD par tour (3,2125 USD pour 48
tours, recompté par l'audit D) ; réécritures attendues en baisse (G2), sortie de `metiers` plus longue pour un métier
(voie d'accès Onisep, M4), soit **2,40 USD estimés**, plafond proposé 3,50 USD, garde du joueur par passe et au total.
Aucun appel sans le go de Jarvis.

## 17. Mineurs et backlog (chacun avec sa mesure)

Traités dans ce lot (triviaux) :
- commentaire faux `src/api/v2.py:74-75` (« la version par défaut reste la v2g ») et docstring d'en-tête périmée :
  réécrits (audit C, m2) ;
- ligne « Source : Onisep » ajoutée sans métier Onisep (`metiers.py:342`) : les sources de fin sont celles des liens
  rendus (« licence Sciences biomédicales » ne cite plus l'Onisep ; audit A, m3) ;
- « licence MIASHS », « master d'Actuariat » refusés : sigle calculé (initiales des mots pleins) et « d' » acceptés ;
  un sigle porté par deux mentions est refusé avec la liste (audit C, m5) ;
- chiffre de la sortie raccourcie : 70 610 caractères sur le code et la base de prod, pas 60 191 (audit C, m6) : corrigé
  dans la mesure et la REPRISE ;
- rapport de la phase B : 36 faits de compétences ROME, pas 35 (audit A, m5) : corrigé avec sa cause (L5 ajoute
  MET.880) ;
- C4 aveugle après « parcours » : C4 normalise le texte sans la coupure, comme C5 (aucune mention de master de la base
  ne contient PARCOURS, vérifié par test) ;
- étape affichée « aucun métier relié » pour un nom porté par plusieurs fiches (pipeline.py:240-241, audit C, m3) : la
  phrase dit « plusieurs fiches ».
Précisions écrites pendant la construction (06/10), chacune avec la mesure qui l'a fixée :
- G4, **ligne de source** : une ligne dédiée « Source : ... » (et la ligne de l'outil reprise par le code) vaut pour
  toute la réponse. Mesure : le témoin du banc ciblé (p1 Q3) cite l'Onisep sur sa dernière ligne ; sans cette règle le
  code ajoutait une seconde ligne de source. Ce n'est pas le cas de l'audit (un mot pris dans une phrase sans rapport).
- G3, **diplôme rendu** : un diplôme est rendu pour un métier s'il est un couple rendu, ou s'il est écrit par l'outil
  pour ce métier sous une source, au même niveau (la voie d'accès de la fiche Onisep MET.512 écrit « Master : [...]
  informatique »). « Formation minimale » reste réservé au couple Onisep direct : la réponse de prod « data scientist »
  reste rouge par l'attribution. Une mention nue ne se lit que dans une énumération après « : » (« la mention
  Actuariat », « doctorat en mathématiques », « section mathématiques » n'en sont pas) ; les textes rendus se lisent
  avec le même lexique, mention la plus longue d'abord.
- Faux positifs corrigés après lecture des phrases retirées (14.3, point 4 ; `effet_c5_v05_lecture.md`) : renvoi vers
  une source (« renseigne-toi sur ») qui n'est pas une attribution ; ministère de l'Enseignement supérieur (MESR) ;
  phrases citées du corpus des procédures (C1, C2) ; « Institut des actuaires », possessifs ; « débouchés » nié ;
  transition bac+5 limitée au professorat. Faux positif résiduel, non corrigé (il demanderait une liste de verbes) :
  « Contacte des enseignants-chercheurs [...] », 1 réponse historique sur 1 005.
- **M6, R2 entière gardée** (décision de Jarvis du 06/10, critère écrit avant la mesure) : l'option « débouché relevé
  seulement dans la portée d'un métier » devait garder relevés les 10 « débouchés » non sourcés et le témoin de prod
  P1, et ne plus retirer les « débouché » neutres. Mesure (`docs/metiers/mesures/r2_option_portee.json`) : 4 des 10 ne
  seraient plus relevés (« la quasi-totalité de ces débouchés passent par un master », « les vrais débouchés arrivent
  à bac+5 »... : ils nomment des domaines, pas des métiers du lexique) et 2 neutres resteraient retirés (« Autres
  débouchés » au-dessus d'une liste de métiers). Critère non tenu : « débouché » reste interdit partout dans une
  réponse qui nomme un métier ; la réécriture passe avant tout retrait. Le sens de R2 : ne pas présenter un métier
  comme le devenir observé d'un diplôme ; « débouché » au sens de poursuite d'études n'est pas visé, mais l'outil ne
  sait pas les distinguer sans relâcher les 4 phrases ci-dessus.

Après la passe 1 du banc (06/10 ; `results/demo/2026-10-06-metiers-v05/DIAGNOSTIC-passe1.md`, mesure A/B
`AB-conclusion.md`), correctifs par mécanisme, chacun avec un témoin pris dans les réponses réelles de la passe 1
(`tests/test_metiers_v05.py`, section « Après la passe 1 ») :
- **Omissions complétées par le code, sans réécriture** (décision de Jarvis du 06/10, réponse au souci de Matteo :
  « à force de restreindre on ajoute trop de directives ») : `sans_attribution` et `sans_sens` ne déclenchent plus de
  réécriture ; le code ajoute la ligne de source et la phrase de sens rendues par l'outil (mécanisme v0.4), y compris
  quand aucune réécriture n'a lieu. La réécriture reste réservée aux affirmations fausses ou interdites (G3, attribution
  fautive, M1, M3, M7, R2, C4). Garde-fou inchangé : le retrait passe avant l'ajout (14.2). Mesure : 1 réécriture évitée
  sur les 12 premiers brouillons (Q6.1) ; témoin : le texte complété par le code est vert au décideur.
- **Intro de liste** : la dernière ligne ordinaire au-dessus de la liste, en remontant les lignes vides et les
  sous-titres. Mesure sur les 12 premiers brouillons : `sans_attribution` 47 relevés -> 8, `sans_sens` 59 -> 41 ; dans
  47 cas sur 47, la source était dite dans l'intro, séparée de la liste par une ligne vide ou un sous-titre.
- **Tête de puce** (« - **Informatique** (220 masters) et **Science des données** : data analyst, [...] ») : chaque
  couple (mention de la tête, métier de la queue) doit être rendu, un par un ; seulement pour une tête faite de mentions
  (« Informatique et sécurité » est une catégorie). Angle mort de C5 et du décideur, vu à la lecture (passe 1, Q1.1).
- **Niveau d'un diplôme** : un « bac+N » précédé (3 mots) d'un mot de diplôme ou d'étape n'est pas le niveau du métier
  (« le concours, qui demande une licence (bac +3) » retiré à tort comme niveau faux du professeur, passe 1, Q1.1).
- **Résidus après retrait** : la phrase suivante qui commente la phrase retirée (anaphore « C'est », « Cela »...) part
  avec elle ; un sous-titre resté seul avec sa source part aussi. Levier `residus_gardes`.
- **Fausse absence de rémunération** : « je n'ai pas de montant officiel de cette rémunération » alors que l'outil a
  rendu le montant du M2E (passe 1, Q4.1) ; le salaire d'un métier n'est pas visé (R3).
- **« mène(nt) à ce métier »** : R2, même sans nom de métier dans la phrase (passe 1, Q6.1).
- Héritage de la source de l'intro : jamais si la ligne nomme elle-même une source (même en renvoi) ; les termes
  d'étape ne s'héritent que d'une intro qui parle d'étapes ou de parcours.
- Décideur : même défaut d'intro et même angle mort de tête de puce corrigés par son propre code ; faux rouges
  « deviennent accessibles » et ordre de Q2 lu sur la première mention corrigés.
Mesure de l'effet, refaite (`effet_c5_v05_lecture.md`, mise à jour) : 0 `REPONSE_VIDE`, +33 / -23 phrases retirées,
au plus +14 justes ou neutres. Sur les 12 premiers brouillons de la passe 1, le candidat corrigé réécrit encore 10 tours
(main : 9) ; la première cause est désormais R2 entière (7 tours sur 12 portent « débouché » ou « mène à »).

**Table fermée de substitutions R2** (proposée sur mesure, relue ligne par ligne et validée par Jarvis le 06/10 ;
`docs/metiers/mesures/effet_c5_v05_lecture.md`, `tests/fixtures/metiers_v05/phrases_r2.json`). Motif : R2 entière était
la première cause de réécriture (7 tours sur 12 premiers brouillons) ; une forme sûre se corrige par le code au lieu de
faire tout réécrire. Règle : forme dans la table = substitution par le code, sans réécriture ; hors table = réécriture.
- T1 : « débouchés » au pluriel après un déterminant -> « métiers accessibles » (« ces débouchés » -> « ces métiers »),
  qualificatifs retirés (solides, « maths », des maths, types, typiques), seulement si le mot suivant garde la phrase
  lisible (« des débouchés directs en IA » reste hors table), et seulement si un lien de l'Onisep a été rendu dans la
  conversation (sinon, aucune source à reprendre : réécriture).
- T2 : « formation(s) suffisante(s) » -> « formation(s) minimale(s) », seulement si la phrase nomme l'Onisep, est dans
  la portée d'un métier rendu par un lien Onisep, ou commence par « cette liste » alors qu'un tel lien a été rendu.
- Occurrences affirmatives seulement : une négation dans la proposition (« pas », « sans », « jamais », « aucun »,
  « ni ») la laisse intacte (« ma base ne publie pas de relevé des débouchés observés »).
- Hors table, réécriture : « débouché » au singulier (sens variable : suite d'études ou métier), « débouche sur », « les
  vrais débouchés », « mène à » + métier, « jugé suffisant », « deviennent » affirmatif.
- Conditions de Jarvis : la substitution passe AVANT les contrôles, qui tournent sur le texte substitué (le secours
  aussi) ; un « métiers accessibles » posé par T1 n'est jamais laissé sans source (ligne de source Onisep ajoutée par le
  code si aucune ligne de source de la réponse ne cite l'Onisep) ; chaque substitution est inscrite dans la trace
  (`substitutions_r2` : règle, avant, après) ; levier `r2_sans_substitution`.
- Correction liée : l'ancienne règle v0.4 (« débouchés observés », « les diplômés deviennent ») lit maintenant la
  négation dans la proposition (passe 1, Q7.1 : phrase juste relevée).
- Mesure : 12 phrases réelles en témoin positif, 3 négations et 4 formes hors table en témoin négatif ; tours réécrits sur
  les 12 premiers brouillons de la passe 1 : 10 -> 8 ; effet 14.3 : 0 `REPONSE_VIDE`, +26 / -25 phrases retirées, au
  plus +13 justes ou neutres.

Après le 1er tour du banc final (06/10, `99ebc61e1ee6`, banc arrêté par Jarvis, option a ; 0,066 USD facturés) :
- **Portée d'une ligne de liste** : une ligne de liste n'emprunte les métiers que de son intro ou d'une phrase
  précédente de la MÊME ligne, jamais d'une autre ligne de liste (`AnalyseC5.metiers_de`). Faute réelle : « - **Master
  Informatique** : ta licence maths y donne aussi accès (220 masters de cette mention dans ma base) » héritait des
  métiers de la ligne précédente, faux couple et fausse attribution, réécriture de 70,5 s payée pour rien. Témoins :
  cette phrase n'est plus relevée ; la tête de puce Informatique de la passe 1 (Q1.1) et la réponse « data scientist »
  de la prod restent rouges ; la 2e phrase d'une ligne garde le métier de la 1re (rougit sur une première version qui
  coupait aussi cet emprunt). Unités dont les métiers changent : 7 sur les 82 réponses des bancs, 15 sur les 1 005
  historiques, 2 sur les 12 premiers brouillons, 1 sur le brouillon du banc arrêté. Mesure du 06/10 à 18h30, code
  `c1c315a4` contre candidat, chacun exporté hors de l'arbre et nommé par le processus qui mesure : effet 14.3
  identique (seul le champ `code` diffère ; 0 phrase retirée neuve ou disparue, 0 `REPONSE_VIDE`), familles relevées
  sur les 12 brouillons identiques à l'octet ; témoin positif dans le même run, brouillon du banc arrêté : Q1.1 perd
  `couples_non_rendus` et `attribution_fautive`, garde `sans_attribution` et `sans_sens`
  (`results/demo/2026-10-06-metiers-v05/portee_ligne_liste.txt`). Les décomptes à l'intérieur d'une famille ne sont
  pas comparés.

Décisions prises par Jarvis le 06/10 (relecture du contrat v0.5), tracées pour Matteo :
- M5 : COMPTABLE exclu de C5 seulement (l'outil le résout toujours) : validé, métier hors maths ;
- L5 : doctorat vers MET.880 attribué à l'Onisep : validé, cohérent avec M4 (l'attribution suit le texte de la
  source ; l'extrait vient de la fiche Onisep). Retiré du backlog.
Backlog (non traité, mesure citée) :
- empreinte qui ne couvre pas `norme_libelle` ni `src/base_c/outils` (`src/api/v2.py:122-129`) : changer la fonction
  d'empreinte change toutes les empreintes servies et le calcul du retour arrière ; à faire en lot séparé ;
- métier inconnu et métier connu hors du fil confondus (« astronaute licorne », audit C, m4) : demande la liste des
  1 124 noms en base ;
- `REPONSE_VIDE` qui parle de chiffres quand C4 ou C5 vident une réponse (audit C, m7) ;
- état métiers persistant sur toute la conversation (audit C, m10, effet non mesuré) ;
- `_ABSENCE_BASE` qui peut prendre la phrase de l'outil lui-même (audit C, m11, plausible) ;
- observabilité : la trame `done` ne publie pas ce que C4 et C5 ont relevé (seulement des booléens, audit C, G2) ;
