# B784 en prod, et B714 fermé par la mesure (ordre 2026-12-01-0950)

Option A de Matteo (Telegram 16190 et 16191) : corriger les défauts de vérité encore ouverts, mettre en prod, puis
pause. Lignes de backlog : `BACKLOG-lignes.md` (numéros donnés par Jarvis : B804 et B805, reportés par Claudette 2).

## 1. Ce qui est servi

| Empreinte | Avant (fedc95b9, c9ede76b) | Après (5d4650bb, 169226ec) |
|---|---|---|
| version | v2x | v2x |
| `src_v2_sha` | b9a222bd037c | **1df4e873b122** |
| `prompt_fichier_sha` | 4e8134864012 | 4e8134864012 |
| base | 06178b961537 / ca11f5e2d50d | inchangée |
| corpus | 1c66a8112920 | inchangé |

Code seul : base, volume et variables inchangés. Seule différence d'image entre c9ede76b et la tête de `main`
d8ae4250 : `src/v2/outils.py` et `src/api/v2.py`. Mesure : `diff -rq` des deux exports par les chemins du Dockerfile,
482 fichiers chacun. #372, fusionnée après #374, ne touche que `docs/`, `results/` et `CLAUDE.md`, qui n'entrent pas
dans l'image.

## 2. Déroulé (01/12, heures de Paris)

