# Métiers, phase mesure : ce que la base et nos caches portent déjà pour le fil des maths

Ordre 2026-10-05-1230 (décision de Matteo 11529, 11531, go 11533), écrit par Claudette le 05/10/2026. Lecture seule,
0 appel modèle, 0 réseau, aucun fichier sous `src/`. Les sources externes (ROME, Onisep métiers, RNCP) sont instruites
par Jarvis en parallèle : ce document ne dit que ce qui est **déjà sur le disque**.

**Chaque chiffre vient de `docs/metiers/mesures/fil_maths.py`** (rejouable : `ORIENTIA_DONNEES=~/projets/OrientIA
.venv/bin/python docs/metiers/mesures/fil_maths.py`, 15 s), qui écrit `docs/metiers/mesures/fil_maths.json`. Le
document cite la clé entre crochets, par exemple [M1.par_type_role]. Le script s'arrête si la base lue n'est pas
celle de la prod : sha256 `a49826ee3c9f`, égal au `base_sha_fichier` de `/health` lu le 05/10 [M0].

Le fil des maths, ici, c'est toute formation rangée en `maths` dans `rangement_lu` : **714 formations**, 554 en
principal et 160 en secondaire seulement (26 portent les deux rôles, comptées en principal) [M1.par_role]. Le
périmètre F1 (165 licences, 180 masters, clé `fil_maths` de la table `meta`) y est inclus en entier
[M1.perimetre_f1].

## 1. En une page

1. **La base ne porte aucun métier** : 0 identifiant ROME ou RNCP, 0 lien vers un métier [M1.rome_ou_rncp_dans_la_base],
   ce que Jarvis a mesuré de son côté.
2. **La meilleure porte déjà ouverte est la mention nationale.** Les 165 licences et les 180 masters du périmètre
   portent leur mention officielle (`releve_de` vers un diplôme national, 100 %) [M1.par_type_role]. Jointe par son
   libellé exact à la formation Idéo « licence mention X » ou « master mention X » du brut Idéo-Actions, elle donne,
   **sans téléchargement** :
   - des métiers Onisep (`formations_min_requise` des fiches métiers en cache) pour **157 masters sur 180** et **159
     licences sur 165** ;
   - un code RNCP (fiche nationale de la mention) pour 157 masters et 161 licences [M6.par_la_mention].
   Grain : la **mention**, pas la formation. Les 95 masters « Mathématiques et applications » du fil recevraient les
   mêmes 13 métiers [M6.exemples_mention].
3. **Ce qui manque à cette porte est nommé** : 23 masters (16 MIASHS, 7 « science des données ») et 4 licences
   [M6.mentions_sans_FOR]. Pour MIASHS, la cause est vue : notre mention finit par le sigle « (MIASHS) » alors que le
   libellé Idéo n'en a pas (FOR.10455, « master mention mathématiques et informatique appliquées aux sciences
   humaines et sociales », présent dans le brut). C'est un écart de normalisation, pas une absence ; non corrigé ici.
4. **La porte formation par formation est cassée pour les licences de maths** : 135 pages Parcoursup du fil pointent
   vers l'identifiant Onisep FOR.5012, absent du brut Idéo-Actions, qui range ces licences sous FOR.11137
   [M6.FOR_de_page_absentes_d_ideo_actions]. Ce que vaut FOR.5012 (ancien identifiant, redirection) n'est pas établi :
   cela demande une lecture externe, donc chez Jarvis.
