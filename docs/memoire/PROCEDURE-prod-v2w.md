# Mise en prod de la v2w (mémoire de l'élève, moteur) : procédure (écrite le 15/11/2026, NON jouée)

Ordre 2026-11-14-1900 (Jarvis), contrat `CONTRAT-memoire` v1.7 figé, plan `PLAN-MOTEUR` (dossier
`~/projets/_orientai-ref/memoire-eleve-2026-11-14/`), délégation de nuit de Matteo à Jarvis (15430) : **procédure écrite
seulement**. Déclinée de `docs/verificateur/PROCEDURE-prod-v2v.md` (exécutée le 02/11). **Aucun geste Railway ni sur
`main` avant le go de Matteo relayé par Jarvis, avec le merge-approval.** Chaque étape porte son témoin ; une étape dont le
témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu lieu). **STOP avant la section 4.**

> **Principe : deux temps, deux go.** (1) La fusion déploie la v2w en `off` : `ORIENTIA_MEMOIRE` absente vaut `off`
> (`src/api/memoire.py`, `etat_memoire`), aucune variable à poser, UN déploiement. (2) L'allumage, plus tard et sur un go
> à part : secret posé des deux côtés, puis `ORIENTIA_MEMOIRE=on`, UN déploiement, retour par la même variable sans code.
>
> **Ordre : le moteur d'abord, en `off` ; puis le site (lot 3 de Claudette 1) ; puis `on`** (PLAN-MOTEUR 7). Un site qui
> envoie `memoire` à un moteur qui ne la connaît pas ne casse rien (`V2Request`, `extra="ignore"`, `schemas.py`) ; un
> moteur v2w sans site qui envoie `memoire` lit une mémoire absente.

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api`

## 0. Ce que la PR embarque

PR #330, `feat/memoire-eleve`, base `main` (8798745c au 15/11, B415 fusionné par #331 ; `main` fusionné dans la branche
le 15/11, sans réécriture), brouillon. `src/**` est surveillé par Railway, qui attend la CI GitHub : **tant que
GitHub Actions ne démarre aucun job (facturation, constaté le 12/11 et de nouveau le 15/11 sur #331, déploiement
ba59ccac SKIPPED), la fusion ne déploie pas** ; le déploiement passe alors par `railway up` (section 4 bis).

- **Version servie : v2w** (`ATTENDU = ATTENDU_V2W`, `src/api/v2.py`). Empreintes : celles de la v2v sauf
  - `src_v2_sha` : **à relever sur `git archive` du commit de la PR** (2c3495cddeab sur `git archive` de e32f3efa, 15/11 ;
    cfd4c9b6fc26 sur `git archive` du commit de fusion de `main`, qui apporte B415 dans `pipeline.py` ; toute modification de `src/v2` le change) ;
  - `prompt_fichier_sha` b76f2e49189e (consigne v11 : la v10 plus trois puces validées, 15372 et 15378) ;
  - `corpus_sha` 0638f3ff19b4 (lot M4 : fiche « Comment je fonctionne » v2, B404 ; calendrier Parcoursup 2027 en source
    officielle, B405 ; index `page` recalculé le 14/11, `docs/memoire/mesures/index_m4.json`).
  - **Base inchangée** (v2t, 2e86c1b31161 / 47892be34907) : `ORIENTIA_BASE_C_PATH` reste sur `base_c_20261030_v2t/`.
  - Le corpus et son index sont dans le dépôt (`data/procedures/`, `COPY` du `Dockerfile`, l.41) : ils partent avec la
    fusion et reviennent avec son revert.
- **Ce qui change en `off`** (lu dans le code, à confirmer par les témoins 3.3 et 3.4) :
  - consigne v11 servie à tous (les trois puces parlent de ce que Claire sait de l'élève ; sans bloc de mémoire, rien à
    rappeler) ;
  - corpus M4 : la fiche « Comment je fonctionne » v2 et le calendrier 2027 ;
  - le pipeline v2w est construit avec la mémoire (`avec_memoire()` vaut vrai pour la v2w, `v2.py:257` ;
    `outils.activer_memoire()`, `v2.py:532`) : `mettre_a_jour_profil` propose au lieu d'écrire une case déjà remplie,
    **dans la conversation**, même en `off` (décision de Matteo 15443, D2 A ; joué sans modèle le 15/11, 3.3 et 3.4 : une commune déjà
    remplie est proposée, jamais écrite) ; la lecture du bloc
    `memoire` du site, elle, est coupée ;
  - `/health` gagne le bloc `memoire` (`etat`, `effectif`, `anomalie`, `secret`) ; `/v2/court` gagne l'usage `memoire`
    (403 tant que `off`).
- **Ce qui change en `on`** (section 6) : lecture du bloc `memoire` signé par le site, profil de départ, résumés, Ma
  liste, échéances, envoi du tour au site (`/api/v1/moteur/memoire`, secret `CLAIRIERE_MEMOIRE_SECRET`), résumé de fin
  de conversation par `/v2/court`. `on` n'agit qu'avec `ORIENTIA_RELECTURE` en `comptage` ou `copie` (la prod est en
  `copie`, `/health` lu le 15/11 à 00h40 Paris).
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral.
- **Mesuré** : hors ligne (section 3) ; scénario de Matteo joué une fois en réel (cerveau Mistral, même modèle, site
  simulé, 0,253911 USD, 10 attendus lisibles sur 10, `results/memoire/2026-11-14_scenario_reel/`) ; mesure de fin :
  `docs/memoire/PROTOCOLE-mesure-fin.md` (résultat à citer ici une fois jouée).

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2v, e9f4e54923d4, 8c50fd5d2442, 2e86c1b31161 / 47892be34907, feb4fb4806ed, `ok` true (lu le 15/11 à 00h40, et par Jarvis à 13h55Z : B415 fusionné mais pas déployé) ; `relecture.etat` `copie` ; pas de bloc `memoire` |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` sur `base_c_20261030_v2t/` ; ni `ORIENTIA_MEMOIRE`, ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_SABOTAGE_*` ; `CLAIRIERE_MEMOIRE_SECRET` absente (posée en section 6 seulement) |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor origin/main <tête>`) ; sinon fusion de `main` dans la branche, annoncée au peer, et section 3 rejouée |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête>` = celui d'`ATTENDU_V2W` et de `docs/prod/empreintes_attendues.json` (`docs/memoire/relever_v2w.py --arbre <copie>` le recalcule) ; `corpus_sha` de la copie = 0638f3ff19b4 |
| PR | MERGEABLE, CI « pytest deterministe (bloquant) » verte sur la tête ; dépôt PRIVATE (`gh repo view --json visibility`) |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 4, 6 et 7 |
| Disque | `df /mnt/c` au-dessus de 10 Go avant toute construction d'image |

## 2. PR et CI (aucun déploiement)

1. Titre et description pour la prod par l'API (`gh pr edit` échoue sur ce dépôt) :
   `gh api -X PATCH repos/matjussu/OrientAI/pulls/330 -f title=... -F body=@<description>`, puis `gh pr ready 330`.
   Témoin : `gh pr view 330 --json baseRefName,title,headRefOid,isDraft`.
2. CI verte sur la tête (`gh pr checks 330`), MERGEABLE.

## 3. Témoins hors ligne (gratuits, À JOUER sur la tête finale)

1. **Suite de tests** sur la tête, sous `/tmp/clairiere-lourd.lock` et `garde.sh` (une suite à la fois sur la machine).
2. **Empreintes sur `git archive`** de la tête (copie dans le scratchpad) : `src_v2_sha`, `prompt_fichier_sha` de la v11,
   `corpus_sha` ; égales à `ATTENDU_V2W` et au fichier du canary. Le texte de la v11 comparé au texte validé (Jarvis,
   `src/v2/prompt.py`, l.39).
3. **Démarrage, réseau coupé**, sur la copie : v2w sans variable (`memoire.etat` `off`, `effectif` false) ; avec
   `ORIENTIA_MEMOIRE=on` et `ORIENTIA_RELECTURE=copie` (`on`, `effectif` true) ; `on` sans relecture (`effectif` false,
   anomalie) ; valeur inconnue (`off`, anomalie) ; `ORIENTIA_V2_VERSION=v2v` refusée (« src_v2_sha = ... au lieu de
   9cf685c8525a », la v2v de `main` avec B415). Plus un tour doublé en `off` qui dit si une case remplie est proposée ou écrite (section 0).
4. **Image** (règle du 01/10 : l'image qui démarre fait foi), construite depuis `git archive` de la tête, jouée
   `--network none`, `MISTRAL_API_KEY=factice`, base v2t montée en lecture seule au chemin de prod : les cas de 3.3 ;
   la v11 et `src/v2/memoire_textes.json` présents (`tests/api/test_image_prompts.py` ne garde que les prompts de
   `CHEMINS`). Disque relevé avant et après. **À rejouer si la tête change sur `src/`, `data/procedures/`,
   `Dockerfile` ou les prompts.**
5. **Lanceur des témoins de prod** joué à sec sur des lignes de la v2v : rouge (version), vert sur les mêmes passées en v2w.

**Joués le 15/11/2026 sur la tête 3eb6f73bde72635be4599c3266af690ef7eb13dd** (fusion de `main` acb5bcb4 et la procédure ;
ordre de Jarvis du 15/11, 14h56) :

1. Suite complète hors ligne en deux moitiés, sous le verrou et `garde.sh` (base v2t liée, `2e86c1b31161`) : 146 fichiers,
   3 127 réussis, 25 ignorés, 1 xfail (B412), 0 échec, 14 min 41 s ; 147 fichiers, 3 065 réussis, 32 ignorés, 0 échec,
   23 min 40 s. Total 6 192 réussis, 0 échec. Ignorés : anciennes bases, bruts hors git, tests qui demandent le réseau.
   CI GitHub : `pytest deterministe` rouge en 2 s, job non démarré (annotation : « recent account payments have failed »).
2. Sur `git archive` de acb5bcb4 (même `src/`, `data/procedures/` et `Dockerfile` que la tête) : `src_v2_sha`
   cfd4c9b6fc26, corpus 0638f3ff19b4, prompt v11 b76f2e49189e ; égaux à `ATTENDU_V2W` et au canary.
3. Démarrage réseau coupé (`docs/memoire/temoin/temoin_demarrage.py`, sortie `docs/memoire/temoin/demarrage.txt`) : les
   cinq cas attendus. v2v refusée : « src_v2_sha = cfd4c9b6fc26 au lieu de 9cf685c8525a ; corpus_sha = 0638f3ff19b4 au
   lieu de feb4fb4806ed ». Deux tours sans modèle en `off`, chacun clos par `finir_tour` comme dans `v2.py` : Lyon
   écrite (case vide), puis Nantes **proposée**, Lyon gardée. Une première passe sans `finir_tour` écrivait Nantes : c'était
   le témoin, faux (état lu comme perdu, `dernier_tour` None), pas le code ; `v2.py` clôt toujours le tour, avec un id
   tiré au hasard sans billet.
4. Image `orientia-v2w:3eb6f73b` (`46ae7ae17e54`, contexte de 14 Mo tiré par `git archive` des chemins `COPY`, 1,2 Go),
   `--network none` (`docs/memoire/temoin/image.txt`) : le serveur du `CMD` démarre, `/health` lu dans le conteneur, `ok`
   true, v2w, empreintes égales ; `memoire` `off` sans variable, `on` et `effectif` avec `on` et `copie` ; dernières clés
   `[billet, relecture, memoire]`. Les cinq cas de 3.3 rejoués dans l'image, mêmes sorties, Nantes proposée. v11 (13 058
   octets, b76f2e49189e), `memoire_textes.json` et `sections.jsonl` présents. C: libre 16 545 Mo avant, 16 504 après.
5. Non joué (pas demandé dans l'ordre du 15/11) : le lanceur des témoins de prod à sec.

**STOP ICI** : rapport à Jarvis ; la section 4 attend le go de Matteo et le merge-approval.

## 4. Fusion du moteur, en `off`, UN déploiement

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête » et « PR » du §1. **Aucune
variable à poser.**

1. `gh pr merge 330 --merge --match-head-commit <sha COMPLET de la tête du §1>` (merge-approval relayé par Jarvis ; si
   le garde-fou refuse : `order-blocked`, pas de contournement). Témoin : sha de la fusion.
2. `railway deployment list $P --json` jusqu'à l'état final du déploiement du commit de fusion : SUCCESS. Un build en
   échec laisse la v2v servir : `/health` reste v2v, section 5.1 rouge, rien à défaire.

## 4 bis. Si la CI GitHub ne démarre pas : `railway up` depuis le commit de fusion (geste de Matteo, sur go)

Voie déjà jouée le 12/11 pour la relecture (`docs/relecture/PROCEDURE-prod-relecture.md`, section 1 bis, déploiement
919ced9b). Le contexte ne contient que ce que le `Dockerfile` copie, tiré du commit de fusion par `git archive`.

```
D=<dossier jetable> ; rm -rf $D ; mkdir -p $D
CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C $D
# témoin avant envoi : sha_src_v2($D/src/v2) == ATTENDU_V2W ; corpus de $D/data/procedures/sections.jsonl == 0638f3ff19b4
cd $D && railway up "$D" $P --ci      # chemin ABSOLU : « railway up . » s'arrête à « Indexing... prefix not found » (12/11)
```

Le classifieur refuse ce geste sur le seul accord de Jarvis (12/11) : il faut l'autorisation écrite de Matteo dans le
terminal de Claudette 2, sur le modèle du 12/11 : « J'autorise Claudette 2 à déployer en prod le moteur au commit
<sha de la fusion de #330> (fusion de la #330) avec la commande railway up qu'elle a préparée ». Ce déploiement emporte
B415 (#331, sauté par Railway) et la v2w en `off`. Pas de `commitHash` côté Railway : la trace est l'empreinte de
`/health`. Ancre de retour : l'ID du déploiement actif avant le geste (`railway deployment list $P --json`), noté ici.

## 5. Témoins après déploiement

**Joués le 15/11/2026** sur le déploiement 491e578e (`railway up` de f3048a50, section 4 bis) : 5.1 à 5.5 VERTS, 4 tours
réels pour 0,300455 USD ; 5.6 au geste de Jarvis. Rapport : `results/demo/2026-11-15-v2w-prod-temoins/RAPPORT.md`.

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2w), `ok` true ; cerveau Scaleway,
   secours Mistral ; **`memoire` = `{"etat": "off", "effectif": false, "anomalie": null, "secret": false}`** ;
   `relecture` et `billet` inchangés ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert sur le sha de la fusion ; si Actions ne démarre pas, le
   contrôle local `python scripts/prod/canary_health.py` (comme le 12/11).
3. Trois vraies questions (**payant, plafond 0,50 USD, sur le go de la section 4**), mêmes questions que la v2v, plus
   « comment tu fonctionnes ? » (fiche v2 servie). Vert si chaque tour aboutit, `done.version` v2w, aucun secours.
4. Lignes de journal relues : une par tour, v2w ; aucune ligne `memoire_perdue` (rien ne part au site en `off`).
5. `/v2/court` usage `memoire` : 403 (`off`).
6. Chaîne entière par Jarvis dans Chrome, sur une vraie question : le site actuel ne voit aucune différence hors la
   fiche et la consigne.

## 6. Allumage (go à part de Matteo, après le site)

Préparé le 15/11 (ordre de Jarvis, 17h08 Paris ; Matteo 15495 : « Go texte puis on allume »). **Rien de cette section
n'est joué.** Ordre : (1) textes légaux du lot 8 publiés par Claudette 1 ; (2) secret posé des deux côtés ; (3) site
allumé ; (4) moteur allumé, UN déploiement. Le moteur en `on` sans le site allumé lit une mémoire absente et n'envoie
rien d'utile (section 0) ; le secret seul, `off`, ne change rien au service.

**Corrigé le 15/11 :** poser une variable sans `--skip-deploys` redéploie le dernier commit de `main` depuis la source
(`docs/comptes/PROCEDURE-prod-L1.md`, section Variables), et Railway attend la CI GitHub, qui ne démarre pas : les
fusions de #330 et #332 ont été SKIPPED (dcde656d, fe6a53ae, mesuré) ; un déploiement par variable le serait sans doute
aussi (supposé, non essayé). Et
`railway redeploy` (CLI 5.74) redéploie « le dernier déploiement du service », sans choix d'id : au 15/11 à 16h10Z c'est
fe6a53ae, SKIPPED, sans image (fusion de #332) ; ce qu'il en ferait n'est **pas établi**. Le déploiement de l'allumage
passe donc par la voie jouée le 15/11 (section 4 bis) : `railway up` du contexte tiré de la tête de `main`, les deux
variables posées avant avec `--skip-deploys`.

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

### 6.1 Le secret, jamais affiché ni écrit dans un message

Même valeur sur Vercel et sur Railway (`CLAIRIERE_MEMOIRE_SECRET` des deux côtés : `src/api/memoire.py`, `envoyer` ;
`src/lib/comptes/reception-memoire.ts` du site, HMAC sur la chaîne brute, sans contrainte de forme). Un fichier, deux
lecteurs, puis effacement. Le saut de ligne final est retiré à la création : les deux côtés lisent les mêmes octets.

1. Claudette 2 crée (même utilisateur Linux que Claudette 1) :
   ```
   D=~/.config/clairiere/allumage-memoire ; ( umask 077 ; mkdir -m 700 $D && openssl rand -base64 32 | tr -d '\n' > $D/secret )
   stat -c '%a %s' $D $D/secret            # 700 ; 600 et 44 octets
   sha256sum $D/secret | cut -c1-8         # empreinte courte, notée ; la valeur n'est jamais lue à l'écran
   ```
2. Claudette 2 pose le côté moteur, sortie jetée (la sortie d'une commande de variable peut porter la valeur) :
   ```
   railway variable set CLAIRIERE_MEMOIRE_SECRET --stdin --skip-deploys $P < $D/secret > /dev/null ; echo $?
   ```
   Témoins : code 0 ; nom présent dans la liste des noms ; empreinte courte de la valeur de Railway (lue par un tube
   Python qui n'imprime que les 8 premiers caractères du sha256) égale à celle du fichier ; `railway deployment list` :
   aucun déploiement nouveau.
3. Claudette 1 pose le côté site depuis le même fichier (forme de `docs/comptes/PROCEDURE-mise-en-service.md` du site) :
   `vercel env add CLAIRIERE_MEMOIRE_SECRET production --sensitive --yes < $D/secret`, empreinte courte du fichier
   relue juste avant, égale à celle du point 1. Puis elle efface : `shred -u $D/secret && rmdir $D`.
4. Claudette 2 relit l'absence (`ls $D` en échec). Jarvis coordonne les deux temps ; aucun des deux agents ne lit la
   valeur, aucun message ne la porte.

### 6.2 Le moteur, après le site allumé

1. Juste avant : hors des minutes :15 à :35 ; aucun tour en cours ; `/health` v2w cfd4c9b6fc26, `memoire.etat` `off`,
   `secret` false : la variable posée en 6.1 n'est lue qu'au démarrage du processus, elle n'apparaît qu'après le
   déploiement de 6.2.3 (ce n'est pas un rouge).
2. `railway variable set ORIENTIA_MEMOIRE=on --skip-deploys $P > /dev/null ; echo $?` ; aucun déploiement nouveau.
3. Contexte tiré de la tête de `main` (21e23e1d au 15/11, même `src/` que f3048a50) et `railway up`, comme en 4 bis :
   ```
   D2=<dossier jetable> ; CHEMINS=$(git show <tête>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
   git archive <tête> Dockerfile .dockerignore $CHEMINS | tar -x -C $D2   # témoin : sha_src_v2($D2/src/v2) == cfd4c9b6fc26
   cd $D2 && railway up "$D2" $P --ci
   ```

**Mesuré au geste du 15/11 (19h36 Paris) : ce `railway up` est SKIPPED** (déploiement e7aff692, « no changes detected
in watch paths, build will skip »). Le filtre des chemins surveillés de Railway s'applique aussi à `railway up` : un
contexte dont `src/` est identique au déploiement actif ne se construit pas. Le `railway up` de 15h59 était passé parce
que `src/` changeait (B415 et v2w). `ORIENTIA_MEMOIRE=on` était déjà posée (`--skip-deploys`) : variables à `on`, service
à `off`. Voie retenue par Jarvis : « Redeploy » de 491e578e au tableau de bord Railway, par Matteo (même image,
variables du moment) ; ni `railway redeploy` en CLI (il vise le dernier déploiement, SKIPPED), ni l'API. **Pour un
changement de variable seule, la voie est ce clic, pas `railway up`.** Même chose pour le retour arrière à `off`.

### 6.3 Témoins après l'allumage

1. Déploiement SUCCESS ; `/health` : `ok` true, bloc `v2` inchangé (v2w, cfd4c9b6fc26, b76f2e49189e, 0638f3ff19b4),
   **`memoire` = `{"etat": "on", "effectif": true, "anomalie": null, "secret": true}`**, `relecture.etat` `copie`
   (sans elle, `effectif` serait false) ; canary local VERT (`scripts/prod/canary_health.py`).
2. Journal du déploiement : démarrage complet, aucune erreur, aucune `memoire_perdue`.
3. `/v2/court` usage `memoire`, billet `temoin` : n'est plus 403 (`results/demo/2026-11-15-v2w-prod-temoins/court_memoire_off.py`
   rougit, c'est le témoin attendu) ; payant (un résumé), à jouer seulement sur go.
4. Chaîne réelle par le site (Claudette 1 ou Jarvis, compte témoin, payant, plafond à fixer avec le go) : deux
   conversations ; la 2e reprend la commune de la 1re ; un changement de commune proposé puis accepté par le bouton Oui ;
   l'envoi signé reçu par le site (204 au journal, aucune `memoire_perdue`) ; le résumé de la 1re rendu ou `null`
   (jamais une phrase en Il ou Elle).

**Phrase de Matteo, dans le terminal de Claudette 2, avant 6.1.2 :** « J'autorise Claudette 2 à poser
CLAIRIERE_MEMOIRE_SECRET et ORIENTIA_MEMOIRE=on sur le moteur de prod puis à le redéployer par railway up depuis la
tête de main, comme elle l'a préparé ». Une seule phrase pour les deux temps ; Claudette 2 attend le signal de Jarvis
(site allumé) entre 6.1 et 6.2.

## 7. Retour arrière

**Éteindre la mémoire, sans code (UN déploiement)** : si un témoin de la section 6 rougit, ou sur décision.
```
railway variable set ORIENTIA_MEMOIRE=off --skip-deploys $P > /dev/null     # puis « Redeploy » du déploiement actif au tableau de bord
```
Pas de pose sans `--skip-deploys` tant que la CI ne démarre pas (section 6, corrigé du 15/11). Vérifier d'abord que la
tête de `main` est la v2w. Témoins : SUCCESS ; `/health` `memoire.etat` `off` ; canary vert. Ce
que le site a déjà gardé reste chez lui (CONTRAT, oubli et effacement côté site).

**À la v2v (revert)** : si c'est la v2w elle-même qui est en cause (consigne v11, corpus M4, proposition en `off`).
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte, annoncée au peer avant.
2. Fusion du revert (`--match-head-commit`), déployée par la section 4 bis si la CI ne démarre pas. Témoins : SUCCESS ;
   `/health` = v2v avec B415, 9cf685c8525a (e9f4e54923d4 si on revient au déploiement actuel par un redeploy), prompt 8c50fd5d2442,
   corpus feb4fb4806ed ; canary vert. Base inchangée : aucune variable de base à remettre.
3. `ORIENTIA_MEMOIRE` et `CLAIRIERE_MEMOIRE_SECRET` peuvent rester posées : la v2v ne les lit pas (à vérifier par
   `git grep` sur le commit du revert). Les retirer ensuite sans déployer.

## 8. Ce qui n'est pas établi

- L'effet en prod des deux phrases de 15426 (échéance non répétée, résumé sans Il ni Elle) sur le modèle : jouées hors
  ligne seulement (doublure) ; la mesure de fin ou un rejeu le dira.
- La proposition au lieu de l'écriture en `off` (section 0) : jouée sans modèle (3.3, 3.4) ; ce que le modèle en fait
  (phrase d'écart, question) n'est pas joué en `off`.
- La chaîne avec le vrai site : attend le lot 3 de Claudette 1 et l'essai de bout en bout.
- L'image en prod : la construction de Railway n'est pas celle de 3.4 ; le témoin reste `/health` après le déploiement.
