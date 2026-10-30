# Cartographie de dauphine.psl.eu pour la base C

Ordre 2026-10-22-1435 (Jarvis, accord de Matteo 13360 à 13363). Lecture seule : rien en prod, aucune écriture dans la
base C, aucun modèle, aucun sous-agent. Branche `docs/cartographie-dauphine` (worktree `OrientIA-wt-dauphine`, depuis
`origin/main` 377bb84a). Toutes les mesures datent du 22/10/2026 ; leurs fichiers sont dans ce dossier.

## 0. Synthèse

> **Remesure du 30/10 sur la base v2s (a54f69f9a042)** : les comptes de rattachement et de métiers ci-dessous datent du
> 22/10 (base 8f1827b322de). Comptes à jour : `PHASE0-lot-dauphine.md`, section 1.4 (21 présentes, 0 hors domaine,
> 142 absentes).

- **Le site se lit en HTML, sans modèle.**
  - Coût LLM : 0.
  - Chaque fiche porte un bloc structuré de caractéristiques (régime, ECTS, capacité d'accueil, année, langue, stage,
    type de diplôme), présent sur 99 % des fiches de master et 100 % des fiches de licence.
  - Les fiches ont aussi des onglets réguliers : programme, admissions, carrières, poursuite d'études.
- **Inventaire.** 163 formations (32 fiches de licence, 128 de master, 2 magistères, 1 certificat), 26 pages de mention
  et 63 fiches métier. 983 pages lues au total.
- **Rattachement à la base 8f1827b322de.**
  - **8 formations présentes** : 3 licences par Parcoursup, 5 M1 par MonMaster.
  - **13 absentes car hors domaine** : le droit et l'éco-gestion ont une ligne nationale, mais la base ne couvre pas ces
    domaines.
  - **142 absentes pour une autre raison.** Dans 116 cas, l'année n'a pas d'entrée nationale : 90 M2 (MonMaster recrute en
    M1) et 26 L2 ou L3 (Parcoursup recrute en L1). Dans 23 cas, un M1 ou une formation d'établissement n'a aucune ligne
    MonMaster.
- **Clés nationales des 155 formations absentes** (demande de Claudette 2, relayée par Jarvis) :
  - 13 ont une clé de fiche (psup ou mm) ;
  - 117 n'ont qu'une clé de diplôme, c'est-à-dire une ligne InserSup de la mention ;
  - **25 n'ont aucune clé nationale.**
  - Une fiche peut-elle naître d'un site seul ? C'est à Matteo de trancher (section 4.3).
- **Ce que le site apporte de plus que la base, pour les 8 formations présentes :**
  - les liens de poursuite (L1 vers L2 vers L3 vers M1 vers M2), absents de la base pour les licences Dauphine ;
  - les intitulés des cours (13 à 26 UE par fiche) et les prérequis ;
  - la capacité par majeure.
- **Question type « que faire après la L1 MIDO ? »**
  - Avec la base seule : 0 poursuite, 0 métier.
  - Avec le site : 22 formations atteintes en 4 sauts, et 21 métiers cités « selon l'université ».
- **Métiers.** 63 fiches métier et 143 liens métier vers formation. Seules 5 fiches ont un nom exact dans les 132 métiers
  Onisep de la base.
- **Incident pendant la collecte** (section 12) : 212 requêtes envoyées dans une zone interdite par robots.txt, plus 589
  requêtes redemandées en double. Cause établie, collecteur corrigé, test qui rougit sur l'ancienne version.

## 1. Méthode et rejeu

