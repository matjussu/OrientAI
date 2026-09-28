# Mesures back et Railway, 28/09/2026 (Claudette, ordre 2026-09-28-1525, phase A)

Lecture seule. Aucun geste sur Railway, aucune variable modifiée, aucun appel payant. Les secrets ne sont jamais
affichés : les variables Railway sont listées par leur NOM (`railway variables --json`, clés seulement), et seules
des variables non secrètes nommées une à une ont été lues en valeur (chemins, `ENV`).

## 1. Railway

Commandes : `railway status`, `railway status --json` (structure puis champs de l'instance, variables exclues),
`railway logs --build <id>`, `railway volume files --volume orientia-api-volume list /`, `railway variables --json`
(clés seulement).

| Point | Mesure |
|---|---|
| Projet, environnement | `orientia-api`, un seul environnement `production` (EU West, `europe-west4`) |
| Service | `orientia-api`, source GitHub `matjussu/OrientAI` branche `main`, builder `DOCKERFILE` (`/Dockerfile`) |
| Instances | `numReplicas: 1`, une instance `RUNNING` |
| Déploiement actif | `2dc97da8`, créé le 2026-09-10 12:01Z par `railway up` depuis le poste (`cliCaller: claude_code`, `reason: redeploy`), statut `SUCCESS` |
| Dernier déploiement | `b3c42a6b`, créé le 2026-09-28 12:47Z par le merge de #202 (25f98b9), `FAILED` |
| Healthcheck Railway | aucun (`healthcheckPath: null`) ; redémarrage `ON_FAILURE`, 10 essais |
| Domaine | `orientia-api-production.up.railway.app`, port cible 8080 ; aucun domaine personnalisé |
| Volume | `orientia-api-volume`, monté sur `/app/data/embeddings`, 734 Mo utilisés sur 5 000 Mo, état `READY` |
| Contenu du volume | `formations.index` (213 Mo), 4 sous-index `formations_v7_*` (196 Mo), `formations_partition_manifest.json`, `golden_qa.index` (2,8 Mo), `test_upload.json` (reste d'un essai du 13/06), `lost+found` |
| Mémoire, CPU | **non mesurés** (pas de métrique lue ; le commentaire de `src/api/server.py` annonce environ 1,5 Go par worker, non vérifié) |

### Cause exacte de l'échec du build

Journal de build de `b3c42a6b` (35 lignes, étapes 1 à 6 réussies) :

```
[ERRO] [7/9] COPY data/processed/formations.json ./data/processed/formations.json
Build Failed: build daemon returned an error < failed to solve: failed to compute cache key: failed to calculate
checksum of ref ...: "/data/processed/formations.json": not found >
```

`data/processed/formations.json` est ignoré par git (`.gitignore:46`) : un build depuis GitHub ne l'a jamais. Le
`Dockerfile` (l.31) le copie dans l'image. La prod ne se met donc à jour que par un `railway up` lancé depuis le poste,
qui envoie le fichier local (`.railwayignore` le ré-inclut). Dernier en date : le 10/09.

### Variables du service (noms seulement)

`ANTHROPIC_API_KEY`, `DEPLOY_TIMESTAMP`, `ENV`, `MISTRAL_API_KEY`, `ONISEP_APP_ID`, `ONISEP_EMAIL`, `ONISEP_PASSWORD`,
`ONISEP_USERNAME`, `OPENAI_API_KEY`, `ORIENTIA_API_KEY`, `ORIENTIA_FICHES_PATH`, `ORIENTIA_INDEX_PATH`,
`ORIENTIA_NARRATIVE_MODE`, `PLATFORM_ORIGIN`, `PYTHONPATH`, `PYTHONUNBUFFERED`, plus les `RAILWAY_*` du système.

Valeurs lues (non secrètes) : `ENV=prod`, `ORIENTIA_FICHES_PATH=data/processed/formations.json`,
`ORIENTIA_INDEX_PATH=data/embeddings/formations.index`, `ORIENTIA_NARRATIVE_MODE=1`, `PYTHONPATH=/app`.

Constat : `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` et les 4 `ONISEP_*` sont posées sur le service de prod alors que le
serveur ne lit que `MISTRAL_API_KEY`, `ORIENTIA_API_KEY`, `ORIENTIA_*`, `ENV`, `PLATFORM_ORIGIN`
(`grep -n "environ" src/api/server.py`). Surface inutile (non vérifié : un module importé au démarrage pourrait en lire
une ; à trancher au lot 1, retrait = geste de prod du lot 2).

## 2. `/health` de la prod

`GET https://orientia-api-production.up.railway.app/health` (public, sans clé), 28/09 13:26Z :
`ok: true`, `version: v4.1`, `index_size: 52040`, provenance `prompt 601adcee86b9`, `corpus 2e4276e6155b`,
`index 8c91dfcf5323`, `model_gen mistral-medium-2604`, `model_aux mistral-small-2603`, `model_embed mistral-embed-2312`.
C'est le v1 du lot 1 de juillet.

## 3. Le v2 n'est servi par aucune route

`grep -rn "src.v2" src/api/` : vide. `src/api/server.py` (778 lignes) expose `/health`, `/answer`, `/answer/stream`,
tous sur le pipeline v1 (`make_production_pipeline`). La route `/v2/answer/stream` est à écrire (lot 2).

Le v2 s'appelle en synchrone (`Pipeline.repondre(message, etat, on_etape)`, `src/v2/pipeline.py:282`) et rend la
réponse entière une fois vérifiée ; `on_etape` reçoit une phrase par appel d'outil. Il n'y a pas de flux de jetons.

## 4. Ce que le v2 lit au démarrage et à l'usage

Mesure : arbre simulé de l'image (scratchpad, `git archive HEAD src data/procedures` + la base C), `HOME` vide,
environnement vide, construction de `Pipeline(..., prompt="v3", connaissance=True, conversation=True)` avec
`Outils(conversation=True)`, puis appel hors ligne de `trouver_commune`, `trouver_formation`, `lister_valeurs`,
`chercher_connaissance` (plongement factice).

| Fichier | Taille | sha256 (12) | Suivi git | Dans l'image aujourd'hui |
|---|---|---|---|---|
| `data/processed/base_etape_c.sqlite` | 61 415 424 o | `2472b5f03105` (empreinte canonique `54f8aab3110f`) | non (`.gitignore:77`) | non |
| `data/processed/base_etape_c.manifest.json` | petit | - | non | non (lu par l'empreinte, pas par les outils) |
| `data/procedures/` (95 fichiers, dont `sections.jsonl` `fd3d2ac321f1`, `embeddings-mistral-embed-2312.npz` `90bd6aab75a3`, `...-page.npz` `1b6d301ab47f`) | 6,5 Mo | voir colonne | oui | non : le `Dockerfile` ne le copie pas |
| `docs/cerveau/etape{3,4,5,6}/prompt_conseiller_v*.txt` | petits | v3 `b891c4ecff1b` | oui | non : `.dockerignore` exclut `docs/` |
| `src/v2/sigles.json` | petit | - | oui | oui (sous `src/`) |

Premier démarrage dans l'arbre simulé sans les prompts : `FileNotFoundError ... docs/cerveau/etape3/prompt_conseiller_v0.txt`
(`src/v2/prompt.py:17-19` lit les 4 versions à l'import). Avec les prompts, `data/procedures` et la base : pipeline
construit (9 outils), outils exécutés sans erreur de fichier. Aucun fichier sous `~/projets/_orientai-ref` n'est lu à
l'import (`src/eval/exposition_d.py:26` n'est qu'un chemin).

Le v2 importe des modules de `src/eval/` (`grille_d`, `format_d`, `battery.numbers`) : ils sont sous `src/`, donc dans
l'image. Aucune dépendance nouvelle (rapport de l'étape 5, section 6 ; `requirements.lock`).

## 5. Empreinte du cerveau servi

`V2E5().empreinte()` hors ligne, sur main 25f98b9 (le 28/09) :

```
modele zai-glm-5-3, modele_filtre mistral-small-2603, serveur https://api.eu.mistral.ai, prompt v3,
prompt_sha d9b1e6c343d2, prompt_fichier_sha b891c4ecff1b, echeance_s 120.0, src_v2_sha e7a56e1904ce,
base_empreinte 54f8aab3110f, corpus_sha fd3d2ac321f1, config_index page, seuil_cosinus 0.82, rrf_k 60,
recherche mixte, conversation True, memoire_ttl_s 7200.0
```

Les 12 manifestes de `results/multiversion/2026-09-27_v2e5/` portent `src_v2_sha e7a56e1904ce`, `base_empreinte
54f8aab3110f` et `corpus_sha fd3d2ac321f1` (`grep -rho`, 12 sur 12). Le code v2 de main est donc octet pour octet celui
qui a été mesuré aux bancs de l'étape 5. Cette égalité est le premier critère de « la v2 fonctionne en prod »
(CONTRAT-prod, section 7).

## 6. Latence et coût du v2 (repris des mesures de l'étape 5, pas remesurés)

- Latence : gate F p90 40,4 s, maximum 107,2 s ; maximum sur tout ce qui a été joué 121,01 s (GF4, seuil 125 s)
  (`results/multiversion/2026-09-27_v2e5/RAPPORT.md` l.49 et l.93).
- Coût par tour : gate G5 2,7072 USD pour 45 tours (0,060), gate F 2,2181 USD pour 32 tours (0,069) ; conversation la
  plus chère 0,458 USD (`budget.json` du tag).

## Non mesuré

Mémoire et CPU de l'instance ; charge simultanée ; mémoire occupée par 5 000 conversations ; comportement réel d'une
connexion SSE de plus de 60 s à travers le proxy Railway ; l'environnement Railway `847fbe05...` cité par le lien du
check GitHub de #202 (un seul environnement listé par `railway status`).
