# Mise en prod de la v2v (vérificateur en observation, tour de 210 s) : procédure (écrite le 02/11/2026, EXÉCUTÉE le 02/11 à 19h39 Paris)

Ordres 2026-11-02-1515 et 2026-11-02-1710 (Jarvis), décisions de Matteo 14020, 14022 (observation), 14054, 14056 (210 s) et 14059
(badge). Conception, inventaire et mesures : `CONCEPTION-observation.md` et `CONCEPTION-limite-tour.md` (même dossier). Écrite par Claudette 1, déclinée de `docs/prod/PROCEDURE-prod-v2t.md`
(exécutée le 30/10). **Aucun geste Railway ni sur `main` avant le go de Matteo relayé par Jarvis, avec le
merge-approval.** Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (section 6 si un
geste de prod a déjà eu lieu). **STOP avant la section 4.**

> **Principe : variable puis fusion, UN déploiement ; retour par la variable, UN déploiement, sans code.** Le code de la
> v2t en prod ne lit pas `ORIENTIA_VERIFICATEUR` (`git grep` sur `origin/main` 4a71b4aa, 02/11 : aucune occurrence) : la
> poser avant la fusion ne change rien à la prod, même si le
> conteneur redémarre entre les deux (pas de fenêtre dangereuse, contrairement à une variable de base). La fusion déploie
> la v2v, qui lit la variable au démarrage et sert en observation.
>
> **Ordre : le SITE d'abord (PR OrientAI_Platform #121), le moteur ensuite.** Un client plus patient ne casse rien. L'inverse
> ferait expirer le client à 180 s, avec une erreur, sur un tour de 210 s. Le badge change au déploiement du site, quel que soit
> le mode (décision 14059).

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api`

> **Exécutée** : site `dafafff6`, moteur `26e15aad`, Railway `8a7a980f`. Écarts : témoin 4.0 joué avec un flux doublé, la réponse réelle
> vient du témoin Chrome ; 2 des 3 questions de 5.3 non jouées (garde de budget, décision de Jarvis). Détail :
> `results/demo/2026-11-02-v2v-prod-temoins/RAPPORT.md`.

## 0. Ce que la PR embarque

PR de `feat/verificateur-observation`, base `main` 4a71b4aa, brouillon. `src/**` est surveillé par Railway : **la fusion
déploie**.

- **Version servie : v2v** (`ATTENDU = ATTENDU_V2V`, `VERSION` par défaut « v2v » dans `src/api/v2.py`). Empreintes :
  celles de la v2t (prompt v10 8c50fd5d2442, corpus feb4fb4806ed, base 2e86c1b31161 / 47892be34907) sauf `src_v2_sha`,
  relevé sur `git archive` du commit de la PR (valeur dans `docs/prod/empreintes_attendues.json`). **Ni base, ni
  prompt, ni corpus à changer** : `ORIENTIA_BASE_C_PATH` reste sur `base_c_20261030_v2t/`.
- **Ce qui change** : avec `ORIENTIA_VERIFICATEUR=observation`, le vérificateur n'agit plus (ni réécriture, ni retrait,
  ni lecture d'office) ; le premier brouillon est servi ; ce qu'il aurait fait est noté dans la trace et dans le journal
  du tour (champ `verificateur`). `/health` gagne le bloc `v2.verificateur` ; le canary accepte les deux modes
  (`verificateurs_permis`). Sans la variable : mode actif, comportement de la v2t.
- **Limite du tour** : avec `ORIENTIA_ECHEANCE_S=210`, moteur 210 s, route 240 s, un appel n'est plus coupé à 120 s. `/health` gagne
  `v2.limite_tour`, le journal `echeance_s`, le canary `echeances_permises`. Sans la variable : 120 s et 150 s, comme avant. Le
  secours ne change pas.
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral.
- **Site, à déployer AVANT** : PR #121, client 270 s, relais 300 s, badge « D'après N fiches officielles » (décision 14059), phrases
  d'attente (B364) et renvoi après arrêt (B365), décision 14073. Pour un élève, la trame `done` ne change pas ; `verificateur` n'y paraît
  qu'avec l'en-tête de mesure. Ces deux corrections ne touchent pas le moteur : les témoins de la section 3 restent valables.
- **Sans aucune variable, un seul comportement change** : une réponse vide après relance sert le secours au lieu de l'erreur `REPONSE_VIDE`
  (rejeu à 210 s, V-INF-04.1).
- **Mesuré** : hors ligne (section 3) ; rejeu payant à 210 s sur les 15 tours passés à l'échéance, 3,0266 USD
  (`results/demo/2026-11-02-v2v-rejeu-210/RAPPORT.md`, avec ses limites). Pas de recette (`CONCEPTION-observation.md`, section 6).

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2t, f9853139b994, 8c50fd5d2442, 2e86c1b31161 / 47892be34907, feb4fb4806ed ; cerveau Scaleway, secours Mistral, `silence_s` 15.0 ; `mistral_cle` ok ; pas de bloc `verificateur` (la v2t ne l'a pas) |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite` ; ni `ORIENTIA_VERIFICATEUR`, ni `ORIENTIA_ECHEANCE_S`, ni `ORIENTIA_V2_STREAM_TIMEOUT_S`, ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_DATE_FIGEE`, ni `ORIENTIA_SABOTAGE_*` |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor`) ; sinon fusion de `main` dans la branche, annoncée au peer, et section 3 rejouée |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête>` = celui de `ATTENDU_V2V` et des empreintes attendues |
| PR | MERGEABLE, CI « pytest deterministe (bloquant) » verte sur la tête ; dépôt PRIVATE (`gh repo view --json visibility`) |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 4 et 6 |

## 2. PR et CI (aucun déploiement)

1. Titre et description pour la prod par l'API (`gh pr edit` échoue sur ce dépôt) :
   `gh api -X PATCH repos/matjussu/OrientAI/pulls/<n> -f title=... -F body=@<description>`, puis `gh pr ready <n>`.
   Témoin : `gh pr view <n> --json baseRefName,title,headRefOid,isDraft`.
2. CI verte sur la tête (`gh pr checks <n>`), MERGEABLE.

## 3. Témoins hors ligne (JOUÉS le 02/11, gratuits)

1. **Suite de tests** sur le code final (`src_v2_sha` e9f4e54923d4). Sans la base, comme la CI : 4 481 réussis, 843 sautés, 0 rouge.
   Avec la base v2t, un fichier à la fois, sans construction : 17 fichiers du pipeline, 488 réussis, 2 sautés, 1 rouge hors du lot
   (fichier de données absent du worktree neuf). **La suite entière avec la base n'a pas de résultat** (conception, section 8).
2. **Brouillons réels** : `python docs/verificateur/temoin/temoin_brouillons_reels.py <base v2t>` ; 3 tours de la recette
   v2t VERTS sur le code final (sortie `docs/verificateur/temoin/sortie.json`) ; ROUGE (code 1) sous `ORIENTIA_SABOTAGE_V2=observation_agit`,
   joué avant la limite du tour.
3. **Démarrage**, réseau coupé (`docs/verificateur/temoin/demarrage.txt`) : v2v en actif sans variable, en observation
   avec, en actif avec anomalie sur une valeur inconnue ; v2t refusée (« src_v2_sha = ... au lieu de f9853139b994 »).
4. **Lanceur des témoins de prod** joué à sec (`results/demo/2026-11-02-v2v-prod-temoins/temoins_prod.py lignes`) : ROUGE
   sur les lignes de prod de la v2t du 30/10 (version, champ `verificateur` absent), VERT sur les mêmes lignes passées en
   v2v avec le champ.
5. **Image** (demandée par Jarvis, règle du 01/10 : l'image qui démarre fait foi), `orientia-v2v:2acf56cc`, construite depuis
   `git archive`, jouée `--network none`, `MISTRAL_API_KEY=factice`, base v2t montée en lecture seule au chemin de prod
   (`docs/verificateur/temoin/image.txt`). Sans variable : actif, 120 s, route 150 s. Avec `observation` et `210` : observation, 210 s,
   route 240 s. Valeurs invalides : actif, 120 s, et les deux anomalies. Empreintes égales aux attendues dans ces trois cas. Avec
   `ORIENTIA_V2_VERSION=v2t` : `ok: false`, « src_v2_sha = e9f4e54923d4 au lieu de f9853139b994 ». C: libre 20 118 Mo avant, 20 098 Mo
   après. **À rejouer si la tête change sur `src/`, `Dockerfile` ou les prompts.**

**STOP ICI** : rapport à Jarvis ; la section 4 attend le go de Matteo et le merge-approval.

## 4. Le site, puis variables et fusion du moteur, en UN déploiement du moteur

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête » et « PR » du §1.

0. **Le site d'abord.** PR OrientAI_Platform #121 prête, CI verte, `gh pr merge 121 --merge --match-head-commit <sha>` (merge-approval
   relayé par Jarvis). Témoin : déploiement Vercel de prod READY sur le commit de fusion ; une réponse en prod porte « D'après N
   fiches officielles » ; `/api/v1/sonde-duree` rend toujours 404 en prod. Le moteur reste v2t : côté moteur, rien d'autre ne change. Si ce
   témoin rougit, on s'arrête là.
1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_VERIFICATEUR=observation --set ORIENTIA_ECHEANCE_S=210 --skip-deploys
   ```
   Témoin : variable relue (ce nom seulement) ; aucun déploiement nouveau (`railway deployment list $P --json`) ;
   `/health` toujours v2t.
2. `gh pr merge <n> --merge --match-head-commit <sha COMPLET de la tête du §1>` (merge-approval relayé par Jarvis ; si le
   garde-fou refuse : `order-blocked`, pas de contournement). Si la fusion n'a pas lieu, la variable peut rester : la v2t
   ne la lit pas. Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'état final du déploiement du commit de fusion : SUCCESS. Un build en
   échec laisse la v2t servir : `/health` reste v2t, section 5.1 rouge, rien à défaire.

## 5. Témoins après déploiement

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2v, `src_v2_sha` de la PR, prompt,
   base et corpus de la v2t), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage` null ;
   **`v2.verificateur` = `{"mode": "observation", "demande": "observation", "anomalie": null}`** ; **`v2.limite_tour` :
   `echeance_s` 210.0, `route_s` 240.0, `anomalie` null** ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert sur le sha de la fusion.
3. Trois vraies questions (**payant : plafond 0,50 USD**, sur le go de la section 4 ; 0,36 USD pour les mêmes tours de la
   v2t le 30/10) :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- ../OrientIA/.venv/bin/python results/demo/2026-11-02-v2v-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-11-02-v2v-prod-temoins/tours.json
   ```
   Mêmes trois questions que la v2t (L1 MIDO, places en M1 MIAGE, campus de Londres), mêmes chaînes attendues ; vert
   si chaque tour aboutit, `done.version` v2v, aucun secours, chaque appel chez Scaleway.
4. Lignes de journal (`railway logs $P --json -n 500 > .../logs.jsonl`), puis `temoins_prod.py lignes` : une ligne par
   tour, v2v, champ `verificateur` en mode observation, `echeance_s` 210, appels tous Scaleway, 1er appel au plus 9 000 jetons. Puis
   `python docs/verificateur/releve_journaux.py .../logs.jsonl` pour le premier relevé (motifs, latence médiane).
5. Réponses relues en entier ; `/health` après les tours : 0 écart.
6. **Chaîne entière avec une vraie question, par Jarvis, dans Chrome, après la mise en prod** (décision de Jarvis du 02/11) : le seul
   témoin navigateur, relais, moteur sur un vrai tour. La sonde par la prévisualisation ne mesure que la durée d'un flux.

## 6. Retour arrière

**Au mode actif, sans code (UN déploiement)** : si un témoin de la section 5 rougit sur le mode, ou sur décision.
```
railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_VERIFICATEUR=actif
```
Sans `--skip-deploys` : Railway déploie le dernier commit de `main` (mesure du 28/09), donc la v2v, en mode actif.
Vérifier d'abord que la tête de `main` est bien la v2v (sinon, c'est elle qui partirait). Témoins : déploiement
SUCCESS ; `/health`, `v2.verificateur.mode` = `actif` ; canary vert ; les tours suivants portent `"mode": "actif"` dans
leur ligne de journal.

**À 120 s, sans code (UN déploiement)**, indépendant du mode :
```
railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_ECHEANCE_S=120
```
Mêmes précautions et mêmes témoins (`v2.limite_tour.echeance_s` 120.0, `route_s` 150.0). Le site reste : plus patient, il ne gêne pas.

**À la v2t (revert)** : si c'est la v2v elle-même qui est en cause. La variable ne suffit pas : la v2t exige son propre
`src_v2_sha`.
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte, annoncée au peer avant.
2. Fusion du revert (`--match-head-commit`). Témoins : déploiement SUCCESS ; `/health` = v2t, f9853139b994 ; canary vert.
3. `ORIENTIA_VERIFICATEUR` et `ORIENTIA_ECHEANCE_S` peuvent rester posées : la v2t ne les lit pas. Les retirer ensuite, sans déployer
   (`railway variable edit --skip-deploys`, voir la mémoire Railway du 28/09 sur `variable delete`).

## 7. Ce qui n'est pas établi

- Le temps gagné en prod : estimé par les bancs (environ 17 s par tour réécrit pour rien), pas mesuré ; le relevé des
  journaux le dira, par mode.
- La suite entière avec la base n'a pas de résultat (section 3.1).
- Arrêter puis renvoyer : joué par la chaîne navigateur, relais et vraie route du moteur, pipeline doublé
  (`verify/clairiere/attente-renvoi.verif.mjs` du site), pas par un vrai tour ni par la prod. Effet de la réponse abandonnée, restée dans la
  mémoire du moteur, sur le tour renvoyé : non mesuré (B367). Quota du moteur supposé partagé par tous les élèves : non mesuré (B368).
- La qualité jugée (D1a, D1b) des premiers brouillons servis : pas de recette (conception, section 6) ; les premiers
  brouillons ont été lus un par un sur 382 tours de bancs, pas jugés par le juge.
