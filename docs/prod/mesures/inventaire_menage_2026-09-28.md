# Inventaire ménage OrientIA (lecture seule), 28/09/2026

Dépôt : `~/projets/OrientIA`. Branche courante `docs/contrat-prod-v2` (autre agent), tête 25f98b9 = `origin/main`
(`git rev-parse origin/main main` identiques). Seul fichier non suivi : `DEPLOY_LOT1_RUN_ME.sh` (`git status --porcelain`,
rejoué en fin d'inventaire : inchangé). Aucune écriture dans le dépôt ; seule opération sur les refs : `git fetch --prune origin`
(rc 0). Le dépôt GitHub a été renommé : l'API renvoie `matjussu/OrientAI` (`gh api .../runs/<id>/jobs` -> `check_run_url`).

## 1. Branches

Méthode (script `classify.py` dans le scratchpad) : pour chaque ref de `refs/heads` et `refs/remotes/origin` sauf `main`
et `HEAD` (194 refs) : `git rev-parse --short`, `git log -1 --format=%cs`, `git merge-base --is-ancestor <ref> origin/main`
(code retour), `git rev-list --count origin/main..<ref>`, `git cherry origin/main <ref>` (lignes `+`), et
`gh pr list --state all --limit 1000` (197 PR : 183 MERGED, 8 OPEN, 6 CLOSED) joint par `headRefName`. Puis revue manuelle
des PR mergées dont le `baseRefName` n'est pas `main` (`gh pr view <n> --json baseRefName,mergeCommit`).

### Comptes

| Classe | refs | noms uniques | local | distant |
|---|---|---|---|---|
| (a) mergée, ancêtre de origin/main | 137 | 121 | 17 | 120 |
| (b) non ancêtre, contenu déjà sur main | 12 | 9 | 6 | 6 |
| (c) non mergée, à archiver en `archive/<nom>` | 45 | 27 | 24 | 21 |

Worktrees : un seul (`git worktree list` -> `/home/matteo_linux/projets/OrientIA 25f98b9 [docs/contrat-prod-v2]`).
Aucune branche n'est tenue par un worktree annexe.

### Points d'attention

- `docs/contrat-prod-v2` (locale) : classe (a) techniquement (tête = origin/main) mais c'est la branche courante de l'autre
  agent. Ne pas supprimer.
- `jarvis/analyse-2026-09-05` (locale et distante, c1dfb48, 2 commits hors main, aucune PR) : NE JAMAIS MERGER. Elle porte
  le commit WIP c7402d3 (`wip(lot2.1): set de pertinence ... checkpoint pre-clear`), qui est aussi la tête de
  `feat/h1-lot2-relevance-set`. Mesure fichier par fichier (`git cat-file -e origin/main:<f>` puis `git diff --quiet`) :
  c1dfb48 = 49 fichiers, 43 déjà identiques sur main, 6 absents (`results/jarvis_analyse_2026-09-05/{aggregate.py,
  battery.json, judge.py, run_battery.py, smoke.py, spike_agent.py}`, non ignorés par `.gitignore` selon `git check-ignore`) ;
  c7402d3 = 33 fichiers, 1 identique, 6 différents, 26 absents. Contenu unique réel : à archiver en étiquette, jamais à merger.
- Piège des PR empilées (base non re-ciblée) : 4 PR "MERGED" n'ont jamais atteint main.
  - PR #63 (`doc/notation-v5-humaine`) mergée dans `feat/faiss-rebuild-multi-corpus-bench-v5` (base), merge 40c68e6 non
    ancêtre de main (rc 1). Son `_SYNTHESIS.md` fait 252 lignes contre 144 pour la version archivée sur main
    (`results/_archive_pre_2026-06/bench_personas_v5_2026-04-25/_SYNTHESIS.md`) : la notation humaine n'est pas sur main.
  - PR #66 (`feat/3-corpora-aggreges`) mergée dans `feat/reranker-domain-aware`, merge b705b1d non ancêtre. Le code a été
    repris sur main (fichiers identiques ou modifiés), mais 27 fichiers `results/...` absents à ce chemin.
  - Les têtes distantes de `feat/faiss-rebuild-multi-corpus-bench-v5` (40c68e6) et `feat/reranker-domain-aware` (b705b1d) sont
    ces merges empilés : classées (c).
  - PR #119 (`feature/vague-0-5-polish`) mergée dans `feature/data-surgery-vague-0` : `git cherry` sans ligne `+`, donc
    contenu sur main, classée (b).
- `feature/corpus-url-enrichment` (locale, sans PR) : même sha 613f000 que la tête de la PR #163, squash-mergée
  (mergeCommit a7bab74 ancêtre de main, rc 0). Reclassée (b).
- `feature/alpha-restricted-llm` : upstream `[gone]` (`git for-each-ref --format='%(upstream:track)'`), la copie locale
  est la seule. Branches (c) locales sans distant : `dev/data-sources-expansion`, `dev/j7-phase-c-hygiene`,
  `dev/rome-api-scaffold`, `feat/sprint10-A-sop-corpus-router`, `feat/sprint12-bench-mistral-large-vs-medium`,
  `feature/alpha-restricted-llm` : l'étiquette doit être poussée avant toute suppression locale.
- Les 8 PR ouvertes (#12, #47, #99, #101, #116, #117, #126, #154) sont toutes sur des branches (c). Archiver ces branches
  demande de décider aussi de fermer ces PR (décision Matteo).
- Une PR fermée non mergée porte du contenu : #115 (`feat/sprint12-D5-...`), #155 (`fix/factcard-salaire-...`).

### Étiquettes existantes

`git tag -l` : une seule, `prompt-pre-purge` -> 0f2b782 (2026-05-02, commit léger, ancêtre de main rc 0). Absente du
distant (`git ls-remote --tags origin` vide) : elle n'existe que sur ce poste. Aucune `archive/*` n'existe encore.

### Tableau complet

Colonnes : `is-ancestor rc` = code retour de `git merge-base --is-ancestor <ref> origin/main` (0 = ancêtre) ;
`+ cherry` = lignes `+` de `git cherry origin/main <ref>`.

#### Classe (c) a archiver : 45 refs

| ref | nom | sha | dernier commit | is-ancestor rc | commits hors main | `+` cherry | PR | note |
|---|---|---|---|---|---|---|---|---|
| local | `axe2/pydantic-profileclarifier` | 62f5c72 | 2026-04-22 | 1 | 1 | 1 | #12:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `axe2/pydantic-profileclarifier` | 62f5c72 | 2026-04-22 | 1 | 1 | 1 | #12:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `claude/orientai-audit-research-ziab4f` | 16c5fef | 2026-06-10 | 1 | 1 | 1 | - | 1 commit(s) sans equivalent sur main |
| local | `dev/data-sources-expansion` | 4a2b96b | 2026-04-23 | 1 | 4 | 4 | - | 4 commit(s) sans equivalent sur main |
| local | `dev/j7-phase-c-hygiene` | 9642368 | 2026-06-09 | 1 | 1 | 1 | - | 1 commit(s) sans equivalent sur main |
| local | `dev/rome-api-scaffold` | 16848df | 2026-04-23 | 1 | 2 | 2 | - | 2 commit(s) sans equivalent sur main |
| local | `diag/sprint11-P1-leak-comment-quoi` | b653ab7 | 2026-04-30 | 1 | 2 | 2 | - | 2 commit(s) sans equivalent sur main |
| remote | `diag/sprint11-P1-leak-comment-quoi` | b653ab7 | 2026-04-30 | 1 | 2 | 2 | - | 2 commit(s) sans equivalent sur main |
| local | `doc/notation-v5-humaine` | 8f9480e | 2026-04-25 | 1 | 1 | 1 | #63:MERGED | PIEGE : PR #63 mergee dans la branche empilee feat/faiss-rebuild-multi-corpus-bench-v5, pas dans main ; _SYNTHESIS.md 252 lignes contre 144 dans results/_archive_pre_2026-06 de main |
| remote | `doc/notation-v5-humaine` | 8f9480e | 2026-04-25 | 1 | 1 | 1 | #63:MERGED | idem ligne locale |
| local | `docs/sprint9-data-50-prompts-draft` | ab0ab3d | 2026-04-28 | 1 | 2 | 2 | - | 2 commit(s) sans equivalent sur main |
| remote | `docs/sprint9-data-50-prompts-draft` | ab0ab3d | 2026-04-28 | 1 | 2 | 2 | - | 2 commit(s) sans equivalent sur main |
| local | `docs/sprint9-sample-humain-protocol` | cc4ccb6 | 2026-04-29 | 1 | 1 | 1 | - | 1 commit(s) sans equivalent sur main |
| remote | `docs/sprint9-sample-humain-protocol` | cc4ccb6 | 2026-04-29 | 1 | 1 | 1 | - | 1 commit(s) sans equivalent sur main |
| local | `feat/3-corpora-aggreges` | c8db4dd | 2026-04-25 | 1 | 1 | 1 | #66:MERGED | PIEGE : PR #66 mergee dans feat/reranker-domain-aware, pas dans main ; code repris sur main mais 27 fichiers results/ absents de main a ce chemin |
| remote | `feat/3-corpora-aggreges` | c8db4dd | 2026-04-25 | 1 | 1 | 1 | #66:MERGED | idem ligne locale |
| local | `feat/bench-personas-2026-04-24` | 6e86948 | 2026-04-24 | 1 | 1 | 1 | #47:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `feat/bench-personas-2026-04-24` | 6e86948 | 2026-04-24 | 1 | 1 | 1 | #47:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `feat/faiss-rebuild-multi-corpus-bench-v5` | 40c68e6 | 2026-04-25 | 1 | 2 | 1 | #61:MERGED | sa tete 40c68e6 est le merge de #63 (empile) ; son propre travail #61 est sur main |
| local | `feat/h1-lot2-relevance-set` | c7402d3 | 2026-07-16 | 1 | 1 | 1 | - | WIP lot 2.1 contenu aussi dans jarvis/analyse-2026-09-05 ; 26/33 fichiers absents de main |
| remote | `feat/h1-lot2-relevance-set` | c7402d3 | 2026-07-16 | 1 | 1 | 1 | - | idem |
| remote | `feat/reranker-domain-aware` | b705b1d | 2026-04-25 | 1 | 2 | 1 | #65:MERGED | tete b705b1d = merge de #66 (empile) ; son propre travail #65 est sur main |
| local | `feat/sprint10-A-sop-corpus-router` | a4a9b2e | 2026-04-29 | 1 | 3 | 3 | - | 3 commit(s) sans equivalent sur main |
| local | `feat/sprint12-D5-inserjeunes-insersup-data-gouv` | 26b565d | 2026-05-01 | 1 | 2 | 2 | #115:CLOSED | 2 commit(s) sans equivalent sur main |
| remote | `feat/sprint12-D5-inserjeunes-insersup-data-gouv` | 26b565d | 2026-05-01 | 1 | 2 | 2 | #115:CLOSED | 2 commit(s) sans equivalent sur main |
| local | `feat/sprint12-axe-2-agent-pipeline-bench` | 5f8e773 | 2026-05-01 | 1 | 2 | 2 | #116:OPEN | 2 commit(s) sans equivalent sur main |
| remote | `feat/sprint12-axe-2-agent-pipeline-bench` | 5f8e773 | 2026-05-01 | 1 | 2 | 2 | #116:OPEN | 2 commit(s) sans equivalent sur main |
| local | `feat/sprint12-axe-2-agentic-phase-1` | 656823c | 2026-05-01 | 1 | 4 | 4 | - | 4 commit(s) sans equivalent sur main |
| remote | `feat/sprint12-axe-2-agentic-phase-1` | 656823c | 2026-05-01 | 1 | 4 | 4 | - | 4 commit(s) sans equivalent sur main |
| local | `feat/sprint12-axe-2-golden-pipeline` | b41bc73 | 2026-05-02 | 1 | 9 | 9 | #117:OPEN | 9 commit(s) sans equivalent sur main |
| remote | `feat/sprint12-axe-2-golden-pipeline` | b41bc73 | 2026-05-02 | 1 | 9 | 9 | #117:OPEN | 9 commit(s) sans equivalent sur main |
| local | `feat/sprint12-bench-mistral-large-vs-medium` | 3306843 | 2026-05-02 | 1 | 1 | 1 | - | 1 commit(s) sans equivalent sur main |
| local | `feat/sprint8-w2-axe2-financement-opco-complets` | 52e8352 | 2026-04-27 | 1 | 1 | 1 | #99:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `feat/sprint8-w2-axe2-financement-opco-complets` | 52e8352 | 2026-04-27 | 1 | 1 | 1 | #99:OPEN | 1 commit(s) sans equivalent sur main |
| local | `feat/sprint9-data-pipeline-agentique` | fbd6202 | 2026-05-02 | 1 | 14 | 14 | #101:OPEN | 14 commit(s) sans equivalent sur main |
| remote | `feat/sprint9-data-pipeline-agentique` | fbd6202 | 2026-05-02 | 1 | 14 | 14 | #101:OPEN | 14 commit(s) sans equivalent sur main |
| local | `feature/alpha-restricted-llm` | 4076075 | 2026-04-19 | 1 | 1 | 1 | - | upstream [gone] : la copie locale est la SEULE copie |
| local | `feature/calendrier-dse-crous` | 40700b8 | 2026-05-08 | 1 | 1 | 1 | #126:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `feature/calendrier-dse-crous` | 40700b8 | 2026-05-08 | 1 | 1 | 1 | #126:OPEN | 1 commit(s) sans equivalent sur main |
| local | `feature/orientai-prod-revert-c-volume` | f4c28c9 | 2026-06-13 | 1 | 1 | 1 | #154:OPEN | 1 commit(s) sans equivalent sur main |
| remote | `feature/orientai-prod-revert-c-volume` | f4c28c9 | 2026-06-13 | 1 | 1 | 1 | #154:OPEN | 1 commit(s) sans equivalent sur main |
| local | `fix/factcard-salaire-attribution-insertion-pro` | 87a57a1 | 2026-06-13 | 1 | 2 | 1 | #155:CLOSED | 1 commit(s) sans equivalent sur main |
| remote | `fix/factcard-salaire-attribution-insertion-pro` | 87a57a1 | 2026-06-13 | 1 | 2 | 1 | #155:CLOSED | 1 commit(s) sans equivalent sur main |
| local | `jarvis/analyse-2026-09-05` | c1dfb48 | 2026-09-05 | 1 | 2 | 2 | - | NE JAMAIS MERGER. Porte le WIP c7402d3 (= tete de feat/h1-lot2-relevance-set) + c1dfb48 ; 43/49 fichiers de c1dfb48 deja identiques sur main, 6 scripts absents (aggregate.py, battery.json, judge.py, run_battery.py, smoke.py, spike_agent.py) |
| remote | `jarvis/analyse-2026-09-05` | c1dfb48 | 2026-09-05 | 1 | 2 | 2 | - | idem, NE JAMAIS MERGER |

#### Classe (b) contenu sur main : 12 refs

| ref | nom | sha | dernier commit | is-ancestor rc | commits hors main | `+` cherry | PR | note |
|---|---|---|---|---|---|---|---|---|
| local | `dev/data-phase1a-fill-typage-region` | 086d5c4 | 2026-06-14 | 1 | 17 | 0 | - | git cherry sans ligne + |
| local | `dev/j7-phase-a-fixes` | 5d86690 | 2026-06-09 | 1 | 1 | 0 | - | git cherry sans ligne + |
| local | `feature/corpus-url-enrichment` | 613f000 | 2026-06-15 | 1 | 3 | 3 | - | meme sha 613f000 que la tete de la PR #163, squash-mergee dans main (mergeCommit a7bab74 ancetre de origin/main) |
| remote | `feature/data-surgery-vague-0` | d028d50 | 2026-05-08 | 1 | 5 | 0 | #118:MERGED | tete d028d50 = merge de #119 ; git cherry sans ligne + |
| local | `feature/narrative-adaptive-form` | 613f000 | 2026-06-15 | 1 | 3 | 3 | #163:MERGED | PR mergee dans main (squash) : #163:MERGED |
| remote | `feature/narrative-adaptive-form` | 613f000 | 2026-06-15 | 1 | 3 | 3 | #163:MERGED | PR mergee dans main (squash) : #163:MERGED |
| local | `feature/orientai-mode-recit` | 5b26f67 | 2026-06-13 | 1 | 4 | 0 | - | git cherry sans ligne + |
| remote | `feature/orientai-mode-recit` | e919273 | 2026-06-13 | 1 | 3 | 0 | - | git cherry sans ligne + |
| local | `feature/vague-0-5-polish` | b6d8b3f | 2026-05-08 | 1 | 4 | 0 | #119:MERGED | idem |
| remote | `feature/vague-0-5-polish` | b6d8b3f | 2026-05-08 | 1 | 4 | 0 | #119:MERGED | PR #119 mergee dans la branche empilee feature/data-surgery-vague-0, mais git cherry sans ligne + : patchs presents sur main |
| remote | `fix/pont-h1-pydantic-max-length-3000` | b400b59 | 2026-05-13 | 1 | 1 | 0 | #133:MERGED | git cherry sans ligne + |
| remote | `fix/pont-h2-mistral-timeout-25s` | 7d77b27 | 2026-05-13 | 1 | 1 | 0 | #134:MERGED | git cherry sans ligne + |

#### Classe (a) mergee : 137 refs

| ref | nom | sha | dernier commit | is-ancestor rc | commits hors main | `+` cherry | PR | note |
|---|---|---|---|---|---|---|---|---|
| remote | `bench/persona-complet-baseline-pre-agentique` | 73c8122 | 2026-04-26 | 0 | 0 | 0 | #75:MERGED |  |
| local | `chore/archive-results-avril-mai-2026` | 7f84d0b | 2026-09-05 | 0 | 0 | 0 | #175:MERGED |  |
| remote | `chore/archive-results-avril-mai-2026` | 7f84d0b | 2026-09-05 | 0 | 0 | 0 | #175:MERGED |  |
| remote | `chore/h0-hygiene-repo` | 7c034f8 | 2026-07-15 | 0 | 0 | 0 | #166:MERGED |  |
| remote | `chore/h1-deploy-lot1-script` | d01e1ca | 2026-07-16 | 0 | 0 | 0 | #174:MERGED |  |
| remote | `chore/h1-lot1-guardrails-dormants` | 35ca1c1 | 2026-07-16 | 0 | 0 | 0 | #171:MERGED |  |
| remote | `chore/version-docs-canoniques` | 847dc05 | 2026-07-15 | 0 | 0 | 0 | #167:MERGED |  |
| remote | `deploy/data-fills-1304` | c83c60c | 2026-06-14 | 0 | 0 | 0 | #161:MERGED |  |
| remote | `deploy/volume-migration-1501` | bf9575e | 2026-06-14 | 0 | 0 | 0 | #162:MERGED |  |
| remote | `dev/evening-23-04` | 4337fba | 2026-04-23 | 0 | 0 | 0 | #37:MERGED |  |
| remote | `doc/adr-mistral-timeout` | 749b570 | 2026-04-25 | 0 | 0 | 0 | #58:MERGED |  |
| remote | `doc/r3-revert-triple-run-final` | 237aef9 | 2026-04-25 | 0 | 0 | 0 | #69:MERGED |  |
| local | `docs/analyse-jarvis-2026-09-05` | 6f17656 | 2026-09-05 | 0 | 0 | 0 | #176:MERGED |  |
| remote | `docs/analyse-jarvis-2026-09-05` | 6f17656 | 2026-09-05 | 0 | 0 | 0 | #176:MERGED |  |
| local | `docs/audit-golden-qa-2026-05-02` | db06a8e | 2026-05-08 | 0 | 0 | 0 | - |  |
| remote | `docs/audit-golden-qa-2026-05-02` | 0f2b782 | 2026-05-02 | 0 | 0 | 0 | - |  |
| remote | `docs/bench-dedie-dares-triple-run-blocs` | 4bb0282 | 2026-04-26 | 0 | 0 | 0 | #72:MERGED |  |
| local | `docs/cerveau-contrat` | 587c377 | 2026-09-25 | 0 | 0 | 0 | #187:MERGED |  |
| remote | `docs/cerveau-contrat` | 587c377 | 2026-09-25 | 0 | 0 | 0 | #187:MERGED |  |
| remote | `docs/codebase-reference-html` | c679a9f | 2026-05-18 | 0 | 0 | 0 | #140:MERGED |  |
| local | `docs/contrat-prod-v2` | 25f98b9 | 2026-09-28 | 0 | 0 | 0 | - | BRANCHE COURANTE d'un autre agent (tete = origin/main 25f98b9) : NE PAS SUPPRIMER |
| remote | `docs/data-inventory-refresh-2026-04-26` | 546d907 | 2026-04-26 | 0 | 0 | 0 | #74:MERGED |  |
| local | `docs/etape-c-contrat` | e763fbb | 2026-09-23 | 0 | 0 | 0 | #182:MERGED |  |
| remote | `docs/etape-c-contrat` | e763fbb | 2026-09-23 | 0 | 0 | 0 | #182:MERGED |  |
| remote | `docs/future-phases-2026-05-18` | d060423 | 2026-05-18 | 0 | 0 | 0 | #139:MERGED |  |
| remote | `docs/reprise-etat-23-09` | 517e3af | 2026-09-23 | 0 | 0 | 0 | #181:MERGED |  |
| remote | `feat/3-corpora-aggreges-rebase` | 5e961b9 | 2026-04-25 | 0 | 0 | 0 | #67:MERGED |  |
| remote | `feat/adr-046-regenerate-script` | 4d55acf | 2026-04-24 | 0 | 0 | 0 | #45:MERGED |  |
| remote | `feat/agent-sprint1-profile-clarifier` | 6f7b2ba | 2026-04-26 | 0 | 0 | 0 | #76:MERGED |  |
| remote | `feat/agent-sprint2-query-reformuler` | 546b7be | 2026-04-26 | 0 | 0 | 0 | #77:MERGED |  |
| remote | `feat/agent-sprint3-fetch-stat-latency` | c9aa6b1 | 2026-04-26 | 0 | 0 | 0 | #78:MERGED |  |
| remote | `feat/agent-sprint4-end-to-end-bench` | 3b75190 | 2026-04-26 | 0 | 0 | 0 | #79:MERGED |  |
| remote | `feat/agent-sprint5-rebench-apples-audit` | bf67f8e | 2026-04-26 | 0 | 0 | 0 | #80:MERGED |  |
| remote | `feat/apec-pdf-ingestion` | 0bebc89 | 2026-04-24 | 0 | 0 | 0 | #53:MERGED |  |
| remote | `feat/apec-regions-corpus` | 94fe419 | 2026-04-25 | 0 | 0 | 0 | #59:MERGED |  |
| local | `feat/banc-confirmation-modeles` | cac6ba9 | 2026-09-24 | 0 | 0 | 0 | #186:MERGED |  |
| remote | `feat/banc-confirmation-modeles` | cac6ba9 | 2026-09-24 | 0 | 0 | 0 | #186:MERGED |  |
| remote | `feat/bench-multi-domain` | d216d8c | 2026-04-25 | 0 | 0 | 0 | #62:MERGED |  |
| remote | `feat/cfa-merger-integration` | 6c14f35 | 2026-04-24 | 0 | 0 | 0 | #46:MERGED |  |
| local | `feat/concordance-page-publique` | da8bf3d | 2026-09-25 | 0 | 0 | 0 | #189:MERGED |  |
| remote | `feat/concordance-page-publique` | da8bf3d | 2026-09-25 | 0 | 0 | 0 | #189:MERGED |  |
| remote | `feat/crous-ingestion` | af64aa3 | 2026-04-24 | 0 | 0 | 0 | #54:MERGED |  |
| remote | `feat/dares-metiers-2030` | c986f74 | 2026-04-26 | 0 | 0 | 0 | #43:MERGED;#70:MERGED |  |
| local | `feat/donnee-etape-a` | 1c9de18 | 2026-09-23 | 0 | 0 | 0 | #178:MERGED |  |
| remote | `feat/donnee-etape-a` | 1c9de18 | 2026-09-23 | 0 | 0 | 0 | #178:MERGED |  |
| local | `feat/donnee-etape-b-1` | 363c7f9 | 2026-09-23 | 0 | 0 | 0 | #179:MERGED |  |
| remote | `feat/donnee-etape-b-1` | 363c7f9 | 2026-09-23 | 0 | 0 | 0 | #179:MERGED |  |
| local | `feat/donnee-etape-b-2` | b9554e4 | 2026-09-23 | 0 | 0 | 0 | #180:MERGED |  |
| remote | `feat/donnee-etape-b-2` | b9554e4 | 2026-09-23 | 0 | 0 | 0 | #180:MERGED |  |
| local | `feat/etape-c-construction` | 6d9e13d | 2026-09-23 | 0 | 0 | 0 | #183:MERGED |  |
| remote | `feat/etape-c-construction` | 6d9e13d | 2026-09-23 | 0 | 0 | 0 | #183:MERGED |  |
| local | `feat/etape-d-grille` | bc45fe5 | 2026-09-24 | 0 | 0 | 0 | #185:MERGED |  |
| remote | `feat/etape-d-grille` | bc45fe5 | 2026-09-24 | 0 | 0 | 0 | #185:MERGED |  |
| local | `feat/etape1-instrument-multiversion` | bcbd5ef | 2026-09-25 | 0 | 0 | 0 | #188:MERGED |  |
| remote | `feat/etape1-instrument-multiversion` | bcbd5ef | 2026-09-25 | 0 | 0 | 0 | #188:MERGED |  |
| remote | `feat/france-comp-blocs-rncp` | ba39b16 | 2026-04-26 | 0 | 0 | 0 | #71:MERGED |  |
| remote | `feat/ft-live-ingestions` | a2e9b22 | 2026-04-24 | 0 | 0 | 0 | #52:MERGED |  |
| remote | `feat/h1-lot1-answer-pur` | 1fe9e98 | 2026-07-16 | 0 | 0 | 0 | #173:MERGED |  |
| remote | `feat/h1-lot1-bench-serving` | d0c5c4e | 2026-07-16 | 0 | 0 | 0 | #170:MERGED |  |
| remote | `feat/h1-lot1-pin-modeles-provenance` | 3cac645 | 2026-07-16 | 0 | 0 | 0 | #172:MERGED |  |
| remote | `feat/h1-lot1-r8-r9-prompt-servi` | 0c255e2 | 2026-07-16 | 0 | 0 | 0 | #168:MERGED |  |
| remote | `feat/h1-lot1-verif-chiffre-source` | 69e0b4f | 2026-07-16 | 0 | 0 | 0 | #169:MERGED |  |
| remote | `feat/ideo-fiches-metiers` | 780ee50 | 2026-04-24 | 0 | 0 | 0 | #55:MERGED |  |
| remote | `feat/insee-salaan-2023-ingestion` | 3e7b659 | 2026-04-24 | 0 | 0 | 0 | #50:MERGED |  |
| remote | `feat/insee-scaffold` | 6b53e05 | 2026-04-24 | 0 | 0 | 0 | #39:MERGED |  |
| remote | `feat/inserjeunes-ingestion` | 311022b | 2026-04-24 | 0 | 0 | 0 | #42:MERGED |  |
| remote | `feat/insersup-ingestion` | a6ebc8c | 2026-04-24 | 0 | 0 | 0 | #41:MERGED |  |
| remote | `feat/ip-doc-doctorat` | 94c45e9 | 2026-04-24 | 0 | 0 | 0 | #44:MERGED |  |
| local | `feat/lot0-banc-gate` | 0b8ac3f | 2026-09-23 | 0 | 0 | 0 | #177:MERGED |  |
| remote | `feat/lot0-banc-gate` | 0b8ac3f | 2026-09-23 | 0 | 0 | 0 | #177:MERGED |  |
| remote | `feat/multi-corpus-metiers` | 74c4323 | 2026-04-25 | 0 | 0 | 0 | #56:MERGED |  |
| remote | `feat/multi-corpus-router` | dee5339 | 2026-04-25 | 0 | 0 | 0 | #60:MERGED |  |
| remote | `feat/narrative-structured-emit` | e6da3df | 2026-06-16 | 0 | 0 | 0 | #164:MERGED |  |
| remote | `feat/orientai-bloc-a-factcard` | 9f3cbac | 2026-06-11 | 0 | 0 | 0 | #144:MERGED |  |
| remote | `feat/orientai-j2-select-sigles` | 24f2990 | 2026-06-11 | 0 | 0 | 0 | #145:MERGED |  |
| remote | `feat/parcours-bacheliers` | 42f3f41 | 2026-04-25 | 0 | 0 | 0 | #57:MERGED |  |
| remote | `feat/sprint10-B-normalize-frontmatter-reembed` | 4d49cc8 | 2026-04-29 | 0 | 0 | 0 | #105:MERGED |  |
| remote | `feat/sprint10-C-activate-filter-default` | 4a7ee74 | 2026-04-29 | 0 | 0 | 0 | #106:MERGED |  |
| remote | `feat/sprint10-D-golden-qa-fewshot` | bf012f2 | 2026-04-29 | 0 | 0 | 0 | #104:MERGED |  |
| remote | `feat/sprint10-E-cli-tests-e2e-mesures` | 05c3421 | 2026-04-29 | 0 | 0 | 0 | #107:MERGED |  |
| remote | `feat/sprint10-rag-filtre-metadonnees` | 6545d68 | 2026-04-29 | 0 | 0 | 0 | #102:MERGED |  |
| remote | `feat/sprint10-textualisation-onisep-rncp` | d9d3d5e | 2026-04-29 | 0 | 0 | 0 | #103:MERGED |  |
| remote | `feat/sprint11-P0-buffer-session` | d0afe5a | 2026-04-29 | 0 | 0 | 0 | #109:MERGED |  |
| remote | `feat/sprint11-P0-item4-rerun-e2e` | 915fb57 | 2026-04-30 | 0 | 0 | 0 | #111:MERGED |  |
| remote | `feat/sprint11-P0-llm-judge-faithfulness` | 9c9b59d | 2026-04-29 | 0 | 0 | 0 | #110:MERGED |  |
| remote | `feat/sprint11-P0-prompt-refonte` | beeb8ca | 2026-04-29 | 0 | 0 | 0 | #108:MERGED |  |
| remote | `feat/sprint11-P1-1-backstop-b-soft` | 7f7b7fb | 2026-05-01 | 0 | 0 | 0 | #113:MERGED |  |
| remote | `feat/sprint11-P1-1-strict-grounding-stats` | 12c7047 | 2026-05-01 | 0 | 0 | 0 | #112:MERGED |  |
| remote | `feat/sprint12-D1-profil-admis-expose-rag` | 0d10280 | 2026-05-01 | 0 | 0 | 0 | #114:MERGED |  |
| remote | `feat/sprint6-bench-rebuild-verdict` | a332607 | 2026-04-27 | 0 | 0 | 0 | #86:MERGED |  |
| remote | `feat/sprint6-dares-re-agg-fap-region` | af62c26 | 2026-04-27 | 0 | 0 | 0 | #81:MERGED |  |
| remote | `feat/sprint6-domtom-territorial` | 415e84e | 2026-04-27 | 0 | 0 | 0 | #84:MERGED |  |
| remote | `feat/sprint6-financement-corpus` | 36bcc19 | 2026-04-27 | 0 | 0 | 0 | #83:MERGED |  |
| remote | `feat/sprint6-inserjeunes-bacpro-re-agg` | 7b6f8ba | 2026-04-27 | 0 | 0 | 0 | #82:MERGED |  |
| remote | `feat/sprint6-onisep-bacpro-qualitatif` | 3199d97 | 2026-04-27 | 0 | 0 | 0 | #85:MERGED |  |
| remote | `feat/sprint7-action1-fact-check-redesign` | dfc13d8 | 2026-04-27 | 0 | 0 | 0 | #87:MERGED |  |
| remote | `feat/sprint7-action2-bench-enrichi` | 3a8ce60 | 2026-04-27 | 0 | 0 | 0 | #89:MERGED |  |
| remote | `feat/sprint7-action3-anti-hallu-llm` | c920a9a | 2026-04-27 | 0 | 0 | 0 | #91:MERGED |  |
| remote | `feat/sprint7-action3b-r6-citation-inline` | bf7c6fa | 2026-04-27 | 0 | 0 | 0 | #92:MERGED |  |
| remote | `feat/sprint7-action4-amplifier-3b-granularite3` | a724cc1 | 2026-04-27 | 0 | 0 | 0 | #90:MERGED |  |
| remote | `feat/sprint7-action5-tuner-intent` | 22f834a | 2026-04-27 | 0 | 0 | 0 | #88:MERGED |  |
| remote | `feat/sprint7-bench-final-verdict` | ec4516b | 2026-04-27 | 0 | 0 | 0 | #93:MERGED |  |
| local | `feat/sprint7-user-test-v3` | aff0687 | 2026-04-27 | 0 | 0 | 0 | #94:MERGED |  |
| remote | `feat/sprint7-user-test-v3` | da9e712 | 2026-04-27 | 0 | 0 | 0 | #94:MERGED |  |
| remote | `feat/sprint8-w1-bench-check-verdict` | 59ad781 | 2026-04-27 | 0 | 0 | 0 | #97:MERGED |  |
| remote | `feat/sprint8-w1-data-corrections-5-erreurs` | 41a9f70 | 2026-04-27 | 0 | 0 | 0 | #96:MERGED |  |
| remote | `feat/sprint8-w1-fix-bug-q8-github-url` | 19f3514 | 2026-04-27 | 0 | 0 | 0 | #95:MERGED |  |
| remote | `feat/sprint8-w2-axe1-drom-enrichi` | b7012e4 | 2026-04-27 | 0 | 0 | 0 | #98:MERGED |  |
| remote | `feat/sprint9-archi-multi-agents-hierarchique` | 764a766 | 2026-04-28 | 0 | 0 | 0 | #100:MERGED |  |
| remote | `feat/v4-fact-checker-mistral-small` | bef7532 | 2026-04-24 | 0 | 0 | 0 | #49:MERGED |  |
| remote | `feature/c2b-salaire-insersup-doctorat` | 161ae67 | 2026-06-12 | 0 | 0 | 0 | #147:MERGED |  |
| remote | `feature/embed-annexes-text-field-chantier-c-plus` | 112078a | 2026-05-13 | 0 | 0 | 0 | #137:MERGED |  |
| remote | `feature/orientai-batch-data-0825` | 2a55941 | 2026-06-12 | 0 | 0 | 0 | #148:MERGED |  |
| remote | `feature/orientai-golden-ci-0825` | ad62261 | 2026-06-12 | 0 | 0 | 0 | #149:MERGED |  |
| remote | `feature/orientai-neutralize-dense-sigle-0825` | 9292b69 | 2026-06-12 | 0 | 0 | 0 | #150:MERGED |  |
| remote | `feature/orientai-prod-align-railway` | 76d37e6 | 2026-06-12 | 0 | 0 | 0 | #152:MERGED |  |
| remote | `feature/orientai-prod-option-c` | b89f611 | 2026-06-12 | 0 | 0 | 0 | #153:MERGED |  |
| remote | `feature/orientai-verdict-regel-0825` | ab1a84a | 2026-06-12 | 0 | 0 | 0 | #151:MERGED |  |
| remote | `feature/router-llm-quad-subindexes` | 76a4f63 | 2026-05-10 | 0 | 0 | 0 | #128:MERGED |  |
| remote | `feature/vague-0-5-redo` | 3cf9b96 | 2026-05-08 | 0 | 0 | 0 | #120:MERGED |  |
| remote | `feature/vague-1-data-surgery` | c9c2728 | 2026-05-08 | 0 | 0 | 0 | #121:MERGED |  |
| remote | `feature/vague-3-enrichment` | 8d80986 | 2026-05-08 | 0 | 0 | 0 | #125:MERGED |  |
| remote | `fix/audit-and-data-quality` | 6a57800 | 2026-04-24 | 0 | 0 | 0 | #38:MERGED |  |
| local | `fix/base-c-insertion` | 32a8aad | 2026-09-23 | 0 | 0 | 0 | #184:MERGED |  |
| remote | `fix/base-c-insertion` | 32a8aad | 2026-09-23 | 0 | 0 | 0 | #184:MERGED |  |
| remote | `fix/codebase-reference-graphs-render` | 3f7a35c | 2026-05-18 | 0 | 0 | 0 | #141:MERGED |  |
| remote | `fix/codebase-reference-mermaid-dagre` | 672a763 | 2026-05-18 | 0 | 0 | 0 | #142:MERGED |  |
| remote | `fix/dares-boost-tune-1.0` | 074466b | 2026-04-26 | 0 | 0 | 0 | #73:MERGED |  |
| remote | `fix/dedup-parcoursup` | 134c1be | 2026-04-25 | 0 | 0 | 0 | #64:MERGED |  |
| remote | `fix/factcard-salaire-attribution` | 4a9e650 | 2026-06-13 | 0 | 0 | 0 | #156:MERGED |  |
| remote | `fix/ft-scope-names` | 4719336 | 2026-04-24 | 0 | 0 | 0 | #40:MERGED |  |
| remote | `fix/parse-pistes-grouping` | 85c74fa | 2026-06-16 | 0 | 0 | 0 | #165:MERGED |  |
| remote | `fix/q11-domain-hint-voie-pre-bac` | 70fe7d7 | 2026-05-14 | 0 | 0 | 0 | #138:MERGED |  |
| remote | `fix/rome-j11-social-mapping-order-1840` | c65ba06 | 2026-06-11 | 0 | 0 | 0 | #146:MERGED |  |
| remote | `fix/spot-check-v5-regressions-2026-05-13` | 422c6ee | 2026-05-13 | 0 | 0 | 0 | #135:MERGED |  |
| remote | `fix/v3-fiche-to-text-anti-hallu` | 6ed21c5 | 2026-04-24 | 0 | 0 | 0 | #48:MERGED |  |
| remote | `fix/v4-romeo-payload-openapi` | bba6eaa | 2026-04-24 | 0 | 0 | 0 | #51:MERGED |  |

## 2. Racine du dépôt

Mesure : boucle sur `ls -A` avec `git ls-files`, `git check-ignore`, `du -sh`, `stat -c %y` (date de modification disque).
"fichiers suivis" = `git ls-files <dossier> | wc -l`.

| Entrée | Suivi git | Taille | Date disque | Fichiers suivis | Proposition |
|---|---|---|---|---|---|
| `.claude/` | non (seul contenu `settings.local.json`, ignoré par `~/.config/git/ignore:1`) | 8K | 2026-09-26 | 0 | garder (local) |
| `.dockerignore` | oui | 4K | 2026-06-13 | - | garder |
| `.env` | ignoré | 4K | 2026-05-13 | - | garder (local, jamais lu en valeur ici) |
| `.env.example` | oui | 4K | 2026-04-23 | - | garder, à resynchroniser avec les noms réels de `.env` (15 clés, dont ONISEP_*, FT_*, LBA_API_TOKEN, RAILWAY_API_TOKEN, VERCEL_TOKEN, LANGFUSE_*) : non comparé ici |
| `.github/` | oui | 32K | 2026-04-22 | 3 | garder (cf section 6) |
| `.gitignore` | oui | 8K | 2026-09-23 | - | garder |
| `.pytest_cache/` | ignoré | 428K | 2026-04-10 | 0 | garder (cache) |
| `.python-version` | oui | 4K | 2026-04-10 | - | garder |
| `.railwayignore` | oui | 4K | 2026-09-23 | - | garder |
| `.venv/` | ignoré | 366M | 2026-09-24 | 0 | garder |
| `CLAUDE.md` | oui | 20K | 2026-09-23 | - | garder, réécrire (section 4) |
| `DEPLOY_LOT1_RUN_ME.sh` | **non** (ni suivi ni ignoré) | 8K | 2026-07-16 | - | périmé : le déplacer hors dépôt ou le supprimer (décision Matteo) ; une version voisine suivie existe déjà |
| `Dockerfile` | oui | 4K | 2026-09-23 | - | garder |
| `LICENSE` | oui | 4K | 2026-04-11 | - | garder |
| `LLM_Final.md` | oui | 40K | 2026-09-23 | - | archiver dans `docs/archive/` (audit v4.1 daté du 2026-05-10, ligne 4 ; versionné le 15/07 par 847dc05) ; aucune référence dans src/tests/scripts/CLAUDE.md/README (`git grep LLM_Final` vide) |
| `README.md` | oui | 24K | 2026-05-11 | - | garder, à actualiser (dernier commit 2026-06-13) |
| `audit_empirique_2026-06-09/` | oui | 12M | 2026-09-23 | 156 | archiver (ex. `docs/archive/audit_empirique_2026-06-09/` ou `results/_archive_...`), MAIS cité par du code : voir ci-dessous |
| `data/` | oui | 2.0G | 2026-09-27 | 6840 | garder |
| `docs/` | oui | 4.5M | 2026-09-25 | 164 | garder, ranger (section 3) |
| `experiments/` | oui | 292K | 2026-04-29 | 7 | archiver (un seul sous-dossier `phase0_baseline`, avril) ; seule citation : commentaire `src/agent/agent.py:7` vers `experiments/poc_mistral_toolcall.py`, fichier qui n'existe plus |
| `infra/` | oui | 44K | 2026-05-13 | 6 | garder si Langfuse reste l'outil d'observabilité (à trancher), sinon archiver |
| `logs/` | ignoré | 276K | 2026-05-02 | 0 | local, sans enjeu git ; purgeable à la main |
| `prompts/` | oui | 20K | 2026-05-02 | 1 | **ne pas déplacer sans changer le code** : `src/agents/hierarchical/empathic_agent.py:30-31` lit `prompts/persona_conseiller_v1.txt` |
| `pyproject.toml` | oui | 4K | 2026-06-12 | - | garder |
| `requirements-eval.txt` | oui | 4K | 2026-09-26 | - | garder |
| `requirements.lock` | oui | 4K | 2026-05-12 | - | garder (copié dans l'image, `Dockerfile:13`) |
| `requirements.txt` | oui | 4K | 2026-05-18 | - | garder |
| `research/` | oui | 232K | 2026-05-12 | 9 | archiver (analyse R du pilote de mai, `research/r-analysis-pilote-2026-05/`) ; aucune référence (`git grep research/` vide dans src/tests/scripts) ; contient `donnees_brutes.csv` : vérifier l'absence de données personnelles, le dépôt est PUBLIC |
| `results/` | oui | 360M | 2026-09-26 | 4710 | garder |
| `scripts/` | oui | 8.7M | 2026-09-23 | 131 | garder |
| `src/` | oui | 6.6M | 2026-09-25 | 246 | garder |
| `tests/` | oui | 11M | 2026-09-27 | 201 | garder |

### `DEPLOY_LOT1_RUN_ME.sh` (non suivi, 85 lignes)

Ce qu'il fait (lecture des lignes 1-85, `grep -nE '^(#|echo)|railway|git |exit'`) :
1. Garde-fous : `git fetch`, abort si `origin/main` n'est plus `EXPECTED_SHA="f10d47d"` (ligne 18) ou si l'arbre "baké" dévie
   d'origin/main, vérifie le corpus et que `railway status` pointe `orientia-api` / `production`.
2. Note l'ID du déploiement Railway courant comme ancre de rollback, demande "oui", puis `railway up --detach`.
3. Attend la bascule et valide `/health` de prod par empreinte (hash prompt `601adcee86b9`, modèle `mistral-medium-2604`).

Secrets : aucun en clair (grep `key|token|secret|password|sk-|Bearer|API` : seules correspondances = l'URL publique de prod).
Il est **périmé** : origin/main vaut 25f98b9, le script abandonnerait à l'étape 1. Son en-tête (ligne 3) renvoie à
`audit_empirique_2026-06-09/deploy_lot1_h1_prod.sh`, fichier suivi qui existe mais **diffère** (`diff -q` rc 1).

### Citations de `audit_empirique_2026-06-09/` (bloquent un déplacement sans retouche)

- `.github/workflows/golden-ci.yml:13,71` (commentaire et message du gate golden -> `golden_ci.sh`)
- `tests/test_golden_ci.py:8` (docstring -> `golden_ci.sh`)
- `scripts/bench_e2e_1403.py:29-30` (chemins par défaut `BENCH_OUT`, `BENCH_QUESTIONS`)
- `scripts/rebuild_index_c4.py:16` (commentaire, log)
- `.railwayignore:31` (exclusion, à retirer si déplacé)

## 3. `docs/`

Mesures : `git ls-files docs | wc -l` = **164 suivis** ; `find docs -type f | wc -l` = **171 sur disque**. Les 7 écarts :
`docs/INRIA_AI_ORIENTATION_PROJECT.md` (ignoré, `.gitignore:102`) et 6 `__pycache__/*.pyc` sous `docs/cerveau`.
Dates : `git log -1 --format=%cs` (dernier commit) et `git log --diff-filter=A` (création) par fichier. Hors `cerveau/`,
86 fichiers : 36 au dernier commit d'avril, 32 de mai, 7 de juin, 10 de juillet, 1 de septembre (`DECISION_LOG.md`).
Attention : les 10 "juillet" sont des fichiers de mai re-touchés en masse le 2026-07-15.

### Arborescence (2 niveaux, fichiers directs par dossier)

```
docs/                      84 fichiers directs (dont 1 ignoré)
docs/28/04/                1  ("2026 plan" : nom de fichier accidentel issu d'une date 28/04/2026)
docs/_archived/            1  (APEC_REGIONAL_SUMMARY_2026-04-24-jarvis-source.md)
docs/vivatech-2026/        1  (02_AUDIT_EXISTANT.md)
docs/cerveau/              2  (CONTRAT-cerveau.md, README.md) ; 78 suivis en tout, 84 sur disque
  etape3/ 2   etape4/ 3 (+mesures/)   etape5/ 3 (+gate_g5/, mesures/)
  etape6/ 5 (+gate_g6/, mesures/, sources/)   gate_f/ 2   lotC/ 1 (+mesures/)
```

### Vivant (ne pas déplacer)

- `docs/cerveau/` en entier : la référence (README : contrat v1.2 du 25/09/2026). Lu par le code :
  - `src/v2/prompt.py:17-19` : `DOSSIER = ... / "docs/cerveau"`, prompts v0 (etape3), v1 (etape4), v2 (etape6), v3 (etape5)
  - `src/eval/multiversion/gate_f.py:33`, `src/eval/multiversion/gate_g6.py:29,31`, `src/eval/multiversion/lanceur.py:30,32,34`
  - `tests/test_v2_etape6.py:321` exécute `docs/cerveau/etape6/gate_g6/verifie_g6.py`
  - `etape6/prompt_conseiller_v2_1.txt` n'est lu par aucun code (`grep -rn v2_1 src tests` vide) : fichier de contrat, rester.
- `docs/DECISION_LOG.md` (dernier commit 2026-09-23, 60 titres `## ADR-`, dernier ADR-066).
- `docs/PIPELINE_v4_1_FLAGS.md`, `docs/LIMITATIONS.md` tant que la prod sert v4.1 (le serveur n'importe pas `src.v2` :
  `grep -rn "src.v2" src/api/` vide) : à trancher, candidats "vivants jusqu'à la bascule v2".
- `docs/CODEBASE_REFERENCE.html` : régénéré par `scripts/generate_reference_html.py:40` ; vivant seulement si ce script l'est.

### Périmé (avril à juillet) -> `docs/archive/`

Tout le reste de la racine de `docs/` : `STRATEGIE_VISION_2026-04-16.md`, `SESSION_HANDOFF*.md`, les `SPRINT*_VERDICT*.md`,
`sprint10-*`, `sprint11-*`, `sprint12-*`, `AUDIT_*`, `SPOT_CHECK_V5_*`, `OBSERVABILITY_*`, `VERDICT_*`, `rapport-expert-*`,
`audit-*-2026-05-02.md`, `HANDOFF_*`, `BENCH_GATES.md`, `BENCHMARK_PHASE_D_2026-05-11.md`, `FUTURE_PHASES_2026-05-18.md`,
`ARCHITECTURE_EXPLICATIVE.md`, `DATA_SCHEMA_V2.md`, `DATA_INVENTORY_2026-04-26.md`, `TODO_MATTEO_APIS.md`,
`METHODOLOGY.md` (dernier commit 2026-05-11), `REVUE_MODE_RECIT_2026-06-13.md`, `research-calendrier-*`,
plus `docs/_archived/`, `docs/28/`, `docs/vivatech-2026/` (à fusionner dans `docs/archive/`).
Liste exhaustive avec dates : sortie de la commande de datation ci-dessus (86 lignes, scratchpad `docs_dates.tsv`).

### Fichiers de `docs/` lus ou écrits par du code (`grep -rn "docs/" src tests scripts --include=*.py`, littéraux hors commentaires)

Lus, donc déplacer casse :
- `docs/sprint10-E-raw-results-2026-04-29.jsonl` : `tests/test_judge_faithfulness.py:50` ET `scripts/bench_judge_vs_regex_sprint11_p0_item3.py:33`.
  **Piège** : le test fait `pytest.skip` si le fichier est absent (ligne 62-63). Le déplacer ne casse rien de visible,
  il rend 3 tests de vérité terrain silencieusement ignorés (faux vert).
- `docs/sprint11-P1-1-rerun-v5b-raw-2026-05-01.jsonl` : `scripts/bench_backstop_b_soft_sprint11_p1_1.py:66`
- `docs/sprint11-P1-1-ab-temperature-raw-2026-04-30.jsonl` : `scripts/bench_v5b_vs_v5_vs_v4_sprint11_p1_1.py:48`, `scripts/bench_v5_vs_v4_sprint11_p1_1.py:45`
- `docs/sprint11-P1-1-rerun-v5-raw-2026-04-30.jsonl` : `scripts/bench_v5b_vs_v5_vs_v4_sprint11_p1_1.py:49`
- `docs/APEC_REGIONAL_SUMMARY.md` : `src/collect/apec_regions.py:31` (lecture, ligne 201-216). Le fichier n'existe **déjà plus**
  à ce chemin (seule copie : `docs/_archived/APEC_REGIONAL_SUMMARY_2026-04-24-jarvis-source.md`) : chemin déjà cassé,
  non mesuré si un test l'exerce (`tests/test_apec_regions.py` importe le module).
- `docs/cerveau/...` : voir "Vivant".

Écrits (sorties par défaut ; déplacer ne casse pas, mais un rejeu recréera le fichier dans `docs/`) :
`scripts/bench_backstop_b_soft_sprint11_p1_1.py:68-69`, `scripts/validate_d1_d5_retrieval.py:58-59`,
`scripts/spot_check_v5.py:303`, `scripts/test_serving_e2e.py:52-53`, `scripts/observability/diff_pre_post.py:18`,
`scripts/audit_phase_0_v5.py:359`, `scripts/bench_v5b_vs_v5_vs_v4_sprint11_p1_1.py:50-51`,
`scripts/test_serving_partial_sprint11p0.py:32`, `scripts/bench_v5_vs_v4_sprint11_p1_1.py:46-47`,
`scripts/bench_judge_vs_regex_sprint11_p0_item3.py:35-36`, `scripts/audit_data_quality.py:361`,
`scripts/diag_ab_temperature_sprint11_p1_1.py:41-42`, `scripts/observability/analyze_spot_check_traces.py:36`,
`scripts/audit_corpora_schema_compliance.py:441`, `scripts/observability/analyze_multi_axis.py:40`,
`scripts/generate_reference_html.py:40`.
Les autres mentions `docs/...` (une soixantaine, ex. `docs/TODO_MATTEO_APIS.md` x26) sont des commentaires ou docstrings :
liens morts après déplacement, pas de casse.

Proposition : déplacer les 4 `.jsonl` lus avec les scripts de sprint qui les consomment (ou pointer les constantes vers
`docs/archive/`) dans le même commit, et changer `tests/test_judge_faithfulness.py:50` en même temps, en vérifiant que
les 3 tests de vérité terrain passent de "skipped" à "passed/deselected" et non l'inverse.

## 4. `CLAUDE.md` racine : sections périmées

Le fichier se déclare lui-même périmé (lignes 5-12, bannière du 05/09 : "sera réécrit au palier 3 du ménage").

| Section (lignes) | Affirmation | Mesure du 28/09 |
|---|---|---|
| Titre + intro (1-3) | "Soumission au concours INRIA" ; juges Anthropic + OpenAI | Projet devenu OrientAI (repo renommé `matjussu/OrientAI` côté API) ; les bancs récents passent par l'agent `juge-aveugle` / `claude` CLI (`scripts/judge_faithfulness.py`), pas par l'API OpenAI |
| Statut (12) | "Statut au 2026-04-16", pivot V2/RAFT | Travail courant = cerveau v2 par étapes (`docs/cerveau/`, étapes 3 à 6 et lot C mergées, PR #199 à #202 du 27-28/09, `gh run list`) |
| À lire en premier (16-23) | STRATEGIE_VISION, SESSION_HANDOFF | Derniers commits 2026-04-22 et 2026-06-13 ; la référence est `docs/cerveau/README.md` + `CONTRAT-cerveau.md` (v1.2 du 25/09) + `results/jarvis_analyse_2026-09-05/REPRISE.md` (présent sur main, dernier commit e1beb57 du 23/09) |
| Stack (27-34) | "Railway prêt mais non-actif" ; "3 202 verts au 2026-07-15" | Prod active : `GET https://orientia-api-production.up.railway.app/health` -> 200 ; canary et `DEPLOY_LOT1` visent cette prod. Tests : **3 854 collectés** (collect-only ci-dessous) ; CI du 28/09 : 3 706 passés, 149 ignorés (`gh run view 36424101026 --log`) |
| Commandes (40-64) | `pytest tests/` "3202 attendu" | Lancée telle quelle, cette commande fait de vrais appels (section 5). Les commandes de benchmark (`run_real_full`, 7 systèmes) existent encore (`src/eval/run_real_full.py`) mais ne sont plus la méthode : les bancs passent par `src/eval/multiversion/lanceur.py` |
| Observability (68-162) | Langfuse, Ragas, TODO "Phase 2 faithfulness" au 18/05 | Aucune trace d'usage récent mesurée ici (non vérifié) ; TODO datés de mai. À réduire à un pointeur |
| Architecture (166-189) | 7 dossiers src ; `tests/ (3 202 verts)` ; `experiments/ notebooks` | `ls src` : 17 dossiers (dont `v2`, `agent`, `agents`, `axe2`, `backstop`, `base_c`, `experimental`, `lookup`, `state`, `validator` absents de l'arbre) ; `docs/cerveau/` absent ; `experiments/` n'a pas de notebook |
| Décisions et ADR (195-200) | "ADR-001 -> ADR-015 actuels, prochains ADR-021+" | 60 titres `## ADR-` dans `docs/DECISION_LOG.md`, dernier ADR-066 |
| Workflow benchmark (202-209) | 32 dev + 68 test, multi-juge Sonnet + GPT-4o + Haiku | Méthode actuelle : gates par étape (gate F 30 q, G5, G6) et juge aveugle, cf contrats `docs/cerveau/*` |
| Tests (211-215) | "3 202 tests verts au 2026-07-15" | 3 854 collectés |
| Fichiers protégés (225-235) | `src/prompt/system.py` v3.2 load-bearing | Toujours présent (prod v4.1) ; le v2 lit ses prompts dans `docs/cerveau/` avec sha256 figés (`src/v2/prompt.py:21-23`) : le nouveau fichier load-bearing manque au tableau |
| Variantes systèmes (239-251) | "7-system matrix actuelle" | `src/eval/systems.py` non modifié depuis 2026-07-16 ; la comparaison actuelle se fait par versions du cerveau (`results/multiversion/2026-09-27_v2e5`, `_v2e6`) |
| Budget (255-263) | "Run F+G ~$42" | Historique d'avril, pas un budget courant |
| Confidentialité (280-287) | "Repo PRIVATE" | **Faux** : `gh repo view --json visibility` -> `PUBLIC`. Conséquence directe sur ce qui peut être versionné (ex. `research/.../donnees_brutes.csv`) |
| Reprendre une session (291-301) | `pytest tests/` "3202 attendu", `cat docs/SESSION_HANDOFF.md` | Voir ci-dessus |

### Plan de réécriture (sections, pas le texte)

1. Identité et statut daté (OrientAI, prod v4.1 servie, cerveau v2 en construction, date + mesure du statut).
2. Point de reprise : un seul pointeur vers `REPRISE.md` + `docs/cerveau/README.md` (ordre de lecture court).
3. Carte du dépôt réelle (src/v2 vs pipeline v4.1 prod, `docs/cerveau` = contrats, `results/`, `docs/archive/`).
4. Fichiers load-bearing : prompts `docs/cerveau/*` (sha256 figés dans `src/v2/prompt.py`), `prompts/persona_conseiller_v1.txt`,
   fichiers protégés v4.1 encore servis, chemins lus par des tests.
5. Tests : commande sûre par défaut (hors ligne, sans `.env`), nombre attendu avec date et commande de mesure, suites qui appellent le réseau et comment les lancer volontairement.
6. Mesure et bancs : lanceur multiversion, gates par étape, juge aveugle, règle budget / go Matteo.
7. Prod et déploiement : Railway, `/health` avec empreinte, canary (état réel), renvoi au skill `/deploy`.
8. Git et ménage : conventions de branches, étiquettes `archive/*`, interdiction de merger `jarvis/*`, PR empilées à re-cibler.
9. Confidentialité : dépôt PUBLIC, ce qui ne doit pas être versionné.
10. Historique : un paragraphe + lien vers `docs/archive/` (Run F+G, matrice 7 systèmes, observabilité de mai).

## 5. `OFFLINE_JUDGE_TESTS`

Où elle est lue (`grep -rn OFFLINE_JUDGE_TESTS` hors `.venv`) : **un seul lecteur en code**, `tests/test_judge_faithfulness.py:38`
(`SKIP_REAL = os.environ.get("OFFLINE_JUDGE_TESTS") == "1"`), utilisée par le marqueur `skip_real` (lignes 39-42).
Posée par la CI : `.github/workflows/golden-ci.yml:41` (`OFFLINE_JUDGE_TESTS: "1"`). Le reste des occurrences est de la doc
(REPRISE.md:73 et 571, rapports `results/donnee_etape_b|c`, `results/multiversion/...`, `docs/cerveau/etape6/CONTRAT-etape6.md:902,1387`).
Pas de `conftest.py` (absent), pas de `pytest.ini`/`setup.cfg` ; `pyproject.toml:11-17` déclare les marqueurs `golden` et
`integration` sans les exclure par défaut (pas d'`addopts`).

Comportement par défaut aujourd'hui (variable absente) : les 8 tests marqués `@skip_real` (lignes 93, 107, 120, 137, 157,
184, 215, 243) appellent réellement `claude` en sous-processus (Haiku, docstring lignes 13-15 : "~$0.001 x 5 tests + ~3 min").

Autre test qui appelle le réseau par défaut sur ce poste, **sans être couvert par la variable** :
- `tests/test_golden_ci.py:19` : `skipif(not index_available())`. `src/eval/golden_ci.py:45-54` charge **tout** `.env` dans
  `os.environ` si `MISTRAL_API_KEY` est absent, et ce dès la collecte (décorateur évalué à l'import). Sur ce poste l'index
  existe (`data/embeddings/formations.index`, 213 Mo) et `.env` contient `MISTRAL_API_KEY` (noms de clés seulement,
  `cut -d= -f1 .env`) : le test tourne et appelle l'API Mistral (`golden_ci.py:118`, embeddings des questions golden, payant).
  Effet de bord : toutes les clés de `.env` (Anthropic, OpenAI, Railway, Vercel...) se retrouvent dans l'environnement de toute la session pytest.
- `tests/test_citation_check.py:171` (`golden`) et `tests/test_rncp.py:250` (`integration`) lisent des fichiers locaux, pas le réseau.
- `tests/test_onisep.py` : requêtes mockées (`patch("src.collect.onisep.requests.post")`).
- Recherche heuristique seulement (`grep` sur `requests.|httpx.|urllib.request|subprocess ... claude` dans tests/) :
  l'absence d'autres appels n'est **pas prouvée**. Contrôle positif pour la prouver : lancer la suite sans réseau
  (ex. `unshare -rn`) et lister les échecs.

Ce qu'il faudrait changer pour du hors-ligne par défaut :
1. Inverser le sens : une variable d'adhésion (ex. `LIVE_JUDGE_TESTS=1`) au lieu d'un retrait, ou un marqueur `live`
   exclu par `addopts = "-m 'not live and not golden'"` dans `pyproject.toml`.
2. `tests/test_golden_ci.py` : ne plus appeler `_load_env()` dans le `skipif` ; exiger une clé déjà présente dans
   l'environnement ou le marqueur explicite. Aujourd'hui la simple collecte lit `.env`.
3. Garder `OFFLINE_JUDGE_TESTS` reconnu un temps pour la CI (ligne 41 du workflow), puis la retirer.
4. Falsification : rejouer une fois avec le réseau coupé et exiger 0 échec, et une fois avec `LIVE_*=1` pour vérifier que les 8 tests repassent en "passed".

Comptage demandé : `OFFLINE_JUDGE_TESTS=1 .venv/bin/python -m pytest --collect-only -q | tail -3` ->
**`3854 tests collected in 3.48s`**, 0 erreur de collecte (`grep -ciE '^ERROR'` = 0), dont 32 dans `test_judge_faithfulness.py`.
Écart assumé avec la commande demandée : j'ai ajouté `MISTRAL_API_KEY=dummy-collect-only` (pour que `_load_env` ne lise
pas `.env`, cf. ci-dessus) et `-p no:cacheprovider` ; ni l'un ni l'autre ne change le nombre collecté (la collecte n'exécute
pas les tests, `skipif` n'enlève rien de la collecte). La CI du 28/09 compte 3 706 + 149 = 3 855 (1 d'écart non expliqué, non creusé).

## 6. Surveillance

Workflows (`.github/workflows/`, `gh workflow list --all` : les 3 `active`, aucun désactivé) :

| Workflow | Déclencheurs | Secret requis | État mesuré |
|---|---|---|---|
| `canary-answer.yml` (Canary prod /answer) | `schedule: '23 * * * *'` (horaire) + `workflow_dispatch` | `ORIENTIA_API_KEY` | 100/100 derniers runs `success` (`gh run list --workflow canary-answer.yml --limit 100`) mais **non armé** : annotation du run 36389363813 = "Canary non arme - Secret ORIENTIA_API_KEY absent ... Le canary ne surveille RIEN". Vert sur l'existence. Cadence réelle ~6-7 runs/jour au lieu de 24 (horodatages 27-28/09) |
| `golden-ci.yml` (Golden CI) | `pull_request`, `push` sur main, `workflow_dispatch` | `MISTRAL_API_KEY` (job golden seulement) | Job pytest déterministe vert (run 36424101026 : 3 706 passés, 149 ignorés). Job `golden-retrieval-gate` ne tourne que sur `workflow_dispatch` et sort en `exit 0` si le cache `faiss-index-v1` ou le secret manque : `gh cache list` ne montre que 2 caches `setup-python-...`, donc gate jamais armé |
| `data-refresh-monthly.yml` (Monthly Data Refresh) | `schedule` le 1er du mois + `workflow_dispatch` | `MISTRAL_API_KEY` (rebuild FAISS manuel seulement) | 5 runs mensuels `success` (01/05 au 01/09). Annotation du 01/09 : "ROME zip absent - a refresh manuellement v2". Aucune PR `data/auto-refresh-*` jamais ouverte (jointure sur les 197 PR) : soit rien ne change, soit la détection ne voit rien ; log du run 33486132728 non récupérable (`gh run view --log` rend 0 ligne), **non mesuré** |

Secrets : `gh secret list` rc 0, sortie vide ; `gh api repos/matjussu/OrientIA/actions/secrets` -> `total=0`. Aucun secret
d'Actions au niveau dépôt, donc `ORIENTIA_API_KEY` et `MISTRAL_API_KEY` absents. 19 environnements existent
(`orientia-api / production` + 18 `OrientAI-pr-*`, créés par l'intégration Railway) : leurs secrets d'environnement n'ont
pas été listés, et le job canary ne déclare pas d'`environment`, donc ils ne lui seraient pas visibles de toute façon.

Autres scripts de santé/canary : aucun dans `scripts/` sauf `smoke_ft_live.py` (API France Travail) ; dans
`audit_empirique_2026-06-09/` : `smoke_prod_vivatech.sh`, `verify_prod_0825.sh`, `verify_recit_prod.sh`,
`canary_2026-06-12/` et `VERDICT_canary_juge_2026-06-12.md` (juge, pas prod), tous manuels. Pas d'uptime externe trouvé
dans le dépôt (non vérifié hors dépôt : Railway, Vercel, services tiers).

Ce qui manque pour que la surveillance tourne vraiment :
1. Poser le secret `ORIENTIA_API_KEY` dans les secrets Actions du dépôt (valeur dans Railway, service `orientia-api`) : geste Matteo.
2. Faire échouer (rouge) le canary quand il n'est pas armé, au lieu de `exit 0` vert, sinon l'absence reste invisible.
3. Contrôle positif du canary une fois armé : `workflow_dispatch` avec une question vers une URL cassée, voir l'issue `canary-prod` s'ouvrir.
4. Golden gate : seeder le cache `faiss-index-v1` et poser `MISTRAL_API_KEY`, ou assumer qu'il est local-only et le dire.
5. La cadence horaire n'est pas tenue par GitHub (~1 run / 3-4 h mesuré) : si l'heure compte, un ping externe est nécessaire.

## Non mesuré

- Contenu des logs des runs mensuels de refresh (0 ligne via `gh`).
- Secrets des 19 environnements GitHub.
- Absence d'autres tests réseau (recherche par motif seulement, pas de run sans réseau).
- Pertinence actuelle de Langfuse / `infra/` (aucune mesure d'usage).
- Données personnelles éventuelles dans `research/r-analysis-pilote-2026-05/donnees_brutes.csv` (non ouvert).
- Écart de 1 test entre la collecte locale (3 854) et la CI (3 855).