5. **Les textes des établissements** : 459 formations du fil ont un texte « Débouchés professionnels ». Selon une
   relecture humaine de 30 textes tirés au hasard, **12 nomment au moins un métier précis** (40 %), les autres des
   familles (« métiers de l'ingénierie »), des secteurs, des concours ou un lien. Forme : surtout des paragraphes
   libres (342), des listes à puces (114) [M4].
6. **MonMaster n'a aucune rubrique débouchés** dans ce que nous avons : ni dans le cache de l'API de liste, ni dans
   l'open data (0 clé) [M3.monmaster].
7. **InserSup, pour les masters** : taux d'emploi (salarié en France, stable, non salarié) jusqu'à 30 mois pour 144
   masters sur 180. Mais **aucun salaire chiffré** (« nd » pour les 172 masters rattachés), et **aucune colonne de type
   d'emploi, de niveau cadre, de secteur ou de métier** dans le brut (101 colonnes) [M5].

## 2. Inventaire du fil et identifiants (livrable 1)

Couverture de chaque identifiant joignable, par type et rôle [M1.par_type_role]. « via DE » = porté par le diplôme
d'établissement relié (`releve_de`, exact_code ou valide) ; « via DN » = par le diplôme national ; « action Onisep » =
identifiant `onisep_action=AF.n` porté par les valeurs de coût de la base.

| Type, rôle | Formations | cod_aff_form | ifc | mention normée (via DN) | sise_diplome (via DE) | libellé officiel (via DE) | paysage | action Onisep |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| master, principal | 180 | - | 180 | 180 | 172 | 172 | 180 | 0 |
| licence, principal | 165 | 165 | - | 165 | 2 | 2 | 150 | 3 |
| CPGE, principal | 165 | 165 | - | 0 | 0 | 0 | 41 | 20 |
| LAS, secondaire | 58 | 58 | - | 0 | 0 | 0 | 50 | 0 |
| master, secondaire | 42 | - | 42 | 0 | 0 | 0 | 0 | 0 |
| PASS, secondaire | 23 | 23 | - | 0 | 0 | 0 | 20 | 0 |
| licence, secondaire | 21 | 21 | - | 0 | 5 | 5 | 20 | 1 |
| BUT, principal | 15 | 15 | - | 0 | 0 | 0 | 15 | 0 |
| autre, principal et secondaire | 21 | 21 | - | 0 | 0 | 0 | 17 | 0 |
| CUPGE, principal | 11 | 11 | - | 0 | 0 | 0 | 8 | 0 |
| école d'ingénieurs, principal et secondaire | 11 | 11 | - | 0 | 0 | 0 | 10 | 2 |
| titre pro, secondaire | 2 | 2 | - | 0 | 0 | 0 | 0 | 0 |

`uai` et `cle_fine` (notre clé interne) couvrent presque tout et ne sont pas repris. **`mefstat11` : 0 sur le fil**
(il n'est porté que par les BTS d'InserJeunes). Les identifiants Onisep n'existent dans la base que par l'action de
coût : 26 formations du fil sur 714 [M2.fil_par_type].

## 3. Onisep Idéo-Actions (livrable 2)

Brut en cache : `data/raw/onisep/ideo_actions_es.csv`, 28 588 lignes, 32 colonnes [M2.colonnes]. La base n'en lit
que le coût (`src/collect/couts.py`).

- **Formation Idéo** : oui, `FOR URL et ID Onisep` (identifiant `FOR.n`, 3 972 formations distinctes)
  [M2.actions_FOR_distinctes].
- **Code RNCP** : oui, indirectement, par `FOR URL référentiel`, qui est une URL France compétences
  (`.../rncp/<n>/`) pour 12 642 lignes ; ailleurs un PDF de référentiel (6 169 sur enqdip, 2 944 sur le site du
  ministère...), ou vide (3 572) [M2.FOR_URL_referentiel]. Pas de code CertifInfo.
- **Métiers** : **aucune colonne**. Les seules colonnes qui en approchent sont `FOR nature du certificat` et
  `FOR URL référentiel` [M2.colonnes_qui_parlent_de_metier_rncp_ou_referentiel].
- Sur le fil, l'action Onisep rattachée par la base (règle `onisep_uai_intitule`) mène à une FOR pour 26
  formations, dont 4 avec un code RNCP [M2.fil_par_type].

## 4. Fiches publiques MonMaster et Parcoursup en cache (livrable 3)

**MonMaster** [M3.monmaster]. Le cache `data/raw/pages_publiques/mm/` (178 réponses de l'API de **liste**, 71 clés)
et l'open data `monmaster_2025.json` (144 clés) n'ont **aucune clé** de débouchés, métier, RNCP ou insertion. Le
cache retrouve 154 masters du périmètre sur 180. Seuls des textes libres (`commentaire`, `motifsLibres`) existent :
109 sur le fil, dont 5 parlent de débouchés, par exemple « les débouchés sont en R&D (ingénieur, doctorat industriel
ou universitaire) » (mm:1703416PD4KR). La fiche détaillée MonMaster n'est pas en cache.

**Parcoursup** [M3.parcoursup.par_type]. La rubrique « Débouchés professionnels » existe sur 459 des 492 pages du fil
qui en ont une (CPGE 165 sur 165, licences en principal 151 sur 165, LAS 45 sur 58, BUT 15 sur 15). **Aucune ne porte
de code RNCP** en champ ; 7 pages citent RNCP ou France compétences dans leur texte (écoles, « autre », titre pro).
Le lien « Onisep » de la page est de trois sortes :

| Type | Lien vers une formation Idéo (FOR.n) | Vers un article Onisep | Vers une recherche Onisep | Absent |
|---|---:|---:|---:|---:|
| licence, principal | 151 | 0 | 0 | 14 |
| CPGE | 0 | 165 | 0 | 0 |
| LAS | 45 | 0 | 0 | 13 |
| PASS | 22 | 0 | 0 | 1 |
| BUT | 0 | 0 | 15 | 0 |

Cinq extraits bruts de la rubrique [M3.parcoursup.exemples_bruts] :

1. psup:10021 (CPGE) : `<p>De nombreux débouchés offerts : carrières d'ingénieur, recherche, enseignement secondaire et supérieur…</p>`
2. psup:10137 (BUT) : `<p>Nos diplômés occupent des postes tels que :</p><ul><li>Chargé d'études statistiques, développeur statistique, statisticien (Data Analyst, Data scientist),</li><li>Chargé d'études marketing</li>...`
3. psup:10204 (licence) : `<p>Tous les métiers de niveau BAC + 3 en relation avec les mathématiques et les divers concours de la fonction publique.</p><h2>Secteurs d'activités (visés par la formation)</h2>...`
4. psup:10025 (CPGE) : `<p>Quelques exemples de fonctions:</p><ul><li>Ingénieur conseil</li><li>Ingénieur recherche</li>...`
5. psup:10043 (CPGE) : `<p>Cette formation débouche essentiellement, par le biais des concours, à des études préparant aux métiers de l'ingénierie, de la recherche et de l'enseignement.</p>`

## 5. Textes « Poursuite d'études » et « Débouchés professionnels » (livrable 4)

Instrument, en deux temps [M4] :

- **Repérage automatique** : un libellé du répertoire des métiers Onisep du dépôt (1 950 libellés tirés par script de
  `onisep_metiers.json` et `ideo_fiches_metiers.json`), en mots entiers. Témoins dans le même passage : il voit
  « actuaire, statisticien, professeur des écoles », et ne voit rien dans trois phrases réelles du fil qui nomment
  des familles [M4.temoins].
- **Relecture humaine** d'un tirage fixe de 30 textes (`echantillon_m4.py`, graine 20261005, verdicts dans
  `relecture_m4.csv`, relus par Claudette). Règle : « nomme au moins un intitulé de métier précis », pas une famille
  (« métiers de l'ingénierie »), un secteur, ou « ingénieur » seul.

| Sur les 30 textes relus | Nombre |
|---|---:|
| Nomment un métier précis (relecture) | 12 |
| Repérés par l'instrument | 4 |
| Faux positifs de l'instrument | 0 |
| Faux négatifs (data scientist, ingénieur d'affaires, animateur scientifique, ingénieur de recherche...) | 8 |
| Cas limites (comptés tels que lus, notés `limite`) | 3 |

[M4.calibrage_relecture]. L'instrument est donc un **plancher** : 106 textes sur 459 au moins nomment un métier du
répertoire, et la relecture situe la part réelle autour de 40 % (12 sur 30, échantillon petit). Par type, au plancher
[M4.par_type] : licences en principal 43 sur 151, CPGE 21 sur 165, BUT 9 sur 15, LAS 10 sur 45.

Forme [M4.forme_debouches] : paragraphes libres 342, listes à puces 114, intertitres 3. Les métiers, quand il y en
a, sont des intitulés libres en français ou en anglais (« Data Analyst »), jamais un code. Les dix extraits de
[M4.exemples_bruts] et les trente de `relecture_m4.csv` sont bruts.

Deux passages de l'instrument ont été jetés avant celui-ci, chacun sur un défaut vu dans sa sortie (commentaires du
script) : « ingénieur / ingénieure chimiste » coupé en deux faisait de chaque « ingénieur » un ingénieur chimiste (189
fiches) ; « navale » et les synonymes Idéo (« analyste » pour psychanalyste) faisaient le même effet. Le témoin négatif
du premier passage ne pouvait pas le voir ; il est désormais fait de phrases réelles du fil.

## 6. InserSup pour les 180 masters du périmètre (livrable 5)

[M5]. Brut : `data/raw/insersup_diplomes_ensemble_2023_2024.csv`, 101 colonnes, une seule déclinaison
(diplômés, genre, nationalité et régime « ensemble »). Rattachement : couple (diplôme SISE, établissement Paysage) du
diplôme d'établissement relié, 172 masters sur 180.

| Indicateur | Dans la base (masters avec valeur) | Dans le brut (masters avec un nombre) |
|---|---:|---:|
| sortants, poursuivants | 172, 137 | 172, 144 |
| taux d'emploi salarié en France | 6, 12, 18 mois : 137 | 6 à 30 mois : 144 à 12 mois, 141 à 30 mois |
| taux d'emploi stable | 12 mois : 137 | 6 à 30 mois : 144 à 12 mois |
| taux d'emploi non salarié | non repris | 144 à 12 mois |
| salaire (Q1, médiane, Q3) | 0 | **0** : « nd » pour les 172 |
| type d'emploi, niveau cadre, secteur, métier, PCS | absent | **absent du brut** (aucune colonne) |

Le niveau cadre, le secteur ou le métier exercé ne viendront donc pas d'InserSup tel que nous l'avons.

## 7. Caches métiers du dépôt, hors base (complément)

Déjà sur le disque, téléchargés le 14/06/2026, jamais lus par le code servi (constat du 02/10,
`docs/debouches/ETAT-BASE-2026-10-02.md`, M9) [M6.caches] :

- `ideo_fiches_metiers.json` : 1 075 fiches métiers Onisep, chacune avec ses `formations_min_requise` (2 476
  formations Idéo citées) et ses codes ROME v3 ;
- `onisep_metiers.json` : 1 518 métiers, codes ROME ;
- `rncp_certifications.json` : 6 590 fiches RNCP actives avec codes ROME et NSF (extrait partiel, pas tout le
  répertoire) ;
- `formations_etape_b2.json` (corpus de l'étape B-2) : champ `debouches` (codes ROME, méthode du v1 non relue) pour
  15 BUT sur 15, 23 PASS sur 23, 2 licences sur 165, 0 CPGE [M6.corpus_b2]. Provenance `rome_4_0` partout, sauf 19
  PASS dont la provenance n'est pas renseignée.

Attention au sens de `formations_min_requise` : c'est la formation **minimale requise** pour exercer le métier, vue du
métier, pas un débouché observé des diplômés. « Médiateur scientifique » y figure pour la licence comme pour le
master de maths.

## 8. Ce que cela dit pour la conception (constats, pas décisions)

- La jointure par **mention nationale** couvre déjà 87 % des masters et 96 % des licences en principal, au grain
  de la mention, par des sources d'État (Onisep, France compétences) en cache. Les CPGE, BUT, LAS et PASS n'ont pas
  de mention ; il leur faut une autre porte (formation Idéo de la page pour LAS et PASS, ROME du corpus B-2 pour BUT
  et PASS, et rien de direct pour les CPGE, qui mènent à des écoles).
- La même structure vaut pour tous les domaines : une formation → une clé nationale (mention, ou FOR Idéo) → des
  métiers (fiche Onisep) et une certification (RNCP) → des codes ROME. Le domaine n'intervient nulle part dans la
  chaîne.
- Fraîcheur à trancher : les caches métiers datent du 14/06, et la fiche RNCP d'une mention a une date de fin
  d'enregistrement (ex. 31/12/2029 pour MIASHS licence) [M6.exemples_rncp].

## 9. Non mesuré, supposé

- Ce que vaut FOR.5012 (135 pages) : non établi, demande une lecture externe.
- L'alias MIASHS : cause vue sur un cas, correctif non joué, gain supposé de 16 masters.
- La relecture porte sur 30 textes, lus par une seule personne : la part de 40 % est une estimation grossière.
- La qualité des métiers rendus par `formations_min_requise` pour une mention donnée n'est pas relue (ex. « architecte
  produit industriel » pour le master de mathématiques, FOR.5119).
- La méthode qui a rattaché les ROME du corpus B-2 (v1, `src/collect/merge.py`) n'est pas relue.
