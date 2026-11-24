# Suite complète du lot fiches justes (ordre 2026-11-24-0720), 24/11

Montage de Claudette 2 (suite de #351, `~/projets/_orientai-ref/suite351-disque-2026-11-24/`) : décor `data/` de la suite locale, garde 10 240 Mo et mémoire 1 024 Mo (300 Mo pour eco), `--basetemp` par paquet ou par unité, vidé après ; verrou `/tmp/clairiere-lourd.lock` ; worktree complet `~/projets/OrientIA-wt-cerveau`, détaché sur la tête jouée ; base servie 6c6761484548.

**Résultat : VERT, 6 803 tests verts, 0 échec.**

## Couverture

337 unités de `suite_locale.sh` réparties en 10 paquets (chaque fichier dans le paquet qu'il avait chez Claudette 2 ; `test_fiches_justes.py` et `test_observability_usage_combine.py`, absents de ses listes, en p08). Collecte (`--collect-only`) : 6 885 identifiants d'un bloc, 6 885 dans la somme des paquets, union identique (`collecte.txt`, `union.txt`, `diff_couverture.txt` vide).

## Paquets et tête jouée

| Paquet | Tête | Mode | Résultat |
|---|---|---|---|
| p03_b15 | cd8f5b81 | un processus | 11 passed in 37.69s |
| p01_api | cd8f5b81 | un processus | 633 passed, 13 skipped in 55.35s |
| p02_memoire | cd8f5b81 | un processus | 521 passed in 2.02s |
| p04_autres_dossiers | cd8f5b81 | un processus | 465 passed, 1 skipped, 3 warnings in 182.91s (0:03:02) |
| p05_racine_1 | cd8f5b81 | un processus | 1290 passed, 15 skipped, 5 warnings in 142.73s (0:02:22) |
| p06_racine_2 | cd8f5b81 | un processus | 1293 passed, 10 skipped, 1 xfailed, 3 warnings in 386.24s (0:06:26) |
| p07_racine_3 | cd8f5b81 | un processus | 1287 passed, 17 skipped, 3 warnings in 654.79s (0:10:54) |
| p08_racine_4 | 81f69064 | fichier par fichier | 62 unités sur 62 vertes ou vides (code 5), 1261 tests verts |
| p09_eco | 81f69064 | test par test, 300 Mo | 20 unités sur 20 vertes ou vides (code 5), 20 tests verts |
| p10_lotC | 81f69064 | seul, délai 5 400 s | 1 unités sur 1 vertes ou vides (code 5), 22 tests verts |

## Preuve : cd8f5b81 et 81f69064 ont le même code

```
docs/couverture/BACKLOG.md          | 1 +
 tests/test_relecture_prod_moteur.py | 5 +++--
 2 files changed, 4 insertions(+), 2 deletions(-)
```

`git diff --name-only cd8f5b81 81f69064 -- src` : vide. p01 à p07 ne contiennent pas `tests/test_relecture_prod_moteur.py` ; `src_v2_sha` des deux têtes : c37367e9c9c3. Accord de Jarvis du 24/11 (11h55) : p01 à p07 restent valables.

## Arrêts et reprises

- `fin1/` : arrêt sur `tests/test_observability_usage_combine.py`, code 5 (aucun test collecté : module sauté à l'import, `langchain_mistralai` absent). Accepté comme dans `suite_locale.sh` (accord de Jarvis) ; B718.
- `fin2/` : vrai rouge `tests/test_relecture_prod_moteur.py::test_m6_la_ligne_dit_ce_qui_distingue`, témoin M6 figé sur l'ancien titre de liste ; changement voulu (relecture R2), témoin recalé en 81f69064, son levier `ligne_sans_type` rougit toujours.
- Disque : C: de 12 166 Mo au départ à 12 127 Mo à la fin (`disque.tsv`, `disque_fin.tsv`).
