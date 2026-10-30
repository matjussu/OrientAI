# Tests qui copient la base C : inventaire (29/10, Claudette 2, demande de Jarvis après le crash de 19h01)

Inventaire statique, 0 USD, sans lancer un seul test copieur. Méthode :
- `grep` des fichiers de `tests/` qui touchent `sqlite` et copient ;
- arbre syntaxique (`ast`) de chaque fonction qui appelle `copyfile`, `copy2` ou `copytree` : portée et dossier cible ;
- `pytest --collect-only` (aucune fixture ne tourne) pour le nombre de cas paramétrés.

**Taille d'une copie** : 348 Mo (`du -h` de la base L3 du worktree, le 29/10). La base P2 fait 364 Mo.

## 1. Ce que pytest 9.0.3 efface, et quand

Mesuré dans `_pytest/tmpdir.py` (pytest 9.0.3 du `.venv`) :
- la politique par défaut est `all` : chaque `tmp_path` est gardé jusqu'à la fin de la session, et les 3 dernières
  sessions sont gardées (`tmp_path_retention_count`) ;
- `none` n'efface qu'à la fin de la session (`pytest_sessionfinish`) : le pic de disque pendant la suite ne bouge pas ;
- `failed` efface le `tmp_path` de chaque test réussi dès sa fin (teardown de la fixture `tmp_path`). C'est la seule
  valeur qui baisse le pic ;
- aucune des trois ne touche à `tmp_path_factory.mktemp` avant la fin de la session.

## 2. Copies par `tmp_path` (portée fonction) : couvertes par `failed`

| Fichier | Où se fait la copie | Cas collectés qui copient (au moins) |
|---|---|---|
| `test_socle_debouches.py` | `test_sabotage_rougit_sa_cible` (paramétré), `_fautes`, `valeurs` (2 copies) | 17 + 2 + appels de `_fautes` |
| `test_metiers.py` | `copie(tmp_path)`, dont `test_sabotage_rougit_sa_cible` | 15 + 5 appels |
| `test_domaines.py` | 4 tests, dont 2 paramétrés | 12 + 3 + 3 + 1 |
| `test_fil_maths.py` | 4 tests, dont 1 paramétré | 7 + 3 |
| `test_couverture_b16_b17.py` | 6 tests de levier | 6 |
| `test_couverture_lot4.py` | `copie(tmp_path, ...)` | 5 appels |
| `test_b15_capes_nsi.py` | `_copie(tmp_path, ...)` | 4 appels |
| `test_lot_insertion.py` | fixture `copie` (portée fonction) | 3 usages |
| `test_couverture_lots12.py` | `non_relue(tmp_path, ...)` | 2 appels |
| `test_couverture_metiers.py`, `test_v2_fil.py`, `test_visite_de_la_base.py` (falsification) | 1 test chacun | 3 |

**Estimation, non mesurée** : de l'ordre de 80 à 90 copies de 348 Mo, soit 28 à 31 Go, toutes gardées jusqu'à la fin
de la session avec la politique `all`. Ce volume dépasse ce que C: avait de libre le 29/10 (environ 27 Go avant que
Jarvis ne purge le cache docker). C'est un ordre de grandeur compatible avec la saturation supposée du crash de 19h01,
pas une preuve.

## 3. Copies par `tmp_path_factory` (portée module) : PAS couvertes par `failed`

| Fichier | Fixture | Portée |
|---|---|---|
| `test_couverture_menage.py` | `base_type_neuf` | module |
| `test_visite_de_la_base.py` | `copie` | module |
| `test_metiers.py` | `copie(tmp_path_factory.mktemp("relue"))` | appel ponctuel |

Environ 3 copies, gardées jusqu'à la fin de la session quelle que soit la politique : de l'ordre de 1 Go.

## 4. Proposition

1. `tmp_path_retention_policy = "failed"` dans `[tool.pytest.ini_options]` (accordé par Jarvis le 29/10). Le pic attendu
   passe d'environ 30 Go à quelques copies en vol plus celles du §3, environ 1 à 2 Go.
2. Le mesurer au tour de Jarvis, sous la garde disque : un plugin pytest du scratchpad compte les octets copiés par
   `shutil.copyfile`, et on relève le pic de `df /mnt/c` avant et après le changement. L'estimation du §2 devient
   alors une mesure.
3. Les fixtures de portée module du §3 peuvent effacer leur copie en fin de module (`yield`, puis `unlink`), si la
   mesure montre que c'est utile.
