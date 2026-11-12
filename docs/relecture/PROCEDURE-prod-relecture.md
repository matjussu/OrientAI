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
