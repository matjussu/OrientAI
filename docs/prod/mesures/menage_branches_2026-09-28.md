# Ménage des branches, liste exacte (lot 1, 28/09/2026)

Preuves recalculées le 28/09 après `git fetch --prune origin`, contre `origin/main` = `25f98b9`, par un
script en lecture seule : `git merge-base --is-ancestor <tête> origin/main` (code retour), `git cherry origin/main
<tête>` (lignes `+`), `git rev-list --count origin/main..<tête>`, jointure sur les PR (`gh pr list --state all`, par nom
de branche et par sha de tête). Hors liste : `main`, `docs/contrat-prod-v2`, `chore/lot1-menage`.

Ordre d'exécution : étiquettes créées et poussées, vérifiées sur le distant (`git ls-remote --tags`), puis PR fermées,
puis suppressions, en vérifiant avant chaque suppression que la tête n'a pas bougé depuis ce relevé.

Comptes : (a) 136 refs mergées ; (b) 12 refs dont le contenu est sur main ; (c) 45 refs archivées en 27 étiquettes puis supprimées.

## (c) Étiquettes à créer, puis refs supprimées

| Étiquette | sha | Ref | Commits hors main | Non équivalents | PR |
|---|---|---|---|---|---|
| `archive/axe2/pydantic-profileclarifier` | `62f5c72` | `axe2/pydantic-profileclarifier` | 1 | 1 | #12 OPEN (base main) |
| `archive/axe2/pydantic-profileclarifier` | `62f5c72` | `origin/axe2/pydantic-profileclarifier` | 1 | 1 | #12 OPEN (base main) |
| `archive/claude/orientai-audit-research-ziab4f` | `16c5fef` | `origin/claude/orientai-audit-research-ziab4f` | 1 | 1 | - |
| `archive/dev/data-sources-expansion` | `4a2b96b` | `dev/data-sources-expansion` | 4 | 4 | - |
| `archive/dev/j7-phase-c-hygiene` | `9642368` | `dev/j7-phase-c-hygiene` | 1 | 1 | - |
| `archive/dev/rome-api-scaffold` | `16848df` | `dev/rome-api-scaffold` | 2 | 2 | - |
| `archive/diag/sprint11-P1-leak-comment-quoi` | `b653ab7` | `diag/sprint11-P1-leak-comment-quoi` | 2 | 2 | - |
| `archive/diag/sprint11-P1-leak-comment-quoi` | `b653ab7` | `origin/diag/sprint11-P1-leak-comment-quoi` | 2 | 2 | - |
| `archive/doc/notation-v5-humaine` | `8f9480e` | `doc/notation-v5-humaine` | 1 | 1 | #63 MERGED (base feat/faiss-rebuild-multi-corpus-bench-v5) |
| `archive/doc/notation-v5-humaine` | `8f9480e` | `origin/doc/notation-v5-humaine` | 1 | 1 | #63 MERGED (base feat/faiss-rebuild-multi-corpus-bench-v5) |
| `archive/docs/sprint9-data-50-prompts-draft` | `ab0ab3d` | `docs/sprint9-data-50-prompts-draft` | 2 | 2 | - |
| `archive/docs/sprint9-data-50-prompts-draft` | `ab0ab3d` | `origin/docs/sprint9-data-50-prompts-draft` | 2 | 2 | - |
| `archive/docs/sprint9-sample-humain-protocol` | `cc4ccb6` | `docs/sprint9-sample-humain-protocol` | 1 | 1 | - |
| `archive/docs/sprint9-sample-humain-protocol` | `cc4ccb6` | `origin/docs/sprint9-sample-humain-protocol` | 1 | 1 | - |
| `archive/feat/3-corpora-aggreges` | `c8db4dd` | `feat/3-corpora-aggreges` | 1 | 1 | #66 MERGED (base feat/reranker-domain-aware) |
| `archive/feat/3-corpora-aggreges` | `c8db4dd` | `origin/feat/3-corpora-aggreges` | 1 | 1 | #66 MERGED (base feat/reranker-domain-aware) |
| `archive/feat/bench-personas-2026-04-24` | `6e86948` | `feat/bench-personas-2026-04-24` | 1 | 1 | #47 OPEN (base main) |
| `archive/feat/bench-personas-2026-04-24` | `6e86948` | `origin/feat/bench-personas-2026-04-24` | 1 | 1 | #47 OPEN (base main) |
| `archive/feat/faiss-rebuild-multi-corpus-bench-v5` | `40c68e6` | `origin/feat/faiss-rebuild-multi-corpus-bench-v5` | 2 | 1 | #61 MERGED (base main) |
| `archive/feat/h1-lot2-relevance-set` | `c7402d3` | `feat/h1-lot2-relevance-set` | 1 | 1 | - |
| `archive/feat/h1-lot2-relevance-set` | `c7402d3` | `origin/feat/h1-lot2-relevance-set` | 1 | 1 | - |
| `archive/feat/reranker-domain-aware` | `b705b1d` | `origin/feat/reranker-domain-aware` | 2 | 1 | #65 MERGED (base main) |
| `archive/feat/sprint10-A-sop-corpus-router` | `a4a9b2e` | `feat/sprint10-A-sop-corpus-router` | 3 | 3 | - |
| `archive/feat/sprint12-D5-inserjeunes-insersup-data-gouv` | `26b565d` | `feat/sprint12-D5-inserjeunes-insersup-data-gouv` | 2 | 2 | #115 CLOSED (base main) |
| `archive/feat/sprint12-D5-inserjeunes-insersup-data-gouv` | `26b565d` | `origin/feat/sprint12-D5-inserjeunes-insersup-data-gouv` | 2 | 2 | #115 CLOSED (base main) |
| `archive/feat/sprint12-axe-2-agent-pipeline-bench` | `5f8e773` | `feat/sprint12-axe-2-agent-pipeline-bench` | 2 | 2 | #116 OPEN (base main) |
| `archive/feat/sprint12-axe-2-agent-pipeline-bench` | `5f8e773` | `origin/feat/sprint12-axe-2-agent-pipeline-bench` | 2 | 2 | #116 OPEN (base main) |
| `archive/feat/sprint12-axe-2-agentic-phase-1` | `656823c` | `feat/sprint12-axe-2-agentic-phase-1` | 4 | 4 | - |
| `archive/feat/sprint12-axe-2-agentic-phase-1` | `656823c` | `origin/feat/sprint12-axe-2-agentic-phase-1` | 4 | 4 | - |
| `archive/feat/sprint12-axe-2-golden-pipeline` | `b41bc73` | `feat/sprint12-axe-2-golden-pipeline` | 9 | 9 | #117 OPEN (base main) |
| `archive/feat/sprint12-axe-2-golden-pipeline` | `b41bc73` | `origin/feat/sprint12-axe-2-golden-pipeline` | 9 | 9 | #117 OPEN (base main) |
| `archive/feat/sprint12-bench-mistral-large-vs-medium` | `3306843` | `feat/sprint12-bench-mistral-large-vs-medium` | 1 | 1 | - |
| `archive/feat/sprint8-w2-axe2-financement-opco-complets` | `52e8352` | `feat/sprint8-w2-axe2-financement-opco-complets` | 1 | 1 | #99 OPEN (base main) |
| `archive/feat/sprint8-w2-axe2-financement-opco-complets` | `52e8352` | `origin/feat/sprint8-w2-axe2-financement-opco-complets` | 1 | 1 | #99 OPEN (base main) |
| `archive/feat/sprint9-data-pipeline-agentique` | `fbd6202` | `feat/sprint9-data-pipeline-agentique` | 14 | 14 | #101 OPEN (base main) |
| `archive/feat/sprint9-data-pipeline-agentique` | `fbd6202` | `origin/feat/sprint9-data-pipeline-agentique` | 14 | 14 | #101 OPEN (base main) |
| `archive/feature/alpha-restricted-llm` | `4076075` | `feature/alpha-restricted-llm` | 1 | 1 | - |
| `archive/feature/calendrier-dse-crous` | `40700b8` | `feature/calendrier-dse-crous` | 1 | 1 | #126 OPEN (base main) |
| `archive/feature/calendrier-dse-crous` | `40700b8` | `origin/feature/calendrier-dse-crous` | 1 | 1 | #126 OPEN (base main) |
| `archive/feature/orientai-prod-revert-c-volume` | `f4c28c9` | `feature/orientai-prod-revert-c-volume` | 1 | 1 | #154 OPEN (base main) |
| `archive/feature/orientai-prod-revert-c-volume` | `f4c28c9` | `origin/feature/orientai-prod-revert-c-volume` | 1 | 1 | #154 OPEN (base main) |
| `archive/fix/factcard-salaire-attribution-insertion-pro` | `87a57a1` | `fix/factcard-salaire-attribution-insertion-pro` | 2 | 1 | #155 CLOSED (base main) |
| `archive/fix/factcard-salaire-attribution-insertion-pro` | `87a57a1` | `origin/fix/factcard-salaire-attribution-insertion-pro` | 2 | 1 | #155 CLOSED (base main) |
| `archive/jarvis/analyse-2026-09-05` | `c1dfb48` | `jarvis/analyse-2026-09-05` | 2 | 2 | - |
| `archive/jarvis/analyse-2026-09-05` | `c1dfb48` | `origin/jarvis/analyse-2026-09-05` | 2 | 2 | - |

