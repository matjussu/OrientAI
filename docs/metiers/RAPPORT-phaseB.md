# Métiers, phase B : la couche métiers du fil des maths, construite hors prod

Ordre 2026-10-05-1505, go de Matteo 11541 (contrat `docs/metiers/CONTRAT-metiers.md` v0.2). Écrit par Claudette le
05/10/2026. **Rien en prod** : aucune variable Railway, aucun déploiement, aucun merge, aucun appel payant, aucun banc.
**Mise à jour du soir : relectures de Matteo appliquées (11546, puis L5 : 11551), contrat v0.3** (section 0
ci-dessous). Base du banc de A à Z : `b7cb3f4b4053` (empreinte `8351cdae5ba4`, L5 à relire) ; base finale, L5 validée
après le banc : `f1e793290478` (empreinte `62d8d60ddd1f`). Banc : `results/demo/2026-10-05-metiers/RAPPORT.md`. Les sections 3 à 5 décrivent la première construction, toute
`propose` (`7adae9743b62`) ; leurs preuves ont été rejouées sur la base finale (section 0).

## 0. Relecture de Matteo (11546) et reconstruction

Recopie par `docs/metiers/relecture_11546.py` (rejouable ; relu_par Matteo, message 11546) :
- 23 mentions et 2 alias `valide` ;
- R1 : 4 liens retirés, chacun par une décision par lien (`data/reference/metiers/liens_metiers_decides.csv`,
  identifiants lus dans la base par leur libellé exact) : licence Informatique, technicien/ne de maintenance en
  informatique (MET.554) ; licence Physique, électromécanicien/ne (MET.436) ; licence Économie et gestion, assistant/e
  commercial/e (MET.28) ; licence Gestion, conseiller/ère relation client à distance (MET.762) ;
- R2 : compétences ROME gardées en base (36 faits ; 35 à la première construction, MET.880 ajouté par L5 porte le
  36e, compte corrigé le 06/10 sur l'audit A, m5), hors de la vue `fait_metier_lu` et de l'outil ;
- R3 : ligne L5, doctorat en mathématiques vers MET.880 « enseignant/e-chercheur/euse », `propose` puis **`valide`**
  après le banc (Matteo 11551, `docs/metiers/relecture_11551.py`), extrait découpé
  par script dans le champ `acces_metier_description` du brut Onisep du 15/09/2026, texte exact :

  > Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être
  > qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités).

- R4 : mentions non maths du fil avec les métiers de leur discipline, rien à changer ;
- étapes L1 à L4 et F1 à F10 `valide`.

