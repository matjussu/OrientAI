# Journal par appel du cerveau : procédure de mise en prod (écrite le 26/10/2026, EXÉCUTÉE le 26/10 à 10h35-10h52 UTC)

> **Exécutée** (merge-approval de Jarvis, go de Matteo 13470 (a)) : §1 tête 69a39fa5, CI verte (4 209 réussis), aucun
> `POST /v2/answer/stream` dans les 15 minutes d'avant. §2 fusion `db4d51a7` (10:35:16Z) ; déploiement `4b969927`
> SUCCESS à 10:51:03Z (11 min d'attente avant le montage du volume, conteneur démarré à 10:50:33, « v2 prêt »),
> `3afb5d76` REMOVED. §3 `/health` conforme (`src_v2_sha d10e3f72768e`, Scaleway, ni anomalie ni levier) ; une question,
> 200, 23,38 s, 0,07696 USD, VERT ; ligne du tour (`mesures/journal_par_appel/temoin_prod_ligne_2026-10-26.txt`) :
> `appels` rempli, 3 entrées pour 3 appels, jetons, raisonnement et raison de fin. **Critère du cache ROUGE** : cache 0
> au 1er appel (`cache_cree` 10 112), null aux 2e et 3e. Sondes de diagnostic (`sonde_cache_2026-10-26.json`,
> `sonde_cache_outil_2026-10-26.json`) : la lecture est juste (le SDK garde `cached_tokens` et `detail_appel` le lit,
> 8 384 et 8 576 sur des demandes répétées) ; Scaleway omet par intermittence tout `prompt_tokens_details`, y compris
> en HTTP brut sur une demande identique (BACKLOG B123). `null` dans le journal = non rendu par l'API, distinct de `0`.
> Projet Railway non lié dans `~/projets/OrientIA` : commandes passées avec `-p <id du projet> -s orientia-api -e
> production`. Dépense de l'ordre : environ 0,20 USD.

Ordre 2026-10-26-1100 (go de Matteo 13470 (a) : journal par appel en prod). Écrite par Claudette, sans aucun geste de
prod. Conception : `~/projets/_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 6. Chaque étape porte son
témoin ; une étape dont le témoin rougit arrête la procédure (section 4).

## 0. Ce que la PR embarque

- **Code** : `src/api/v2.py` (journal du tour), `src/api/cerveau.py` (entrées de `Releve.fournisseurs`),
  `src/eval/multiversion/comptage.py` (`detail_appel`, et durée, raison de fin, raisonnement sur `Appel`). **`src/v2`
  inchangé** : `src_v2_sha` **d10e3f72768e**, prompt, base et corpus inchangés, version v2l ; le contrôle de démarrage
  sert donc le cerveau mesuré. Aucune variable Railway. `src/**` est surveillé par Railway : **la fusion déploie**.
- **Ce qui change** : la ligne de journal d'un tour gagne `appels` (une entrée par appel au cerveau, dans l'ordre :
  `fournisseur`, `secondes`, `entree`, `cache`, `sortie`, `raisonnement`, `fin`, `cache_cree` chez Scaleway, `echec`,
  `secours`, `motif`) et `cout_facture_usd` ; `cerveau` garde sa forme d'avant. Un tour coupé par `ORIENTIA_TIMEOUT`
  journalise ses appels et son usage ; un tour qui finit après son flux (coupure, client parti) écrit une seconde ligne,
  `evenement` = `fin_apres_le_flux`. Ni la question ni la réponse. Rien pour l'élève : trames inchangées.
- **Bancs** : les exports du lanceur (`vars(a)` des `Appel`) gagnent `secondes`, `fin` et `raisonnement` ; `par_modele`
  ne change pas.
- **Mesures** : nom du champ de raisonnement par sonde (`mesures/journal_par_appel/sonde_raisonnement_2026-10-26.json`,
  `usage.completion_tokens_details.reasoning_tokens` chez les deux fournisseurs ; `created_cache_tokens` chez Scaleway
  seulement). Tests et leviers : `tests/api/test_journal_par_appel.py` (J1 à J3).

## 1. Avant

1. CI verte sur la tête de la PR (nombre de tests exécutés > 0) ; tête notée (sha complet).
2. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json`, `v2.cerveau.actif = scaleway`, `anomalie` et
   `sabotage` à null.
3. **Aucun tour en cours** : `railway logs --json`, depuis `~/projets/OrientIA`. La ligne d'accès d'uvicorn
   `"POST /v2/answer/stream HTTP/1.1" 200 OK` s'écrit au début du flux, la ligne du tour à sa fin (journal du 20/10 :
   08:50:16 puis 08:51:18 pour un tour de 62,4 s). Une ligne d'accès des 3 dernières minutes sans ligne de tour après
   elle = un tour en cours : attendre.
   Hors des minutes :15 à :35 (canary à :23).

## 2. Fusion (merge-approval de Jarvis)

1. `gh pr merge <n> --merge --match-head-commit <sha du §1>`.
2. `railway deployment list` jusqu'à SUCCESS du déploiement du commit de fusion (la liste fait foi, pas le statut
   GitHub).

## 3. Témoins (budget 0,40 USD, une question)

1. `/health` : bloc `v2` égal aux empreintes (`src_v2_sha d10e3f72768e`), `cerveau.actif = scaleway`, secours Mistral,
   `anomalie` et `sabotage` à null.
2. Une vraie question : `railway run .venv/bin/python <worktree>/docs/prod/mesures/journal_par_appel/temoin_un_tour.py
   tour --sortie <dossier>/tour.json` (depuis `~/projets/OrientIA` ; mêmes gardes que les témoins du 20/10).
3. La ligne du tour : `railway logs --json > <dossier>/logs.jsonl`, puis `temoin_un_tour.py ligne <dossier>/tour.json
   <dossier>/logs.jsonl`. VERT : une entrée `appels` par appel au cerveau, des jetons sur chaque appel abouti, un cache
   non nul chez Scaleway. Contrôle du contrôle (26/10) : ROUGE sur une vraie ligne d'avant le lot (conversation
   a7c09157 du déploiement 3afb5d76, « appels : None entrées pour 3 appels »), VERT sur la même ligne au format neuf.

## 4. Retour arrière

Revert de la fusion (`git revert -m 1 <sha>`, annoncé au peer avant : opération git sur `main` partagé), CI verte,
fusion. Aucune variable, rien d'autre : le journal revient à sa forme d'avant.

## 5. Ce qui n'est pas établi

- **Le fil consomme-t-il après une coupure en prod ?** Le fil ne s'annule pas (`asyncio.to_thread`) : mesuré hors ligne
  (test J3, le second appel part après la coupure). En prod, chaque appel au cerveau passe par `Pipeline._appel`, qui
  refuse de partir après l'échéance de 120 s et borne chaque appel au temps qui reste ; la coupure du flux est à 150 s.
  Journal du déploiement 3afb5d76 (20/10 au 26/10, 51 tours) : 0 `ORIENTIA_TIMEOUT`, 0 flux quitté avant la fin, tour
  le plus long 120,2 s. Une coupure réelle n'a donc pas encore été vue ; la ligne `fin_apres_le_flux` la mesurera.
- **Cerveau servi par Mistral seul** (`ORIENTIA_CERVEAU=mistral`) : un appel en échec n'a pas d'entrée (BACKLOG B122).
- **Les leviers `ORIENTIA_SABOTAGE_PROD`** (dont les deux de ce lot) ne sont pas montrés par `/health`, comme ceux
  d'avant ; ceux de `ORIENTIA_SABOTAGE_CERVEAU` le sont, et le canary rougit dessus.
