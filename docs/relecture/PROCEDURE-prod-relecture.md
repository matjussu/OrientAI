# Passer #324 en prod, puis le comptage (geste de Matteo, sur go)

Ordre 2026-11-12-1319. **Rien de ce fichier n'a été joué.** Chaque étape a son témoin ; un témoin rouge arrête la
procédure (section 4).

**Principe : la fusion EST le déploiement.** Railway surveille `src/**` et déploie le commit de fusion de `main`
(`docs/verificateur/PROCEDURE-prod-v2v.md`, section 4). Fusionner #324 met donc le code en prod, éteint : aucune variable
à poser avant. Le comptage s'allume ensuite par une variable, un déploiement, sans code.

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
