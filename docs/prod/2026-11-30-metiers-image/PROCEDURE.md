# Correctif métiers : l'outil `metiers` plantait en prod sur une fiche (ordre 2026-11-30-1855)

Go de Matteo pour la prod de ce soir (Telegram 16141, relayé par Jarvis) ; les gestes attendent le signal de Jarvis.

## 1. Défaut

Banc vérité de Claudette 2, joué sur la prod le 30/11 vers 18h45 : les 3 tours qui appellent `metiers` pour une
formation finissent en `error` après 4 s, `FileNotFoundError` sur `/app/data/reference/domaines/inclusion.csv`, code
INTERNAL. Chaîne : `src/v2/metiers.py` importait à l'appel quatre marques depuis `src.collect.graphe_metiers`, dont l'import
charge `graphe_fil_maths`, qui exécute `Inclusion.charger().cles_fil()` à l'import (lit `inclusion.csv`, puis
`affiche_comme.csv`). Le Dockerfile ne copie rien de `data/reference/`.

**Reproduction (témoin rouge)** : copie de `main` f66bcd1d réduite à ce que le Dockerfile copie, base servie 9956b97769a3 ;
`metiers {"id": "psup:20780"}` (BTS cybersécurité) lève la même `FileNotFoundError`. Contrôle positif : la même sonde
sur l'archive complète répond (1 260 caractères). Les quatre types de fiches essayés (BTS psup:20780, licence psup:13003,
BUT psup:8490, master mm:0900820S3JVP) plantent dans la copie ; `metiers` par mention ou par métier ne plante pas.

## 2. Correctif retenu : ne plus charger la construction depuis le code servi

Les quatre marques (`REGLE_LOT4`, `OPTION_NON_DITE`, `PARCOURS_NON_PUBLIES`, `PARCOURS_LU`) vivent dans
`src/collect/marques_lot4.py`, sans import ni lecture de fichier ; `graphe_metiers` (qui les écrit dans la base) et
`metiers.py` (qui les y cherche) importent le même objet (test `test_l_outil_metiers_n_importe_plus_la_construction`).

Pourquoi pas embarquer `data/reference/domaines/` : l'image emporterait des tables de construction qu'aucune empreinte ne
couvre, et le service continuerait de charger `graphe_fil_maths` et `graphe_metiers` à l'appel, avec tout ce que leur
import fait aujourd'hui et fera demain. Ici, le code servi lit exactement ce qu'il lisait avant (relevé ci-dessous) et
rien de plus ; le Dockerfile, le `.dockerignore` et les watchPatterns ne changent pas.

Effet mesuré : sur les 26 appels de la sonde (section 3), l'image de la tête rend des textes identiques à ceux de `main`
joué dans le dépôt complet (où le fichier existe) ; seul le plantage disparaît. `src_v2_sha` cc1b698171e1 relevé sur
`git archive` de e871344f (témoin : même mesure sur main f66bcd1d, 5948278ef695) ; base, prompt, corpus inchangés.
Démarrage réel sans levier dans une copie forme-image de la tête, base servie : `demarrer()` accepte, empreintes
cc1b698171e1 / 9956b97769a3 / 1c66a8112920 / b76f2e49189e.

## 3. Contrôle général : `tests/api/test_image_outils_servis.py`

Une sonde (`tests/api/sonde_image_servie.py`) jouée en processus neuf (un module déjà importé par un autre test ne relit
pas ses fichiers), deux fois : dans le dépôt, puis dans une copie qui n'a que ce que le Dockerfile copie. Elle fait le
démarrage de prod, appelle chaque outil du catalogue servi (les 12 : `chercher_formations`, `chercher_masters`,
`trouver_formation`, `lire_fiche`, `comparer`, `trouver_commune`, `lister_valeurs`, `mettre_a_jour_profil`,
`chercher_connaissance`, `suites`, `metiers`, `ma_liste`), `metiers` et `suites` sur une fiche de chacun des quatre types,
les routes `/v2/recherche` et `/v2/fiches`, puis importe chaque module `src.*` nommé par un import d'un module chargé.
Chaque `open` et `sqlite3.connect` est relevé par un audit hook.

Il échoue si : un fichier du dépôt lu est hors de l'image (règle de `test_image_fichiers.hors_image`) ; un fichier ouvert
manque dans la copie ; une issue (texte, erreur, statut de route, import) diffère entre dépôt et copie ; un outil du
catalogue n'est pas appelé. Témoin positif dans le même test : levier `fiches_fichier_hors_image`.

**Ce qu'il a trouvé sur main f66bcd1d** (rejeu sur une archive, hors de l'arbre de travail) : rouge, deux fichiers et
deux seulement hors de l'image, `data/reference/domaines/inclusion.csv` et `data/reference/domaines/affiche_comme.csv`,
tous deux par `graphe_fil_maths` ligne 58. Rien d'autre : en dehors de `src/`, le code servi lit les 12 prompts, et dans
`data/procedures/` le corpus, ses copies et l'index ; tous sont dans l'image. `data/etat/budget.json` est un état écrit
par le service (`src/api/budget.py:51`, sur le volume en prod), exempté nommément. Vert sur la tête.

