# Tests ignorés de la v2u : ce qui touche le code changé, joué sur la base du gel (30/10)

Demande de Jarvis du 30/10 (« ignoré n'est pas vert ») : sur les 838 tests ignorés de la suite hors ligne de
`feat/vitesse-lot3` (1ab78b0f : 4 515 réussis, 838 ignorés, 0 échec, sans base), lister ceux qui touchent ce que j'ai
changé (`src/v2/outils.py`, `pipeline.py`, `connaissance.py`, `profil_code.py`, `src/api/v2.py`) et jouer ceux qui
peuvent l'être. Raisons relevées par `pytest -rs` ; classement par fichier selon ce qu'il importe et s'il copie ou
reconstruit une base (`src.collect`, `shutil.copyfile`, `construire(`), puis relu à la main sur les cas limites.

## 1. Joués sur une copie de la base du gel (2c614d46a01f), 32 fichiers : tout vert sauf un instrument

`suite_v2_base.sh` : archive git de HEAD (1ab78b0f) dans le scratchpad, base copiée dans `data/processed/`,
`METIERS_BASE` et `ORIENTIA_BASE_C_PATH` posés, un fichier à la fois. Original relu avant et après : 2c614d46a01f.

| Fichier | Ignorés sans base | Sur la base du gel |
|---|---|---|
| test_metiers_v05 | 71 | 69 réussis, 2 ignorés |
| test_v2 | 56 | 79 réussis |
| test_metiers_v06_correctif | 25 | 25 réussis |
| test_v2_fil | 23 | 25 réussis |
| test_metiers_v06_prototype | 18 | 18 réussis |
| test_couverture_b26_b30 | 15 | 15 réussis |
| test_v2r_p1 | 12 | 38 réussis |
| universites/test_v2t_outils | 11 | 11 réussis |
| test_v2_etape4, etape5 | 9, 8 | 24, 24 réussis |
| test_vitesse_lot3 | 5 | 77 réussis |
| test_v2_lotC, test_rendu_propre, test_couverture_correctifs_rebanc | 5, 5, 5 | 22, 38, 6 réussis |
| test_jouer_v05, test_ab_appels_v05, test_banc_metiers_v05_decideur | 4, 3, 3 | 4, 3, 1 réussis (2 ignorés : brut Onisep hors git) |
| test_corpus_v2, test_forme_pipeline, api/test_v2_route, api/test_v2g_instance | 2, 1, 1, 1 | 13 (1 ignoré), 37, 24, 5 réussis |
| test_v2_etape6 | 1 | 46 réussis, **1 échec de l'instrument** (ci-dessous) |
| test_acces_couverture, test_prepas, test_pass_las, test_metiers_v06 | 1, 42, 61, 29 | 9, 42, 63 (2 ignorés : tableur SIES brut), 29 réussis |
| test_b72_enrichissement, test_b183_recherche, test_b23_correctif1 | 26, 8, 6 | 29, 8, 6 réussis |
| test_format_d, test_couverture_metiers, test_chaines_l4 | 9, 2, 1 | 5 (9 ignorés : corpus B-2 hors git), 2, 2 réussis (1 ignoré : bruts L4 hors git) |

**L'échec de test_v2_etape6** (`test_preparation_du_juge_saute_les_bancs_sans_tache`) : `FileNotFoundError` sur
`data/processed/formations_etape_b2.json`, fichier hors git absent de l'archive. Même échec sur la tête de Claudette 1
(d17bbda9), même base : il ne vient pas du code de la v2u. Le test passe par la préparation du juge (`src/eval`), pas
par le code changé.

## 2. Non joués chez moi : fichiers qui copient ou reconstruisent une base (200 ignorés, 8 fichiers)

test_metiers (53), test_couverture_menage (44), test_couverture_lot4 (28), test_couverture_b16_b17 (21),
test_eco_gestion_lot1 (20), test_v2s_p2 (19), test_fiches_non_trouvees (13), eval_multiversion/test_v2i_recette (2).
Décision de Jarvis du 30/10 : aucun test qui reconstruit une base dans ce tour ; ces tests de construction sont la zone
de Claudette 1 et ont été joués verts sur sa branche au gel. **Couverts côté v2t, pas verts chez moi.** Leurs tests qui
passent par les outils (même fichier que des reconstructions) ne sont donc pas rejoués sur le code de la v2u :
c'est le trou restant de cette liste.

Aussi non joués (copie de base en fixture) : test_lot_insertion (8), test_b15_capes_nsi (7), test_domaines (28),
test_socle_debouches (24), test_fil_maths (14), test_couverture_lots12 (10) et les autres tests de `src/collect` : ils
ne passent pas par le code changé.

## 3. Hors du code changé (non joués)

Réseau payant (juge Haiku, 8), données brutes hors git (ROME, RNCP, corpus anciens, brut Onisep), tests du v1 retiré,
`langchain_mistralai` absent (1), base C5 de la v2j attendue par `api/test_fiches_c5_base` (6 : la page exige cette
base précise).

## 4. Incident disque du tour (30/10, vers 10h55)

1er essai : la suite ENTIÈRE sur l'archive avec `METIERS_BASE` posé. C: est passée de 25 à 11 Go, la garde (12 Go) a tué
pytest par son PID à 53 % ; après nettoyage C: est revenue à 24 Go, original intact. Les 33 échecs vus avant l'arrêt sont
tous des tests de construction de base (test_domaines 12, test_fil_maths 9, test_metiers 5, test_lot_insertion 4,
test_couverture_b16_b17 2, test_couverture_lot4 1). **Cause supposée, non établie** : avec la base posée, ces tests
reconstruisent ou copient chacun une base (400 Mo) ; et leurs échecs viendraient de données brutes hors git absentes de
l'archive. Ajustements de Jarvis appliqués ensuite : garde à 15 Go, df entre chaque fichier, aucune reconstruction ;
C: est resté entre 22 et 24 Go sur les 32 fichiers.

## 5. P1 du banc commun : le trou fermé (30/10, vers 11h20, tour de Jarvis)

Sélection tirée par script, `selection_p1.py` (AST, sortie `selection_p1.json`). Un test est exclu s'il copie, sauvegarde,
sabote ou reconstruit une base, directement ou par un helper ou une fixture du même fichier. Une petite base créée en
mémoire par le test n'est pas une copie. Cas limites relus à la main : `test_b3c` copie la base (`shutil.copyfile`), le
vecteur éco 47248 la recopie (`.backup`). Joué par `suite_v2_base.sh` (identifiants de tests), sur l'archive de f90e1290
et une copie de la base du gel, garde 15 Go relue entre chaque fichier, original 2c614d46a01f avant et après, C: entre
22 et 23 Go.

| Fichier | Tests sans copie ni reconstruction | Résultat |
|---|---|---|
| test_couverture_menage | 41 | 41 réussis |
| test_couverture_lot4 | 26 | 26 réussis |
| test_couverture_b16_b17 | 39 | 39 réussis |
| test_eco_gestion_lot1 | 11 | 11 réussis |
| test_v2s_p2 | 36 | 36 réussis |
| test_fiches_non_trouvees | 15 | 15 réussis |
| eval_multiversion/test_v2i_recette | 10 | 9 réussis, 1 ignoré |
| test_metiers | 26 | 23 réussis, 1 ignoré, **2 échecs de l'instrument** |
| test_metiers, fixture `outils_relus` (exception de Jarvis : UNE copie de 400 Mo pour le module, sans sabotage) | 22 | 22 réussis |

Les 2 échecs (`test_base_propre_verte`, `test_noms_de_la_base_egaux_a_ceux_du_brut`) : `FileNotFoundError` sur
`data/raw/metiers/onisep_ideo_fiches_metiers.zip`, brut hors git absent de l'archive. Identiques sur d17bbda9 : ce sont
des contrôles de la base, pas des outils.

**Restent non joués, par décision** : les tests de reconstruction et de sabotage de base de ces fichiers (zone de
Claudette 1, verts sur sa branche au gel), et 5 tests de test_metiers qui simulent un autre état sur une copie.

**P1 tenu sur f90e1290.** À rejouer de la même façon sur la tête finale au P3 (refusion de la v2t qui part en prod).
