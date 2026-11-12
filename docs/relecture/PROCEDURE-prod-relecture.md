# Passer #324 en prod, puis le comptage (geste de Matteo, sur go)

Ordre 2026-11-12-1319. **Rien de ce fichier n'a été joué.** Chaque étape a son témoin ; un témoin rouge arrête la
procédure (section 4).

**Principe, CORRIGÉ le 12/11 après la fusion de #324 : la fusion n'est le déploiement QUE si la CI GitHub passe.**
Railway surveille `src/**` ET attend la suite de vérifications GitHub du commit (option « attendre la CI »). Mesuré le
12/11 : la fusion de #324 (bb7e25b5) a été sautée, `skippedReason: "CI check suite failed"` (déploiement 16a7384c), parce
que GitHub Actions ne démarre plus aucun job (« recent account payments have failed or your spending limit needs to be
increased », annotation du job `pytest deterministe (bloquant)`). Tant que la facturation bloque Actions : aucune fusion
ne se déploie, et le canary ne tourne pas (dernier succès le 11/11 à 06h37Z).

Voie de déploiement dans ce cas, sans toucher aux réglages Railway : `railway up` depuis un contexte de build réduit
extrait du commit de fusion (section 1 bis). Le comptage s'allume ensuite par une variable, un déploiement, sans code.

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"` ; `H=https://orientia-api-production.up.railway.app/health`.

## 0. Avant (relu le 12/11, lecture publique de `/health`)