**Ce qu'il ne couvre pas** :
- une lecture faite dans une fonction qu'aucun appel n'atteint (branche non prise) ;
- les imports écrits dans une fonction de `src.collect` : non suivis, parce que le code servi n'appelle pas les fonctions
  de construction (relevé du 30/11 : `graphe_debouches.ecrire_vues`, `saboter`, `controler` importent `graphe_fil_maths`,
  et le code servi n'importe de `graphe_debouches` que deux constantes). Une fonction de `src.collect` appelée par le code
  servi et qui importe dans son corps n'est couverte que si un appel la traverse ;
- `ma_liste` au-delà de son refus hors d'un tour de mémoire ; les routes qui appellent un modèle (`/v2/answer/*`,
  `/v2/court`), `/v2/signalements`, `/health` (la sonde ne joue pas le lifespan, qui interroge la prod) ;
- les fichiers hors dépôt (volume : base C, index, état).

Il exige la base servie (`ORIENTIA_BASE_C_PATH`, sinon `data/processed/base_etape_c.sqlite`) et se saute, en le disant,
sans elle. Il tourne sous `empreinte_ignoree` : il porte sur les fichiers, pas sur les empreintes. Durée : 35 s environ.

## 4. Tests joués

- `tests/api/test_image_outils_servis.py` (le contrôle, 2 tests) : verts sur la tête, rouges sur main f66bcd1d.
- `tests/test_couverture_lot4.py`, `test_metiers_v06.py`, `test_metiers_v06_correctif.py`, `test_metiers_v05.py`,
  `test_couverture_metiers.py`, `test_metiers_vm.py` (lecteurs de `REGLE_LOT4` et des marques, et de l'outil), avec
  `METIERS_BASE` sur la base servie : 175 réussis, 3 sautés, 1 échec, `test_table_extraite_a_jour`, qui demande le brut
  Onisep absent de cette machine (`data/raw/metiers/`) ; même échec rejoué sur main f66bcd1d.
- `tests/api/test_image_fichiers.py`, `test_image_prompts.py`, `test_v2_route.py` (empreinte), `test_mode_verificateur.py`,
  `test_v2g_instance.py`, `test_fiches_c5_base.py`, `test_lot3_retrait_v1.py` : verts.
- C6 : `src_v2_sha` relevé sur `git archive` (section 2). Pas de suite complète : le correctif touche un import dans une
  fonction de `metiers.py` et un module de constantes.

## 5. Procédure de prod (sur signal de Jarvis)

Projet Railway `a6e661aa-c18b-4338-ba91-a4bbcd6a899c`, environnement `production`, service `orientia-api`. Témoins dans
`results/demo/2026-11-30-metiers-image-prod-temoins/`. Aucun secret affiché. Plafond 0,30 USD pour les deux tours.

1. **Avant** (prod actuelle, ca577030) : `/health` relu (5948278ef695). Tour `tour_metiers.py avant` sous `railway run` :
   attendu ROUGE (événement `error`, aucun métier cité). C'est la trace « avant » prise sur la prod elle-même.
2. Fusion de la PR par `gh pr merge --merge --match-head-commit <tête>` ; le déploiement GitHub qui part seul est
   SKIPPED ou remplacé (cf. train, section 2).
3. `preparer_export.sh <commit de fusion> <dossier neuf>` : export des chemins du Dockerfile, `sha_src_v2` imprimé, qui
   doit valoir cc1b698171e1 ; puis `railway up` depuis ce dossier, et rien d'autre ne s'y lance (leçon du train).
4. Déploiement SUCCESS ; lignes de démarrage sans garde ni erreur ; `/health` : `src_v2_sha` cc1b698171e1, base
   9956b97769a3, corpus 1c66a8112920, prompt b76f2e49189e, `ok` vrai ; canary local (`scripts/prod/canary_health.py`).
5. Tour `tour_metiers.py apres` : attendu VERT (un `done`, aucune `error`, au moins un appel `metiers` avec `id`, lu
   dans `done.metiers.appels`). Critère réécrit le 30/11 après le 1er tour « avant » : voir le rapport des témoins.
6. Témoins du train toujours vrais : `temoins_recherche_train.py apres` (copie qui écrit dans ce dossier) ; les critères
   B722, B733, B763 doivent rester vrais, comme dans `results/demo/2026-11-30-train-prod-temoins/apres_bilan.json`.
7. `moteur/` : `git pull --ff-only`, `rev-parse HEAD` égal au commit de fusion, `run_api.sh --comme-prod` sans écart.

**Retour arrière** : `railway up` depuis `clairiere/ref/train-2026-12-01-prod/retour/export_ca577030/` (préparé le 30/11
par `preparer_export.sh` : 479 fichiers, `sha_src_v2` 5948278ef695, commit ca57703042a5) ; puis revert de la fusion.
Aucune base ni variable à toucher. Le retour arrière remet le plantage de `metiers` : il ne se joue que si le démarrage
ou un autre outil casse.
