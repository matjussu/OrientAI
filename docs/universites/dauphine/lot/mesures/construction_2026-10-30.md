# Construction de la base v2t (lot Dauphine), 30/10/2026

Commande : `python -m src.collect.base_etape_c --sans-copie-resultats`, au tour de Jarvis, au premier plan, sous `ulimit -v`
de 5 Go. Code : `ad949fca` (branche `feat/dauphine-lot`). Corpus 8b4c63e7f491, le même que celui de la v2s.

| Essai | Résultat | Durée, pic mémoire |
|---|---|---|
| 1 (872f03d3) | refusée : T-FIL-PERIMETRE, T-ECO-PERIMETRE, T-METIER-NATURE, T-METIER-RELU, T-METIER-NOMS | 227 s, 2,86 Go |
| 2 (ba94200f) | refusée : T-COHERENCE, T-PRINCIPAL | 238 s, 2,87 Go |
| 3 (ad949fca) | **acceptée**, 0 faute ; base `66c2ea16553c` (fichier), empreinte canonique `a94997066ee9` | 302 s, 3,43 Go |

Corrections entre les essais : contrat, sections 9 et 10. Aucun contrôle n'a été assoupli.

## Diff contre la v2s (a54f69f9a042), table par table

Fichier : `diff_v2s_vers_v2t_2026-10-30.txt` (`docs/v2/mesures/diff_bases.py`, 24 s, 1,77 Go). Il ne montre que des
ajouts, sauf dans `meta`.

| Table | Ajoutées | Retirées | Lecture |
|---|---|---|---|
| formation | 130 | 0 | les fiches neuves (99 `autre`, 31 `master`) |
| lieu | 130 | 0 | 128 à Paris, 2 à Tunis sans coordonnées |
| valeur | 1 302 | 0 | champs `site_*` |
| source | 532 | 0 | une ligne par page citée |
| lien | 314 | 0 | 182 `poursuite_site`, 130 `rangee_dans` vers `dom:site:universite`, 1 `sous_domaine_de`, 1 `affiche_comme` |
| noeud | 133 | 0 | 130 fiches, plus la racine, le poste et le libellé de `dom:site` |
| identifiant | 394 | 0 | url du site, UAI et clés (`cle_insersup_site`, `cle_mention_site`) |
| champ | 11 | 0 | `site_*` |
| regle | 2 | 0 | `site_dauphine_2026`, `site_dauphine_affichage_2026` |
| meta | 3 | 2 | `controles_socle` et `entrees` changent (voir ci-dessous) ; `site_dauphine` est nouvelle |

`meta.entrees` : le corpus et la table d'inclusion ont le même sha (seul le chemin change). `table_champs`, `regles.csv`
et `sources_statut.csv` ont été changés volontairement, et `site_dauphine` est une nouvelle entrée.
`meta.controles_socle` : 0 faute. 533 alarmes de plus : 532 « source au statut de licence SUPPOSÉ », une par page du
site (U8 = A), et « libellés d'affichage à relire : 1 » (B330). Aucune alarme ne disparaît.

## Effets annoncés (contrat, section 10)

- 0 fiche `univ:` dans `rangement_lu`.
- Phrase de périmètre, rattachements et domaines couverts identiques à ceux de la v2s (`Perimetre.depuis_base`).
- `connaissance.compte_base` : 33 501 avant comme après.
- Alarme « libellés d'affichage à relire (P12) : 1 ».

## Comptes du module (meta `site_dauphine`)

130 fiches neuves (117 par InserSup, 13 par le M1 de leur mention). Domaine de la clé, écrit seulement dans
`domaine_regle` : 78 éco-gestion, 18 droit, 17 informatique, 8 lettres-communication, 5 sciences fondamentales,
3 sciences humaines, 1 arts. 182 poursuites, dont 4 vers une formation restée dehors, non liées, et 21 vers une page qui
n'est pas une fiche. Valeurs ambiguës, non écrites (B328) : le M1 Mathématiques appliquées.

## Témoin B324 sur la base v2t, outils encore ceux de la v2s

`b324_base_v2t_outils_v2s_2026-10-30.json` : les outils se construisent (4,1 s, 241 Mo). `suites` psup:25821 donne
toujours 0, attendu tant que `outils.py` ne lit pas `poursuite_site` ; le contrôle psup:10001 donne 59 suites et
78 métiers, sans changement.

## Tests qui lisent la base locale

`tests/test_v2r_p1.py` et `tests/test_eco_gestion_lot1.py` : 58 réussis, 0 ignoré, 106 s, 3,7 Go,
`-o tmp_path_retention_policy=failed`, basetemp dans le scratchpad.

## F1 back, reconstruction du 30/10 (`ec328913`)

Base `0942519dcc0e` (empreinte canonique), 255 s, 3,44 Go. Diff contre `9b35585eefc5` : identifiant +130
(`domaine_cle_site`), rien d'autre. `tests/universites/test_v2t_outils.py` : 11 sur 11, 43 s, 266 Mo.

