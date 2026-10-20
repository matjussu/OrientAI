# Cerveau servi par Scaleway : procédure de mise en prod (écrite le 20/10/2026, EXÉCUTÉE le 20/10 à 10h38-10h52)

> **Exécutée** (merge-approval de Jarvis, go de Matteo 13103 pour fusionner et basculer, 13104 pour les variables) :
> §1 PR #280 tête 7de3e18e, CI verte, `main` 5d33f22c, aucune des deux variables sur Railway. §2 merge `55296bc3`
> (10h38), déploiement `287c36dc` SUCCESS (10h44) ; `/health` conforme, `cerveau.actif = mistral` ; canary run
> 39395554499 vert ; 3 tours `--attendu mistral` VERTS (23,7 / 6,2 / 72,0 s, 0,2014 USD, `prod_mistral.json`).
> §3 `SCALEWAY_API_KEY` par `--stdin --skip-deploys` (10h46 ; valeur stockée de 36 caractères, comparée en mémoire au
> `.env`, jamais affichée ; aucun déploiement), puis `ORIENTIA_CERVEAU=scaleway` (10h46) : déploiement `3afb5d76` SUCCESS
> (vers 10h49, `287c36dc` REMOVED) ; `/health` `cerveau.actif = scaleway`, secours Mistral, anomalie et levier nuls ;
> canary run 39396266295 vert ; 3 tours `--attendu scaleway` VERTS (61,0 / 8,4 / 22,8 s, 0,3433 USD, 10 appels sur 10
> servis par Scaleway, `prod_scaleway.json`) ; journal Railway : champ `cerveau` sur les 3 lignes de tour. Aucun retour
> arrière. Écart : le tour « court » (Q1) a pris 61,0 s, contre 9,2 s à l'éclaireur du matin (3 appels de 14,5, 12,1 et
> 34,6 s). Incident d'outillage : le classifieur du mode auto a refusé une boucle de lecture du statut Railway ; attente
> reportée sur `/health` public.

Ordre 2026-10-20-1015 (go de Matteo 13095 pour la bascule, périmètre 13096 : le cerveau seul). Écrite par Claudette,
sans aucun geste de prod. Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (section 5
si un geste de prod a déjà eu lieu). Gel de tout changement le mercredi 22/10 à midi ; oral le vendredi 23/10 après-midi.

> **Principe : deux temps, chacun réversible seul.** (1) La fusion met le code en prod SANS changer le fournisseur :
> sans `ORIENTIA_CERVEAU`, le service construit exactement le client et le pipeline d'avant (tests B4 de
> `tests/api/test_cerveau.py`). (2) La variable bascule le cerveau ; la remettre à `mistral` le ramène.
>
> **Poser `ORIENTIA_CERVEAU=scaleway` ne prouve pas que Scaleway sert.** Une valeur mal tapée ou une clé absente laisse
> Mistral servir (le service ne tombe pas, choix délibéré). Le témoin, c'est `/health` (`v2.cerveau.actif = scaleway`,
> `anomalie` et `sabotage` à null) ET le fournisseur de chaque appel d'un vrai tour (`done.fournisseurs_cerveau` dans
> `temoins_prod.py`, champ `cerveau` de la ligne de journal du tour).

## 0. Ce que la PR embarque

PR de `feature/cerveau-scaleway` vers `main`, tête relevée au §1 (sha complet, repris dans `--match-head-commit`).

- **Code** : `src/api/cerveau.py` (neuf), `src/api/v2.py`, `src/eval/battery/config.py` (tarif `glm-5.3`). `src/v2`
  inchangé : `src_v2_sha` **d10e3f72768e**, prompt, base et corpus inchangés, version v2l. `src/**` est surveillé par
  Railway : **la fusion déploie**.
- **Ce qui change sans la variable** : `/health` gagne un bloc `v2.cerveau`, ajouté en dernière clé (les mots-clés des
  moniteurs restent : `tests/api/test_lot3_retrait_v1.py`) ; le journal du tour gagne un champ `cerveau` (null) ; la
  trame `done` de la fumée plafonnée gagne `fournisseurs_cerveau` (null). Rien pour l'élève.
