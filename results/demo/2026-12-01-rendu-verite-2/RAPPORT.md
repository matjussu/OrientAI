# Lot rendu vérité 2 : quatre correctifs étroits de rendu (B771, B38, B772, B780)

Ordre 2026-11-30-2105 (Claudette 2), nuit du 30/11 au 01/12. Branche `feat/rendu-verite-2`, partie de
`origin/train/verite-2026-12-01` à `5df9cac3`, worktree `clairiere/worktrees/moteur-rendu-verite-2`. Aucune prod, aucune
fusion, aucun appel payant. Origine de chaque défaut et de la place de son correctif : note
`docs/cerveau/v2/CONCEPTION-v12-texte-du-modele.md` (branche feat/consigne-v12). Défauts vus au banc vérité du 30/11
(`results/demo/2026-11-30-banc-verite/`, branche docs/banc-verite-2026-11-30, dba6d760).

## 1. Ce qui change, item par item

Un commit par item, chacun avec son test (rouge sur la version d'avant, vu) et son levier `ORIENTIA_SABOTAGE_V2`
(sous lequel le test rougit, vu). Tests : `tests/test_rendu_verite_2.py`.

| Item | Commit | Outil | Levier |
|---|---|---|---|
| B771 | 9d63e59f | `suites` (`src/v2/prepas.py`, `_distribution`) | `prepa_distribution_lignes_nues` |
| B38, condition omise | b59278aa | `suites` (`src/v2/prepas.py`, `_bloc_arrete`) | `prepa_libelle_2e_absent` |
| B772 | 828cee2c | `lire_fiche` (`src/v2/outils.py`, `reserve_absence`) | `absence_sans_reserve` |
| B780 | 19972f50 | `lire_fiche` (`src/v2/outils.py`, `definition_selective`) | `selective_sans_definition` |

### B771 : une ligne de la distribution dit qu'elle n'est pas le total de l'école

Mesure d'abord (30/11, `src/v2/prepas_scei_2026.json`, `b771_mesure.py` et sa sortie `b771_mesure.txt` à côté de ce rapport, avec la clé du code) : 56 lignes servies
dans les 9 distributions (5 premières et égalités, par 2e année) ; **2** portent une abréviation de voie de SCEI
(« ECOLE POLYTECHNIQUE Info. » en MP, « ENSICAEN Mat. et Chimie » en TPC) ; **31** appartiennent à une école qui a
plusieurs lignes dans sa 2e année. Par 2e année, les écoles à plusieurs lignes : MP 68 sur 242, MPI 46 sur 189, PSI 67
sur 243, PC 65 sur 249, PT 48 sur 187, TSI 40 sur 151, TPC 10 sur 36, BCPST 15 sur 73, TB 5 sur 31.

L'abréviation n'est pas le seul cas : « CentraleSupélec - Ingénieur généraliste - statut étudiant – campus de
Paris-Saclay 210 » se lirait « CentraleSupélec (210) » aussi faussement que l'X. La marque est donc posée sur toute ligne
dont l'école a d'autres lignes, pas seulement sur les abréviations.

Clé d'école (`cle_ecole`) : le nom avant le premier tiret, sans parenthèse finale, coupé à la première abréviation de
voie. Elle ne prouve pas l'identité d'une école, elle regroupe des lignes qui commencent par le même nom ; la phrase dit
exactement cela (« lignes « X » de SCEI »). Limites relues sur les 31 : « Lorraine INP » réunit l'ENSEM et l'ENSIC (deux
écoles d'un même institut, la phrase reste vraie) ; une ligne sans tiret ni abréviation (« INSA Lyon Génie Civil ») n'est
pas regroupée avec ses sœurs (aucune n'est dans les 56 servies) ; ENSICAEN, seule ligne de son école en TPC, n'est pas
marquée : son chiffre est bien celui de l'école en TPC.

Texte avant et après (sortie de `suites` MPSI, tour P2 du banc ; texte à la relecture de Jarvis) :

- avant : `ECOLE POLYTECHNIQUE Info. 89 (1,9 %)`
- après : `ECOLE POLYTECHNIQUE Info. 89 (1,9 %) [1 des 3 lignes « ECOLE POLYTECHNIQUE » de SCEI en MP : pas son total]`
- avant : `Centrale Lyon 109 (2,4 %)`
- après : `Centrale Lyon 109 (2,4 %) [1 des 5 lignes « Centrale Lyon » de SCEI en MP : pas son total]`
- avant : `Grenoble INP - ENSIMAG 107 (2,3 %)`
- après : `Grenoble INP - ENSIMAG 107 (2,3 %) [1 des 7 lignes « Grenoble INP » de SCEI en MP : pas son total]`

Les 3 lignes de l'X en MP : « Info. », « P&SI » (banque X-interENS) et « ECOLE POLYTECHNIQUE (MP,MPI,PCI,PSI,PT,BCPST) »
(concours pour candidats étrangers), relues dans le fichier. Une ligne présente dans deux concours compte deux fois, comme
sur la page.

### B38, condition omise : le libellé court de la 2e année garde la condition

La citation de l'art. 2 ne bouge pas. Une ligne la suit, tirée des champs de l'arrêté (`deuxiemes_annees`,
`conditionnees`, `conditions_articles` de `prepas_chaine.json`), jamais tapée ; seulement pour les voies dont l'art. 2
pose des conditions (MPSI, MP2I, PCSI, PTSI). Texte à la relecture de Jarvis :

- avant : (rien après la citation, puis « Condition [[...]] (art. 4) »)
- après, MPSI : `Libellé à reprendre pour la 2e année : « la MPSI conduit en 2e année en MP ; en PSI ou en MPI, dans les conditions des articles 4 et 18 de l'arrêté du 10/02/1995 »`
- après, PCSI : `... « la PCSI conduit en 2e année en PC ou en PSI, dans les conditions des articles 5 et 18 de l'arrêté du 10/02/1995 »`
- après, PTSI : `... « la PTSI conduit en 2e année en PT ; en PSI, dans les conditions des articles 4 et 18 de l'arrêté du 10/02/1995 »`
- après, MP2I : `... « la MP2I conduit en 2e année en MP, en MPI ou en PSI, dans les conditions des articles 4-1 et 18 de l'arrêté du 10/02/1995 »`

Ce correctif ne couvre que la phrase de P8 sur la 2e année. Les autres phrases de B38 (P4 « la voie principale est la
même pour tous », P8 « rarement les rater tous ») sont des jugements du modèle sans source : B38 reste ouvert.

### B772 : un « non disponible » n'est pas la preuve que l'établissement ne publie pas

Mesure (30/11, base servie 9956b97769a3, champ par champ et raison par raison : `b772_raisons.txt` à côté) : 306 couples
champ et raison non disponibles. Retenus, parce que la chose est publiée par l'établissement lui-même et que la raison est
un manque de nos sources :

| Champ | Valeurs | Raisons |
|---|---|---|
| `cout` | 11 554 | les 10 : Onisep sans formation, sans coût lisible ou ambigu ; masters non renseignés (8 167) ; doubles diplômes |
| `sante.capacites_universite` | 522 | « université hors des 10 dont les places publiées sont reprises ici » |
| `sante.passage_universite` | 522 | la même |

Laissés de côté, et pourquoi : la raison qui dit déjà ce qui a été consulté (« l'université ne publie pas [...] sur les
pages consultées », 9 et 223) ; `capacite_accueil` (7 687) et `places_annee_en_cours` (22 139), dont la raison dit déjà
« chiffre publié sur la page officielle de la formation, pas encore repris ici » ; les champs publiés par Parcoursup,
MonMaster, InserSup ou InserJeunes (places, taux, candidats, parts, insertion : leur raison nomme le dispositif, pas
l'établissement) ; `ecole_prix` (2 valeurs, rendu par la fiche d'école, pas par cette ligne) ; le coût dans `comparer`
(même texte « non disponible (raison) », hors de l'ordre qui vise `lire_fiche`). Ces deux derniers sont au backlog.

Texte : je m'écarte de la forme de l'ordre (« ce n'est pas la preuve que l'établissement ne le publie pas ») pour nommer
la chose au lieu du pronom, à la relecture de Jarvis :

- avant : `- Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de l'Onisep).`
- après : `- Coût : non disponible (aucune formation de ce lieu d'enseignement dans les données de l'Onisep ; ce n'est pas la preuve que l'établissement ne publie pas son coût).`
- santé, passage : `... ; ce n'est pas la preuve que l'université ne publie pas de taux de passage)`
- santé, places : `... ; ce n'est pas la preuve que l'université ne publie pas ses places)`

### B780 : une définition de « formation sélective », sources lues avant d'écrire

**Texte que l'élève lira tel quel (il le recevra par le modèle) : à valider par Matteo.**

Sources lues hors ligne le 30/11, dans le corpus de procédures (copies de Jarvis du 27/09/2026, empreintes vérifiées
contre `data/procedures/sources.json`) :
- Parcoursup, « Comment les formations examinent les candidatures ? », `psup-examen-candidatures`, l. 72 (sha256
  7274f1fadf43) ;
- Code de l'éducation, art. D612-1-14, I, `legi-d612-1-phase-principale`, l. 79 (sha256 7bda981fb01d).

L'art. L612-3, VI (`legi-l612-3`, l. 43) dit qui peut sélectionner, pas ce qu'est une formation sélective : non retenu.

Texte proposé (ajouté une fois par appel de `lire_fiche`, quand une fiche est « formation sélective » et a un taux
d'accès disponible, comme la non sélective l'est sous 100 % ; 10 233 fiches Parcoursup en relèvent, mesure du 30/11) :

> - Définition, formation sélective : la commission d'examen des vœux ou le jury examine et classe les candidatures, et la
> décision de l'établissement peut être négative ; un taux d'accès, même élevé, dit jusqu'où le classement a été appelé,
> pas que la formation prend sans sélection. Parcoursup, « Comment les formations examinent les candidatures ? » :
> « Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe les
> candidatures à partir des critères préalablement définis et affichés aux candidats. » Code de l'éducation,
> art. D612-1-14, I : « Lorsque la formation demandée est sélective, la décision du chef d'établissement dispensant
> cette formation peut être négative. » Sources : psup-examen-candidatures (copie du 27/09/2026, sha256 7274f1fadf43) ;
> legi-d612-1-phase-principale (copie du 27/09/2026, sha256 7bda981fb01d).

Ce qui, dans ce texte, n'est pas une citation : la phrase de tête (restitution des deux citations) et sa dernière
proposition, qui s'appuie sur la définition du taux d'accès de la base (« la part des candidats classés jusqu'au rang du
dernier appelé »). C'est elle que Matteo valide ou réécrit.

Test de la citation (`test_definition_selective_cite_ses_copies_mot_pour_mot`) : il relit chaque citation dans sa copie
et chaque copie contre son empreinte. Falsifié en mémoire le 30/11 (injection, pas d'édition du code) : apostrophe
droite à la place de la typographique, empreinte fausse, zéro citation : rouge les trois fois.

## 2. Tests joués (ciblés, pas de suite complète, pas de C6)

Réseau coupé (`unshare -rn`), base de la prod 9956b97769a3 liée en lecture dans `data/processed/`.

- `tests/test_rendu_verite_2.py` (11 tests du lot) : rouge vu sur la version d'avant pour chaque item (B771 : 2 rouges ;
  B38 : 1 ; B772 : 2 ; B780 : 2), vert après, et chaque levier rougit.
- Série ciblée finale, sous le verrou `/tmp/clairiere-lourd.lock`, tête B780 : **491 réussis, 28 ignorés, 0 échec**
  (10 min 55 s). Fichiers et raison : `test_prepas`, `test_prepas_lot_a` (le rendu de `suites` que B771 et B38
  touchent) ; `test_pass_las` (définition de la non sélective et champs santé, B772 et B780) ; `test_v2_etape4`,
  `test_rendu_propre`, `test_v2r_p1`, `test_v2s_p2`, `test_v3b_controles_globaux`, `universites/test_v2t_outils`,
  `test_couverture_correctifs_rebanc`, `test_acces_couverture`, `test_relecture_prod_moteur`, `test_ecoles_moteur`,
  `test_relecture_v3b` (sorties de `lire_fiche` et de `suites` figées mot pour mot) ; `test_train_verite` (les
  correctifs du train sous lesquels la branche part).
- Avant, pour B772 : `test_etape_b1`, `test_relecture_prod_base`, plus une partie des précédents (seuls fichiers de tests
  qui citent un « Coût : non disponible ») : 337 réussis, 21 ignorés.
- Ignorés, motifs relevés sur les sous-séries : `V3B_BASE_TRAVAIL` absente (aucune construction), pages SCEI 2026 et
  tableur SIES bruts absents (hors git). Les motifs des 28 de la série finale n'ont pas tous été relus un par un.

## 3. Rejeu gratuit, avant et après

`rejeu.py` (à côté) rejoue hors ligne, réseau coupé, sur la base 9956b97769a3, les appels d'outil des tours du banc où
chaque défaut a été vu, depuis deux copies `git archive` : avant = `5df9cac3` (tête du train), après = `19972f50`.

| Tour du banc | Appel | Défaut |
|---|---|---|
| P2 t1 | `suites` MPSI | B771, B38 |
| Q5 t1 | `lire_fiche` psup:28564, psup:27793, détail | B772 |
| V-INF-05 t1 | `lire_fiche` psup:130, 167, 23855, 14836, 47254, détail | B780 (et B772 : EPITA et EFREI au coût non disponible) |
| V-INF-05 t2 | `lire_fiche` psup:23855, 14836, 130, 167, détail | B780 |

Témoin de l'instrument : la sortie « avant » est identique, octet pour octet, aux preuves du banc pour la distribution
MP, la ligne de la 2e année et le coût de psup:27793 (`preuves/P2__t1.txt`, `preuves/Q5__t1.txt`).

Différence (`rejeu.diff`) : 14 lignes changées, toutes attendues, aucune autre : 1 libellé de 2e année, 3 distributions
(MP, PSI, MPI), 4 lignes santé « hors des 10 » (les lignes « sur les pages consultées » restent telles quelles),
5 lignes de coût, 3 définitions de la sélective (une par appel qui lit une fiche sélective). Sorties entières :
`rejeu_avant.txt`, `rejeu_apres.txt`.

## 4. Pour Claudette 1 : ce qu'il faut fusionner, conflits probables

- Fusionner `origin/feat/rendu-verite-2` (tête `19972f50`, 4 commits sur `5df9cac3`, sa tête du train au départ) dans
  `train/verite-2026-12-01`. Fichiers : `src/v2/prepas.py`, `src/v2/outils.py`, `src/v2/verificateur.py` (2 leviers
  ajoutés au registre), `tests/test_rendu_verite_2.py` (neuf), et ce dossier de rapport.
- Conflits textuels : aucun avec `feat/consigne-v12` (`git merge-tree` de `19972f50` et `d2b1033f` : arbre propre, aucun
  fichier de `src` en commun ; la v12 touche `src/api/v2.py`, `src/v2/prompt.py`, `src/v2/memoire_textes.json`,
  `src/eval/multiversion/versions/v2x.py` et des tests d'API). Aucun avec le train : sa tête distante est
  toujours `5df9cac3` (`git ls-remote`, avant le push), la fusion est une avance rapide.
- Conflit attendu, sémantique : `src_v2_sha`. Train `fdb1268abb43` ; cette branche `843ae5488500` ; fusion avec
  feat/consigne-v12 `98f398fb87a2` (calcul de `sha_src_v2` sur l'arbre de `git merge-tree`). Toute valeur figée (C6 :
  `ATTENDU_V2W` de `src/api/v2.py`, `docs/prod/empreintes_attendues.json`, CLAUDE.md, et le `src_v2_sha` de la v2x de
  feat/consigne-v12) est à recalculer sur l'arbre final, pas à recopier d'ici.
- Le banc du train jouera ces quatre sorties pour la première fois devant le modèle : aucune n'a été vue servie.

## 5. État final

- Branche `feat/rendu-verite-2` poussée, sans PR, tête `19972f50` (plus le commit de ce rapport).
- Textes à relire par Jarvis : B771, B38, B772 (écart de forme dit en section 1). Texte **à valider par Matteo** : B780.
- Hors lot, restés ouverts au backlog : B96 (cumuls calculés par le code, proposition à décider avec Matteo), B773 et les
  jugements du modèle seul (B38 P4 et P8), avec la mesure de l'éclaireur v12
  (`results/demo/2026-12-01-eclaireur-consigne-v12/LECTURE.md`, branche feat/consigne-v12).
- Backlog (PR #366, branche docs/backlog-familles) : B38, B771, B772, B780 annotés ; les 7 statuts (9 numéros) et 11 lignes
  de Claudette 1 reportés (B781 à B791) ; deux lignes neuves de ce lot (B792, B793).
