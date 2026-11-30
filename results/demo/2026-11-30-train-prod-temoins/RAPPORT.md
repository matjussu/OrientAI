# Train du 01/12 en prod : témoins (30/11/2026)

Ordre 2026-11-30-1300, Claudette 1. GO de Matteo (Telegram 16121, option A de 16120), relayé par Jarvis, qui valait
merge-approval pour la PR du train à la tête 2a4fcb3f. Contenu : B733, B722, B763, B704, B725, B724, B743, et #361
(garde de version), fusionnée le 28/11 mais jamais servie avant ce déploiement. Rapport du train :
`docs/couverture/train-2026-12-01/RAPPORT.md`.

Heures en heure de Paris (UTC+1).

## 1. Relevé avant le geste (lecture seule, 13h01)

- `/health` : v2w, `src_v2_sha` ce6cfdaf490a, base 6c6761484548 / 32ea3ed05ef4, prompt b76f2e49189e, corpus
  1c66a8112920, `ok` vrai, `fiche_ecole.actif` vrai ; cerveau Mistral, secours Scaleway.
- Déploiement actif, ancre de retour : `ec99a5ef-4c9b-485d-b52e-029d48c987d5`, `railway up` du 25/11 07:37 UTC
  (fusion de #356, 21a18aa8 ; CLAUDE.md, statut du 25/11). Sa méta ne porte aucun commit.
- **Écart avec l'ordre** : la prod ne servait pas `main` a8f8cbfe. Le déploiement de la fusion de #361 (09792f04,
  28/11) est SKIPPED. Entre 21a18aa8 et a8f8cbfe, six fichiers de l'image changent hors `src/v2` (dont
  `src/api/garde_version.py` et un appel au démarrage dans `src/api/server.py`), invisibles à `src_v2_sha`. Jarvis a
  décidé de garder #361 dans le train et a rendu obligatoire le témoin des lignes de démarrage (section 3). B748.
- `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261119_v3b/base_etape_c.sqlite`, 41 noms, aucune variable
  interdite (valeur lue seule, aucun secret affiché).
- Volume : 3 847 Mo sur 5 000 ; `base_c_20261201_train/` absent. C: local : 15 Go libres.

## 2. Gestes

| Heure | Geste | Témoin |
|---|---|---|
| 13h03 | Copie de secours `clairiere/bases/train20261201_9956b97769a3.sqlite` et son manifeste | 9956b97769a3, 38a72db0b40b |
| 13h04 | Envoi au volume : `/base_c_20261201_train/base_etape_c.sqlite`, puis le manifeste | tailles égales aux locales (444 895 232 et 1 151 459 octets) ; fichiers retéléchargés : 9956b97769a3 et 38a72db0b40b ; `base_c_20261119_v3b/` intact ; aucun déploiement ; `/health` inchangé |
| 13h10 | PR #364 ouverte (tête 2a4fcb3f, MERGEABLE) ; #362 et #363 fermées sans fusion, avec un renvoi | |
| 13h35 | Variable `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261201_train/base_etape_c.sqlite`, `--skip-deploys` | relue ; aucun déploiement |
| 13h35:47 | Fusion de #364, `--match-head-commit 2a4fcb3f…` : **ca57703042a5bf6136b419b24aeb84059732c00c** | arbre identique à 2a4fcb3f ; déploiement e3112674 parti seul, WAITING puis SKIPPED à 13h36:25 (CI GitHub arrêtée par la facturation : le job « pytest deterministe » n'a pas démarré) |
| 13h36:36 | `railway up` d'un `git archive` de ca577030 (chemins du Dockerfile, 479 fichiers) | `sha_src_v2` de l'export avant envoi : 5948278ef695 |
| 13h37:20 | Déploiement **64c51df1-4253-4e47-ac44-3af5d78beea8** SUCCESS | image sha256:d5950891cee8… ; ancre ec99a5ef passée REMOVED |

