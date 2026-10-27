# Version P1 (v2r) : la v2p qui sert la base L3 (rapport du 27/10/2026)

Ordre 2026-10-27-1915 (Jarvis), point d'étape le 28/10 à 12h. 0 USD, aucun appel payant, rien en prod. Branche
`feat/v2r-moteur-p1`, empilée sur `feat/couverture-l3-licences-but` (258d461a). Règle 13 : chaque chiffre cite sa mesure ;
toutes les mesures sont hors ligne (`unshare -rn`), sur la base L3 de Claudette 1 (fichier 53587eaf2615, canonique
d85f7f1d4d0c), copie relue par son sha.

## 0. En bref

- **La v2r s'ouvre sur la base L3 et la sert.** Avec le code v2p, la base était refusée (`perimetre.json`), et une fois
  ce refus levé, l'ouverture prenait 175 s (B230). v2r : ouverture complète en 3,0 s.
- **B180, B215** : la table `inclusion` et les phrases de `perimetre.json` portent les 17 domaines ; `DomaineCle` est lu
  dans ce fichier (17 clés, égales aux 17 domaines principaux de la base) ; l'ouverture refuse une base dont un domaine
  principal manquerait. Phrases des 5 domaines neufs : brouillons, dans la relecture.
- **B195, B205, B218** : rangements lus une fois. Sur 21 recherches, 0 sortie différente avant/après ; les recherches
  nationales par domaine (4) passent de 2,3 à 5,0 s à 0,12 à 0,13 s, celles qui portent aussi un lieu (8) de 0,07 à
  1,84 s à 0,06 à 0,19 s.
- **B194** : 37 sigles de BTS et de BUT dans la table relue (voie (a) de Jarvis), plus STAPS ; `metiers` déplie un sigle
  à une seule lecture (« BTS MCO »). À relire par Matteo.
- **B212** : une CPGE littéraire (par sa fiche ou par son nom : hypokhâgne, khâgne, prépa A/L, B/L, Chartes) ne reçoit
  plus les classes étoilées ni les banques scientifiques.
- **B219, et un défaut trouvé en route (B231)** : sur la base L3, C5 ne lisait plus une énumération de masters (pluriel
  contre singulier) et laissait passer une fausse « formation minimale ». Corrigé dans `src/v2` ; les autres témoins de
  rendu sont re-tirés de la base, chacun avec sa mesure.
- **Tests d'accès L1 à L3**, code v2p contre code v2r sur la même base : 0 rouge neuf, 11 rouges passés au vert.
- **Recette** : règle écrite avant (`REGLE-recette-p1.md`), éclaireur puis recette, ~13,4 USD estimés, plafond 20,20 ;
  rien joué.

## 1. Ce que la version change

| Item | Changement | Fichiers |
|---|---|---|
| B180, B215 | 14 raisons d'inclusion neuves (et `info`) écrites pour elles-mêmes ; 5 phrases ; `DomaineCle` lu dans `perimetre.json` ; refus d'ouverture si un domaine principal de la base manque (levier `domaines_figes`) | `src/v2/perimetre.json`, `src/v2/outils.py` |
| B230 | `Perimetre.depuis_base` lit la vue `rangement_lu` une fois (175 s -> 0,9 s) | `src/v2/perimetre.py` |
| B195, B205, B218 | table des rangements lue à l'ouverture pour `_las_secondaires` et `_prepas_secondaires` (levier de mesure `rangements_par_requete`) ; clés de domaine admises gardées par connexion | `src/v2/outils.py`, `src/base_c/outils.py` |
| B194 | 37 sigles BTS et BUT et STAPS dans `sigles.json`, lectures ambiguës gardées ; `sigles_base.json` régénéré (128 -> 415 sigles) ; dépliage d'un sigle dans `metiers` (levier `sigle_metiers_ignore`) | `src/v2/sigles.json`, `src/v2/sigles_base.json`, `src/v2/metiers.py`, `docs/couverture/p1/sigles_bts_but.py` |
| B212 | chaîne scientifique réservée aux CPGE des règles M01 et I10 ; voies littéraires nommées reconnues (leviers `prepa_voie_non_scientifique_ignoree`, `prepa_litteraire_ignoree`) | `src/v2/prepas.py`, `src/v2/outils.py` (index : `domaine_regle`) |
| B231 | formes de diplôme et textes de l'outil mis au singulier comme la réponse dans C5 (levier `diplomes_au_pluriel`) | `src/v2/verificateur.py` |
| Version | v2r par défaut, `ATTENDU_V2R`, version du lanceur | `src/api/v2.py`, `src/eval/multiversion/` |
| Contrôle de la table | une clé d'affichage écrite pour elle-même dans `perimetre.json` n'est plus un écart (elle est posée par fiche) | `src/collect/inclusion.py` |

