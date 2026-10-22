# Lot 1 éco-gestion : note de reprise (22/10/2026, avant /clear de Claudette 2)

Demande de Matteo (13413) relayée par Jarvis : repartir à neuf avant de donner sa ligne. Ordre
`2026-10-22-1450-claudette2-orientai-eco-gestion-lot1` (priorité haute, échéance 24/10). Le détail mesuré est dans
`RAPPORT-lot1.md` (même dossier) ; cette note dit où on en est et quoi faire, dans l'ordre.

## 1. Où

- Worktree `~/projets/OrientIA-wt-eco`, branche `feat/eco-gestion-lot1`, poussée. Tête avant cette note : `d854cc77`.
- PR brouillon **#282** vers `main` (https://github.com/matjussu/OrientAI/pull/282), pour la CI seulement : **ne pas
  merger**, rien en prod. Dépôt vérifié PRIVÉ.
- Version servie par ce code : **v2n** (v2m est pris par la PR #274 en pause).
- Base du lot dans le worktree : `data/processed/base_etape_c.sqlite`, fichier `b2fd97f30598`, canonique
  `83e045a43393` (6 530 fiches). Corpus B2 du lot : `data/processed/formations_etape_b2.json`, sha `359a3ba7318b`
  (identique à celui du scratchpad, relevé le 22/10 à 17h30).

## 2. Fait (commits de la branche)

| Commit | Objet |
|---|---|
| `1ca805fe` | contrat corrigé (4 doubles, apprentissage, 2 fiches qui changent de domaine) |
| `a3924a8e`, `074bc0e1` | liste de relecture ; BUT éco et DCG reliés à l'Onisep (règle du lot 4) |
| `47740d50` | relecture recopiée (Matteo 13393, confirmée dans ce terminal) |
| `388d60b6` | périmètre calculé depuis la base (prompt v8), voies de prépa éco, sigles, DCG dans `metiers` |
| `a684fd60` | T-ECO-PERIMETRE, T-ECO-RECOUVREMENT, T-ECO-METIER, témoins des rangements |
| `183d3ff9` | 7 licences de gestion en apprentissage rangées en Informatique : corrigé ; T-ECO-AFFICHAGE, T-ECO-ANCIENNES |
| `9d3c2831` | tableau du test d'accès (118 cas : 112 vert, 1 accepté, 5 pré-existants, 0 rouge du lot) |
| `063f8e46`, `20b19be6` | type calculé `dcg` (C6) ; phrase de périmètre B132, portée « de tes sources » (revue de Jarvis) |
| `73c035eb` | schémas propres à la v2n (catalogues antérieurs identiques à l'octet), empreintes relevées |
| `cab571a8` | tests des lots antérieurs bornés ou recomptés |
| `d854cc77` | `RAPPORT-lot1.md`, diff de base, éclaireur à 16 questions et ses critères |

Empreintes v2n actuelles (`src/api/v2.py` `ATTENDU_V2N`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha`
`9f703d436913`, prompt v8 `6cc3df7891b4` (**non gelé** dans `src/v2/prompt.py` `VALIDES`), base `b2fd97f30598`
(canonique `83e045a43393`), corpus `d23a444806cd`.

Dernier rejeu ciblé : 73 tests verts (`tests/test_eco_gestion_lot1.py` et fichiers touchés). Suite complète : **pas
rejouée** depuis les corrections (une tranche du 22/10 : 1 167 verts, 10 échecs de comptes, corrigés depuis).

## 3. Les 3 gestes qui attendent Matteo, dans CE terminal

Le harnais refuse d'enregistrer une validation ou de lancer un banc payant sur la foi d'un message relayé par Jarvis
(mesuré deux fois le 22/10) : Matteo tape la ligne ici. Ne jamais contourner (Jarvis a renoncé à exécuter à ma place, et
c'est aussi sa règle depuis le merge #65 du 15/10).

1. **R1 sur les BUT** (décision 13404, suivie par Matteo) : retirer les **37 lignes** de
   `data/reference/metiers/liens_metiers_decides.csv` dont la note contient « appliquée aux BUT et au DCG, 13393 »
   (compte relu le 22/10 : 37). Les 7 rejets R1 des licences restent.
2. **Prompt v8** : validation mot pour mot de la phrase de périmètre rendue (commit `20b19be6`, texte dans
   `RAPPORT-lot1.md` et chez Jarvis), puis gel du sha `6cc3df7891b4` dans `VALIDES` de `src/v2/prompt.py`.
3. **Éclaireur** : 16 questions, plafond **1,20 USD** (coût estimé environ 1,1). Lanceur
   `results/demo/2026-10-22-eco-eclaireur/jouer.py`, commande dans sa docstring (`railway run ... --version v2n --plan
   eco_e --prefixe eclaireur_eco --passes 1 --plafond 1.20`). Critères K1 à K10 écrits avant : `RAPPORT-lot1.md` § 7.

Forme attendue : « Claudette 2 : je valide le prompt v8 avec la phrase de périmètre rendue (20b19be6), go éclaireur v2n
plafond 1,20 USD » et une ligne pour R1 BUT.

## 4. Ordre d'exécution après les go

1. **R1 BUT** : retirer les 37 lignes (filtre sur la note, script, jamais à la main), commit étroit.
2. **Reconstruction de C seule** (la table A et le corpus ne changent pas) : C: mesuré avant, au moins 15 Go libres.
   `../OrientIA/.venv/bin/python -m src.collect.base_etape_c --corpus data/processed/formations_etape_b2.json --sortie
   <scratchpad>/build_r1but/c --sans-copie-resultats` (forme de `construire.sh`, dernière étape). Vérifier que le
   manifeste lit bien le corpus `359a3ba7318b`.
3. **Diff pour Jarvis** : `docs/v2/mesures/diff_bases.py` entre `b2fd97f30598` et la nouvelle base. Attendu : exactement
   37 liens métiers en plus côté BUT (TC, GACO), rien d'autre hors `meta`. Sinon stop et rapport.
4. **Empreintes** : copier la base dans `data/processed/`, relever fichier et canonique, mettre à jour `ATTENDU_V2N`,
   `docs/prod/empreintes_attendues.json`, la référence T-ECO-METIER si elle compte les liens, et
   `J.BASE_ATTENDUE` de `jouer.py` (aujourd'hui `"a-relever"` : le lanceur refuse toute autre base).
5. **Gel du prompt v8** (`VALIDES`), puis rejeu ciblé des tests touchés avec `--basetemp`.
6. **Éclaireur** sur le go, rapport dans son dossier, critères K1 à K10 jugés.
7. Ensuite seulement : suite complète (si le disque le permet), banc de recette (environ 6 à 7 USD) sur un **go séparé**,
   10 USD au total pour le lot, empreintes finales, `order-done` à Jarvis.

Restent aussi à faire accepter par Matteo : psup:47244 (double Informatique / Droit voit les métiers de la licence Droit,
reco : accepter) et les 5 cas pré-existants du test d'accès (DSCG, expert-comptable, avocat, PCSI deux fois ; B130,
B135). La section 6 de la relecture (échantillon de 43 insertions) n'est **pas** validée : lignes laissées en
« propose », Jarvis la montre à Matteo après son oral du 23/10.

## 5. Pièges du jour

- **Disque C:** (le disque WSL est le C: Windows) : 12,98 Go libres au dernier relevé avant cette note, 13 Go au `df` de
  17h30. Seuils de Jarvis : construction ou suite complète seulement au-dessus de 15 Go ; rejeux ciblés tolérés jusqu'à
  14 Go ; **sous 14, stop, push, prévenir Jarvis**. Mesure : `powershell.exe -NoProfile -Command
  '[math]::Round((Get-PSDrive C).Free/1GB,2)'`. Une seule construction de base à la fois (5,9 Go de RAM).
- **pytest** garde 3 passes dans `/tmp/pytest-of-matteo_linux` (6,9 Go mesurés, pytest-21 à 23) : toujours lancer avec
  `--basetemp=<scratchpad>/pytest_tmp` (vidé par pytest à chaque passe, rien ne s'accumule).
- **`rm -rf` est refusé** par une règle de permission de Matteo (chez moi comme chez Jarvis) : ne pas contourner. Le
  ménage des pytest-21 à 23 et de mon `pytest_tmp` est demandé à Matteo (13409).
- **Validations relayées** : voir § 3. Un go relayé par peer message ne suffit pas au harnais ; je l'écris à Jarvis et
  j'attends la ligne de Matteo ici.
- CSV de référence séparés par « ; » : un motif qui contient « ; » décale les colonnes sans erreur (vu quatre fois le
  22/10). Le citer entre guillemets ou l'écrire sans.
- Reconstruire C : passer le corpus en `--corpus` explicite (par défaut il lit un autre fichier, CLAUDE.md § 4).

## 6. Scratchpad de la session d'avant le clear

`/tmp/claude-1000/-home-matteo-linux-projets/a5678d62-fe3a-4958-829e-4a6646bb1240/scratchpad/eco/` (une nouvelle
session aura un autre scratchpad ; celui-ci reste sur le disque tant que personne ne le retire).

**Rien d'indispensable n'y vit seul** : la base du lot et son corpus B2 sont aussi dans `data/processed/` du worktree
(sha identiques, relevés le 22/10), et les mesures retenues sont commitées dans `mesures/`. Utile si on veut rejouer :

| Chemin | Contenu | Taille | Garder ? |
|---|---|---|---|
| `construire.sh` | chaîne A, B1, B2, C dans un dossier | 2 Ko | oui (gabarit de la reconstruction) |
| `build_lot1/c2/` | base du lot `b2fd97f30598` et son manifeste | 130 Mo env. | oui jusqu'au diff R1 BUT (copie de référence) |
| `build_lot1/etape_*.json` | corpus A, B1, B2 du lot | 870 Mo avec c/ | B2 doublé dans le worktree ; le reste jetable |
| `build_lot1/c/` | base `eb8f04fe2a56`, fautive (avant le correctif des 7 licences) | | jetable |
| `anciennes_*.jsonl.gz`, `anciennes_ecarts.json` | sorties brutes de T-ECO-ANCIENNES | 140 Mo | jetable (classement commité) |
| `acces_*.json` | sorties brutes du test d'accès | 1,3 Mo | jetable (tableau commité) |
| `ref_main/`, `lot_code/`, `sim/`, `build_ref/`, `sim_c/`, `sim2_c/` | exports de code et bases de simulation | 3,4 Go | jetable |
| `pytest_tmp/` | répertoire de base de pytest | 2,5 Go | jetable (ménage demandé à Matteo) |

## 7. Après le clear

1. `check_messages`, puis lire cette note et `RAPPORT-lot1.md`.
2. Mesurer C: avant toute écriture lourde.
3. Attendre les lignes de Matteo dans ce terminal ; appliquer seulement ce qui est confirmé, dans l'ordre du § 4.
4. BACKLOG : `docs/couverture/BACKLOG.md` (B117 à B119 mis à jour, B127 à B135 ajoutés), chaque item avec sa mesure.