Coupure : `/health` a rendu 502 à 13h37:25 (conteneur en démarrage, de 13h37:13 à 13h37:33), puis 200 à 13h37:32. La
conversation active au relevé (Matteo ou Ella, d'après Jarvis) a été coupée ; c'était accepté.

## 3. Témoins

**`/health`** (`health_apres.json`) : v2w, `src_v2_sha` 5948278ef695, `base_sha_fichier` 9956b97769a3, `base_empreinte`
fa27712ecab1, `prompt_fichier_sha` b76f2e49189e, `corpus_sha` 1c66a8112920, `ok` vrai ; `fiche_ecole` : actif, base
attendue 9956b97769a3. Mémoire on, vérificateur en observation, échéance 210 s, clé Mistral valide.

**Canary local** (`scripts/prod/canary_health.py`) : VERT.

**Lignes de démarrage** (`logs_deploiement_64c51df1.jsonl`, témoin exigé par Jarvis) : aucune ligne de la garde de
version, aucun appel vers le `/health` de prod, aucune erreur. Le seul appel sortant est
`GET https://api.eu.mistral.ai/v1/models` (contrôle de clé, déjà là avant). Les 7 lignes marquées `"level":"error"`
sont la sortie stderr d'uvicorn ; leurs messages sont tous INFO. Ligne utile :

```
[INFO] v2 prêt : {"modele": "zai-glm-5-3", "modele_filtre": "mistral-small-2603", "serveur": "https://api.eu.mistral.ai", "prompt": "v11", "prompt_fichier_sha": "b76f2e49189e", "src_v2_sha": "5948278ef695", "base_sha_fichier": "9956b97769a3", "corpus_sha": "1c66a8112920", "config_index": "page", "seuil_cosinus": 0.82, "base_empreinte": "fa27712ecab1"}
```

**Outils en prod, gratuits** (`temoins_recherche.py`, `GET /v2/recherche`, aucun modèle). Chaque critère porte sur le
texte entier rendu par l'outil. Ils ont été joués sur l'ancienne prod à 13h14, puis sur la nouvelle à 13h38.
Contrôle positif local (`temoin_positif_local.py`, même appel que la route) : tous vrais sur ca577030 et la base
9956b97769a3, tous faux sur a8f8cbfe et la base 6c6761484548.

| Appel | Critère | Avant (prod 13h14) | Après (prod 13h38) |
|---|---|---|---|
| `chercher_formations` licence, « LLCER anglais », Paris, limite 20 | en-tête « Ordre de la liste : du plus grand nombre de places » (B722) | faux | **vrai** |
| idem | « liste incomplète » annoncée | faux | **vrai** |
| idem | une ligne « (sur Parcoursup : » (B733) | faux | **vrai** |
| `trouver_formation` « emlyon Global BBA » (B763) | une même ligne porte emlyon et Global BBA | faux (rend le Global BBA d'Audencia, aucune fiche d'emlyon) | **vrai** (psup:26203 et psup:31992 en tête) |

Critère retiré avant tout geste : « Global BBA dans le rendu » était vrai sur l'ancienne prod (Audencia), donc il ne
distinguait rien. Il a été remplacé par le critère de la ligne.

**Trois tours réels** (`tours_reels.py`, `tours_reels.json`, plafond 0,50 USD) : tous VERTS, **0,190861 USD**, cerveau
Mistral sur les 9 appels.

| Tour | Critère, réponse entière | Pourquoi faux avant | Résultat |
|---|---|---|---|
| « licence LLCER anglais à Paris » | psup:9328 (Paris Cité, 200 places) dans les sources | absente des 20 fiches montrées par l'outil d'avant (ordre des ids) | VERT, 59,8 s, 0,062418 USD ; la réponse liste de 200 à 20 places |
| « Global BBA d'emlyon : places, taux d'accès » | psup:26203 ou psup:31992 dans les sources | l'outil d'avant ne rendait aucune fiche d'emlyon pour ce nom | VERT, 11,6 s, 0,053366 USD ; 556 places, 32 % (campus de Lyon) |
| « différence Global BBA Lyon et Parcours Talents à distance » | les deux en sources, sans « rien ici ne les distingue » | les deux fiches portaient le même nom, marquées « rien ici ne les distingue » | VERT, 21,5 s, 0,075077 USD ; 556 contre 28 places, présentiel contre distanciel |

**Site (clairiere.eu)** : non joué. Le navigateur disponible est connecté au compte de Matteo, et l'ordre exclut ce
compte.

## 4. Après la prod

- `clairiere/moteur` : `git pull --ff-only`, HEAD = ca57703042a5bf6136b419b24aeb84059732c00c (le commit de fusion
  déployé) ; `data/processed/base_etape_c.sqlite` et son manifeste reliés à `ref/b733-construction-2026-11-29/`
  (9956b97769a3, 38a72db0b40b).
- `scripts/run_api.sh --comme-prod 8017` (`run_api_comme_prod.log`) : garde de version, commit ca577030, branche main,
  base 9956b97769a3, « empreintes identiques à la prod » ; aucun écart de réglage signalé. Serveur arrêté par son PID.
- Code servi : l'export `git archive` de ca577030 (rien d'autre). Empreintes égales et commit égal ensemble ; d'après
  B734 et B748, `/health` ne dit toujours pas le commit servi.

## 5. Retour arrière (non joué, validé par Jarvis avant la bascule)

1. `railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261119_v3b/base_etape_c.sqlite --skip-deploys`
2. `railway up` d'un `git archive` de a8f8cbfe (par défaut) ; de 21a18aa8 si l'échec touche le démarrage, la garde de
   version ou `src/api/server.py`. Les deux exports ont été préparés et vérifiés avant la bascule (`sha_src_v2`
   ce6cfdaf490a, 479 fichiers chacun, `preparer_export.sh`). Témoin : `/health` aux empreintes de la section 1.
3. Ensuite : PR de revert de ca577030 vers `main`. On ne compte pas sur un Redeploy de l'ancre, qui est REMOVED.