| Heure | Geste | Mesure |
|---|---|---|
| 11h4x | Fusion de #374 par Matteo (16200), puis de #372 | `main` : 169226ec, puis d8ae4250 |
| 11h47:58 | **Déploiement 5d4650bb lancé SEUL par la fusion** (commit 169226ec, branche `main`) | `railway deployment list --json` relu par Jarvis à 11h53 : SUCCESS |
| 11h48:09 | 1467870f (commit d8ae4250, #372) | SKIPPED, « No changes to watched files » |
| 11h49 | Mon `railway up` refusé par le classifieur de mon harnais : rien n'est parti | `/health` encore b9a222bd037c (build de 5d4650bb non fini) |
| 11h51:41 | `railway up` de Jarvis avec l'accord de Matteo (16203), avec la ligne que je lui avais donnée | **FAILED** au build, sans effet sur ce qui est servi (section 4) |
| 11h52:07 | Démarrage de 5d4650bb | ligne `v2 prêt` : v12, 4e8134864012, 1df4e873b122, 06178b961537, 1c66a8112920 ; aucune ligne de la garde, aucune erreur (lignes stderr d'uvicorn, toutes INFO) |
| 11h53:07 | `/health` | ok, v2x, 1df4e873b122, 4e8134864012, 06178b961537 / ca11f5e2d50d, 1c66a8112920 ; clé Mistral valide |
| ~11h54 | Canary local (`scripts/prod/canary_health.py`) | VERT, « version v2x, empreintes conformes » |
| 11h54:37 | `moteur` en avance rapide sur d8ae4250, base reliée inchangée, `run_api.sh --comme-prod` | garde de version : empreintes identiques à la prod ; aucun écart de réglage. Serveur arrêté par son PID |

**La prod sert 169226ec, construit par Railway depuis le dépôt, pas depuis mon export.** Jarvis a vérifié que
l'export de d8ae4250 est identique à `git archive d8ae4250` pour `src/` et le Dockerfile.

## 3. Témoin

Aucune route ne rend la sortie de `lire_fiche` (`/v2/recherche` ne sert que `trouver_formation` et
`chercher_formations` ; `/v2/fiches` rend des données structurées). Témoin gratuit, en deux maillons, retenu par
Jarvis (pas de tour réel) :

1. `/health` : `src_v2_sha` b9a222bd037c avant (11h49), 1df4e873b122 après (11h53). L'empreinte couvre
   `src/v2/outils.py`, où vit le correctif.
2. `lire_fiche psup:10891` (detail), joué hors ligne avec la base servie, sur une copie de chaque export : **0 ligne**
   « Aucun admis en 2025 : … » sur c9ede76b, **1 ligne** sur 1a39bec1 et sur d8ae4250.

Tests (base servie reliée, PR #374) : 34 sur 34 dans `tests/test_train_verite.py`, dont les deux de B784, rouges sur
c9ede76b ; 45 fichiers qui lisent `lire_fiche` ou le registre des leviers, verts ; balayage complet de `lire_fiche`
(`test_v2_lotC`, toutes les fiches en detail) vert, 928 s. Non joués : 4 fichiers de construction de base (75
`FileNotFoundError`, données brutes absentes du worktree ; disque C: à 14 Go, sous le seuil de 15).

## 4. Ce qui change dans la procédure

- **Une fusion sur `main` a déployé seule.** Ce matin, la fusion de #371 avait été SKIPPED, et la procédure reposait
  sur « une fusion ne déploie pas, le `railway up` d'un export le fait ». Ce n'est plus vrai le 01/12 à 11h47. Cause
  non établie : une hypothèse de Jarvis est que la CI de la PR, redevenue verte, ne fait plus sauter le déploiement.
  Conséquence pour les prochains lots : la fusion EST le geste de prod. Tout ce qui doit précéder le code servi
  (base au volume, variable posée avec `--skip-deploys`) doit être fait AVANT la fusion.
- **Le retour arrière change aussi.** `fedc95b9` est REMOVED : on ne revient pas en un clic. Un revert de 169226ec sur
  `main` redéploierait probablement de lui-même ; c'est **non établi**, à vérifier le jour venu.
- **La ligne de `railway up` que j'avais donnée était fausse.** Lancée depuis `~` avec le chemin de l'export en
  argument, sans `--path-as-root`, elle a envoyé une archive dont la racine était `projets/` ; Railpack ne trouve
  rien, le build échoue (a10a635f). `railway up --help` (CLI de ce PC) : `--path-as-root` « Use the path argument as
  the prefix for the archive instead of the project directory ». Forme à utiliser, **non encore jouée** :

  ```
  railway up <export absolu> --path-as-root -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --ci
  ```

**Rectificatif du 01/12 après-midi** (Claudette 2, ordre 2026-12-01-1205 ; `railway deployment list --json` et
`gh api repos/<dépôt>/commits/<sha>/check-runs`, lus vers 12h20) :
- La fusion de #371 n'a pas été SKIPPED. Elle a créé le déploiement 407acece (motif « deploy »), REMOVED 28 s après au
  profit du `railway up` fedc95b9.
- Les fusions SKIPPED du 28/11 et du 30/11 qui touchaient `src/` (#361, #364, #368) portent la raison « CI check suite
  failed », et pytest est en échec sur ces trois commits. Les fusions à CI verte qui touchent `src/` ont déployé (#371,
  #374). L'hypothèse de Jarvis est donc cohérente avec ce que Railway rapporte. Le réglage lui-même n'est pas lu.
- Une fusion de documents a aussi redéployé : #373 (e152fad3). Sa branche portait une fusion de `main` qui touchait
  `src/` ; c'est la lecture retenue, non établie (le réglage de Railway n'est pas lu).
- Détail et conséquences : `CLAUDE.md`, section 7.

## 5. Retour arrière (si B784 est en cause)

**01/12 après-midi** : ce dossier est vide (modifié à 12h09, auteur non établi). L'export existe dans
`clairiere/ref/train-verite-2026-12-01/export_c9ede76b` (482 fichiers, `sha_src_v2` b9a222bd037c recalculé le
01/12 par le calcul de `src/api/v2.py`). Texte d'origine :

Export du code servi avant : `clairiere/ref/verite-b784-2026-12-01/export_c9ede76b` (482 fichiers, `sha_src_v2`
b9a222bd037c, relu à la préparation). Deux voies, aucune jouée :

1. Revert de la fusion 169226ec sur `main` par PR, si la fusion déploie seule (section 4, non établi) : `/health`
   doit revenir à b9a222bd037c.
2. Sinon, `railway up` de l'export ci-dessus, avec `--path-as-root` (section 4), puis le revert sur `main` pour que
   `main` redise la prod.

Base et variables inchangées : rien à remettre côté volume.