| Témoin | Attendu |
|---|---|
| Site | PR « avis v2 accepté » en prod (#180, ecc9cc2, vérifié par Jarvis le 12/11) |
| `/health` | `v2.version` v2v ; `v2.src_v2_sha` `e9f4e54923d4` ; `billet.etat` `exige` ; **pas** de clé `relecture` |
| `main` | ancêtre de la tête de #324 (`git merge-base --is-ancestor origin/main <tête>`) ; base relue : 758e27c7 |
| #324 | suite complète locale verte sur sa tête de code (voir la PR) ; `gh pr view 324 --json headRefOid,mergeable,baseRefName` |

## 1. Fusion = déploiement du code, éteint

```
gh pr merge 324 --merge --match-head-commit <sha COMPLET de la tête relue au §0>
railway deployment list $P --json      # jusqu'à l'état final du déploiement du commit de fusion : SUCCESS
```

Témoins après déploiement :

```
curl -s $H | jq '{v: .v2.version, sha: .v2.src_v2_sha, ok: .v2.ok, billet: .billet.etat, relecture: .relecture, cles: (keys_unsorted | .[-4:])}'
```

| Champ | Attendu |
|---|---|
| `v2.version`, `v2.src_v2_sha`, `v2.ok` | v2v, **`e9f4e54923d4` inchangé**, true (le cerveau servi n'a pas bougé) |
| `relecture` | `{"etat": "off", "anomalie": null, "secret_copie": false, "src_relecture_sha": "<de la tête fusionnée>", "consigne_classement_sha": "7625536ef986"}` |
| dernières clés | `["signalements_ecriture", "budget", "billet", "relecture"]` (`v2` et `mistral_cle` à leur place : moniteurs) |
| canary | `gh workflow run canary-answer.yml` puis vert (empreintes inchangées) |
| un tour réel par le site | réponse normale ; au site, l'avis arrive en v1, aucune ligne de comptage (variable éteinte) |

`src_relecture_sha` de la tête de code 3df26b17 : `cdb2f576003b` ; à relire sur la tête fusionnée si un commit de code s’ajoute.

## 1 bis. Si la CI GitHub est bloquée : `railway up` depuis le commit de fusion (sur accord de Jarvis)

Le contexte ne contient que ce que le `Dockerfile` copie, tiré du commit par `git archive` : l'image est celle d'un
déploiement lancé par GitHub. Arbre entier : 1,3 Go ; contexte : 14 Mo (mesuré sur bb7e25b5).

```
D=<dossier jetable> ; rm -rf $D ; mkdir -p $D
CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C $D
# témoin avant envoi : sha_src_v2($D/src/v2) == empreinte attendue ; sha_src_v2($D/src/relecture) relevé
cd $D && railway up "$D" $P --ci      # chemin ABSOLU : « railway up . » s'arrête à « Indexing... prefix not found » (12/11)
```

Limite : ce déploiement n'a pas de `commitHash` dans Railway ; la trace est l'empreinte lue dans `/health`.

**Joué le 12/11/2026** sur autorisation directe de Matteo (« J'autorise Claudette 2 à déployer en prod le moteur au commit
bb7e25b5 (fusion de la #324) avec la commande railway up qu'elle a préparée »), après l'accord de Jarvis qui avait
réextrait et comparé le contexte. Premier essai avec `.` : arrêt à l'indexation, rien envoyé, aucun déploiement créé.
Second essai, chemin absolu : déploiement Railway **919ced9b**, SUCCESS à 15h33Z, image `sha256:535e2507...`. Témoins :
`/health` v2v, `src_v2_sha` e9f4e54923d4 inchangé (prompt, base, corpus inchangés), ok true ; `relecture` = off,
anomalie nulle, secret_copie false, `src_relecture_sha` cdb2f576003b, `consigne_classement_sha` 7625536ef986 ; dernières
clés `[signalements_ecriture, budget, billet, relecture]` ; canary joué en local (`scripts/prod/canary_health.py`) :
VERT. Retour arrière prêt : redeploy de 5a0b8e6b (758e27c7), sur go de Jarvis.

## 2. Allumer le comptage (sur go, quand la politique dit le comptage)

```
railway variables $P --set ORIENTIA_RELECTURE=comptage       # un déploiement, sans code
```

| Témoin | Attendu |
|---|---|
| `/health` | `relecture.etat` `comptage`, `anomalie` null |
| un tour réel | au site, avis v2 (thème, outils, fiches, rien trouvé, reformulation) et une ligne de comptage |
| une crise de test | **non** : ne pas jouer de détresse en prod ; E3 est prouvé hors ligne (`tests/relecture/test_avis_copie.py`) |
| un signalement | réponse `{id, theme}` |
| budget | `budget.depense_usd` monte d'environ 0,0002 USD par tour en plus (classement séparé, mesuré le 12/11) |

## 3. La copie : PAS dans ce lot

`ORIENTIA_RELECTURE=copie` et `CLAIRIERE_COPIE_SECRET` attendent : politique publiée, analyse d'impact, e-mail aux comptes
existants avec son délai, et le caviardage avec modèle mesuré dans les cibles (B383).

## 4. Retour arrière

| Symptôme | Geste |
|---|---|
| Comptage en cause | `railway variables $P --set ORIENTIA_RELECTURE=off` : un déploiement, sans code ; `/health` `relecture.etat` off |
| Build en échec à la fusion | rien à défaire : la version d'avant sert, `/health` sans `relecture` |
| Code en cause | revert du commit de fusion de #324 (`gh pr` de revert, sur go) ; témoin : `/health` sans `relecture`, `src_v2_sha` inchangé |

## 5. Allumer le comptage avec le code de #327, en un seul geste (JOUÉ le 12/11 à 19h33Z)

État relu le 12/11 à 18h20 : prod sur 919ced9b (`railway up` de bb7e25b5) ; la fusion de #327 (ee844010) est SKIPPED
(`CI check suite failed`, déploiement 65e03c0b) ; `ORIENTIA_RELECTURE` absente ; `CLAIRIERE_SITE_URL` présente. Côté site :
`CLAIRIERE_COMPTAGE=on` et la politique #183 en prod (Jarvis, 18h14Z). `src/` de ee844010 = celui de la tête testée
4ef0da31 (suite complète verte, 4 831 réussis).

Contexte réduit extrait de ee844010 (14 Mo), mêmes chemins COPY que le Dockerfile. Empreintes relevées sur l'extraction :
`src_v2_sha` e9f4e54923d4 (inchangé), `src_relecture_sha` **0c48aaa0a9a5**, `consigne_classement_sha` 7625536ef986
(inchangée depuis #324), `caviardage_sha` (dans les copies, pas dans /health) aa2e95de5c73.

```
P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"
D=/tmp/claude-1000/-home-matteo-linux-projets-OrientIA-wt-vitesse2/5fbf1a3c-cad5-4a55-94cc-e89554d0fd09/scratchpad/deploy_ee844010
railway variables $P --set ORIENTIA_RELECTURE=comptage --skip-deploys     # 1. aucun déploiement
railway up "$D" $P --ci                                                    # 2. un seul déploiement, code et variable
```

Entre 1 et 2 : variable relue par son nom seulement ; aucun déploiement nouveau dans `railway deployment list`. Si le
conteneur redémarrait entre les deux, 919ced9b lirait `comptage` : même fonction, ancien caviardage, copie toujours
éteinte (sans `CLAIRIERE_COPIE_SECRET` ni `copie`) : sans danger.

Témoins après :
- déploiement SUCCESS (id nouveau, sans commitHash) ;
- `/health` : v2v, `src_v2_sha` e9f4e54923d4, ok true ; `relecture` = `{"etat": "comptage", "anomalie": null,
  "secret_copie": false, "src_relecture_sha": "0c48aaa0a9a5", "consigne_classement_sha": "7625536ef986"}` ;
- `scripts/prod/canary_health.py` en local : VERT ;
- un tour réel par le site (compte non bloqué) : dans les journaux du moteur, un second appel `mistral-small-2603` APRÈS
  la réponse (le classement), puis l'avis 200 ; côté site, une ligne de comptage avec un thème ; `budget.depense_usd`
  monte d'environ 0,0002 USD de plus par tour (mesuré le 12/11).

Retour arrière :
- comptage seul : `railway variables $P --set ORIENTIA_RELECTURE=off --skip-deploys` puis `railway redeploy $P -y` (le
  dernier déploiement, tel quel, avec la variable à off) ; témoin `relecture.etat` off ;
- code : `railway up` depuis le contexte de bb7e25b5 (`deploy_bb7e25b5`, encore présent), c'est-à-dire 919ced9b.

**Joué le 12/11/2026** sur la phrase de Matteo tapée dans le terminal de Claudette 2 (« J'autorise Claudette 2 à poser
ORIENTIA_RELECTURE=comptage sur le moteur et à le déployer en prod au commit ee844010 (fusion de la #327) avec la
commande railway up qu'elle a préparée. »), après la relecture du contexte par Jarvis (un `__pycache__` laissé par le
calcul d'empreintes, retiré ; `diff -r` contre git archive ee844010 : identique). Étape 1 : variable relue, aucun
déploiement. Étape 2 : déploiement **4edf21fd**, SUCCESS à 19h33Z ; 919ced9b passé en REMOVED. Témoins : `/health`
v2v, `src_v2_sha` e9f4e54923d4 inchangé, `relecture` = comptage, `src_relecture_sha` 0c48aaa0a9a5,
`consigne_classement_sha` 7625536ef986 ; canary local VERT. Témoin fonctionnel (tour réel par le site) : côté Jarvis.
