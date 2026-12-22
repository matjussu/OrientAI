# OrientAI (dépôt OrientIA) : backend de l'assistant d'orientation

Assistant d'orientation pour lycéens et étudiants, chaque chiffre vérifiable dans une source officielle. Python 3.12,
FastAPI sur Railway, modèles Mistral (point d'accès UE) ; le cerveau (GLM 5.3) est servi par Mistral depuis le
24/11, Scaleway (Paris) en secours. Le front est un autre dépôt (`~/projets/clairiere/site`, dépôt GitHub `OrientAI_Platform`,
Next.js sur Vercel). Réécrit le 28/09/2026 (ordre 2026-09-28-1525, lot 1) : l'ancien fichier décrivait l'état d'avril.

## 1. Statut (01/12/2026, 11h53)

- **B784 en prod depuis le 01/12 à 11h52 Paris** (`docs/prod/2026-12-01-verite-b784/RAPPORT.md`, ordre
  2026-12-01-0950, option A de Matteo 16191 ; fusion de #374 `169226ec`, **déploiement Railway `5d4650bb` lancé seul
  par la fusion**, `src_v2_sha` 1df4e873b122, consigne, base et corpus de la v2x inchangés) : `lire_fiche` dit
  l'effectif inconnu des parts de 2023 et 2024 des fiches à 0 admis en 2025 (54 fiches). B714 fermé par la mesure, sans
  code. Témoins : /health, canary local, démarrage sans garde ni erreur, `lire_fiche psup:10891` 0 ligne avant et 1
  après. **Une fusion sur `main` peut désormais déployer seule** (rapport, section 4 ; ce qui la déclenche, mesuré :
  section 7). Retour arrière : section 5 du rapport (export de `c9ede76b`, `railway up` avec `--path-as-root`, non
  joué). L'export est dans `ref/train-verite-2026-12-01/export_c9ede76b/` (482 fichiers, `sha_src_v2` b9a222bd037c
  recalculé le 01/12) ; le dossier que cite le rapport, `ref/verite-b784-2026-12-01/`, est vide le 01/12 à 12h20.
  La prod est depuis le déploiement `e152fad3` (fusion de #373 `78986780`, créé à 12h02, SUCCESS et /health
  inchangé relus par Jarvis à 12h08) : même code, redéployé par la fusion (section 7).

- **Train « vérité » en prod depuis le 01/12 à 09h03 Paris, version v2x** (`docs/prod/2026-12-01-train-verite/`,
  procédure section 6, rapport section 13 ; ordre 2026-12-01-0832, go de Matteo 16179, décisions 16166 à 16177 ; fusion
  de #371 `c9ede76b`, déploiement Railway `fedc95b9` par `railway up`, `src_v2_sha` b9a222bd037c, consigne v12 VALIDÉE
  4e8134864012, base NEUVE 06178b961537 / ca11f5e2d50d dans `data/embeddings/base_c_20261201_verite/`, corpus inchangé) :
  taux d'accès dit par la phrase validée (Parcoursup et masters), B765, B711, B490, B496, B510, B647, rendus vérité 2 et
  3 (B771/B794, B38, B772/B795), définition de « formation sélective » (B780, fin simple). Témoins : /health et canary
  verts, démarrage sans garde ni erreur, T1 rouge avant et vert après, 0,39 USD
  (`results/demo/2026-12-01-train-verite-prod-temoins/RAPPORT.md`). Retour arrière : variable remise sur
  `base_c_20261201_train/`, puis `railway up` de `ref/metiers-image-2026-11-30/export_71c8bdff/`, puis revert de
  `c9ede76b`. **Depuis B784 (01/12, 11h52), ce retour arrière retire aussi B784**, servi sur ce code ; le revert de
  `c9ede76b` sur un `main` qui porte `169226ec` n'a pas été essayé, et à CI verte il déploierait seul (section 7).

