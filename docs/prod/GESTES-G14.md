# G14 : retrait des clés inutiles et de la synchronisation Railway vers Vercel (préparé le 01/10/2026)

Ordre `2026-10-01-0855-claudette-orientai-g14-nettoyage-cles`. Ce document est une **préparation** : rien n'a été fait sur
Railway, Vercel ni sur l'intégration. Chaque geste attend le go de Matteo, relayé par Jarvis. Les mesures ont été faites
en lecture seule le 01/10 entre 06h55 et 07h10 UTC. Aucune valeur de secret n'a été affichée : on a relevé les noms, et
quand il fallait des valeurs, on les a comparées par empreinte sha256 sans les imprimer. Outil de relevé :
`scripts/prod/noms_variables.py` (noms et métadonnées seulement, le champ `value` n'est jamais lu). Scripts des mesures 3
et 4 : `docs/prod/mesures/g14_2026-10-01/`.

## 1. Inventaire mesuré (noms seulement)

**Railway, service `orientia-api`, environnement `production` : 33 variables**, relevées par
`railway variables --json`, clés seulement :
- 20 posées : `ANTHROPIC_API_KEY`, `DEPLOY_TIMESTAMP`, `ENV`, `MISTRAL_API_KEY`, `ONISEP_APP_ID`, `ONISEP_EMAIL`,
  `ONISEP_PASSWORD`, `ONISEP_USERNAME`, `OPENAI_API_KEY`, `ORIENTIA_API_KEY`, `ORIENTIA_BASE_C_PATH`,
  `ORIENTIA_CONTROLE_CLE`, `ORIENTIA_FICHES_PATH`, `ORIENTIA_INDEX_PATH`, `ORIENTIA_NARRATIVE_MODE`, `PLATFORM_ORIGIN`,
  `PYTHONPATH`, `PYTHONUNBUFFERED`, plus `RAILWAY_RUN_UID` ;
- 13 fournies par Railway (`RAILWAY_*` hors `RAILWAY_RUN_UID`).

**Vercel, projet `orientai-platform` : 43 variables.** Source : API `GET /v10/projects/{id}/env`, champs de
métadonnées seulement.
- **37 viennent de l'intégration** `railway` (`configurationId` = `icfg_UjL4vgimnLslhLyqRD7bGHCl`). Ce sont les 19
  noms ci-dessus (18 posés + `RAILWAY_RUN_UID`) en Preview, et les mêmes moins `ORIENTIA_API_KEY` en Production. Le
  compte « 35 » du 29/09 est devenu 37 avec les 2 copies d'`ORIENTIA_CONTROLE_CLE`, créées le 29/09 à 07:07:53 UTC.
- **6 sont posées à la main** (sans `configurationId`). Leurs ids, notés pour vérifier qu'elles survivent :

| Nom | Cible | Type | id |
|---|---|---|---|
| `AI_GATEWAY_API_KEY` | Production | sensitive | `AOFrogbsJtRxpE9B` |
| `ORIENTIA_API_KEY` | Production | sensitive | `3cbTSTXxSmj3fFiN` |
| `ORIENTIA_API_URL` | Production | encrypted | `sYydhcfb3K9Kqe75` |
| `ORIENTIA_API_URL` | Preview (`feat/v2-branchement`) | encrypted | `oWOdIri1hn4VLLd9` |
| `ORIENTIA_BACKEND_VERSION` | Production | encrypted | `hvnOQAYw8a3I9jJ2` |
| `ORIENTIA_BACKEND_VERSION` | Preview (`feat/v2-branchement`) | encrypted | `aUxqbfuvKXHBhEMH` |

L'intégration elle-même (`GET /v1/integrations/configuration/icfg_UjL4vgimnLslhLyqRD7bGHCl`) : slug `railway`, source
`external`, `projectSelection: all`, scopes `read-write:project-env-vars` (plus des lectures). Elle a été créée le 13/05
à 23:08:38 UTC, et les premières copies datent de 23:09:16. Elle a donc le droit d'écrire les variables de **tous** les
projets de l'équipe.

## 2. Ce que la synchronisation fait, et ce qu'elle ne fait pas : mesuré, ou non établi

Les dates `createdAt` et `updatedAt` côté Vercel, rapprochées des déploiements Railway, établissent ceci :
- **Une création se propage en quelques secondes, avant même que Railway crée le déploiement.** Deux cas :
  - `ORIENTIA_BASE_C_PATH` : copie Vercel le 28/09 à 16:45:52, déploiement `52beac4c` créé à 16:46:26 ;
  - `ORIENTIA_CONTROLE_CLE` : copie le 29/09 à 07:07:53, déploiement `2ef8de12` créé à 07:07:54.
- **Une modification se propage aussi.** `ORIENTIA_FICHES_PATH` a été modifiée sur Vercel le 28/09 à 16:45:53, en même
  temps que G2 sur Railway.
- Les variables posées à la main survivent aux synchronisations. C'était déjà mesuré au lot 2. On le voit aussi ici :
  `ORIENTIA_API_KEY` Production est restée manuelle, et l'intégration n'en a pas créé de copie.
- **Mesuré le 01/10 par T1 (section 9) : une suppression se propage, en moins de 20 s, même avec `--skip-deploys`.**
  Ce qui suit est la lecture d'avant T1, gardée telle quelle. **Non établi à ce moment-là : qu'une suppression se propage.** Aucune copie orpheline n'existe : les 19 noms copiés sont tous encore
  sur Railway. Ce constat est compatible avec les deux hypothèses : soit les suppressions se propagent, soit rien n'a
  jamais été supprimé. La documentation Railway (https://docs.railway.com/variables) n'en dit rien. Elle dit seulement
  que les variables scellées (sealed) ne sont pas copiées.
- **Non établi : ce que la désinstallation de l'intégration fait de ses 37 copies.** Elle peut les supprimer ou les
  laisser orphelines. C'est le risque principal du test, parce que le front lit 2 de ces copies (section 4).
- **Mesuré le 01/10 par T1 : une modification faite avec `--skip-deploys` déclenche bien la copie (1 à 9 s).** Lecture d'avant T1 :
  **non établi : qu'une modification faite avec `--skip-deploys` déclenche la copie.** Les cas datés ci-dessus étaient
  tous accompagnés d'un déploiement. La copie précédant le déploiement suggère un déclenchement sur l'événement
  « variable », sans le prouver.

## 3. Le back ne lit aucune des clés dites inutiles (CONTRAT-prod section 14, mesuré)

Clés visées : `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `ONISEP_APP_ID`, `ONISEP_EMAIL`, `ONISEP_PASSWORD`,
`ONISEP_USERNAME`, `AI_GATEWAY_API_KEY`. Témoin d'une clé réellement lue : `MISTRAL_API_KEY`.

**Mesure statique** (`closure.py`), qui couvre aussi les chemins servis à la requête. On calcule la fermeture des
imports `src.*` depuis `src/api/server.py`, imports placés **dans les fonctions** compris :
- 83 modules atteints, 0 occurrence des clés visées ;
- témoin : `MISTRAL_API_KEY` trouvée dans 5 modules (`src.api.controle_cle`, `src.api.server`, `src.api.v2`,
  `src.eval.grille_d`, `src.eval.multiversion.versions.v2`) ;
- paquets externes importés : ni `anthropic` ni `openai`. Le SDK `anthropic` est pourtant dans `requirements.lock` ; il
  lirait `ANTHROPIC_API_KEY` tout seul s'il construisait un client ;
- lectures d'environnement à nom calculé (`environ[x]`, `getenv(x)`) : 0 ;
- seul import dynamique : `src/eval/multiversion/versions` (`pkgutil`). Ses 11 fichiers ne contiennent aucune clé visée.

**Mesure dynamique** (`dyn.py`). On importe `src.api.server` comme le fait uvicorn, avec les clés visées retirées de
l'environnement, puis on cherche les noms dans chaque fichier chargé, paquets tiers compris :
- 717 modules, 662 fichiers `.py`, dont 58 de `src` (57 le 28/09 ; s'y est ajouté `src.api.controle_cle`) ;
- 0 occurrence hors du script de mesure lui-même ;
- `anthropic` et `openai` ne sont pas chargés ;
- témoin : `MISTRAL_API_KEY` dans 3 modules de `src`.

**Contrôle positif** : le même relevé, en important en plus `src.config` (qui contient `_require("ANTHROPIC_API_KEY")`
et les `ONISEP_*`), trouve bien ces clés dans `src.config`. L'instrument voit donc une lecture quand elle est chargée.
`src.config` n'est chargé par aucun module du serveur.

Limites :
- mesure faite dans le venv local, pas dans l'image Railway. Le code est le même : le déploiement actif `2ef8de12`
  porte `1ed017d`, et `1ed017d..2fec240` ne touche que `REPRISE.md` ;
- un nom de clé construit par concaténation échapperait aux deux relevés (0 lecture à nom calculé trouvée).

## 4. Le front ne lit aucune des clés visées (mesuré)

- `git grep process.env` sur `origin/main` (`8085bfa`, #53) : le front lit `ORIENTIA_BACKEND_VERSION`, `VERCEL_ENV`,
  `ORIENTIA_API_URL`, `ORIENTIA_API_KEY` et `MISTRAL_API_KEY` (route `/api/v1/summarize`, `route.ts` ligne 563).
- Les dépendances `ai` et `@ai-sdk/gateway` sont déclarées, mais aucun fichier de `src` ne les importe. Elles liraient
  `AI_GATEWAY_API_KEY` toutes seules.
- Bundle construit (`next build` sur un arbre identique à `origin/main`, `git diff HEAD origin/main` vide, 102
  fichiers serveur) :
  - 0 fichier pour `AI_GATEWAY_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, les 4 `ONISEP_*`, `VERCEL_OIDC_TOKEN`
    et l'URL `ai-gateway.vercel.sh` ;
  - témoins : `MISTRAL_API_KEY`, `ORIENTIA_API_URL` et `ORIENTIA_BACKEND_VERSION`, 2 fichiers chacun ;
  - les autres copies de l'intégration (`ENV`, `PYTHONPATH`, `PYTHONUNBUFFERED`, `DEPLOY_TIMESTAMP`,
    `RAILWAY_RUN_UID`, `ORIENTIA_*_PATH`, `ORIENTIA_NARRATIVE_MODE`, `ORIENTIA_CONTROLE_CLE`, `PLATFORM_ORIGIN`) : 0
    dans le bundle comme dans `src`.
- **Ce que le front doit garder parmi les 37 copies** :
  - `MISTRAL_API_KEY` Production et Preview ;
  - `ORIENTIA_API_KEY` Preview (en Production, c'est la variable manuelle qui sert).

## 5. Conservation des valeurs avant retrait (exigée par la ligne G14 de GESTES-lot2)

- Les 6 clés Railway visées ont une valeur **identique** à celle de `OrientIA/.env` local : sha256 égal, longueurs
  égales. Le fichier est ignoré par git, permissions 644, daté du 13/05.
  - Témoins de l'instrument : une valeur croisée (Mistral côté Railway contre Anthropic en local) et une valeur altérée
    d'un caractère rendent « DIFFERENTE ».
  - Cette copie locale est la seule copie mesurée. Si Matteo en veut une seconde, dans son gestionnaire de mots de
    passe, elle se fait avant G14.2.
- `AI_GATEWAY_API_KEY` sur Vercel est de type sensitive : sa valeur ne peut pas être relue. Une variable de ce nom
  existe dans `OrientAI_Platform/.env.local`, mais l'égalité des deux n'est **pas mesurable**. Retour arrière réel :
  recréer une clé dans la console AI Gateway, et non restaurer l'ancienne. Aucun code ne la lit (section 4).

## 6. Outils, mesurés à sec

- `railway` 5.63.1 :
  - **`railway variable delete` n'a pas d'option `--skip-deploys`.** Son comportement n'est donc fixé par aucune option.
    Le 28/09, un `delete` (le retour arrière du premier essai de G2) n'a lancé aucun déploiement. Trace :
    `railway deployment list` ne montre rien entre `0e714d79` (16:19:38 UTC, ce premier essai) et `52beac4c`
    (16:46:26). `set` sans `--skip-deploys`, lui, déploie main (mesuré le 28/09 et le 29/09). Un `delete` par clé
    ferait en plus 6 changements séparés : on préfère un seul `edit --skip-deploys`, qui dit l'intention ;
  - `railway variable edit --skip-deploys --yes --confirm-destructive` existe. Essayé en `--demo` (hors ligne, données
    factices), avec un éditeur scripté qui supprime des lignes par nom exact sans afficher le fichier : le plan sort
    masqué (`«hidden» → ∅`) et indique « deploys would be skipped ». Le comportement réel contre l'API n'est pas mesuré ;
    T1 le mesure sur une variable factice ;
  - `railway redeploy` redéploie le déploiement existant (`--from-source` prendrait main) ;
  - `railway ssh [COMMANDE]` existe (non utilisé).
- `vercel` 53.2.0 : `vercel env rm <nom> <cible> [branche] -y`. `vercel env add <nom> <cible> [branche]` lit la valeur
  sur stdin, et passe en sensitive par défaut en Production et en Preview.

Éditeur scripté utilisé pour les suppressions Railway (`$G` = la liste des noms, séparés par `|`) :

```sh
cat > /tmp/g14_editeur.sh <<EOF
#!/bin/sh
sed -i -E '/^($G)=/d' "\$1"
EOF
chmod +x /tmp/g14_editeur.sh
EDITOR=/tmp/g14_editeur.sh railway variable edit --skip-deploys --yes --confirm-destructive
```

Essayé le 01/10 sur un faux fichier : les 6 noms exacts sont supprimés, un nom qui commence pareil
(`ANTHROPIC_API_KEY_X`), `MISTRAL_API_KEY` et une ligne commentée restent.

## 7. Protocole du test de la synchronisation

### T1 : une suppression se propage-t-elle ? (variable factice, aucun effet sur la prod)

1. `railway variable set G14_SONDE_SYNC=1 --skip-deploys`.
   - Témoin A : `railway deployment list --limit 3` ne montre aucun déploiement nouveau. Le plus récent reste
     `211c29dc` (SKIPPED, 29/09 07:18).
   - Témoin B : `python3 scripts/prod/noms_variables.py attendre G14_SONDE_SYNC present --max 600` donne la latence L.
   - Si le témoin B rend « NON atteint » : la copie ne part pas sur une modification faite sans déploiement. STOP et
     compte rendu : la question de la suppression ne se tranche pas sans déploiement.
2. Supprimer avec l'éditeur scripté, `G='G14_SONDE_SYNC'`.
   - Témoin A : aucun déploiement nouveau.
   - Témoin B : `noms_variables.py railway` revient à 33.
   - Témoin C : `attendre G14_SONDE_SYNC absent --max 600` (ou 10 x L si c'est plus long).
3. Lecture du résultat :
   - absente : les suppressions se propagent. G14.2 retirera aussi les 12 copies Vercel des 6 clés ;
   - toujours présente : elles ne se propagent pas. Les copies se retirent à la main en G14.5, y compris les 2 copies
     orphelines de `G14_SONDE_SYNC`.
- Retour arrière : rien à défaire sur la prod. Si un déploiement Railway part quand même, il porte `2fec240`, même code
  que `1ed017d`. Témoins : `/health` R1 et le canary. Si besoin, `scripts/prod/rollback_railway.py --deploiement 2ef8de12`.

### T2 : retirer la synchronisation

**Ce qu'on retire (ma recommandation) : l'intégration entière, côté Vercel.** Trois raisons mesurées :
- elle a le droit d'écrire les variables de tous les projets de l'équipe ;
- le front ne lit que 2 de ses 37 copies ;
- chaque secret ajouté au back serait recopié dans le front.

L'alternative, ne retirer que la recopie (délier le projet dans les réglages d'intégration du projet Railway), laisse le
jeton valide sur toute l'équipe. Le gain est plus petit.

1. Avant : `noms_variables.py vercel > /tmp/g14_avant_T2.txt` (noms et ids).
2. Geste, fait par Matteo : tableau de bord Vercel > Settings de l'équipe > Integrations > Railway > Manage >
   Uninstall. Équivalent par l'API : `DELETE /v1/integrations/configuration/icfg_UjL4vgimnLslhLyqRD7bGHCl`, non essayé.
3. Témoins :
   - (a) l'intégration n'apparaît plus dans la liste ;
   - (b) les 6 variables manuelles sont présentes **avec les mêmes ids** (table de la section 1) ;
   - (c) les 37 copies sont soit présentes (orphelines), soit supprimées. On lit, puis on suit la branche plus bas ;
   - (d) la recopie s'est arrêtée : `railway variable set G14_SONDE_SYNC2=1 --skip-deploys`, puis
     `attendre G14_SONDE_SYNC2 present --max 600` (ou 10 x L) doit rendre « NON atteint ». On supprime ensuite la
     variable factice avec l'éditeur scripté.
4. Branche « les copies ont été supprimées » : reposer tout de suite les 3 copies dont le front a besoin, depuis
   Railway, sans affichage (dans `~/projets/OrientAI_Platform`) :
   ```sh
   cle() { (cd ~/projets/OrientIA && railway variables --json) | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'],end='')"; }
   cle MISTRAL_API_KEY  | vercel env add MISTRAL_API_KEY production -y
   cle MISTRAL_API_KEY  | vercel env add MISTRAL_API_KEY preview '' -y
   cle ORIENTIA_API_KEY | vercel env add ORIENTIA_API_KEY preview '' -y
   ```
   Témoin : les 3 apparaissent comme « manuelle » dans `noms_variables.py vercel`. La forme `preview ''` (toutes les
   branches) n'a pas été essayée.
   Le déploiement de prod en cours garde-t-il ses variables jusqu'au suivant ? C'est **supposé**, non mesuré sur ce
   projet (CONTRAT-prod section 14). Si c'est faux, `/api/v1/summarize` répond 500 entre la désinstallation et la
   remise des copies : c'est la seule route touchée.
- Retour arrière de T2 : réinstaller l'intégration Railway et relier le projet. Elle recopie alors toutes les variables
  Railway présentes à ce moment-là.

## 8. Liste G14, dans l'ordre (chaque ligne attend le go)

| # | Geste et commande | Redéploie ? | Témoin | Retour arrière |
|---|---|---|---|---|
| G14.1 | T1 (section 7) | non (`--skip-deploys`, vérifié par le témoin A) | latence L ; suppression propagée oui ou non | rien à défaire |
| G14.2 | Railway : retirer les 6 clés en un seul `edit`, avec `G='ANTHROPIC_API_KEY\|OPENAI_API_KEY\|ONISEP_APP_ID\|ONISEP_EMAIL\|ONISEP_PASSWORD\|ONISEP_USERNAME'` | non : `--skip-deploys`. Le conteneur actif garde ses variables jusqu'au prochain démarrage. `variable delete` évité : aucune option pour garantir l'absence de déploiement (section 6) | `noms_variables.py railway` = 27 ; aucun déploiement nouveau ; `/health` inchangé. Si T1 a dit « propagé » : Vercel = 31 | pour chaque clé, depuis `~/projets/OrientIA` : `.venv/bin/python -c "from dotenv import dotenv_values;print(dotenv_values('.env')['K'],end='')" \| railway variable set K --stdin --skip-deploys` (valeurs locales identiques, section 5) |
| G14.3 | Témoin de démarrage sans les clés : `railway redeploy -y` (même image `1ed017d`) | **oui**, 1 redémarrage tracé (à inscrire comme geste voulu de la fenêtre R3) | `/health` R1 : `ok`, `v2.ok`, `mistral_cle.ok`, empreintes ; canary vert. Option : `railway ssh -- sh -c 'env \| cut -d= -f1 \| sort'` ne liste plus les 6 noms | reposer les 6 clés (ligne G14.2) puis `railway redeploy -y` ; code : `rollback_railway.py --deploiement 2ef8de12` |
| G14.4 | T2 : désinstaller l'intégration (section 7) | non : une variable Vercel ne touche pas le déploiement en cours (supposé, section 14) | témoins (a) à (d) de T2 | réinstaller l'intégration |
| G14.5 | Vercel : `vercel env rm AI_GATEWAY_API_KEY production -y` ; pour chacune des 6 clés encore présentes : `vercel env rm K production -y` et `vercel env rm K preview -y` ; branche de #53 (mergée, `8085bfa`) : `vercel env rm ORIENTIA_API_URL preview feat/v2-branchement -y` et `vercel env rm ORIENTIA_BACKEND_VERSION preview feat/v2-branchement -y` ; orphelines de T1 s'il y en a | non : aucun code ne lit ces variables (section 4), donc aucun effet même si la règle de la section 14 était fausse | `noms_variables.py vercel` = 28 (31 - 3, les copies étant déjà parties en G14.2) ; prod : en-tête `x-orientia-backend: v2` (verify-kit prod) | les 6 clés : `vercel env add K <cible>` depuis `.env` local ; `AI_GATEWAY_API_KEY` : nouvelle clé AI Gateway ; variables de preview : `ORIENTIA_API_URL` = URL publique Railway et `ORIENTIA_BACKEND_VERSION` = `v2`, sur la branche |
| G14.6 (option, hors G14 strict) | Vercel : retirer les 11 autres copies inutiles au front, Production et Preview (22 lignes) : `ENV`, `PYTHONPATH`, `PYTHONUNBUFFERED`, `DEPLOY_TIMESTAMP`, `RAILWAY_RUN_UID`, `ORIENTIA_BASE_C_PATH`, `ORIENTIA_FICHES_PATH`, `ORIENTIA_INDEX_PATH`, `ORIENTIA_NARRATIVE_MODE`, `ORIENTIA_CONTROLE_CLE`, `PLATFORM_ORIGIN` | non | Vercel = 6 : `MISTRAL_API_KEY` x2, `ORIENTIA_API_KEY` x2, `ORIENTIA_API_URL` et `ORIENTIA_BACKEND_VERSION` en Production | valeurs toujours sur Railway, à recopier par `vercel env add` |

État attendu à la fin :
- Railway : 27 variables (14 posées + 13 fournies) ;
- Vercel : 28 variables après G14.5, 6 après G14.6 ;
- aucune intégration n'écrit plus dans les variables du front.

Sur R3, avec `--skip-deploys` partout, seul G14.3 crée un déploiement. Le sauter reporterait le témoin de démarrage au
prochain déploiement, c'est-à-dire au lot 3 : un échec y mêlerait deux causes. Je recommande de le jouer.

Hors G14, au choix de Matteo :
- supprimer la branche distante `feat/v2-branchement` du front (mergée par #53) ;
- `chmod 600` sur `OrientIA/.env` local.

## 9. Gestes faits le 01/10/2026 (go de Matteo 11026, G14.1 à G14.3 seulement) : témoins bruts

État de départ, à 07:18:45 UTC :
- derniers déploiements : `211c29dc` SKIPPED, `a2e3ee14` SKIPPED, `2ef8de12` SUCCESS (`1ed017d`) ;
- Railway : 33 variables ; Vercel : 43, dont 37 de l'intégration ;
- `canary_health.py` : « VERT : .../health, version v4.1, empreintes conformes ».

**G14.1 (T1)**
- 07:19:00 : `railway variable set G14_SONDE_SYNC=1 --skip-deploys --json`, réponse `{"keys":["G14_SONDE_SYNC"],"set":true}`.
- Témoin B : « atteint 07:19:09Z, cibles ['preview', 'production'] ». Copies Vercel créées à 07:19:01, avec
  `configurationId` = `icfg_UjL4vgimnLslhLyqRD7bGHCl`.
- Témoin A : aucun déploiement nouveau.
- 07:19:20 : `railway variable edit --skip-deploys --yes --confirm-destructive` (éditeur scripté), réponse « Plan: 0 to
  add, 0 to change, 1 to destroy ». Railway revient à 33.
- Le fichier temporaire de la CLI (`/tmp/railway-vars-*`, valeurs en clair) n'existe plus après la commande.
- Témoin C : « atteint 07:19:43Z » pour absent, au premier relevé. Aucun déploiement.
- **Une suppression se propage.**

**G14.2**
- 07:19:59 : même commande, `G` = les 6 clés. Réponse : « Plan: 0 to add, 0 to change, 6 to destroy », les 6 noms
  listés, valeurs masquées.
- Railway : 27 variables (`noms_variables.py railway`).
- Vercel : 31 variables, dont 25 de l'intégration. Les 12 copies sont parties. Les 6 variables manuelles gardent leurs
  ids (`AOFrogbsJtRxpE9B`, `3cbTSTXxSmj3fFiN`, `oWOdIri1hn4VLLd9`, `sYydhcfb3K9Kqe75`, `aUxqbfuvKXHBhEMH`,
  `hvnOQAYw8a3I9jJ2`).
- Aucun déploiement nouveau. Canary local vert.

**G14.3**
- 07:20:49 : `railway redeploy -y --json`, réponse `{"id":"17c21f30-33fb-4dc9-8b9a-15e24656261e"}`.
- `17c21f30` SUCCESS à 07:22:09, sur `1ed017d`. `2ef8de12` REMOVED.
- `/health`, à 07:22:20 :
  - `ok: true`, `version: v4.1`, provenance prompt `601adcee86b9`, corpus `2e4276e6155b` ;
  - `v2.ok: true`, `src_v2_sha e7a56e1904ce`, prompt `b891c4ecff1b`, base `54f8aab3110f`, corpus `fd3d2ac321f1` ;
  - `mistral_cle: {actif: true, ok: true, statut: 200, il_y_a_s: 0.0}` ;
  - `conversations_actives: 0`.
- Canary local vert. Canary GitHub (workflow_dispatch) : run `36829952833`, success, « VERT : ... empreintes
  conformes ».
- Dans le conteneur, `railway ssh -- sh -c 'env | cut -d= -f1 | grep -cE ...'` : 0 des 6 noms visés ; témoin : 2 sur 2
  pour `MISTRAL_API_KEY` et `ORIENTIA_API_KEY`.

STOP après G14.3, comme demandé.

## 10. G14.4 à G14.6 et redéploiement du front (go 11029 puis 11035, 01/10/2026) : témoins bruts

**T2, étape 1** (07:29:35 UTC) : Vercel 31 variables, dont 25 de l'intégration ; la configuration `icfg_UjL4...`
répond HTTP 200. Les 3 copies utiles au front : `MISTRAL_API_KEY` production (`YAYyDjUv4xZ5xF7D`) et preview
(`0qpkeZfL0hNiTZLh`), `ORIENTIA_API_KEY` preview (`0LhTlZDVPjL32CwC`).

**G14.4 (T2)** : Matteo désinstalle l'intégration à 07:33:12 (11032).
- (a) 07:33:23 : la configuration répond HTTP 404.
- (b) Les 6 variables manuelles sont présentes avec les mêmes ids.
- (c) « 6 variables, 0 venues d'une intégration ». **La désinstallation a supprimé les 25 copies**, y compris les 3
  utiles au front.
- Branche 4, jouée de 07:33:30 à 07:33:35. Script par l'API Vercel (`POST /v10/projects/{id}/env`, valeurs lues sur
  Railway, jamais affichées), plutôt que `vercel env add`, dont la forme preview sans branche n'avait pas été essayée :
  - `MISTRAL_API_KEY` production, id `mREK0SXbY5qOAzww` ;
  - `MISTRAL_API_KEY` preview, id `rz7V3dsTplllX01h` ;
  - `ORIENTIA_API_KEY` preview, id `U7ECHMhYbeSxnfpB`.
  - Trou côté variables : 23 s. Contrôle par sha256 contre Railway : « identique » pour les 3 ; le témoin croisé rend
    « DIFFERENTE ».
- (d) 07:34:03 : `railway variable set G14_SONDE_SYNC2=1 --skip-deploys`. « NON atteint après 200 s », puis « NON
  atteint après 400 s », soit 600 s au total. La copie mesurée en T1 prenait 9 s au plus. **La recopie est arrêtée.**
  Variable factice retirée à 07:44:57 par `edit --skip-deploys`. Aucun déploiement Railway.

**G14.5** (07:37:51 à 07:38:03) :
- `vercel env rm AI_GATEWAY_API_KEY production -y` ;
- `vercel env rm ORIENTIA_API_URL preview feat/v2-branchement -y` ;
- `vercel env rm ORIENTIA_BACKEND_VERSION preview feat/v2-branchement -y` ;
- « Removed Environment Variable » pour les trois. Vercel : 6 variables, toutes manuelles.

**G14.6** : sans objet. Les 22 lignes étaient parties avec la désinstallation, et l'état final visé (6 variables) est
atteint.

**Vérification sur le déploiement en cours** (`dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx`) :
- `ATTENDU=v2 node verify/v2-prod.verif.mjs`, sans QUESTION : vert ;
- `/api/v1/summarize` par curl : 429 de l'anti-bot Vercel, la fonction n'est pas atteinte ;
- rejoué une fois depuis le navigateur du verify-kit : 200.
- Ce 200 ne prouvait pas que les nouvelles variables étaient lues, d'où le redéploiement.

**Redéploiement du front** (go 11035) :
- 07:46:02 : `vercel redeploy dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx --target production` donne
  `dpl_EUJoaYyApuzMyDmavq2xJyE3Aps6`, READY, commit `8085bfa`, alias `orientai-platform.fr` à 07:47:27.
- Retour arrière préparé, non utilisé : `vercel rollback dpl_apJWnstUybvfqX9zbyQ9RfmeoBAx`.
- 07:47:44 : `verify/v2-prod.verif.mjs`, « VERIF COMPLETE : tout est vert ».
- 07:47:57 : un appel `/api/v1/summarize` depuis le navigateur, 200 en 1 935 ms. Journal Vercel du nouveau
  déploiement : `07:47:59 POST /api/v1/summarize 200 dep=dpl_EUJoaYyApuzMyDmavq2xJyE3Aps6`, avec `model`
  `mistral-small-2603` et `tokens_used` 561. **Le nouveau déploiement lit la `MISTRAL_API_KEY` posée à la main.**

État final :
- Railway : 27 variables ;
- Vercel : 6 variables manuelles (`MISTRAL_API_KEY` x2, `ORIENTIA_API_KEY` x2, `ORIENTIA_API_URL` et
  `ORIENTIA_BACKEND_VERSION` en Production) ;
- plus aucune intégration n'écrit dans les variables du front.
- Ce qui reste non mesuré : la règle « une variable Vercel ne s'applique qu'au déploiement suivant » (CONTRAT-prod
  section 14). Le 200 du déploiement en cours ne la tranche pas, puisque la valeur reposée était identique.
