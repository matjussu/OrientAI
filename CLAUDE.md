# OrientAI (dépôt OrientIA) : backend de l'assistant d'orientation

Assistant d'orientation pour lycéens et étudiants, chaque chiffre vérifiable dans une source officielle. Python 3.12,
FastAPI sur Railway, modèles Mistral (point d'accès UE). Le front est un autre dépôt (`~/projets/OrientAI_Platform`,
Next.js sur Vercel). Réécrit le 28/09/2026 (ordre 2026-09-28-1525, lot 1) : l'ancien fichier décrivait l'état d'avril.

## 1. Statut (01/10/2026)

- **Prod : le cerveau v2 seul.** `https://orientia-api-production.up.railway.app` sert `/v2/answer/stream` (v2e5,
  GLM 5.3, point d'accès Mistral UE). Le front Vercel le relaie depuis le 28/09. Témoin : `GET /health` (public), dont le
  bloc `v2` porte les empreintes R1 (`docs/prod/CONTRAT-prod.md`, section 7).
- **Le v1 est retiré depuis le 01/10/2026** (lot 3, décision de Matteo 11043, PR #211) :
  - `/answer` et `/answer/stream` rendent 410 ;
  - le serveur ne charge plus le pipeline v1, et ne construit aucun client Mistral hors UE.
  - Le code du v1 (`src/rag/`) reste : le v2 en garde le filtre de sujet, et les bancs le rejouent.
  - Les fichiers du v1 sur le volume restent jusqu'au 31/10.
- **Chantier mise en prod : CLOS le 01/10/2026.** Détail et témoins : `results/jarvis_analyse_2026-09-05/REPRISE.md`.

## 2. Par où reprendre

1. `results/jarvis_analyse_2026-09-05/REPRISE.md` : journal de reprise, le plus récent en haut.
2. `docs/cerveau/README.md` puis `docs/cerveau/CONTRAT-cerveau.md` : le plan du cerveau v2 (fait foi en cas d'écart).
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
| `docs/cerveau/`, `docs/prod/` | contrats vivants ; `docs/archive/` : l'historique d'avril à juillet |
| `results/` | rapports et traces de chaque banc |

## 4. Fichiers porteurs (ne pas modifier sans contrat)

- `docs/cerveau/etape*/prompt_conseiller_v*.txt` : **lus par le code** (`src/v2/prompt.py`), sha256 figés ; un octet
  changé et le v2 refuse de démarrer. Le prompt v2.1 est refusé (Matteo, 10889).
- `data/processed/formations.json` (sha `2e4276e6155b`) : corpus de la prod v1, ne pas toucher.
- `data/processed/base_etape_c.sqlite` : empreinte canonique `54f8aab3110f`, reconstruite par
  `python -m src.collect.base_etape_c`.
- `prompts/persona_conseiller_v1.txt` : lu par `src/agents/hierarchical/empathic_agent.py`.
- `docs/sprint10-E-raw-results-2026-04-29.jsonl` et 3 autres `.jsonl` de `docs/` : lus par des tests et des scripts
  (`docs/prod/mesures/inventaire_menage_2026-09-28.md`, section 3). Un test ignoré parce que son fichier a bougé est un
  faux vert.
- Empreinte du cerveau mesuré aux bancs de l'étape 5 : `src_v2_sha e7a56e1904ce` ; la changer, c'est servir autre
  chose que ce qui a été mesuré.

## 5. Tests

```bash
cd ~/projets/OrientIA && .venv/bin/python -m pytest tests/ -q      # hors ligne par défaut
ORIENTIA_TESTS_RESEAU=1 .venv/bin/python -m pytest tests/...        # adhésion : appels réels (Haiku, Mistral), payants
```

- Mesure du 28/09, réseau coupé (`unshare -rn`) : 3 812 réussis, 44 ignorés, 0 échec, 74 s.
- Sans adhésion, aucun test n'appelle le réseau ni ne lit `.env` ; `tests/test_hors_ligne.py` le garde.
- `OFFLINE_JUDGE_TESTS=1` (posée par la CI) l'emporte toujours sur l'adhésion.
- Chaque garantie livrée a son test de falsification (levier `ORIENTIA_SABOTAGE_*`, jamais posé en prod).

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
- Canary : `.github/workflows/canary-answer.yml` lit `/health` et compare le bloc `v2` à
  `docs/prod/empreintes_attendues.json` (le v1 n'est plus vérifié depuis le lot 3) ; rouge s'il n'est pas armé, et rouge
  si le contrôle de clé (bloc `mistral_cle`) dit la clé Mistral refusée.
- Moniteurs externes (UptimeRobot) : ils cherchent `"v2":{"ok":true,` et `"mistral_cle":{"actif":true,"ok":true,` dans
  le JSON brut de `/health`. Ne pas changer l'ordre des clés de ces blocs : `tests/api/test_lot3_retrait_v1.py` le garde.

## 8. Git

- Branches `feat/`, `fix/`, `chore/`, `docs/` ; commits conventionnels ; jamais de push sur `main`, merge par
  `gh pr merge` après go de Matteo relayé par Jarvis, tête vérifiée.
- Commits étroits (`git add <chemins>`). Toute opération sur `.git` (réécriture, suppression de branche ou d'étiquette,
  remote) s'annonce avant au peer.
- Branches non mergées : archivées en étiquettes `archive/<nom>` (27 au 28/09), puis supprimées.
- PR empilée : re-cibler sa base sur `main` avant de la merger (4 PR mergées dans une autre branche n'ont jamais atteint
  `main`).

## 9. Confidentialité

Dépôt **privé** (`matjussu/OrientAI`). Il a été public jusqu'au 28/09/2026, repassé privé sur go de Matteo (10964) ;
l'historique a été scanné (gitleaks). Vérifier `gh repo view --json visibility` avant de pousser du contenu interne,
jamais ce fichier. Ne rien versionner de personnel ni de secret.

## 10. Historique

L'état d'avril à juillet (Run F+G, matrice 7 systèmes, stratégie V2 et RAFT, observabilité Langfuse et Ragas de mai,
ADR-001 à 015) est dans `docs/archive/` et `docs/DECISION_LOG.md` (60 ADR, jusqu'à ADR-066). Ce n'est plus la méthode.