## (b) Refs supprimées, contenu déjà sur main

| Ref | sha | Preuve |
|---|---|---|
| `dev/data-phase1a-fill-typage-region` | `086d5c4` | git cherry origin/main : 0 ligne + (17 commits hors main, tous équivalents) |
| `dev/j7-phase-a-fixes` | `5d86690` | git cherry origin/main : 0 ligne + (1 commits hors main, tous équivalents) |
| `feature/corpus-url-enrichment` | `613f000` | PR #163 squash-mergée dans main (a7bab74 ancêtre rc 0), tête PR = tête branche (branche PR : feature/narrative-adaptive-form) |
| `origin/feature/data-surgery-vague-0` | `d028d50` | git cherry origin/main : 0 ligne + (5 commits hors main, tous équivalents) |
| `feature/narrative-adaptive-form` | `613f000` | PR #163 squash-mergée dans main (a7bab74 ancêtre rc 0), tête PR = tête branche (branche PR : feature/narrative-adaptive-form) |
| `origin/feature/narrative-adaptive-form` | `613f000` | PR #163 squash-mergée dans main (a7bab74 ancêtre rc 0), tête PR = tête branche (branche PR : feature/narrative-adaptive-form) |
| `feature/orientai-mode-recit` | `5b26f67` | git cherry origin/main : 0 ligne + (4 commits hors main, tous équivalents) |
| `origin/feature/orientai-mode-recit` | `e919273` | git cherry origin/main : 0 ligne + (3 commits hors main, tous équivalents) |
| `feature/vague-0-5-polish` | `b6d8b3f` | git cherry origin/main : 0 ligne + (4 commits hors main, tous équivalents) |
| `origin/feature/vague-0-5-polish` | `b6d8b3f` | git cherry origin/main : 0 ligne + (4 commits hors main, tous équivalents) |
| `origin/fix/pont-h1-pydantic-max-length-3000` | `b400b59` | git cherry origin/main : 0 ligne + (1 commits hors main, tous équivalents) |
| `origin/fix/pont-h2-mistral-timeout-25s` | `7d77b27` | git cherry origin/main : 0 ligne + (1 commits hors main, tous équivalents) |