- **Canary** : `docs/prod/empreintes_attendues.json` porte `cerveaux_permis: [mistral, scaleway]` ; le canary rougit si
  `v2.cerveau` manque, sert un fournisseur hors liste, sert Scaleway sans secours, dit une anomalie ou un levier posé.
  `v2.modele` et `v2.serveur` restent le cerveau mesuré et le serveur Mistral : leurs valeurs ne changent pas.
- **Avec `ORIENTIA_CERVEAU=scaleway`** : cerveau `glm-5.3` chez `https://api.scaleway.ai` (région Paris d'après la page
  de prix lue le 20/10) ; filtre et embedding chez Mistral ; bascule appel par appel chez Mistral `zai-glm-5-3` sur une
  erreur HTTP 5xx, 429, 423, 401, 403 ou une erreur réseau ; jamais sur un dépassement de temps (P1) ni sur 400/422.
- **Mesures** : banc comparé du matin (Scaleway 27,2 s de médiane contre 48,7 s, 0 échec sur 12 contre 2,
  `~/projets/_orientai-ref/diagnostic-latence-2026-10-20/RAPPORT-mistral-scaleway.md`) ; banc éclaireur par le chemin
  de prod (`results/demo/2026-10-20-eclaireur-scaleway/RAPPORT.md` : 6 sur 6, médiane 24,8 s, bascule vue de bout en
  bout).

## 1. Avant

1. CI verte sur la tête de la PR ; tête notée (sha complet).
2. `/health` de la prod : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (pas encore de `cerveau`).
3. Noms des variables Railway, **sans les valeurs** :
   `railway variable list --json | python3 -c "import json,sys; print(sorted(json.load(sys.stdin)))"`.
   Témoin : ni `ORIENTIA_CERVEAU` ni `SCALEWAY_API_KEY` (relevé le 20/10 vers 10h30 : 27 noms, ni l'une ni l'autre).

## 2. Fusion (go de Matteo) : le code en prod, Mistral sert toujours

Hors des minutes :15 à :35 (canary à :23), hors de toute démo.

1. `gh pr merge <n> --merge --match-head-commit <sha du §1>`. Si le garde-fou du mode auto refuse, Matteo fusionne.
2. `railway deployment list` jusqu'à SUCCESS du déploiement du commit de fusion (la liste fait foi, pas le statut
   GitHub : mémoire `reference_railway_statut_github_trompeur`).