- **Correctif métiers en prod depuis le 30/11 à 19h24 Paris** (`docs/prod/2026-11-30-metiers-image/`, ordre
  2026-11-30-1855, go de Matteo 16141 ; fusion de #368 `71c8bdff`, déploiement Railway `3d937b1a` par `railway up`,
  `src_v2_sha` cc1b698171e1, base, prompt et corpus du train) : `metiers` appelé sur une fiche plantait
  (`inclusion.csv` absent de l'image, B749). Garde : `tests/api/test_image_outils_servis.py` (fichiers lus par le code
  servi contre l'image). Témoins : `results/demo/2026-11-30-metiers-image-prod-temoins/RAPPORT.md`. Retour arrière :
  `railway up` de `ref/train-2026-12-01-prod/retour/export_ca577030/`, puis revert de `71c8bdff`.

- **Train du 01/12 en prod depuis le 30/11 à 13h37 Paris** (`docs/couverture/train-2026-12-01/RAPPORT.md`, ordre
  2026-11-30-1300, go de Matteo 16121 ; fusion de #364 `ca577030`, déploiement Railway `64c51df1` par `railway up`,
  `src_v2_sha` 5948278ef695, base NEUVE 9956b97769a3 / fa27712ecab1 dans `data/embeddings/base_c_20261201_train/`,
  prompt et corpus inchangés) : B733 (nom Parcoursup des programmes d'une même école), B722 (liste rangée par places),
  B763 (`trouver_formation` lit le nom Parcoursup), B704, B725, B724, B743, et #361 (garde de version), jamais servie
  avant. Témoins : /health et canary verts, lignes de démarrage sans garde ni erreur, outils discriminants avant/après
  par `/v2/recherche`, 3 tours réels verts (0,19 USD) (`results/demo/2026-11-30-train-prod-temoins/RAPPORT.md`).
  Retour arrière : variable remise sur `base_c_20261119_v3b/`, puis `railway up` d'un `git archive` de a8f8cbfe
  (21a18aa8 si le démarrage est en cause), puis revert de `ca577030` (section 5 du rapport des témoins).

- **B685 en prod depuis le 25/11 à 08h38 Paris : un Mistral principal muet ou lent bascule chez Scaleway**
  (`docs/fiabilite/b685/`, ordre 2026-11-24-1805, phrase de Matteo du 25/11 et sa réponse « Fusionner » sur la CI
  aveugle ; fusion de #356 `21a18aa8`, déploiement Railway `ec99a5ef` par `railway up`, `src_v2_sha` ce6cfdaf490a
  inchangé, celui de B589). Le cerveau chez Mistral passe en flux : muet 15 s, sous 20 jetons par seconde sur 20 s de
  temps actif ou sous 10 sur 60 s réelles, il bascule, et le reste du tour va chez Scaleway. Témoins : /health (blocs
  `silence_s` et `debit`) et canary verts, 1 tour réel dont les 3 appels Mistral portent `premier_octet_s`
  (`results/demo/2026-11-25-b685-prod-temoins/RAPPORT.md`). Retour arrière : revert de `21a18aa8`. Surveillance : les
  bascules pour lenteur se comptent à part (B706).

- **Cerveau chez Mistral, Scaleway en secours appel par appel, depuis le 24/11 à 12h05 Paris** (`docs/prod/PROCEDURE-cerveau-mistral.md`,
  ordre 2026-11-24-0720, go de Matteo 15952, 15963 et phrase du 24/11 ; fusions de #350 `0289e080` et #351 `1b9f37f4`,
  déploiement Railway `68cdc6c8` par `railway up`, `src_v2_sha` 48e853905c25 inchangé ; `ORIENTIA_CERVEAU=mistral`,
  `ORIENTIA_CERVEAU_SECOURS=scaleway`). Pourquoi : 0,042 USD par question contre 0,106 chez Scaleway, aux mêmes jetons
  (B683). Témoins : /health et canary verts, 4 tours dont **1 à l'échéance** (Mistral lent à midi, 171 s sur un appel) ; Mistral gardé par Matteo (15986) après un 4e tour de 132,6 s (raisonnement de 23 000 jetons) ; prix réaliste à trafic clairsemé 0,074 USD par question, cache froid (B683)
  (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`) ; **surveillance de la semaine ouverte**, seuils (a) à
  (d) de la procédure, section 6. Un Mistral lent ou muet ne basculait pas (P1) jusqu'à B685, le 25/11. Retour arrière sans code : section 5.
  Site : Confidentialité « Mistral rédige, Scaleway en secours » (OrientAI_Platform #195, `5045ae81`).

Mises en prod antérieures (v2f du 01/10 à v2v du 02/11) et leurs retours arrière : `docs/prod/HISTORIQUE-mises-en-prod.md`.

- **Le v1 est retiré depuis le 01/10/2026** (lot 3, décision de Matteo 11043, PR #211) :
  - `/answer` et `/answer/stream` rendent 410 ;
  - le serveur ne charge plus le pipeline v1, et ne construit aucun client Mistral hors UE.
  - Le code du v1 (`src/rag/`) reste : le v2 en garde le filtre de sujet, et les bancs le rejouent.
  - Les fichiers du v1 sur le volume restent jusqu'au 31/10.

## 2. Par où reprendre

1. `results/jarvis_analyse_2026-09-05/REPRISE.md` : journal de reprise, le plus récent en haut.
2. `docs/cerveau/README.md` puis `docs/cerveau/CONTRAT-cerveau.md` : le plan du cerveau v2 (fait foi en cas d'écart) ;
   `docs/forme/` pour la forme des réponses (contrat et rapport du lot B).
   `docs/panneau/` pour le lot du panneau (fiche en panneau, « Mes possibilités », route `GET /v2/fiches`).
3. `docs/prod/` : contrat de la mise en prod, interface back/front, mesures.

## 3. Carte du dépôt

| Chemin | Contenu |
|---|---|
| `src/api/` | serveur FastAPI : `/health`, `/v2/answer/stream` (le v2), `/answer` et `/answer/stream` en 410 depuis le lot 3 |
| `src/v2/` | cerveau v2 : pipeline 4 étages, outils, profil, vérificateur, mémoire des conversations |
| `src/base_c/` | outils de la base SQLite C (`data/processed/base_etape_c.sqlite`, hors git) |
| `src/rag/` | pipeline v1 ; le v2 en garde le filtre de sujet (`ScopeClassifier`) |
| `src/eval/` | instruments de mesure (`multiversion` = lanceur des bancs, gates F, G5, G6) ; le v2 en importe des modules |
| `src/collect/` | construction de la donnée (`python -m src.collect.pipeline_donnee`) |
| `data/procedures/` | corpus de procédures sourcées de l'étape 6 (suivi) |
| `docs/cerveau/`, `docs/prod/`, `docs/forme/` | contrats vivants ; `docs/archive/` : l'historique d'avril à juillet |
| `results/` | rapports et traces de chaque banc |

## 4. Fichiers porteurs (ne pas modifier sans contrat)

- `docs/cerveau/etape*/prompt_conseiller_v*.txt` et `docs/cerveau/forme/prompt_conseiller_v4.txt` (le prompt de
  prod) : **lus par le code** (`src/v2/prompt.py`, dictionnaire `CHEMINS`), sha256 figés ; un octet changé et le v2
  refuse de démarrer. Le prompt v2.1 est refusé (Matteo, 10889).
- **Tout prompt lu au démarrage doit figurer dans le `Dockerfile` (COPY) ET dans le `.dockerignore` (ligne `!chemin`)**.
  `prompt.py` lit tous les prompts de `CHEMINS` à l'import : un seul fichier absent de l'image coupe tout le v2
  (incident du 01/10, 9 min 18 s, REPRISE entrée de 20h15). `tests/api/test_image_prompts.py` le garde pour les
  prompts de `CHEMINS`, et pour eux seulement ; les autres fichiers lus au démarrage n'ont pas été inventoriés contre
  l'image (non vérifié). Les
  tests lisent le dépôt, pas l'image : le témoin reste une image construite qui démarre (`docker build` puis `/health`).
- `data/processed/formations.json` (sha `2e4276e6155b`) : corpus de la prod v1, ne pas toucher.
- `data/processed/base_etape_c.sqlite` : empreinte canonique `3e14bdda5f3d` (fichier `76d1a9dd51df`) depuis les
  domaines, marche M1, en prod depuis le 03/10 à 15h04 (`docs/domaines/m1/`, merge b51087c6, déploiement
  e66ef565, volume `base_c_20261003_m1/`) ; avant `8d8779ae7e31` (socle des
  débouchés, `docs/debouches/socle/`, en prod le 03/10) et `6e6200d75985` (correctif des bachelors du 02/10) ;
  reconstruite par `python -m src.collect.pipeline_donnee`.
- `prompts/persona_conseiller_v1.txt` : lu par `src/agents/hierarchical/empathic_agent.py`.
- **Reconstruire la base C : le corpus d'entrée d'abord.** `python -m src.collect.base_etape_c` lit par défaut
  `data/processed/formations_etape_b2.json`, qui peut différer de celui de la base servie (un worktree du 13/10 avait
  116ea8... au lieu de 034c48...) : la base reconstruite perd alors des faits sans erreur. Lire `entrees.corpus` du
  manifeste de la base servie, passer ce fichier en `--corpus`, et prouver par un diff table par table
  (`docs/v2/mesures/diff_bases.py`) que seuls les ajouts voulus apparaissent.
- `docs/sprint10-E-raw-results-2026-04-29.jsonl` et 3 autres `.jsonl` de `docs/` : lus par des tests et des scripts
  (`docs/prod/mesures/inventaire_menage_2026-09-28.md`, section 3). Un test ignoré parce que son fichier a bougé est un
  faux vert.
- Empreintes du cerveau servi : `docs/prod/empreintes_attendues.json` ; en changer une, c'est servir autre chose que ce qui
  a été mesuré.

## 5. Tests

```bash
cd ~/projets/clairiere/worktrees/moteur-<nom> && .venv/bin/python -m pytest tests/<fichier> -q   # ciblé, hors ligne par défaut
V3B_SUITE_SORTIE=<dossier jetable> docs/catalogue/v3b/construction/suite_locale.sh   # suite complète, une fois, à la fin
ORIENTIA_TESTS_RESEAU=1 .venv/bin/python -m pytest tests/...        # adhésion : appels réels (Haiku, Mistral), payants
```

- Suite complète en local : par ce lanceur (un processus par fichier, gardes mémoire et disque), pas par `pytest tests/` d'un
  seul processus. `V3B_BASE_FINALE` et `V3B_CATALOGUE_DIR` désignent la base et le catalogue ; par défaut, ceux du 19/11
  (en-tête du script), pas la base servie.
- Mesure du 28/09, réseau coupé (`unshare -rn`) : 3 812 réussis, 44 ignorés, 0 échec, 74 s.
- Sans adhésion, aucun test n'appelle le réseau ni ne lit `.env` ; `tests/test_hors_ligne.py` le garde.
- `OFFLINE_JUDGE_TESTS=1` (posée par la CI) l'emporte toujours sur l'adhésion.
- Chaque garantie livrée a son test de falsification (levier `ORIENTIA_SABOTAGE_*`, jamais posé en prod).
- Références hors dépôt : lues par `src/chemins.py` seulement (`CLAIRIERE_REF`, défaut `~/projets/clairiere/ref`).
  Absente en local, le test échoue ; en CI GitHub, il est sauté et compté en fin de run (`tests/references.py`).

## 6. Mesurer (bancs, juge, budget)

- Lanceur : `python -m src.eval.multiversion run|juger|rapport` ; versions dans `src/eval/multiversion/versions/`.
- Chaque étape : contrat écrit avant le code, règle de décision, budget, gates (F, G5, G6), rapport dans `results/`.
- **Aucun banc payant, aucun juge, aucun rejugement sans go de Matteo relayé par Jarvis.** Le juge tourne en `claude -p`
  par un `judge_v2/juge_stdin.sh` écrit dans le dossier du tag (ex. `results/multiversion/2026-09-26_v2e4/`), qui
  refuse une `ANTHROPIC_API_KEY` dans l'environnement.
- Ne jamais sourcer `.env` dans un shell : il contient des clés. La version v2 lit seulement `MISTRAL_API_KEY`.

## 7. Prod et déploiement

- Tout geste de prod (Railway, Vercel, variables, volume, déploiement) se fait sur go de Matteo, par Jarvis ou sur
  délégation nommée. Plan et témoins : `docs/prod/CONTRAT-prod.md`.
- Une seule instance et `--workers 1` : la mémoire des conversations du v2 vit dans le processus.
- Lancer Claire en local à l'identique de la prod : `scripts/run_api.sh --comme-prod` depuis `~/projets/clairiere/moteur`
  (reflet de la prod, règle du 28/11). Au démarrage hors Railway, la garde de version (`src/api/garde_version.py`)
  journalise commit, branche, base, et avertit si la branche n'est pas `main` ou si une empreinte ou un réglage
  diffère du `/health` de prod.
- Canary : `.github/workflows/canary-answer.yml` lit `/health` et compare le bloc `v2` à
  `docs/prod/empreintes_attendues.json` (le v1 n'est plus vérifié depuis le lot 3) ; rouge s'il n'est pas armé, et rouge
  si le contrôle de clé (bloc `mistral_cle`) dit la clé Mistral refusée.
- **Ce qui fait déployer une fusion sur `main`, mesuré le 01/12** (`railway deployment list --json` et
  `gh api repos/<dépôt>/commits/<sha>/check-runs`, lus le 01/12 vers 12h20, ordre 2026-12-01-1205). Chaque fusion crée
  un déploiement Railway, qui est ensuite :
  - sauté, « CI check suite failed », quand la CI GitHub du commit échoue : fusions de #361 (a8f8cbfe, 28/11), #364
    (ca577030, 30/11) et #368 (71c8bdff, 30/11), pytest en échec sur les trois (raison de l'échec non lue) ;
  - sauté, « No changes to watched files », quand aucun commit apporté par la fusion ne touche un fichier surveillé :
    #366, #367, #369, #372, #375, qui ne touchent que `docs/`, `results/` et `CLAUDE.md` ;
  - lancé sinon, après la CI : #371 (c9ede76b, 407acece, remplacé 28 s après par le `railway up` fedc95b9), #374
    (169226ec, 5d4650bb SUCCESS) et #373 (78986780, e152fad3 SUCCESS, même code redéployé). La tête de #373 ne changeait
    que `docs/couverture/BACKLOG.md`, mais sa branche portait une fusion de `main` (3e1dc86f) dont le diff touchait
    `src/` et `tests/`.
  - **Non établi** : la liste des fichiers surveillés (réglage du service Railway, aucun `railway.json` dans le dépôt)
    et la règle exacte de comparaison. Ce qui précède est l'accord des 11 fusions avec la lecture « chaque commit apporté,
    contre son premier parent ».
- Conséquences :
  - une fusion à CI verte qui touche `src/` EST le geste de prod : base au volume et variable (`--skip-deploys`) AVANT
    la fusion, jamais après ;
  - une PR de documents peut redéployer si sa branche contient une fusion de `main` : recréer la branche depuis `main`
    plutôt que d'y fusionner `main`, sinon prévenir que la fusion redéploiera ;
  - les procédures qui disent « la fusion ne déploie pas » (`docs/catalogue/apres-prepa/PROCEDURE-prod-lot-a.md`,
    `docs/catalogue/revue/PROCEDURE-prod-moteur-relecture.md`, `docs/catalogue/v3b/PROCEDURE-prod-v3b.md`,
    `docs/catalogue/train1/PROCEDURE-prod-train1.md`, `docs/memoire/PROCEDURE-prod-v2w.md`,
    `docs/fiabilite/b685/PROCEDURE-prod.md`) le disaient d'une CI en échec ou qui ne démarrait pas, à leur date (non
    revérifié ici) : historique, à ne pas recopier.
- `railway up` d'un export, lancé hors de son dossier : `railway up <export absolu> --path-as-root -p <projet> -e
  production -s orientia-api --ci`. Sans `--path-as-root`, l'archive part avec la racine du dossier courant et le build
  échoue (a10a635f, 01/12, `docs/prod/2026-12-01-verite-b784/RAPPORT.md`, section 4). La forme avec l'option n'a pas
  encore été jouée.
- Les exports de retour arrière vivent dans `~/projets/clairiere/ref/`, sur ce PC seulement (B807). Relire leur
  `sha_src_v2` avant de s'en servir.
- Moniteurs externes (UptimeRobot) : ils cherchent `"v2":{"ok":true,` et `"mistral_cle":{"actif":true,"ok":true,` dans
  le JSON brut de `/health`. Ne pas changer l'ordre des clés de ces blocs : `tests/api/test_lot3_retrait_v1.py` le garde.

## 8. Git

- Branches `feat/`, `fix/`, `chore/`, `docs/` ; commits conventionnels ; jamais de push sur `main`, merge par
  `gh pr merge` après un `merge-approval` de Jarvis, tête vérifiée. Ce message trace le go de Matteo pour un bug, un refacto,
  la sécurité ou un changement de comportement ; pour la doc, le chore, les tests purs et l'outillage, l'audit de Jarvis
  suffit (Matteo, 13/05). Une fusion qui déploie (section 7) reste un geste de prod, sur go de Matteo.
- Commits étroits (`git add <chemins>`). Toute opération sur `.git` (réécriture, suppression de branche ou d'étiquette,
  remote) s'annonce avant au peer.
- Branches non mergées : archivées en étiquettes `archive/<nom>` (27 au 28/09), puis supprimées.
- PR empilée : re-cibler sa base sur `main` avant de la merger (4 PR mergées dans une autre branche n'ont jamais atteint
  `main`).

## 9. Confidentialité

Dépôt **public** (`matjussu/OrientAI`) depuis le 04/12/2026 vers 12h18 UTC, par décision de Matteo (16494 : « pour les
repo en public c'est moi, ne touche pas »). Historique : public jusqu'au 28/09/2026, privé du 28/09 (go 10964) au
04/12. Dernier scan gitleaks connu de l'historique : 28/09 (Jarvis, `docs/prod/CONTRAT-prod.md`) ; les commits suivants
n'ont pas été scannés.

- La visibilité est l'affaire de Matteo seul : aucun agent n'y touche.
- Tout ce qui est poussé est lisible par tous, commits, textes de PR et extraits de journaux compris. Aucun secret,
  aucune donnée personnelle. D'un journal de prod, ne citer que des comptes et des durées : jamais un `request_id`,
  jamais le texte d'un élève.
- Relire `gh repo view --json visibility` avant un push n'est plus une garde : la règle ci-dessus vaut quelle que soit
  la visibilité, puisque le dépôt est public.

## 10. Historique

L'état d'avril à juillet (Run F+G, matrice 7 systèmes, stratégie V2 et RAFT, observabilité Langfuse et Ragas de mai,
ADR-001 à 015) est dans `docs/archive/` et `docs/DECISION_LOG.md` (60 ADR, jusqu'à ADR-066). Ce n'est plus la méthode.