**Un écart de conception trouvé en reconstruisant** : la première reconstruction a été refusée par T-PORTEE (garde
existante) : une fois validés, les faits d'étape étaient portés à la fois par un noeud `concours` et par des noeuds
`diplome_national`, alors qu'un indicateur n'a qu'un type de portée. Plutôt que relâcher T-PORTEE, les trois étapes
génériques ont pris un type à elles, `etape` (contrat v0.3). Conséquence heureuse : le resserrement de T-FIL-NIVEAU de
la première construction n'a plus de raison d'être et il est annulé (fichier revenu à l'identique de `main`).

Base finale `b7cb3f4b4053` : 81 liens mention ou étape vers métier `valide` (80 Onisep + M2E vers MET.85), 4 `rejete`,
1 `propose` (L5) ; 24 liens d'étape `valide` ; 10 faits d'étape écrits ; 49 métiers (MET.880 en plus).

Base finale après L5 (`f1e793290478`) : 82 liens vers métier `valide`, 4 `rejete`, 0 `propose`. Preuves rejouées sur
cette base finale :
- identité : 27 711 sorties identiques à l'octet (v2g), témoin positif à 4 écarts sur la seule fiche modifiée
  (`docs/metiers/mesures/preuve_identite.json`) ;
- `tests/test_metiers.py` et `tests/test_banc_metiers_decideur.py` : 41 verts, 0 ignoré (dont : retrait R1 non
  rendu, compétences absentes de la vue et de l'outil, aucun métier Onisep venu d'un alias non relu, enseignant-chercheur
  présent avec L5 relue et absent sur une copie où elle ne l'est pas, fabrique v2h et ses empreintes) ; suite complète :
  4 065 verts, rouges seulement les deux gardes d'empreinte (attendues) ;
- sabotages : section 4.2 (10 sabotages depuis la v0.3, dont `metier_decision_orpheline`), rejoués sur la base finale :
  10 sur 10 rouges sur leur cible.

## 1. Ce qui est livré

| Pièce | Où |
|---|---|
| Bruts téléchargés, sha au verrou, licence lue sur data.gouv.fr | `data/raw/metiers/` (hors git) ; `data/reference/sources_officielles.json`, `src/collect/sources_officielles.py` |
| Pages officielles archivées (texte brut, sha) | `data/reference/metiers/sources/` et `releves.json` |
| Fichiers de relecture (tout `propose`) | `data/reference/metiers/relecture_mentions.csv` (23 mentions), `alias_mention_metier.csv` (2), `etapes_relevees.csv` (14) |
| Construction | `src/collect/graphe_metiers.py`, branché dans `src/collect/base_etape_c.py` et `graphe_debouches.py` ; schéma : `src/base_c/__init__.py` |
| Outil `metiers` et contrôle C5, version v2h | `src/v2/metiers.py`, `src/v2/outils.py`, `src/v2/pipeline.py`, `src/v2/verificateur.py`, `src/eval/multiversion/versions/v2h.py` |
| Page de revue | `scripts/metiers/generer_revue.py` ; vérification `docs/metiers/verify/revue.verif.mjs` |
| Preuves | `tests/test_metiers.py`, `docs/metiers/mesures/preuve_identite.json`, `docs/metiers/mesures/sabotages.json` |
| Relevé des étapes | `docs/metiers/releve_etapes.py` (bornes de début et de fin dans le texte de la page, jamais recopié à la main) |

## 2. Sources

| `source_id` | Fichier | sha256 (12) | Licence (lue le 05/10/2026) |
|---|---|---|---|
| `onisep_ideo_fiches_metiers` | XML `Onisep_Ideo_Fiches_Metiers_15092026.xml` dans le zip de l'Onisep | `b4cf7f20c11a` | ODbL (data.gouv.fr : odc-odbl) |
| `rome_4_0_v61` | `RefRomeCsv.zip` de France Travail, version 61 publiée le 15/06/2026 | `49f3f06f5859` | Licence Ouverte (fr-lo) |
| `rncp_export_2026_10` | export CSV des fiches RNCP du 05/10/2026 | `1cb8def69658` | Licence Ouverte v2.0 (lov2) |
| `devenirenseignant_2026` | 3 pages HTML (curl, statut 200) | `releves.json` | etalab-2.0 (pied de page des pages) |
| `arrete_doctorat_2016` | article 11, texte copié du DOM (Légifrance refuse curl, 403) | `releves.json` | texte officiel |

La licence des fiches métiers Onisep est l'ODbL (data.gouv.fr), ce qui tranche la contradiction notée au contrat 4.2 :
le docstring de `src/collect/ideo_fiches.py` (« Etalab 2.0 ») est faux, il n'est pas corrigé ici (fichier hors lot).

## 3. Ce que la construction rend (base `7adae9743b62`, empreinte canonique `1f60485ddb2e`)

Comptes de `meta.metiers` :
- 23 mentions atteintes par le fil (21 propres, 2 de seconde mention) ; 20 avec une formation Idéo (dont 2 par alias),
  3 sans (Économie-mathématiques, Maths-physique-SPI, Maths-sciences de la vie : seules des variantes « double diplôme
  licence - DU » existent) ;
- 18 mentions avec au moins un métier, 2 avec une FOR mais aucun métier (MPCI, Sciences biomédicales) ;
- 48 métiers, 84 liens `accessible_avec`, 31 liens `rncp_vise` (revue seulement) ;
- 35 codes ROME v3 de l'Onisep, **35 présents tels quels dans le ROME 4.0 v61** (contrat 4.3 : mesuré, 0 absent) ;
  35 métiers ont des compétences, 13 n'ont aucun code ROME ;
- étapes : 25 liens (15 licences vers le concours, 1 concours vers M2E, 1 M2E vers MET.85, 8 masters vers le doctorat),
  10 faits d'étape à relire (non écrits dans la base tant qu'ils ne sont pas validés : un relevé n'est pas une
  validation, P6).

**Remesure contre le cache de juin** (contrat 4.1) : le brut du 15/09 a 1 124 fiches (1 075 au cache), et 266 fiches
communes ont une autre liste de formations minimales. Effet visible : la licence Gestion n'avait aucun métier au cache et
en a 6 au 15/09. Le premier passage d'un test le supposait encore ; il a été réécrit sur la mesure.

**Précision de construction** : l'index des formations Idéo réunit les libellés d'Idéo-Actions et ceux que les fiches
métiers citent elles-mêmes (même producteur, même identifiant FOR). C'est par lui que « master mention sciences des
données » (FOR.11886) est trouvé : il n'est pas dans Idéo-Actions du 23/09.

## 4. Preuves

### 4.1 Identité des sorties existantes (contrat 7.1)

`docs/metiers/mesures/preuve_identite.json` : les 27 711 sorties de `preuve_socle.py` (outils de la v2g, couche base,
trame, route `/v2/fiches`, sur les 3 945 fiches) sont **identiques à l'octet** entre le code de `origin/main` sur la base
de prod `a49826ee3c9f` et le code de la branche sur la base métiers `7adae9743b62` : 0 écart, aucune clé en plus ou en
moins. Aucune exception depuis la v0.2 (aucune fiche ajoutée). Témoin positif dans le même passage : un fait de
mm:1501103JZDP5 augmenté de 1 sur une copie fait apparaître 4 écarts, tous sur cette fiche (`bc_lire_fiche`, `trame`,
2 `v2_lire_fiche`).

### 4.2 Contrôles et sabotages (contrat 7.3)

Base propre : 0 faute bloquante. `docs/metiers/mesures/sabotages.json` (rejoué sur la base relue, contrat v0.3) :
10 constructions complètes, une par sabotage, l'une après l'autre, sur le code final ; chacune s'arrête (code 1) et fait
rougir SON contrôle.

| Sabotage | Contrôle visé | Contrôles rouges |
|---|---|---|
| `metier_brut_altere` | T-SOURCE | T-SOURCE |
| `metier_par_ressemblance` | T-METIER-EXACT | T-METIER-EXACT, T-METIER-RELU |
| `metier_sans_relecture` | T-METIER-RELU | T-METIER-RELU |
| `metier_sens_observe` | T-METIER-NATURE | T-METIER-NATURE, T-METIER-EXACT |
| `metier_salaire` | T-METIER-SANS-SALAIRE | T-METIER-SANS-SALAIRE, T-PORTEE |
| `metier_source_fermee` | T-METIER-LICENCE | T-METIER-LICENCE |
| `metier_statut_expose` | T-METIER-STATUT | T-METIER-STATUT |
| `metier_decision_orpheline` | T-METIER-DECIDE | T-METIER-DECIDE |
| `etape_extrait_paraphrase` | T-ETAPE-EXTRAIT | T-ETAPE-EXTRAIT |
| `etape_transition_echue` | T-ETAPE-PERIODE | T-ETAPE-PERIODE, T-ETAPE-EXTRAIT |

Les rouges en plus viennent de la forme du sabotage, pas d'une garde qui se trompe : le lien `mene_a_observe` saboté
porte la règle Onisep sans preuve lisible (T-METIER-EXACT) ; un salaire inséré à la main n'a pas la portée de son
indicateur (T-PORTEE) ; une transition insérée à la main n'a pas d'extrait relevé (T-ETAPE-EXTRAIT) ; le lien inséré
par ressemblance n'a pas de ligne de relecture (T-METIER-RELU). Chaque contrôle visé est aussi testé seul sur une copie
de la base (`tests/test_metiers.py` : cible absente avant le sabotage, présente après).

Un premier passage des sabotages a été arrêté à 3 sur 9 (tous rouges sur leur cible) : le code de la couche devait
encore changer, et un passage sur un code intermédiaire n'aurait pas prouvé le code livré.

### 4.3 Tests

`tests/test_metiers.py` : 32 tests, avec `METIERS_BASE` sur la base construite (0 ignoré). Suite complète du dépôt,
base construite liée dans le worktree : tout vert sauf les deux gardes d'empreinte, rouges par construction comme en F2
(`test_sha_src_v2_egal_a_celui_du_lanceur` : `src_v2_sha` d47aba563d75 au lieu de 5433d6b5a824 ;
`test_vraie_base_acceptee` : base 7adae9743b62 au lieu de a49826ee3c9f). `ATTENDU` n'est pas touché.

Témoins de l'outil (contrat 7.2), sur une COPIE de la base où la relecture est simulée (jamais dans les fichiers de
référence) : master Actuariat donne actuaire ; MIASHS sans alias relu ne donne rien, avec alias relu donne data
scientist ; licence Mathématiques passe par les masters compatibles et par le concours ; « professeur de maths ou de
physique-chimie » donne licence, CAPES, M2E avec leurs extraits et la transition 2026-2027 ; « actuaire » donne les
masters et leurs licences compatibles ; MPCI dit qu'il n'a pas de métier direct ; un BTS et « infirmier » reçoivent un
refus explicite ; « statisticien » ne porte aucun montant en euros ; deux entrées sont refusées. Catalogue v2g identique
à l'octet à celui de `origin/main` (3 variantes, empreintes mesurées sur le code de main) ; v2h = v2g + `metiers` à la
fin, +1 757 caractères (le contrat supposait environ 1 500).