## 2. Mesures

### B195 : recherches par domaine (`mesures/b195_avant_apres_base_l3.json`)

Script `mesurer_b195.py` : mêmes 12 appels que les mesures de L2 et L3, plus 9 recherches qui passent par les deux
fonctions corrigées ; médiane de 5 ; « avant » = levier `rangements_par_requete` (la requête par fiche de la v2p, le
cache des clés admises restant actif). Sorties comparées à l'octet : **0 différente sur 21**. Extraits :

| Recherche | Avant (ms) | Après (ms) |
|---|---|---|
| domaine enseignement (national) | 3 713 | 126 |
| domaine info, CPGE (national) | 5 017 | 124 |
| domaine physique-chimie, licences (national) | 4 500 | 131 |
| domaine santé, Bretagne | 258 | 99 |
| domaine éco, licences, Paris | 376 | 107 |
| `trouver_formation` « BTS management commercial opérationnel » | 66 | 66 |

Référence du code v2p sur la même base (mesure de Claudette 1, `docs/couverture/l3/mesures/recherches_base_l3.json`) :
éco Paris 333,7 ms, santé Bretagne 256,1, `trouver_formation` BTS MCO 171,6.

### Ouverture

`Perimetre.depuis_base` : 175 s avec le code v2p une fois `perimetre.json` complété (sonde du 27/10), 0,9 s pour la vue ;
ouverture complète des outils de la v2r (construction, métiers, lot v2, périmètre) : 3,0 s.

## 3. Tests d'accès L1, L2, L3 (même base, code v2p contre v2r)

Joués par `src.eval.couverture.acces`, code v2p en copie `git archive` de 258d461a hors de l'arbre, code v2r de l'arbre ;
sorties et tableaux dans le scratchpad du 27/10 (non commités : 1 Mo par jeu).

| Spécification | Verts v2p | Verts v2r | Rouges neufs | Rouges passés au vert |
|---|---|---|---|---|
| BTS (`l1/spec_acces_bts.json`) | 85 | 90 | 0 | NDRC, GPME, GTLA, MOS par sigle ; filtre « BTS en tourisme » |
| Masters (`l2/spec_acces_masters.json`) | 69 | 69 | 0 | aucun |
| L3 (`l3/spec_acces_l3.json`) | 58 | 64 | 0 | BUT GEII, CJ, MMI, génie civil par sigle ; CPGE A/L et B/L (B212) |

Rouges restants, tous déjà rouges avec le code v2p : métiers « pas encore reliés » des BTS, BUT et masters neufs (B216,
relecture), mentions refusées par `metiers` (BTS par leur nom de mention, MEEF, LLCER, STAPS), sigles « BTS PI », « BTS
SP3S » (B233), maintenance des systèmes et esthétique.

## 4. Tests (B219)

Joués un fichier à la fois, hors ligne, `--basetemp` dans le scratchpad, vidé après chaque fichier. Résultats : section
remplie après la série du 27/10 (voir plus bas).

