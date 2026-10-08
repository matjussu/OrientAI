# B23, correctif 1 : effet mesuré hors ligne (08/10/2026)

Critère : `CRITERE-correctif1-b23.md` (commit 90731a12, avant le code). Code : commits 86c737ec et b4af3f21. Aucun
modèle, 0 USD.

## Méthode

`effet_correctif1.py` :
1. relève les 184 appels `trouver_formation` distincts des archives de `results/` : `effet/appels.json`, sha256
   `76e416b1bdfb` ;
2. les rejoue deux fois sur la même base (`data/processed/base_etape_c.sqlite`, fichier `0174aadc8313`) :
   - code « avant » : `git archive 9d0bbf7b` (main) ;
   - code « après » : `git archive b4af3f21`.

   Les deux arbres sont exportés dans le scratch de la session. L'arbre de travail n'est pas touché.
3. compare les sorties appel par appel.

Le verdict complet est dans `effet/verdict.json` (sha256 `63dd17f0f384`), et les 96 premières lignes avant et après
dans `effet/premieres_lignes_changees.json` (sha256 `1e347f82c01a`).

## Résultat

| | appels |
|---|---:|
| Rejoués | 184 |
| En erreur | 0 |
| Tronqués | 96 |
| Non tronqués | 88 |
| Sorties changées | 96 |
| Changées hors de la 1re ligne | 0 |
| Non tronqués changés | 0 |
| Nombre de candidats encore en tête de la 1re ligne, après | 0 |
| Témoin : même contrôle sur les sorties avant, appels relevés | 96 sur 96 |

Les 4 conditions de la section 2 du critère sont tenues. Les tests du correctif sont dans
`tests/test_b23_correctif1.py` (condition 4, F6). Sous le levier `compte_candidats_rendu`, les tests de F2, F3 et F6
rougissent, et celui de F1 reste vert.

Exemple, F3 : « 287 candidat(s), les 15 plus proches, dont les 15 à égalité au meilleur score » devient « les 15
candidats les plus proches, tous à égalité au meilleur score, d'autres ne sont pas montrés ».

## Défaut trouvé par la mesure, corrigé

Le premier passage, sur le commit 86c737ec, a rendu **8 appels non tronqués changés**, par exemple « ISFA actuariat »
et « PASS Lille ». La cause : une seconde forme non tronquée, « 13 candidat(s), dont les 13 à égalité au meilleur
score », qui manquait au tableau du critère (ligne F1) et que le code avait perdue. Elle est rétablie à l'identique
dans b4af3f21, avec son test (`test_f1_non_tronquee_avec_groupe_ex_aequo_inchangee`). Le second passage donne 0 non
tronqué changé.

**Correction du critère** : la ligne F1 couvre deux formes, « N candidat(s) » et « N candidat(s), dont les N à égalité
au meilleur score », toutes deux inchangées.

## Ce que la mesure ne dit pas

- Elle ne dit pas ce que le modèle fera de la nouvelle ligne. C'est le rôle du rebanc, sur go, avec un critère commité
  avant.
- La ligne T2 (F5) n'est pas touchée : c'est la question QB du critère.

## Suite complète, réseau coupé (08/10, sur b4af3f21)

`unshare -rn` avec `lo` levé : 4337 réussis, 54 ignorés, 5 échecs en 251 s. Les 5 échecs portent tous sur l'empreinte
du code servi : `src_v2_sha` vaut `01bd7a769906` au lieu de `87e8d08850af` (prod). Ce sont `test_v2_route` (2),
`test_v2g_instance` (2) et `test_metiers` (1). L'empreinte change parce que `src/v2` change : elle se relève sur
`git archive` au moment de la PR unique, comme au lot 4.
