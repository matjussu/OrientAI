# B589, part réservée : suite complète, et preuve d'équivalence de la tête du banc et de la prod

Décision de Jarvis du 24/11 : la suite complète tourne sur **826afa7d** (option A, déjà en file sous le verrou) ; les
commentaires faux sur D4 sont corrigés ensuite en **41614cb4**, et cette correction est prouvée sans comportement changé
par l'AST, À LA PLACE d'une nouvelle suite entière. Le banc et la prod partent sur la tête qui porte 41614cb4.

## 1. Suite complète sur 826afa7d

Montage du lot fiches justes du 24/11 : worktree complet `~/projets/OrientIA-wt-cerveau` détaché sur 826afa7d (0
fichier suivi modifié, `src_v2_sha` 5f8f322f4f4c), base servie 6c6761484548, décor `METIERS_BASE`, `V3B_BASE_TRAVAIL`,
`ORIENTIA_CATALOGUE=2026` ; garde 10 240 Mo et 1 024 Mo (300 Mo pour eco) ; `--basetemp` vidé après chaque paquet ou
unité ; p01 à p06 un processus chacun, p07 (test_domaines test par test, B720), p08, p09, p10 unité par unité ; arrêt au
premier rouge ; sous `/tmp/clairiere-lourd.lock`. Lanceur et relevés : `~/projets/_orientai-ref/suite-b589-2026-11-24/`
(`jouer_suite.sh`, `resume.txt`, `disque.tsv`, un log par paquet).

**Couverture, prouvée sur la tête jouée avant le premier paquet** (`preuve.txt`) : collecte d'un bloc 6 896 ids ; somme
des collectes par paquet 6 896 ; union 6 896 ; 0 doublon ; `diff_couverture.txt` vide. Piège rencontré : une collecte
de p07 par `$(cat …)` rendait 0, des ids paramétrés de `test_domaines` contenant des espaces ; le lanceur lit p07 ligne à
ligne et passe chaque unité entre guillemets ; les listes p01 à p06 n'ont aucune ligne avec espace (vérifié).

**Résultat : VERTE, 6 813 verts, 0 échec, sur 826afa7d** (`tete.txt` et `tete_fin.txt` : 826afa7d, 0 fichier suivi
modifié au début et à la fin). Verrou pris à 19:22:38, suite finie à 20:42:20 ; C: de 16 767 Mo au départ, minimum vu
15 956 Mo (`disque.tsv`).

| Paquet | Mode | Résultat |
|---|---|---|
| p03_b15 | un processus | 11 passed in 11.99s |
| p01_api | un processus | 633 passed, 13 skipped in 54.49s |
| p02_memoire | un processus | 520 passed, 1 skipped in 1.79s |
| p04_autres_dossiers | un processus | 465 passed, 1 skipped, 3 warnings in 182.38s |
| p05_racine_1 | un processus | 1290 passed, 15 skipped, 5 warnings in 141.05s |
| p06_racine_2 | un processus | 1293 passed, 10 skipped, 1 xfailed, 3 warnings in 372.30s |
| p07_racine_3 | unité par unité (test_domaines test par test) | 91 unités sur 91 vertes |
| p08_racine_4 | fichier par fichier | 63 unités sur 63 vertes ou vides (code 5) |
| p09_eco | test par test, 300 Mo | 20 unités sur 20 vertes |
| p10_lotC | seul, délai 5 400 s | 1 unité sur 1 verte |

Somme : 6 813 passed, 83 skipped, 1 xfailed, 0 failed, soit 6 897 résultats pour 6 896 ids collectés. L'écart d'un vient
de `tests/test_observability_usage_combine.py` : lancé seul (p08), il rend « 1 skipped », code 5 (module sauté à
l'import, `langchain_mistralai` absent, B718), accepté comme dans `suite_locale.sh` ; la collecte d'un bloc ne lui compte
aucun id.

## 2. Correction des commentaires (41614cb4)

Cinq textes attribuaient à D4 « la liste nationale n'est jamais changée », ce que D4 ne dit pas (D4, Matteo 15706,
`docs/catalogue/v3b/CONCEPTION-couche-1.md`, l. 210 et 355 : un bloc séparé, « jamais mêlé ») : l'en-tête de
`src/v2/ecoles.py` (l. 17, écrit avec C3), les docstrings de `classer_par_texte` et `bloc_ecoles_de_la_liste`, la
docstring et un commentaire de `tests/test_b589_fiches_recherche.py`. Ils disent désormais ce qui est vrai et mesuré :
la liste principale est inchangée, vérifié par préfixe ; D4 exige seulement de ne jamais mêler les écoles aux licences ou
aux masters. L'en-tête de C3 était faux à un second titre, relevé au passage : `bloc_ecoles` complète la phrase « 0
formation(s) trouvée(s) » quand la liste est vide.