| Étape | Script (`scripts/universites/`) | Sortie (`docs/universites/dauphine/`) |
|---|---|---|
| Collecte polie | `dauphine_collecter.py` (s'appuie sur `collecte.py`) | `collecte.json` |
| Audit du cache contre robots.txt | `audit_robots.py` | `incident_robots_2026-10-22.json` |
| Inventaire champ par champ | `dauphine_inventorier.py` (s'appuie sur `page_html.py`) | `inventaire_pages.json` |
| Rattachement et comparaison | `dauphine_rattacher.py --base ... --raw ...` | `rattachement.json` |
| Graphe des métiers | `dauphine_metiers.py --base ...` | `graphe_metiers.json` |
| Question type (L1 MIDO) | `dauphine_question_type.py --base ...` | `question_type_l1_mido.json` |
| Inventaire unique pour la page de lecture | `dauphine_inventaire.py` | `inventaire_dauphine.json` |

Rejeu complet, dans le worktree, sans aucune requête vers le site tant que le cache est là :

```bash
P=~/projets/OrientIA/.venv/bin/python
BASE=~/projets/OrientIA-wt-v2m/data/processed/base_etape_c.sqlite   # sha256 8f1827b322de (v2l servie)
RAW=~/projets/OrientIA/data/raw
$P scripts/universites/dauphine_collecter.py --a-blanc   # liste ce qui serait demandé (0 le 22/10)
$P scripts/universites/dauphine_collecter.py --hors-ligne
$P scripts/universites/dauphine_inventorier.py
$P scripts/universites/dauphine_rattacher.py --base $BASE --raw $RAW
$P scripts/universites/dauphine_metiers.py --base $BASE
$P scripts/universites/dauphine_question_type.py --base $BASE
$P scripts/universites/dauphine_inventaire.py
$P -m pytest tests/universites -q                        # 24 tests hors ligne
```

**Références exactes** (`rattachement.json`, bloc `reference`) :
- base C : `8f1827b322de3114...`, ouverte en `mode=ro` ;
- Parcoursup 2025 : `5bb0e6604c7d...`, 8 lignes Dauphine sous les UAI 0750736T, 1340045W (Madrid) et 1320021F
  (Londres) ;
- MonMaster 2025 : `1c82acd573e8...`, 19 lignes dont `lieux` cite Dauphine (18 sous l'UAI de PSL 0756036D, 1 sous
  l'UAI de l'EHESS 0753742K) ;
- InserSup : `insersup_diplomes_ensemble_2023_2024.csv`, 26 libellés de diplôme sous 0750736T (59 lignes au total).

**Ce que le code garantit pendant la collecte** (`collecte.py`, état après l'incident) :
- robots.txt est appliqué selon la RFC 9309 (jokers `*` et `$`, la règle la plus longue l'emporte) ;
- au plus 1 requête par seconde ;
- user-agent `OrientAI-cartographie/0.2 (+https://clairiere.eu)`, sans identité personnelle ;
- l'URL est normalisée (https, sans « / » final ni fragment) avant la consultation du cache ;
- un budget de requêtes par passe : 1,2 fois les URL du sitemap dans le périmètre ;
- le cache est hors git : `~/.cache/orientia-universites/dauphine/`, avec `index.jsonl` (URL, URL finale, statut,
  date UTC, sha256).

Chaque garde est rejouée sous son levier `ORIENTIA_SABOTAGE_COLLECTE=robots|cadence|normalisation|budget`, et le test
exige qu'elle rougisse (règle 9).

**Parseur** : `html.parser` de la bibliothèque standard. Le venv n'a ni bs4 ni lxml (mesuré), et ajouter une dépendance
est une décision de stack. Seul le contenu de `<main>` est lu.

## 2. Carte du site

- **Technologie : TYPO3.** robots.txt interdit `/typo3/`, le sitemap porte un namespace typo3 et les URL ont des
  paramètres `tx_solr`. Ce n'est pas Drupal.
- **Sitemap exhaustif** : 22 sous-sitemaps, 5 211 URL, dont 1 252 sous `/formations`. Les pages de liste n'ont donc pas
  besoin d'être parcourues avec leur pagination.
- **Périmètre retenu** : `/formations/` sans `/formations/doctorat/` (349 pages de thèses), soit 903 URL du sitemap.
  S'y ajoutent les pages trouvées par lien.

**Collecte close** (`collecte.json`) :
- 983 pages lues : 967 en 200, 16 en 404 (URL périmées du sitemap, par exemple `/formations/master/management-global`) ;
- 80 pages lues hors du sitemap, trouvées par lien ;
- 3 435 liens interdits par robots.txt (`/formations/detail-de-lue/*`) écartés sans être demandés.

**Types de pages** (`inventaire_pages.json`) :

| Type | Nombre | Repère |
|---|---|---|
| Fiche de licence | 32 | bloc `ul.caracteristiques` (h5/dd) |
| Fiche de master | 128 | idem ; 6 servies en anglais (redirection vers `/en/training/`, libellés anglais) |
| Magistère, certificat | 2 + 1 | |
| Page de mention (licence, master) | 6 + 20 | a des fiches enfants et pas de bloc h5 propre |
| Onglets | programme, admissions, carrieres, vie-du-master, poursuite-etudes, mobilite-internationale | rattachés à leur fiche par l'URL |
| Fiche métier | 63 | `/formations/metiers/<slug>`, 8 domaines |
| Alias | 53 | URL qui redirige vers une autre page française (souvent la mention) ; ce n'est pas une formation de plus |
| Autres | 174 | procédures, pages de domaine, scolarité, frais |

## 3. Inventaire champ par champ

Taux de présence mesurés sur les fiches (`taux_de_presence`) :

| Champ | Licences (32) | Masters (128) | Où il se lit |
|---|---|---|---|
| Régime d'études (FI, FA, FC, Executive) | 100 % | 99 % | bloc de caractéristiques |
| Crédits ECTS, année universitaire, langue, stage | 100 % | 99 % | idem |
| Type de diplôme | 100 % | 100 % | idem (« diplôme de grand établissement conférant le grade de... », « Diplôme national de Master ») |
| Capacité d'accueil | 75 % | 94 % | idem |
| Objectifs (texte) | 100 % | 100 % | section « objectifs » |
| Programme : intitulés des UE | 94 % | 93 % | onglet programme ; le détail des UE est interdit par robots.txt |
| Modalités pédagogiques | 94 % | 90 % | onglet programme ; volume horaire chiffré dans 3 % et 43 % des fiches |
| Prérequis (« Qui peut postuler ? ») | 100 % | 92 % | onglet admissions |
| Procédure de sélection | 81 % | 88 % | onglet admissions |
| Calendrier (dates) | 75 % | 78 % | onglet admissions |
| Plateforme (Parcoursup, MyCandidature, MonMaster...) | 75 % | 80 % | onglet admissions |
| Frais | 100 % | 95 % | **renvoi seulement** : 148 des 154 sections renvoient à `/formations/scolarite/droits-et-tarifs`, 0 montant sur une fiche |
| Alternance | 13 % | 44 % | régime « Alternance » ou onglet programme-alternance |
| Débouchés et métiers (liste) | n.a. | 50 % | onglet carrières, texte libre, « selon l'université » |
| Chiffres d'insertion | n.a. | 44 % | onglet carrières ; enquête CGE sur 56 fiches sur 56 ; « selon l'université » |
| RNCP | (sur les mentions, 100 %) | 44 % | lien France Compétences |
| Liens vers les fiches métier | n.a. | 27 % | onglet carrières |
| Poursuite d'études (liens internes) | 97 % | 25 % | onglet poursuite d'études |
| Lieu | non structuré | non structuré | campus dans l'intitulé dans 2 + 2 fiches (Madrid, Tunis) ; les villes citées dans le texte (31 % et 15 %) sont bruitées par la mobilité internationale |

Ce que le site **ne donne pas** sous forme exploitable :
- le contenu des cours au-delà des intitulés (le détail des UE est interdit par robots.txt, et les descriptifs PDF sont
  hors périmètre) ;
- les montants des frais par formation : une seule page générique, avec des « droits modulés » selon les revenus et des
  tarifs par groupe de programmes (par exemple L1 Madrid 9 787 €). L'extraction est possible en lisant ce tableau, mais
  il faudrait encore relier chaque formation à son groupe : non fait ;
- un lieu structuré.

## 4. Rattachement à la base C

### 4.1 Voies et statuts

Clés communes avec le contrat éco-gestion de Claudette 2 (section 5) : `psup:<cod_aff_form>`, `mm:<ifc>` (UAI de PSL),
UAI InserSup 0750736T.

| Voie | Ce qu'elle rattache | Mesure |
|---|---|---|
| RNCP (onglet carrières, mention) | un **diplôme national** de la base, jamais une formation | 30 RNCP distincts sur le site, 3 dans la base (39278 Informatique, 39416 Mathématiques et applications, 39490 MIAGE), tous sur des nœuds `dn:master:*` ; 16 fiches y gagnent leur diplôme national |
| Parcoursup | une fiche L1 par vœu | les `g_ta_cod` sont posés sur les pages de liste et de mention, groupés par campus, jamais sur la fiche. Table `CORRESPONDANCE_PSUP` écrite à la main et relue (libellé Parcoursup contre titre de la fiche) : 7 vœux sur 8 ont une fiche, et le vœu Londres (25819) n'en a aucune dans `/formations` |
| MonMaster | une fiche M1 par intitulé normalisé, parmi les 19 lignes dont `lieux` cite Dauphine | 19 lignes sur 19 appariées, **toutes relues à la main** (`RELUS`) ; voir 4.2 |

Statuts des 163 formations (`rattachement.json`) :

| Rubrique | Présente | Absente, domaine hors base | Absente, autre raison |
|---|---|---|---|
| Licences (32) | 3 | 3 | 26 |
| Masters (128) | 5 | 10 | 113 |
| Magistères, certificat (3) | 0 | 0 | 3 |
| **Total (163)** | **8** | **13** | **142** |

**Règle de statut.** « Domaine hors base » veut dire que la formation a une ligne nationale (Parcoursup ou MonMaster)
dans une discipline hors base. Sans ligne nationale, le statut est « autre raison », avec sa raison : si le domaine
entrait dans la base, la formation resterait absente faute de clé.

Raisons des 142 « autre raison » :
- 90 M2 : MonMaster recrute en M1, et la candidature en M2 passe par MyCandidature ;
- 26 L2 ou L3 : Parcoursup ne recrute qu'en L1 ;
- 23 sans ligne MonMaster appariée, dont la plupart sont des diplômes de grand établissement ;
- 3 diplômes d'établissement (magistères, certificat).

Sur ces 142, le domaine estimé d'après les mots de l'intitulé (un jugement, pas une source) donne 112 hors base, 27 dans
un domaine de la base et 3 indéterminés. **27 formations sont donc dans un domaine de la base mais restent absentes**,
faute d'entrée nationale à leur année : M2 d'informatique, de maths et de MIAGE, L2 et L3 MIDO.

### 4.2 Appariement par intitulé : seuil et relecture

- **Score** : le plus haut entre le recouvrement des mots (Jaccard) et la part des mots du site présents dans le libellé
  national, pluriels retirés.
- **Deux faux négatifs corrigés** : « MIAGE - 1re année » (Jaccard 0,17) et « Economies et sociétés ».
- **Seuil à 0,6.** Les 5 appariements à 0,5 étaient tous faux, par exemple Gestion de patrimoine vers MIAGE. Tous ceux à
  0,67 et plus, relus un par un, sont justes.
- **Limite** : le seuil est calibré sur les données qu'il classe. Il faut le revalider sur une autre université.
- **Cas notés à la relecture :**
  - les 4 majeures du M1 Mathématiques appliquées se rattachent au même parcours MonMaster ;
  - « Politiques publiques (M1) » est ambigu entre 4 ifc de même libellé ;
  - deux pages du site portent la même formation (Droit des affaires et fiscalité ; Management de l'innovation) ;
  - le parcours « Economie et sociétés » est porté par l'EHESS et enseigné à Dauphine.

### 4.3 Formations absentes et leurs clés (pour le contrat éco-gestion)

Liste complète dans `rattachement.json`, clé `absentes_avec_cles`. Chaque entrée donne son URL, son année, son statut, sa
raison, ses clés, et l'état de relecture de son appariement.

| Catégorie | Nombre | Exemples |
|---|---|---|
| Clé de fiche (`psup:` ou `mm:` sous 0756036D) | 13 | psup:25813, 25818, 25820 (Sciences des organisations) ; mm:1900171MXSQE (CCA) ; mm:2500014RSNMP (Droit public) |
| Clé de diplôme seulement (ligne InserSup 0750736T de la mention) | 117 | « DIPLOME DE PARIS-DAUPHINE, MENTION FINANCE » pour les M1 et M2 Finance ; « ..., MENTION MANAGEMENT ET ORGANISATIONS » |
| **Aucune clé nationale** | **25** | 2 magistères, 1 certificat, 7 L2 ou L3 (Sciences des organisations, double licence IA, Talents, franco-allemand), 13 M2 de droit et de MIAGE, Research in Management (M1, M2) |

- **Appariement InserSup** : même ensemble de mots normalisés entre la mention InserSup (alternatives séparées par « / »)
  et la mention du site (titre de la mention parente ou segment d'URL), avec le niveau filtré (« premier cycle » pour les
  licences). Les 26 libellés InserSup de Dauphine sont tous utilisés, et chaque appariement a été relu contre la mention.
- **Remarque pour la décision de Matteo** : un M2 sans clé appartient presque toujours à une mention dont le M1 a une clé
  (par exemple les M2 MIAGE et le M1 MIAGE `mm:2500012P38ZU`). Le choix n'est donc pas binaire : la fiche du M2 pourrait
  naître du site **et** se rattacher par la clé de son M1.

## 5. Comparaison avec la base (8 formations présentes)

Côte à côte, champ par champ : `rattachement.json`, clé `comparaisons`.

| Formation | Base | Capacité : site / base | Métiers : site / base | Poursuites : site / base | UE sur le site |
|---|---|---|---|---|---|
| L1 MIDO | psup:25821 | 160 / 160 (2026) | 0 / 0 | 2 / 0 | 25 |
| L1 Talents | psup:25822 | 30 / 5 | 0 / 0 | 1 / 0 | 26 |
| Double licence IA et organisations | psup:35697 | 40 / 35 | 0 / 0 | 2 / 0 | 24 |
| M1 Informatique IDD | mm:2500011NR64D | 50 / 45 | 0 / 31 | 3 / 0 | 18 |
| M1 Maths appliquées, majeure Actuariat et statistiques | mm:1900199SKANG | 75 / 105 | 0 / 14 | 0 / 1 | n.a. |
| M1 Maths appliquées, majeure Maths approfondies | mm:1900199SKANG | 40 / 105 | 0 / 14 | 2 / 1 | 13 |
| M1 Maths appliquées, majeure Statistiques | mm:1900199SKANG | 40 / 105 | 0 / 14 | 0 / 1 | 23 |
| M1 MIAGE | mm:2500012P38ZU et PIR1C | 80 / 48 + 24 | 0 / 12 | 3 / 0 | 24 |

Lecture des écarts :
- **Capacité** : elle n'a pas le même sens des deux côtés.
  - La fiche Talents du site couvre deux vœux (Sciences des organisations : 30 places, MIDO : 5), alors que la base n'a
    que le vœu MIDO.
  - Les majeures de maths totalisent 155 places sur le site, contre 105 pour le parcours MonMaster.
  - MIAGE : 80 sur le site contre 72 dans MonMaster (initiale et alternance). C'est un écart réel, qui reste inexpliqué.
  - Les deux valeurs restent côte à côte, aucune n'en remplace une autre.
- **Métiers** : la base relie les métiers au diplôme national (Onisep), le site dans l'onglet carrières des M2. Sur les M1
  présents, le site n'en cite aucun.
- **Insertion** :
  - la base porte le chiffre **national** de la mention (InserSup 2024, par exemple 64,3 % d'emploi salarié en France
    pour le master Informatique) ;
  - le site publie, pour 56 masters, l'enquête de l'université avec la CGE (taux d'insertion, salaire médian) ;
  - ce sont deux grandeurs différentes, gardées dans deux colonnes distinctes ;
  - aucun des masters présents n'a de chiffre d'insertion sur le site : les chiffres CGE sont tous sur des masters
    d'éco, de gestion et de droit.
- **Ce qui est neuf, avec la page et la date à chaque fois** : poursuites internes, intitulés des UE, prérequis,
  calendrier, plateforme, régime (alternance) et RNCP.

## 6. Question type : « que faire après la L1 MIDO ? »

`question_type_l1_mido.json`. Aucun modèle : uniquement les champs qu'on peut atteindre.

| | Base seule (psup:25821) | Base et site |
|---|---|---|
| Poursuites | **0** : aucun lien `releve_de` vers un diplôme national (« formation valant grade de licence », type autre) | L1, puis 2 L2 (Maths-Info, Maths appliquées), puis 3 L3 (IM2D, MIAGE, Maths appliquées), puis 3 M1 (IDD, Maths et applications, MIAGE), puis 14 M2 ou majeures : **22 formations** en 4 sauts |
| Métiers | **0** | **21** cités « selon l'université » (data scientist, actuaire, analyste quantitatif, consultant BI...) |
| Admission de la L1 | 36 champs (places, taux d'accès, profil des admis 2023-2025) | les mêmes, plus les prérequis et les intitulés des 25 UE |
| Masters atteints | 0 | 17 pages (16 fiches et la mention Maths et applications) : 16 avec capacité, 14 avec prérequis, 0 avec un chiffre d'insertion |

## 7. Graphe des métiers

`graphe_metiers.json`.
- 63 fiches métier, 143 liens métier vers formation, 0 lien vers une page non collectée et 0 fiche sans lien.
- Les liens pointent surtout vers des **pages de mention** (65) et des formations absentes de la base (65). 12 visent
  des pages de domaine, qui ne sont pas des fiches. Seul 1 lien vise une formation présente.
- **Correspondance avec les 132 métiers Onisep de la base** (nom normalisé, comparé à la liste des noms de la fiche
  Onisep) :
  - pour les fiches métier : 5 exactes (data scientist, data analyst, chef de projet informatique, product owner,
    analyste quantitatif vers « ingénieur financier »), 2 supposées à relire, 56 absentes ;
  - pour les 375 métiers en texte libre des onglets carrières : 12 exacts, 10 supposés, 353 absents.

**Au niveau des trois mentions présentes dans la base** (dédoublonné, `par_mention_presente`) :

| Mention | Métiers cités par le site | Reconnus dans la base | Déjà reliés à ce diplôme dans la base | Métiers du diplôme dans la base |
|---|---|---|---|---|
| Informatique | 10 | 4 | 3 | 31 |
| MIAGE | 13 | 5 | 2 | 12 |
| Mathématiques et applications | 15 | 4 | 4 | 14 |

Lecture :
- Les métiers du site, centrés sur la finance, le conseil et la data, ne sont pour la plupart **pas des métiers Onisep**.
  Les intégrer voudrait dire créer des nœuds métier « selon l'université », ou relire une correspondance à la main.
- Quand un métier est reconnu, il est le plus souvent déjà relié au bon diplôme : le site confirme plus qu'il ne
  contredit.

## 8. Provenance : ce que garde chaque donnée

- **Traçabilité de chaque champ.** Chaque champ de `inventaire_pages.json` porte `url`, la page exacte qui le montre,
  onglet compris. Il porte aussi `consulte_le`, la date UTC de la requête. Chaque fiche porte en plus le `sha256` de sa
  page et l'URL réellement servie, utile pour les redirections vers l'anglais.
- **Chiffres de l'université.** Les indicateurs d'insertion et les salaires des fiches métier portent
  `portee: "selon l'université"`. Ils ne partagent jamais un champ avec un chiffre national.
- **Source de l'enquête.** L'origine est écrite sur la page : « Enquête menée en collaboration avec la Conférence des
  Grandes Ecoles » (56 fiches sur 56). La population, le millésime et la méthode ne figurent pas sur la fiche, ils sont
  sur `/formations/insertion-professionnelle`. À afficher tels quels, avec le lien.
- **Précédent dans la base.** 9 sources de niveau `etablissement` (capacités MMOP, `src/collect/sante_universites.py`),
  avec une licence `ouverte_info_publique` au statut **SUPPOSÉ** (« information publique d'une administration (CRPA), à
  confirmer juridiquement », décision Jarvis du 02/10, D3). Dauphine relèverait du même statut, que personne n'a tranché
  juridiquement.
- **Écart avec le schéma actuel** (mesuré sur 8f1827b322de).
  - La table `valeur` porte un `source_id`, et l'URL vit dans `source`, à raison d'une ligne par document.
  - Garder l'URL exacte de chaque page demande donc soit une source par page (environ 1 000 lignes pour Dauphine), soit
    une colonne d'URL par valeur.
  - C'est un choix de schéma à faire avant toute intégration. Rien n'est écrit en code ici.

## 9. Fraîcheur : coût d'une relecture à chaque rentrée

- **Volume.** Une passe complète représente environ 1 000 requêtes : 983 pages, plus le sitemap et robots.txt.
- **Durée.** Le plancher est d'environ 17 min à 1 requête par seconde. Mesure du 22/10 : la passe principale a fait
  environ 1 000 requêtes de 12:31 à 12:58 UTC, en comptant les 212 de l'incident. Aucun modèle n'intervient, et les
  scripts aval tournent en quelques secondes.
- **Le sitemap ne permet pas de relecture incrémentale.** 863 des 903 URL du périmètre ont un `lastmod` en octobre 2026 :
  le sitemap semble régénéré en bloc, ce qui reste supposé. Pour repérer ce qui a changé, il faut tout relire et
  comparer les `sha256` page par page.
- **Signes d'usure à suivre à chaque passe** :
  - 16 URL du sitemap rendent 404 ;
  - 53 alias ;
  - 6 fiches basculées en anglais.

## 10. Réplicabilité

**Générique, réutilisable tel quel** :
- `collecte.py` : robots.txt selon la RFC 9309, cadence, normalisation, budget, cache et index de provenance ;
- `page_html.py` : lecture de `<main>`, découpage par titres h2 ;
- le parcours par le sitemap ;
- les voies de rattachement nationales : Parcoursup par UAI, MonMaster par `lieux` puis intitulé, InserSup par mention ;
- le modèle de provenance ;
- l'audit robots et l'essai à blanc.

**Propre à Dauphine** :
- le bloc `ul.caracteristiques` (h5/dd) de son thème TYPO3 ;
- les noms d'onglets ;
- les codes Parcoursup posés par vœu sur les pages de liste, d'où la table manuelle `CORRESPONDANCE_PSUP` ;
- le statut de grand établissement : diplômes d'établissement hors MonMaster, candidature MyCandidature ;
- l'enquête CGE ;
- les redirections vers `/en/` ;
- le vocabulaire des titres de section ;
- les mots du domaine estimé ;
- le seuil d'appariement de 0,6.

**Estimation pour une autre université (supposé, aucune n'a été mesurée)** :
- 0,5 à 1 jour pour adapter l'inventaire (sélecteurs, titres, onglets) ;
- une collecte proportionnelle au nombre de pages : une grande université à 3 000 à 10 000 pages de formation prendrait
  1 à 3 h à 1 requête par seconde.
- Une université dont les masters passent par MonMaster devrait se rattacher bien mieux que Dauphine, dont l'essentiel de
  l'offre de master est un diplôme de grand établissement. Il faut aussi revalider le seuil d'intitulé et la table des
  vœux Parcoursup.

## 11. Limites

- **Champs textuels.** Prérequis, objectifs et modalités sont gardés bruts (tronqués à 3 000 ou 4 000 caractères), avec
  leur provenance. Aucune lecture fine n'en a été faite.
- **Domaine estimé.** C'est un jugement par mots-clés : il sert seulement à expliquer une absence.
- **Lieu.** Paris est implicite. Seuls Madrid et Tunis apparaissent dans des intitulés, et le campus de Londres n'a pas de
  fiche dans `/formations`.
- **Comparaison.** Elle porte sur 8 formations : c'est un échantillon mince pour juger les écarts de capacité.

## 12. Incident de collecte

| | Écart 1 : robots.txt enfreint | Écart 2 : doublons http |
|---|---|---|
| Heures (UTC) | 12:50:27 à 12:54:05 | 12:57:15 à 13:08:22 |
| Requêtes | 212, toutes sur `Disallow: /formations/detail-de-lue/*` (audit complet de l'index : aucune autre règle touchée) | 589, toutes des pages déjà en cache sous leur adresse https, autorisées par robots.txt |
| Cause | `urllib.robotparser` lit le `*` comme un caractère littéral : `can_fetch` rend True sur `/formations/detail-de-lue/ue/X`. Mon premier test écrivait la règle sans joker et restait vert : le test inventait sa donnée | des liens absolus en `http://` dans les pages ; la normalisation gardait le schéma tel quel, et l'essai à blanc ne voit que les liens déjà en cache |
| Arrêt | processus arrêté par son PID à 12:54:06, sur relecture de l'index | processus arrêté par son PID à 13:08 |
| Correction | analyseur RFC 9309 (classe `Robots`) ; 212 pages retirées du cache, jamais lues par l'inventaire ; trace sans contenu dans `incident_robots_2026-10-22.json` | schéma forcé en https et URL normalisée dans `lire()` avant le cache ; 589 doublons retirés |
| Témoin | test sur la copie octet pour octet du robots.txt servi (sha256 identique à la lecture en direct de `audit_robots.py`) : 6 URL interdites de 6 familles refusées, 4 autorisées par une règle Allow plus longue acceptées, et `urllib.robotparser` laisse passer au moins 3 des 6 sur le même fichier | `test_doublon_http_jamais_redemande` (http, « / » final, casse de l'hôte, fragment) et son levier `normalisation` |

**Garde-fous ajoutés au moment de la requête** (demande de Jarvis) :
- la normalisation avant le cache ;
- un budget par passe (`BudgetDepasse`).

Les deux ont leur test et leur levier. Avant toute relance, un essai à blanc (`--a-blanc`) liste les URL qui seraient
demandées : il en donnait 29 puis 0, avec 0 interdite, vérifié aussi par un contrôle indépendant sur les 21 préfixes
Disallow.

**Total envoyé à dauphine.psl.eu le 22/10 : 1 814 requêtes** (à 2 près : une requête en vol au moment de chaque arrêt a
pu ne pas être journalisée).
- 1 011 sont encore dans l'index (pages gardées et relectures de robots.txt) ;
- 212 vers la zone interdite ;
- 589 doublons http ;
- 2 curl de la sonde initiale (robots.txt et index du sitemap).

Toutes sont parties à 1 requête par seconde au plus, avec un user-agent identifié : la 0.1, qui portait une adresse
électronique, jusqu'au premier arrêt (12:54:06 UTC), puis la 0.2, sans adresse, pour la reprise et les relectures de
robots.txt.