### 4.4 Page de revue (contrat 8)

Générée depuis la base, refusée si les fichiers de relecture ont changé depuis la construction. Vérification (verify-kit
v2, harness) en 390 px et en bureau, clair et sombre : 37 cartes (23 mentions, 14 étapes), aucun défilement horizontal,
aucun lien sans cible, 0 erreur console. Témoin du contrôle de débordement (`TEMOIN_DEBORDEMENT=1`, un bloc de
900 px injecté) : rouge en 390 px (écart 526 px), vert en bureau où il tient ; le contrôle voit donc un débordement là
où il compte. Oracle visuel sur 4 captures :

```json
{"captures": ["revue-mobile-light.png", "revue-mobile-masters.png", "revue-mobile-etapes.png", "revue-desktop-dark.png"],
 "reference": "contrat Métiers 8 : une colonne, gouttière 16 px, lisible sur téléphone, clair et sombre",
 "score": 0.9, "verdict": "pass",
 "differences": [{"zone": "cartes de master", "attendu": "lecture rapide", "constate": "le master Mathématiques et applications porte 14 métiers : carte longue au téléphone", "gravite": "mineur"}]}
```

## 5. Écarts au contrat, et ce qui reste

- **T-FIL-NIVEAU restreint** à ses natures (`releve_de`, `compatible_reglementaire`) : sans cela, les liens
  `poursuite_possible` vers le M2E et le doctorat (des diplômes nationaux) le faisaient rougir. La garde des étapes est
  T-METIER-NATURE. C'est un resserrement de périmètre, compensé, à relire.
- Les faits d'étape d'une ligne `propose` ne sont pas écrits dans la base (le contrat 2.4 bis ne le disait pas) : la page
  de revue les lit dans le fichier de relevé.
- Le refus pour un métier hors du fil est générique (« pas encore relié ») : la base ne porte que les 48 métiers du fil,
  elle ne sait pas dire « ce métier existe chez l'Onisep » (contrat 6.4, formulation à revoir).
- Les liens URL des fiches Onisep suivent le motif `onisep.fr/http/redirection/metier/slug/MET.n`, repris du cache
  `onisep_metiers.json` ; non vérifiés un par un.
- À relire par Matteo : les 23 mentions et leurs métiers, les 2 alias, les 14 extraits d'étape, et les formulations de
  l'outil (contrat 9).
- Banc de A à Z (contrat 10) : non joué, attend un go séparé.