## 3. Preuve d'équivalence 826afa7d -> 41614cb4

`sondes/equivalence_ast.py 826afa7d 41614cb4` (`sondes/equivalence_ast.txt`) : 2 fichiers `.py` modifiés.

| Fichier | AST brut identique | AST sans docstrings identique | Docstrings changées |
|---|---|---|---|
| src/v2/ecoles.py | non | **oui** | module, `bloc_ecoles_de_la_liste`, `classer_par_texte` |
| tests/test_b589_fiches_recherche.py | non | **oui** | module |

Pourquoi « sans docstrings » : `ast.dump` contient les docstrings (ce sont des nœuds), et 4 des 5 textes corrigés en
sont ; les commentaires `#` ne sont pas dans l'AST. Un AST identique une fois les docstrings retirées prouve que seuls
des docstrings et des commentaires changent. Une docstring lue à l'exécution changerait un comportement : les seuls
lecteurs de `__doc__` de `src/v2` sont les classes d'outils de `outils.py` (le catalogue), aucun ne lit `ecoles.py`
(`grep -rn "__doc__\|getdoc" src/`, 24/11).

Témoin positif de l'instrument (`sondes/equivalence_ast_temoin.txt`) : la même mesure entre fbd1a0d9 et 826afa7d (option
A, vrai changement de code) rend « AST sans docstrings identique False » sur `src/v2/ecoles.py`, `src/api/v2.py` et le
test, et code de sortie 1 : l'instrument sait dire non.

Rejeu des tests ciblés sur l'arbre de 41614cb4 (`sondes/rejeu_32_tests.txt`) : `tests/test_b589_fiches_recherche.py` et
`tests/test_ecoles_moteur.py`, 32 verts ; `tests/api/test_v2_route.py` et `tests/relecture/test_empreintes_relecture.py`,
25 verts et 1 sauté, après le C6.

De la tête de la suite à la tête finale (`sondes/equivalence_ast.py 826afa7d bb1fd418`,
`sondes/equivalence_ast_tete_finale.txt`) : mêmes résultats pour `src/v2/ecoles.py` et le test, plus `src/api/v2.py`
(AST différent), dont la seule ligne de code changée est la constante d'empreinte, `ATTENDU_V2W["src_v2_sha"]`
5f8f322f4f4c -> ce6cfdaf490a, le report du C6 ci-dessous, gardé par `tests/api/test_v2_route.py` (vert). Les autres
`.py` modifiés sont des sondes de `docs/`, hors de l'image.

## 4. C6 sur la nouvelle tête

`src_v2_sha` **ce6cfdaf490a** sur git archive de 41614cb4 (témoin : la même mesure sur main 0e86132e rend 6a1d911a1be7,
l'empreinte servie). Reporté dans `ATTENDU_V2W` (`src/api/v2.py`), `docs/prod/empreintes_attendues.json`,
`temoin_prod.py` (neuf, propre au lot ; celui du lot fiches justes vise la prod actuelle et n'est pas touché),
`PROCEDURE-prod.md` et `banc/REGLE-banc.md`.

Témoin de prod, discriminance prouvée hors ligne (`sondes/corps_recherche.py`, corps de `GET /v2/recherche` calculés par
les fonctions de la route, sans serveur) : sur le code de main, ROUGE, 5 critères sur 8 (`sondes/temoin_main.txt`) ;
sur la branche, VERT, 8 sur 8 (`sondes/temoin_branche.txt`).