3. Témoins, **prod identique** :
   - `/health` : bloc `v2` égal à `empreintes_attendues.json` de `main` ; `v2.cerveau.actif = mistral`, `secours`,
     `anomalie` et `sabotage` à null ;
   - canary : `gh workflow run canary-answer.yml`, run vert sur le sha de fusion ;
   - tours réels : depuis `~/projets/OrientIA`, `railway run .venv/bin/python
     <worktree>/results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py --attendu mistral --sortie <...>/prod_mistral.json`.
     Trois tours, plafond 0,60 USD. Vert : chaque tour abouti, garanties vertes, `fournisseurs_cerveau` null (client
     d'avant).
   Un rouge ici : revert de la fusion (section 5.2).

## 3. Variables : la bascule

Hors des minutes :15 à :35, hors de toute démo, **avant le gel du mercredi 22/10 à midi**. Railway redéploie le dernier
commit de `main` à chaque variable posée sans `--skip-deploys` (mémoire `reference_railway_variable_deploie_le_dernier_commit`) :
le code doit donc être fusionné AVANT (section 2).

1. La clé, sans jamais l'afficher ni la mettre dans une ligne de commande :
   `grep '^SCALEWAY_API_KEY=' .env | cut -d= -f2- | tr -d '\n' | railway variable set SCALEWAY_API_KEY --stdin --skip-deploys`
   (depuis `~/projets/OrientIA` ; relevé le 20/10 sans l'afficher : valeur de 36 caractères, sans guillemets, suivie
   d'un saut de ligne, que `tr` retire). Témoin : la liste des noms du §1.3 porte `SCALEWAY_API_KEY` ; `railway deployment
   list` : aucun déploiement nouveau. Le geste `--stdin` n'a pas été joué sur ce projet (forme tirée de `railway
   variable --help`, CLI 5.71.0, relu le 20/10) : relire le témoin avant d'aller plus loin.
2. `railway variable set ORIENTIA_CERVEAU=scaleway` (sans `--skip-deploys` : c'est le déploiement de la bascule).
   Témoin : déploiement SUCCESS dans `railway deployment list`.
3. Témoins de la bascule :
   - `/health` : `v2.cerveau.actif = scaleway`, `modele = glm-5.3`, `secours.fournisseur = mistral`, `anomalie` et
     `sabotage` à null ; reste du bloc `v2` égal à `empreintes_attendues.json`. **`actif = mistral` avec une `anomalie`
     = la variable est posée mais Scaleway ne sert pas** : lire l'anomalie, corriger, ou section 5.1 ;
   - canary : run manuel vert ;
   - tours réels : `temoins_prod.py --attendu scaleway --sortie <...>/prod_scaleway.json`, plafond 0,60 USD. Vert :
     chaque appel au cerveau servi par Scaleway. ORANGE : la prod répond mais Scaleway a refusé au moins un appel
     (motif dans le relevé) : ne pas conclure avant de lire le motif ;
   - latence : noter la durée de chaque tour (éclaireur : Q1 9,2 s, Q8 36,1 s) ;
   - journal : `railway logs --json`, la ligne du tour porte `cerveau` avec `fournisseur: scaleway`.

## 4. Jour de l'oral

- Le matin et 15 minutes avant : `temoins_prod.py --attendu scaleway` (environ 0,30 USD). Un ORANGE ou un rouge : passer
  à la démo enregistrée, et ne PAS changer de variable dans l'heure qui précède (chaque changement est un déploiement).
- Questions les plus sûres à l'éclaireur : Q1 (9 s), Q2 (17 s), Q7 (21 s). La plus risquée : Q5 (65 s ici, 110 s au
  banc du matin).

## 5. Retour arrière

1. **Revenir à Mistral sans toucher au code** : `railway variable set ORIENTIA_CERVEAU=mistral` (un déploiement).
   Témoins : `/health` `v2.cerveau.actif = mistral` ; `temoins_prod.py --attendu mistral` vert. `SCALEWAY_API_KEY` peut
   rester (lue seulement quand `ORIENTIA_CERVEAU=scaleway`).
2. **Retirer le code** : PR de revert de la fusion (`git revert -m 1 <sha>`, annoncée au peer avant : opération git sur
   `main` partagé), CI verte, fusion. Le code d'avant ignore `ORIENTIA_CERVEAU` : la variable peut rester posée, il n'y
   a pas d'ordre à respecter entre les deux. `empreintes_attendues.json` revient avec le revert (sans
   `cerveaux_permis`, le canary ne lit plus `v2.cerveau`).

Pendant un déploiement, l'ancien sert jusqu'au SUCCESS du nouveau (constaté aux lots précédents, procédure v2l
section 7).

## 6. Ce qui n'est pas établi

- Le débit de Scaleway vendredi après-midi : deux fenêtres mesurées, mardi matin.
- Les limites de débit de Scaleway (requêtes par minute) : non mesurées ; peu probables pour une démo à un utilisateur.
- La justesse en général : 7 réponses lues au banc éclaireur, 24 au banc comparé ; pas de juge.
- Une bascule réelle (Scaleway vraiment en panne) : vue seulement par le levier `scaleway_en_panne`, qui lève un 503
  avant tout réseau. Les erreurs réseau réelles sont couvertes par les tests (`httpx.ConnectError`,
  `RemoteProtocolError`, `NoResponseError`), pas observées.
- Le coût réel : majorant (entrée au plein tarif) ; Scaleway ne publie pas de tarif cache pour glm-5.3 (lu le 20/10).