Témoins de rendu choisis sur la v2p, re-tirés de la base L3 :
- **Défaut, pas décor** : `test_metiers_v05` (data scientist, tête de puce) : la cause était dans C5 (B231), corrigée ;
  les témoins n'ont pas changé. Contrôle : avec le code v2r, `test_metiers_v05` passe en entier sur la base v2p (71 sur
  71) ; et `test_metiers_v05`, `test_couverture_correctifs_rebanc`, `test_metiers_v06_correctif`, `test_couverture_lots12`
  passent sur la base v2p avec le code v2r (bases échangées le temps du jeu, puis remises, sha relus).
- **Décor** (comptes de la base, chacun recompté ou mesuré, citation dans le test) : masters compatibles avec la licence
  Mathématiques 25 (le même total que l'outil `suites`), dont 11 formation minimale ; candidats « ingénieur » 126, autant
  que les métiers relus portant « ingénieu » dans un de leurs noms (compté par la table des noms) ; Actuariat, 7 licences
  compatibles en base sur 10 ; enseignant-chercheur, 17 mentions de master ; filtre « maths » 182 licences et 313
  masters (le code v2r redonne 165 et 180 sur la base v2p) ; 584 licences sans mention de l'annexe (B237).
- **Plafond relevé, à confirmer** : longueur de `metiers` « licence Mathématiques », 5 396 caractères, plafond 5 500
  (B232).
- **Sans témoin sur L3** : la ligne de source Onisep absente quand aucun lien Onisep n'est rendu (B236).
- **Transitions de L0 à L3 refermées** : `test_inclusion_l0` (plus aucun domaine « en attente de P1 », falsifications
  gardées sur un domaine et une ligne fantômes), `test_v2_fil` (17 clés, refus d'ouverture et son levier),
  `test_eco_gestion_lot1` (tout couvert, le mécanisme « non couvert » gardé sur un périmètre construit ; un témoin de
  levier devenu vide retiré, B238), catalogue des outils (seule l'énumération des domaines change : remise à 12 clés,
  chaque catalogue redonne son empreinte du 05/10).

## 5. Empreintes

`src_v2_sha` relevé sur le code final : voir `ATTENDU_V2R` (`src/api/v2.py`) et `docs/prod/empreintes_attendues.json` ;
prompt v8 `6cc3df7891b4` et corpus `d23a444806cd` inchangés ; base 53587eaf2615 (canonique d85f7f1d4d0c).

## 6. Recette

Règle écrite avant tout appel : `REGLE-recette-p1.md` (projet). Éclaireur des 40 questions neuves des lots L1 à L3, puis
recette (questions neuves, éco, vertical, lot v2) contre la référence v2p du 26/10 et rejeu ciblé seulement (règle de
Matteo 13542). Estimation ~13,4 USD sans rejeu, plafond 20,20 USD. Aucun appel avant le go de Matteo.

## 7. Ce qui attend une décision

- Relecture P1 (`RELECTURE-p1.md`) : 5 phrases, phrase de périmètre et « en détail » (B235), 37 sigles et STAPS, plafond
  de longueur (B232).
- Recette : la règle, l'enveloppe, et la place des 40 questions (éclaireur et recette, proposé).

## 8. Écarts de ma main

- **Copie de la base dans un autre worktree** : `data/embeddings` de mon worktree est un lien vers celui de la v2m ; j'y
  ai copié la base L3 avant de voir le lien. Retiré aussitôt (dossier supprimé, état relu : seul `base_c_20261013_v2j`
  y reste, `git status` du worktree v2m vide), signalé à Jarvis. La copie vit dans mon `data/processed` (ignoré par git).
- **Tests d'accès joués pendant une modification du code** : le premier jeu « après » a tourné pendant que je modifiais
  B212 ; rejoué en entier sur le code suivant, seuls ces résultats sont cités.
- **`sigles.json` reformaté** par une première écriture JSON (listes sur plusieurs lignes) : remis à l'état commité, le
  script écrit désormais une ligne par clé.
