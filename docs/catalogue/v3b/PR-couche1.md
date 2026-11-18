# PR : V3b couche 1, écoles privées (diplômes visés et à grade) et concours communs

Branche `feat/v3b-couche1-c3` (ordre 2026-11-16-1340), vers `main`. **C'est la SEULE fusion du back pour ce train**
(décision de Jarvis du 18/11) : elle contient la PR B de Claudette 1 (#343), qui n'est pas fusionnée à part. Une fusion,
un déploiement ; aucune fenêtre où le code de #343 servirait seul. Base et code ensemble : à fusionner avec l'envoi de
la base reconstruite sur le volume et `ORIENTIA_BASE_C_PATH`, jamais avant, sur la phrase de Matteo
(`docs/catalogue/v3b/PROCEDURE-prod-v3b.md`).

> **Texte À METTRE À JOUR après la fusion de la branche de Claudette 1 et la reconstruction** : les chiffres des
> sections suivantes datent de C2 et de la base 79210ffe1ff4 ; les corrections de la relecture d'affichage du 18/11
> (A, B, C1, C2, D, E-09, S-12, départage des égalités, faux voisins, C4, C6) y seront décrites avec leurs mesures.

## Ce que cette PR porte de #343 (relecture de la prod, PR B, Claudette 1)

Les commits de `feat/relecture-affichage-prod-base` sont dans cette branche (rebasée sur sa tête 46764645 le 18/11,
puis fusion de ses corrections suivantes, `git merge`, jamais de rejeu). Leur description, leurs mesures et leurs leviers
restent ceux de **#343**, qui fait foi ; détail dans `docs/catalogue/revue/RAPPORT-relecture-prod.md` et
`docs/catalogue/revue/relecture-prod/M*.md`. Mécanismes portés :
- base : R2 (département du jeu d'apprentissage), M4 (sélectivité vide), M20 (nom du département), M9 (définitions),
  M13 (neuves présentes avant, alternance datée), M5 (coût sans période, montants sous condition), M2 option A et M8
  (données ouvertes 2025, parts sur zéro), M12a (doubles diplômes), M19 (T-JARGON), M17a à M17c (places de santé),
  M6c (type « cs » par l'intitulé), M15a à M15c (insertion), M16 (lieux à vérifier) ;
- moteur, sous `src_v2_sha` : `sante.py` (raison de page non lue, parts LAS, écart au total) et `outils.py`
  (`CS_PAR_INTITULE`, `lieu_a_verifier`, `lister_valeurs` des CS) ;
- corrections du 18/11 au soir de la relecture d'affichage (sept constats : raison InserJeunes sans cause, taux national
  seul, homonymes, lien de Lille, « non disponible ; N places », « jeu » dans les libellés de source avec T-JARGON
  étendu, tirets longs) : **liste et mesures à reprendre de #343 au moment de la fusion** ;
- **#343 sera fermée comme portée par cette PR** (GitHub la marque fusionnée quand ses commits entrent dans `main`).
Ce paragraphe est relu par Claudette 1.

## Ce que la PR apporte

**C1, données gelées** (`data/reference/v3b_*`, `docs/catalogue/v3b/tables/geler.py`) : 342 lignes Onisep (338 actions)
avec type et date de fin RNCP, porte d'entrée, durée, prix, sigles, domaines et métiers liés de l'Onisep ; tables
relues des rattachements (198), des tiers (66), des places 2026 (252 lignes du document, 906 portes), de l'emploi
InserSup (198 + 144), des domaines ; annexe 1 du document des places.

**C2, base** (`src/collect/ecoles_v3b.py`, `concours_v3b.py`, `controles_v3b.py`), ÉCRIT, NON BRANCHÉ :
- l'enrichissement de 225 fiches Parcoursup ;
- 154 fiches neuves `univ:e…` (nature `ecole`, l'école d'abord dans l'intitulé, avec leur nœud) ;
- 12 champs `ecole_*`, dont `ecole_entree` ;
- 8 fiches de concours `concours:<clé>` (nœuds `etape`, nature `concours_commun`) ;
- les noms de recherche ;
- 15 contrôles T-V3B, chacun avec son levier, et la garde de licence.

**C3, moteur** (`src/v2/ecoles.py`, crochets dans `src/v2/outils.py`) :
- un bloc « Formations d'écoles hors Parcoursup » sur une recherche sans types ;
- les blocs D4 « même valeur qu'une licence / qu'un master » ;
- la fiche type dans `lire_fiche` (l'entrée et la durée d'abord) ;
- prix et places dans `comparer` ;
- les fiches de concours par leur nom ;
- l'index des alias d'école ;
- 7 leviers.

Les phrases sont celles de `src/eval/couverture/rendu_v3b.py`, validées par Matteo (revue 3, 15751).

**C5, harnais du test d'accès** (`src/eval/couverture/acces.py`) : `MOTIF_ID` reconnaît `univ:` et `concours:` ; les
catégories `ids:`.

## Ce qui est prouvé (mesure ou test, avec la trace)

- **Catalogue d'outils inchangé à l'octet** : empreintes relevées avant C3 et gardées par `tests/test_ecoles_moteur.py`
  (configuration servie : 18 204 caractères, 2a776ce458de). Donc 0 caractère ajouté au premier appel par le catalogue.
- **Base de travail** (copie de la base servie 0cf2d76283bc et couche 1, 18/11) : les 15 contrôles sont verts, et le
  **témoin canonique est vert** (sans la couche, la base est celle d'avant, table par table).
- **Leviers** : chaque levier de base et de construction fait rougir son contrôle ; ceux du rendu et du moteur aussi.
  68 tests du lot verts et 8 tests d'intégration verts sur la base de travail.
- **Test d'accès « après »** hors ligne (`docs/catalogue/v3b/acces/apres/TABLEAU.md`) : **46 VERTS sur 54**, dont Q5
  recalé sur la fiche `concours:sesame` (décision 14, motif écrit). Il a trouvé 5 défauts de C3, corrigés avant tout
  banc payant.
- **Tables relues par des relecteurs indépendants** sur dossiers fermés :
  - rattachements, tiers et places : deux passes ;
  - places : 261 portes relues sur images, aucun écart de nombre, de NC ni de campus, avec un comparateur falsifié ;
  - emploi des 144 : deux passes.
- **Revue de 20 fiches par Matteo** : « je trouve ça bien » (15751).
- **Suite du moteur** sur la base locale : 312 verts. Les 4 rouges l'étaient aussi avant C3 (copie de la tête
  précédente, mêmes données) : base locale antérieure au train 1 (B529).

## Ce qui est supposé (à mesurer)

- **Poids des sorties d'outils** au premier appel et aux suivants : 0 ajouté par le catalogue, mesuré ; le poids des
  sorties (blocs d'école, fiche type) se mesure au banc « après », avec ENTREE_MAX = max + 150 (B473 ;
  `docs/catalogue/v3b/lanceurs/`).
- **Comportement du modèle** devant les blocs D4 et les fiches de concours : banc « après » des 10 questions, sur go.
- **Lecture de l'affichage par un humain qui n'a pas construit** : relecture indépendante, préparée
  (`docs/catalogue/v3b/relecture_affichage/`), à générer à la prochaine base de travail.

## Ce qui dépend de la PR B

- **`base_etape_c.py`** : branchement de C2 (imports, construction, sources, manifeste, contrôles). Les conflits
  textuels attendus sont des unions. C2 doit passer **avant** `remplir_departements` et la règle M16 des 30 km
  (`docs/catalogue/v3b/C3-fonctions-touchees.md`, section 3).
- **`src/v2/outils.py`** : la PR B touche le tuple `SABOTAGES` (union) et une autre zone de `chercher_formations`.
- **C6**, version et empreintes (`src_v2_sha`, `ATTENDU_<version>`, `empreintes_attendues.json`) : à prendre APRÈS la
  fusion de la PR B, qui change aussi `src_v2_sha`.
- **C4**, API du panneau (`src/api/fiches.py`) et le **front** (B536) : PR suivantes.

## Limites connues (backlog)

| Entrée | Limite |
|---|---|
| B530 | Mots d'élève absents des sources (stylisme, styliste, écoresponsable) |
| B531 | Épreuves et dates des concours, en attente de l'avocat |
| B532 | 464 vœux du catalogue 2026 absents de la base |
| B533 | Couche 2, titres RNCP |
| B534 | Lignes non départagées des tables |
| B535 | Bloc d'écoles limité aux recherches sans filtre de types |
| B536 | Front |
| B537 | `metiers` sur une école |
| B526 | NSF 242 |
| B529 | Tests sur une base locale ancienne |

## Plan de test

- `pytest tests/test_ecoles_v3b.py tests/test_controles_v3b.py tests/test_places_v3b.py tests/test_rendu_v3b.py
  tests/test_concours_v3b.py tests/test_ecoles_moteur.py`, puis la même chose avec `V3B_BASE_TRAVAIL=<base de travail>`.
- `docs/catalogue/v3b/tables/base_de_travail.py`, sous verrou : contrôles et témoin canonique.
- `docs/catalogue/v3b/acces/jouer_apres.py`, réseau coupé.
- Après branchement : construction complète, diff table par table, test d'accès sur la base construite, relecture
  indépendante de l'affichage, banc « après » sur go.

Generated with Claude Code (https://claude.com/claude-code)
