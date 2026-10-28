# Suite complète sur l'arbre fusionné (7d012276 + docs), 28/10/2026, 06h26 à 06h53 UTC

Ordre 2026-10-28-0720, étape 3. Jouée UNE fois, un fichier à la fois (255 fichiers de `tests/`), `--basetemp` dans le
scratchpad, vidé après chaque fichier, arrêt prévu si C: passait sous 12 Go (minimum relevé : 17 Go). Aucune
construction de base en même temps. Un premier lancement d'un seul tenant a été arrêté à 22 % : chaque test copiait la
base L3 (348 Mo) dans son dossier temporaire, gardé jusqu'à la fin de la session (2,4 Go en 4 minutes). Base au chemin
par défaut (`data/processed/base_etape_c.sqlite`) : la base L3 53587eaf2615. Trace : `suite_par_fichier.txt`.

**Résultat : 5 070 réussis, 52 ignorés, 6 rouges dans 5 fichiers.** CI « pytest deterministe » verte sur 7d012276 (sans
base, ces tests y sont ignorés).

## Les 6 rouges : tous antérieurs à la fusion

Classés par deux rejeux, chacun sur une copie `git archive` hors de l'arbre de travail :
- sur 954d81f7 (avant la fusion), base L3 : **6 rouges sur 6** ;
- sur l'arbre fusionné (4bc2fd93), base v2p 2389eda134b9 au chemin par défaut : **5 verts, 1 rouge**.

| test | cause lue |
|---|---|
| `test_forme_pipeline::test_g7_aucun_nombre_lu_dans_un_marqueur_sur_toute_la_base` | compte figé de la v2p : 6 530 formations (30 043 sur L3) |
| `test_lot_insertion::test_d1_masters_sans_ligne_portent_leur_cause_mesuree` | comptes figés de la v2p : 142 et 11 masters sans ligne (1 590 et 71 sur L3) |
| `test_metiers_v06_prototype::test_identifiants_distincts_et_stables` | compte figé : 1 560 + 880 + 37 identifiants (5 680 sur L3) |
| `test_metiers_v06_prototype::test_f3_diplome_ecrit_dans_le_texte_cite` | C5 sur la base L3 relève un couple « master Mathématiques et applications » sans métier ; vert sur la v2p |
| `test_visite_de_la_base::test_lecture_seule_et_sorties` | plafond de taille figé : `visite-valeurs.json` 31,8 Mo pour 16 Mo |
| `test_v2::test_chaque_lecture_de_sigle_rencontre_la_base` | **rouge sur les deux bases** : 29 des sigles de B194 gardent une lecture égale au sigle (« mco », « ndrc », « geii »...), qui ne rencontre aucune formation de la base (les fiches portent le nom long). Écart du code de la v2r, sans lien avec la fusion : B245 |

Aucun de ces tests ne touche `src/api` ; la fusion n'a changé ni `src/v2`, ni `src/base_c`, ni `src/collect`, ni ces
tests (`git diff --stat 954d81f7 7d012276` vide sur ces chemins). Les cinq premiers sont des témoins figés sur la base
v2p, de la même famille que ceux re-tirés en P1 (`docs/couverture/p1/RAPPORT-P1.md`, section 4, qui a joué 40 fichiers ;
lesquels exactement : non relu) : B246.