## (a) Refs supprimées, ancêtres de origin/main (rc 0 pour chacune)

| Ref | sha |
|---|---|
| `origin/bench/persona-complet-baseline-pre-agentique` | `73c8122` |
| `chore/archive-results-avril-mai-2026` | `7f84d0b` |
| `origin/chore/archive-results-avril-mai-2026` | `7f84d0b` |
| `origin/chore/h0-hygiene-repo` | `7c034f8` |
| `origin/chore/h1-deploy-lot1-script` | `d01e1ca` |
| `origin/chore/h1-lot1-guardrails-dormants` | `35ca1c1` |
| `origin/chore/version-docs-canoniques` | `847dc05` |
| `origin/deploy/data-fills-1304` | `c83c60c` |
| `origin/deploy/volume-migration-1501` | `bf9575e` |
| `origin/dev/evening-23-04` | `4337fba` |
| `origin/doc/adr-mistral-timeout` | `749b570` |
| `origin/doc/r3-revert-triple-run-final` | `237aef9` |
| `docs/analyse-jarvis-2026-09-05` | `6f17656` |
| `origin/docs/analyse-jarvis-2026-09-05` | `6f17656` |
| `docs/audit-golden-qa-2026-05-02` | `db06a8e` |
| `origin/docs/audit-golden-qa-2026-05-02` | `0f2b782` |
| `origin/docs/bench-dedie-dares-triple-run-blocs` | `4bb0282` |
| `docs/cerveau-contrat` | `587c377` |
| `origin/docs/cerveau-contrat` | `587c377` |
| `origin/docs/codebase-reference-html` | `c679a9f` |
| `origin/docs/data-inventory-refresh-2026-04-26` | `546d907` |
| `docs/etape-c-contrat` | `e763fbb` |
| `origin/docs/etape-c-contrat` | `e763fbb` |
| `origin/docs/future-phases-2026-05-18` | `d060423` |
| `origin/docs/reprise-etat-23-09` | `517e3af` |
| `origin/feat/3-corpora-aggreges-rebase` | `5e961b9` |
| `origin/feat/adr-046-regenerate-script` | `4d55acf` |
| `origin/feat/agent-sprint1-profile-clarifier` | `6f7b2ba` |
| `origin/feat/agent-sprint2-query-reformuler` | `546b7be` |
| `origin/feat/agent-sprint3-fetch-stat-latency` | `c9aa6b1` |
| `origin/feat/agent-sprint4-end-to-end-bench` | `3b75190` |
| `origin/feat/agent-sprint5-rebench-apples-audit` | `bf67f8e` |
| `origin/feat/apec-pdf-ingestion` | `0bebc89` |
| `origin/feat/apec-regions-corpus` | `94fe419` |
| `feat/banc-confirmation-modeles` | `cac6ba9` |
| `origin/feat/banc-confirmation-modeles` | `cac6ba9` |
| `origin/feat/bench-multi-domain` | `d216d8c` |
| `origin/feat/cfa-merger-integration` | `6c14f35` |
| `feat/concordance-page-publique` | `da8bf3d` |
| `origin/feat/concordance-page-publique` | `da8bf3d` |
| `origin/feat/crous-ingestion` | `af64aa3` |
| `origin/feat/dares-metiers-2030` | `c986f74` |
| `feat/donnee-etape-a` | `1c9de18` |
| `origin/feat/donnee-etape-a` | `1c9de18` |
| `feat/donnee-etape-b-1` | `363c7f9` |
| `origin/feat/donnee-etape-b-1` | `363c7f9` |
| `feat/donnee-etape-b-2` | `b9554e4` |
| `origin/feat/donnee-etape-b-2` | `b9554e4` |
| `feat/etape-c-construction` | `6d9e13d` |
| `origin/feat/etape-c-construction` | `6d9e13d` |
| `feat/etape-d-grille` | `bc45fe5` |
| `origin/feat/etape-d-grille` | `bc45fe5` |
| `feat/etape1-instrument-multiversion` | `bcbd5ef` |
| `origin/feat/etape1-instrument-multiversion` | `bcbd5ef` |
| `origin/feat/france-comp-blocs-rncp` | `ba39b16` |
| `origin/feat/ft-live-ingestions` | `a2e9b22` |
| `origin/feat/h1-lot1-answer-pur` | `1fe9e98` |
| `origin/feat/h1-lot1-bench-serving` | `d0c5c4e` |
| `origin/feat/h1-lot1-pin-modeles-provenance` | `3cac645` |
| `origin/feat/h1-lot1-r8-r9-prompt-servi` | `0c255e2` |
| `origin/feat/h1-lot1-verif-chiffre-source` | `69e0b4f` |
| `origin/feat/ideo-fiches-metiers` | `780ee50` |
| `origin/feat/insee-salaan-2023-ingestion` | `3e7b659` |
| `origin/feat/insee-scaffold` | `6b53e05` |
| `origin/feat/inserjeunes-ingestion` | `311022b` |
| `origin/feat/insersup-ingestion` | `a6ebc8c` |
| `origin/feat/ip-doc-doctorat` | `94c45e9` |
| `feat/lot0-banc-gate` | `0b8ac3f` |
| `origin/feat/lot0-banc-gate` | `0b8ac3f` |
| `origin/feat/multi-corpus-metiers` | `74c4323` |
| `origin/feat/multi-corpus-router` | `dee5339` |
| `origin/feat/narrative-structured-emit` | `e6da3df` |
| `origin/feat/orientai-bloc-a-factcard` | `9f3cbac` |
| `origin/feat/orientai-j2-select-sigles` | `24f2990` |
| `origin/feat/parcours-bacheliers` | `42f3f41` |
| `origin/feat/sprint10-B-normalize-frontmatter-reembed` | `4d49cc8` |
| `origin/feat/sprint10-C-activate-filter-default` | `4a7ee74` |
| `origin/feat/sprint10-D-golden-qa-fewshot` | `bf012f2` |
| `origin/feat/sprint10-E-cli-tests-e2e-mesures` | `05c3421` |
| `origin/feat/sprint10-rag-filtre-metadonnees` | `6545d68` |
| `origin/feat/sprint10-textualisation-onisep-rncp` | `d9d3d5e` |
| `origin/feat/sprint11-P0-buffer-session` | `d0afe5a` |
| `origin/feat/sprint11-P0-item4-rerun-e2e` | `915fb57` |
| `origin/feat/sprint11-P0-llm-judge-faithfulness` | `9c9b59d` |
| `origin/feat/sprint11-P0-prompt-refonte` | `beeb8ca` |
| `origin/feat/sprint11-P1-1-backstop-b-soft` | `7f7b7fb` |
| `origin/feat/sprint11-P1-1-strict-grounding-stats` | `12c7047` |
| `origin/feat/sprint12-D1-profil-admis-expose-rag` | `0d10280` |
| `origin/feat/sprint6-bench-rebuild-verdict` | `a332607` |
| `origin/feat/sprint6-dares-re-agg-fap-region` | `af62c26` |
| `origin/feat/sprint6-domtom-territorial` | `415e84e` |
| `origin/feat/sprint6-financement-corpus` | `36bcc19` |
| `origin/feat/sprint6-inserjeunes-bacpro-re-agg` | `7b6f8ba` |
| `origin/feat/sprint6-onisep-bacpro-qualitatif` | `3199d97` |
| `origin/feat/sprint7-action1-fact-check-redesign` | `dfc13d8` |
| `origin/feat/sprint7-action2-bench-enrichi` | `3a8ce60` |
| `origin/feat/sprint7-action3-anti-hallu-llm` | `c920a9a` |
| `origin/feat/sprint7-action3b-r6-citation-inline` | `bf7c6fa` |
| `origin/feat/sprint7-action4-amplifier-3b-granularite3` | `a724cc1` |
| `origin/feat/sprint7-action5-tuner-intent` | `22f834a` |
| `origin/feat/sprint7-bench-final-verdict` | `ec4516b` |
| `feat/sprint7-user-test-v3` | `aff0687` |
| `origin/feat/sprint7-user-test-v3` | `da9e712` |
| `origin/feat/sprint8-w1-bench-check-verdict` | `59ad781` |
| `origin/feat/sprint8-w1-data-corrections-5-erreurs` | `41a9f70` |
| `origin/feat/sprint8-w1-fix-bug-q8-github-url` | `19f3514` |
| `origin/feat/sprint8-w2-axe1-drom-enrichi` | `b7012e4` |
| `origin/feat/sprint9-archi-multi-agents-hierarchique` | `764a766` |
| `origin/feat/v4-fact-checker-mistral-small` | `bef7532` |
| `origin/feature/c2b-salaire-insersup-doctorat` | `161ae67` |
| `origin/feature/embed-annexes-text-field-chantier-c-plus` | `112078a` |
| `origin/feature/orientai-batch-data-0825` | `2a55941` |
| `origin/feature/orientai-golden-ci-0825` | `ad62261` |
| `origin/feature/orientai-neutralize-dense-sigle-0825` | `9292b69` |
| `origin/feature/orientai-prod-align-railway` | `76d37e6` |
| `origin/feature/orientai-prod-option-c` | `b89f611` |
| `origin/feature/orientai-verdict-regel-0825` | `ab1a84a` |
| `origin/feature/router-llm-quad-subindexes` | `76a4f63` |
| `origin/feature/vague-0-5-redo` | `3cf9b96` |
| `origin/feature/vague-1-data-surgery` | `c9c2728` |
| `origin/feature/vague-3-enrichment` | `8d80986` |
| `origin/fix/audit-and-data-quality` | `6a57800` |
| `fix/base-c-insertion` | `32a8aad` |
| `origin/fix/base-c-insertion` | `32a8aad` |
| `origin/fix/codebase-reference-graphs-render` | `3f7a35c` |
| `origin/fix/codebase-reference-mermaid-dagre` | `672a763` |
| `origin/fix/dares-boost-tune-1.0` | `074466b` |
| `origin/fix/dedup-parcoursup` | `134c1be` |
| `origin/fix/factcard-salaire-attribution` | `4a9e650` |
| `origin/fix/ft-scope-names` | `4719336` |
| `origin/fix/parse-pistes-grouping` | `85c74fa` |
| `origin/fix/q11-domain-hint-voie-pre-bac` | `70fe7d7` |
| `origin/fix/rome-j11-social-mapping-order-1840` | `c65ba06` |
| `origin/fix/spot-check-v5-regressions-2026-05-13` | `422c6ee` |
| `origin/fix/v3-fiche-to-text-anti-hallu` | `6ed21c5` |
| `origin/fix/v4-romeo-payload-openapi` | `bba6eaa` |

## PR ouvertes à fermer (C7)

- #12 : sa branche est archivée en `archive/axe2/pydantic-profileclarifier`
- #47 : sa branche est archivée en `archive/feat/bench-personas-2026-04-24`
- #99 : sa branche est archivée en `archive/feat/sprint8-w2-axe2-financement-opco-complets`
- #101 : sa branche est archivée en `archive/feat/sprint9-data-pipeline-agentique`
- #116 : sa branche est archivée en `archive/feat/sprint12-axe-2-agent-pipeline-bench`
- #117 : sa branche est archivée en `archive/feat/sprint12-axe-2-golden-pipeline`
- #126 : sa branche est archivée en `archive/feature/calendrier-dse-crous`
- #154 : sa branche est archivée en `archive/feature/orientai-prod-revert-c-volume`