Tests existants qui lisent la base, un à un, au tour : `test_forme_pipeline` 37, `test_rendu_propre` 38,
`test_image_fichiers` 2, `test_couverture_correctifs_rebanc` 6, `test_v2r_p1` 38, `test_v2s_p2` 37 et `test_domaines` 30
(seul, 144 s) sont verts. Trois tests ont été mis à jour, par des catégories décidées et tirées de la base, sans rien
assouplir :
- `test_forme_pipeline` (G7) : le compte figé passe de 33 547 à 33 677 fiches, et G7 tient sur les fiches `univ:` ;
- `test_v2s_p2` (E12) : la requête suit le critère de la fonction B240 (établissement Paysage) ; les 2 fiches de Tunis
  du site sont à l'étranger sans Paysage ;
- `test_domaines` : les fiches `univ:` n'ont pas de bloc de domaine, par décision (conception B, B330).

Reste rouge, et c'est attendu : `api/test_fiches_c5_base.py::test_gc5_4_src_v2_intact`. L'empreinte `src_v2_sha` change
avec la v2t, et `docs/prod/empreintes_attendues.json` se relève au gel du back, sur un git archive, comme pour la v2s
(`60ddaa7b`).

## Décisions de Matteo 13863, reconstruction du 30/10 à 10h34 (base du gel)

Le nom d'usage « Dauphine » entre dans les attributs des 130 nœuds `univ:` (`site_nom`), pour le bouton « Voir sur le
site de Dauphine ». 344 s, 3,44 Go, exit 0. Fichier `2c614d46a01f`, empreinte canonique `4be6b21b9e9d`. C'est la base du
gel : aucune autre reconstruction n'est prévue, sauf si la recette en demande une. Diff contre `0942519dcc0e` : NON
MESURÉ au moment de l'écrire (attendu : `noeud`, 130 lignes changées, rien d'autre) ; il sera joué au tour suivant.

Corpus : la fiche « Comment je fonctionne » dit 33 631 formations « tirées de Parcoursup, de MonMaster et des sites
d'universités » (`recopier_compte_fiche_v2t.py`, compte de `compte_base` sur cette base). Empreinte de `sections.jsonl`
`feb4fb4806ed` (334 sections). L'index sémantique est à recalculer au gel : `indexer_v2t.py`, plafond 0,05 USD, environ
0,009 USD estimé d'après P1 (`index_13687.json` : 0,0084 USD).

Suite complète du back, au tour, par tranches (environ 4 760 tests, au plus 3,44 Go, C: entre 25 et 26 Go) : restent les
rouges attendus au gel (déclaration de la v2t, environ 16 tests ; index sémantique, 6 tests). Corrigés en route : B326 sur
un master (`21ecf73c`), `compte_base` sur les bases miniatures, la table des sigles qui aurait perdu « miage », les
comptes figés.

## Gel du back v2t (30/10, tour de Jarvis)

- Diff de la base du gel (`2c614d46a01f` / `4be6b21b9e9d`) contre la base de PROD v2s (`a54f69f9a042`) :
  `diff_v2s_prod_vers_gel_v2t_2026-10-30.txt`, 21 s, 1,77 Go. Ajouts seulement : formation +130, lieu +130,
  valeur +1 302, source +532, lien +314, noeud +133, identifiant +527 (394 + 3 alias + 130 `domaine_cle_site`), regle +2,
  champ +11 ; `meta` (entrées, contrôles, `site_dauphine`). Le diff contre `0942519dcc0e`, annoncé, est devenu
  impossible : la reconstruction de 10h34 a écrasé cette base au même chemin. Leçon : mettre la base précédente de côté
  avant chaque reconstruction.
- Index sémantique recalculé (go de Jarvis, plafond 0,05 USD, sans `railway run`, clé lue dans le `.env` local et passée
  à la seule commande) : corpus `feb4fb4806ed` contrôlé avant l'appel, 11 appels, 334 textes, 86 794 jetons,
  **0,008679 USD** (`index_v2t.json`).
- Empreintes relevées (`relever_empreintes_v2t.py`) : `src_v2_sha` `ac7688dd9627` (identique sur le `git archive` de
  `fe8c6f40`), prompt v10 `8c50fd5d2442` (validé par Matteo, 13863), corpus `feb4fb4806ed`, base `2c614d46a01f` ;
  `ATTENDU_V2T` et `docs/prod/empreintes_attendues.json` à la v2t.
- Tests du gel rejoués (`tests/api`, `test_metiers`, `test_corpus_v2`, `test_v2_etape6`, `test_v2t_outils`) : 373 passés,
  7 ignorés (6 de `test_fiches_c5_base` demandent `C5_BASE`, joués verts au tour précédent contre 8f1827b322de), 0 rouge ;
  185 s, 1,14 Go.
