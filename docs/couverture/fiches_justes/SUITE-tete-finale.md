# Suite complète du lot fiches justes, tête finale df29296c (24/11, après le correctif FJ-04)

**Résultat : VERT, 6 804 tests verts, 0 échec, tout sur df29296c** (`tete.txt`, `tete_fin.txt` : 0 fichier suivi modifié).
Même montage que le passage du matin (`../suite-fiches-justes-2026-11-24/RAPPORT.md`) : décor, gardes 10 240 Mo et
1 024 Mo, `--basetemp` vidé, verrou, worktree complet détaché ; base servie 6c6761484548. `src_v2_sha` 6a1d911a1be7.

Couverture : 6 886 identifiants d'un bloc = somme des paquets = union (`preuve.txt`, `diff_couverture.txt` vide) ; un de
plus que le matin, le test FJ-04.

| Paquet | Mode | Résultat |
|---|---|---|
| p03_b15, p01_api, p02_memoire, p04, p05, p06 | un processus chacun | 11, 633, 521, 465, 1 290, 1 293 verts (`resume.txt`) |
| p07_racine_3 | un processus | coupé par la garde disque (code 99, C: 10 201 Mo), aucun rouge : `p07_coupe/` |
| p07_racine_3, reprise | fichier par fichier | 19 fichiers verts, puis garde disque sur `tests/test_domaines.py` seul (C: 10 092 Mo) : `reprise1/` |
| p07b_racine_3_suite | `test_domaines` test par test (30, identifiants égaux à la collecte), puis 42 fichiers un par un | 72 unités sur 72 |
| p08_racine_4 | fichier par fichier | 62 sur 62 |
| p09_eco | test par test, 300 Mo | 20 sur 20 |
| p10_lotC | seul | 22 verts en 29 min 58 s |

Cause des coupures, mesurée : chaque test paramétré de `test_domaines.py` copie la base de 440 Mo dans son `tmp_path`
(l. 64, 80, 99) ; les copies restent jusqu'à la fin du processus (environ 1,8 Go). Test par test, minimum de C: vu par la
garde : 11 099 Mo. Suite à donner : B720 (une copie par module), après la prod.
