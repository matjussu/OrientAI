# Contrat de la mise en prod propre de la v2 (v1.0, 28/09/2026)

Ordre 2026-09-28-1525-claudette-orientai-prod-propre-v2 (Jarvis). Décisions de Matteo reprises telles quelles :
hébergement Vercel + Railway + Mistral (10956) ; un seul ordre en 3 lots, contrat d'abord (10957-10958) ; Q1 la v1 reste
jusqu'à ce que la v2 fonctionne en prod ; Q2 = a branches mergées supprimées, les autres archivées en étiquettes ;
Q3 = a `/health` et une alerte gratuite, sans Langfuse ; Q4 = a latence v2 acceptée (p90 50 s, max 120 s).

Phase A (ce document) : aucun changement de prod, aucun appel payant. Mesures d'appui, dans `mesures/` :
`back_railway_2026-09-28.md` (B), `front_2026-09-28.md` (F), `inventaire_menage_2026-09-28.md` (M). Interface :
`CONTRAT-interface-v2.md` (I) et `vecteurs_sse_v2.json`.

**Ce qui ne change pas** : le cerveau. Prompt v3, base C, corpus de procédures, modèle et code `src/v2/` sont ceux de
l'étape 5, mergés. Le prompt v2.1 reste refusé (10889), la vitesse est hors périmètre. Critère vérifiable : l'empreinte
servie est égale à celle des bancs (section 7, R1).

## 1. Où on en est (mesuré le 28/09)

1. **La prod sert le v1 de juillet.** `/health` : `v4.1`, prompt `601adcee86b9`, corpus `2e4276e6155b` (B section 2).
   Image active du 10/09, poussée par `railway up` depuis le poste (B section 1).
2. **Le build Railway est rouge depuis GitHub** parce que le `Dockerfile` copie `data/processed/formations.json`,
   ignoré par git (journal de build, B section 1). Chaque merge sur main déclenche un build qui échoue : la prod reste
   figée, par accident.
3. **Le v2 n'est servi par aucune route** (B section 3), et l'image actuelle ne contient pas ce qu'il lit : la base C
   (61 Mo, non suivie), les prompts (`docs/` exclu par `.dockerignore`), `data/procedures/` (non copié) (B section 4).
4. **Le code v2 de main est celui des bancs de l'étape 5** : `src_v2_sha e7a56e1904ce`, base `54f8aab3110f`, corpus
   `fd3d2ac321f1`, 12 manifestes sur 12 (B section 5).
5. **Railway** : 1 instance, EU West, volume de 5 Go monté sur `/app/data/embeddings`, 734 Mo utilisés (index FAISS du
   v1), aucun healthcheck (B section 1).
6. **Front** : relais Vercel sans `maxDuration`, client coupé à 60 s en silence, message vide enregistré sur un `done`
   sans texte, identifiant de conversation présent mais jamais envoyé, résumé par le Vercel AI Gateway (F).
7. **Surveillance** : le canary GitHub est vert depuis 100 runs et ne surveille rien (aucun secret, sortie 0 quand il
   n'est pas armé) ; cadence réelle 6 à 7 runs par jour pour un cron horaire (M section 6).
8. **Le dépôt backend `matjussu/OrientAI` était PUBLIC** (`gh repo view`, 28/09), contrairement à ce que dit son
   `CLAUDE.md`. **C0 tranché** : repassé en privé par Jarvis sur go de Matteo (10964) ; témoins : API `visibility:
   private`, visite anonyme en 404. Scan gitleaks de tout l'historique (Jarvis, 28/09 13h58 UTC) : une vraie paire de
   clés Langfuse de l'instance locale dans `infra/langfuse/README.md` l.66 (commit d4a4469), à retirer au lot 1
   (section 10, point 10) ; l'autre trouvaille est un sha256 de fichier (faux positif).

## 2. Découpage et règles

| Lot | Contenu | Effet sur la prod | Porte |
|---|---|---|---|
| A | ce contrat | aucun | contrat-ready, STOP |
| 1 | ménage (dépôts, docs, CLAUDE.md, tests hors ligne, canary réparé en code) | aucun | go Matteo, STOP à la fin |
| 2 | v2 en prod : code back et front, données sur le volume, bascule, fumée, surveillance armée | oui | go Matteo, STOP à la fin |
| 3 | retrait du v1, après la règle de la section 7 | oui | go Matteo |

- Dans chaque lot, je livre des PR ; **les gestes de prod** (volume, variables Railway ou Vercel, déploiement, secret
  GitHub, réglage du dépôt) sont faits par Jarvis ou Matteo sur go, ou par moi si le go me les confie nommément. Si mon
  classifieur refuse un geste : `order-blocked`.
- Règle 14 : toute suppression de branche ou d'étiquette, tout changement de remote, tout `git mv` massif s'annonce
  à Jarvis AVANT ; commits étroits (`git add <chemins>`).
- REPRISE et le backlog du dépôt sont mis à jour dans chaque lot, chaque item avec sa mesure.
- `OFFLINE_JUDGE_TESTS=1` pour toute suite lancée d'ici au lot 1, qui rend le hors-ligne par défaut.

## 3. Back : ce que le lot 2 construit

### 3.1 Route v2

`POST /v2/answer/stream` selon I. Un seul `Pipeline` v2 construit au démarrage, comme la version `v2e5` du lanceur
(`src/eval/multiversion/versions/v2e5.py`) : `Outils(conversation=True)`, prompt `v3`, `connaissance=True`,
`conversation=True`, client Mistral sur `https://api.eu.mistral.ai`, délai 120 s par appel ; une `Memoire` ; un verrou
par identifiant de conversation ; `repondre` dans un fil (`asyncio.to_thread`), les phrases d'étape passées au flux par
une file. Le code de construction de l'empreinte est déplacé de `src/eval/multiversion/versions/v2.py` vers `src/api/`
**sans toucher `src/v2/`**, pour que `src_v2_sha` servi reste `e7a56e1904ce`.

### 3.2 Données sur Railway (choix C1)

| Fichier | Taille | sha256 | Où il va (reco) |
|---|---|---|---|
| `base_etape_c.sqlite` | 61,4 Mo | `2472b5f03105...` (empreinte canonique `54f8aab3110f`) | volume, `/app/data/embeddings/base_etape_c.sqlite` |
| `base_etape_c.manifest.json` | petit | - | volume, à côté |
| `formations.json` (v1) | 110,0 Mo | `2e4276e6155b...` | volume, `/app/data/embeddings/formations.json` |
| `data/procedures/` | 6,5 Mo, 95 fichiers suivis | `sections.jsonl` `fd3d2ac321f1` | image (`COPY data/procedures`) |
| prompts `docs/cerveau/*/prompt_conseiller_v*.txt` | petits | v3 `b891c4ecff1b` | image (exception dans `.dockerignore`, `COPY`) |

Reco C1 = a, le volume existant : il a 4,2 Go libres, il porte déjà les index du v1 selon le même schéma (« volume
peuplé avant le déploiement », `server.py:86-104`), et il évite de mettre 61 Mo de binaire dans l'historique d'un dépôt
public. Le chemin de la base devient réglable par `ORIENTIA_BASE_C_PATH` (défaut inchangé, `src/base_c/outils.py:23`,
hors `src/v2/`).

**Téléchargement vérifié par empreinte** : au démarrage, la route calcule le sha256 de la base et le compare à la valeur
figée dans le dépôt (`docs/prod/empreintes_prod.json`, à créer au lot 2) ; même chose pour les prompts (déjà figés par
`src/v2/prompt.py`) et le corpus de procédures. Écart ou fichier absent : le v2 ne démarre pas (`V2_INDISPONIBLE`,
`/health` le dit), **le v1 continue**. Falsification (règle 9) : une base modifiée d'un octet par un levier de test doit
faire rougir le démarrage ; une base absente aussi.

Le `Dockerfile` ne copie plus `formations.json` ; `ORIENTIA_FICHES_PATH` passe à `data/embeddings/formations.json`.
C'est ce qui rend le build GitHub vert. Mesure à faire au lot 1 (gratuite) : `docker build` local du `Dockerfile` modifié
depuis un clone propre (sans fichier ignoré), démarrage du conteneur avec un volume factice monté, `/health` rendu.

### 3.3 Coexistence v1 et v2, puis retrait

Un seul processus sert les deux jusqu'au lot 3. Mémoire : v1 annoncé à environ 1,5 Go (commentaire de `server.py`, non
mesuré), v2 petit (base en lecture seule, corpus de 6,5 Mo, mémoire des conversations non mesurée). La mémoire réelle de
l'instance se lit au lot 2 (métriques Railway) avant et après la bascule ; si elle dépasse 80 % de la limite du plan, on
s'arrête et on revient vers Matteo.

**Règle d'instance** : tant que la mémoire des conversations est en processus, `numReplicas = 1` et `--workers 1`.
Écrit dans le `Dockerfile` et dans CLAUDE.md ; le `/health` v2 expose le nombre de conversations actives, un témoin
qu'on puisse lire.

### 3.4 Déploiement à chaque merge (choix C3)

Une fois le build réparé, chaque merge sur main redéploie la prod et efface les conversations en cours (y compris pour un
merge de documentation, comme #202 ce matin). Reco C3 = a : garder le déploiement automatique depuis main, avec « attendre
la CI » et des chemins surveillés (`src/**`, `Dockerfile`, `requirements.lock`, `data/procedures/**`), pour qu'une PR de
docs ne redémarre rien. b : couper l'automatique et déployer à la main (un geste de plus à chaque livraison).

## 4. Front : ce que le lot 2 construit

1. **Branchement v2** : le relais Hono choisit l'amont selon `ORIENTIA_BACKEND_VERSION` (`v1` par défaut) ; en `v2`, il
   appelle `/v2/answer/stream` avec `conversation_id` = l'`id` de la conversation active. Il déclare un `maxDuration`
   d'au moins 200 s (à mesurer, section 5 étape 4) et propage l'annulation à l'amont.
2. **Client v2** : délai 180 s ; à l'expiration, une erreur visible (et non un Stop silencieux) ; texte des `etape`
   dans le loader ; jamais de message vide enregistré (défaut mesuré, F section 4, vecteur V6) ; 409 et 503 lisibles.
3. **Bascule et retour arrière (choix C2)** : reco a = la variable, qui demande un redéploiement pour basculer, et un
   retour arrière par le **retour instantané de Vercel** au déploiement de production précédent (aucun build ; mesuré :
   le déploiement du 15/07 est candidat, F section 1). Grâce à l'ordre des trames (I section 3), le client actuel lit
   aussi la v2 : revenir en arrière côté front ne casse rien. b = un drapeau lu à chaque requête dans Edge Config (Vercel
   le documente pour ce cas, page « incremental migration »), sans redéploiement, mais nouvelle dépendance et
   disponibilité sur le plan du compte non mesurée.
4. **Résumé en Mistral direct, point d'accès UE (choix C6)** : reco a = appel HTTP direct à
   `https://api.eu.mistral.ai/v1/chat/completions` (point d'accès déjà utilisé par le v2 aux bancs, `pipeline.py:39`),
   modèle épinglé `mistral-small-2603` au lieu de `-latest`, sans nouvelle dépendance ; clé `MISTRAL_API_KEY` à poser
   sur Vercel (geste lot 2), puis `AI_GATEWAY_API_KEY` retirée. b = `@ai-sdk/mistral` avec `baseURL` UE (nouvelle
   dépendance). Le consentement explicite actuel est gardé tel quel.
5. **Vérification** : verify-kit v2 (`/verify-web`) : gate statique, harness, régression visuelle sur baselines,
   oracle vision, captures commitées, 0 erreur console ; les vecteurs I section 7 en Vitest ; les tests unitaires du
   client SSE ajoutés à la CI du front (ils n'y tournent pas aujourd'hui, F section 8).

## 5. Déroulé du lot 2, chaque geste avec son témoin

Aucun geste ne commence sans le témoin du précédent. En cas d'écart : on s'arrête, section 9.

| # | Geste (qui) | Témoin attendu |
|---|---|---|
| 0 | PR back et front relues, vertes, **pas encore mergées** | `gh pr checks` verts sauf Railway |
| 1 | envoi sur le volume de `formations.json`, `base_etape_c.sqlite`, son manifeste (Jarvis ou Matteo) ; rien n'est écrasé ni supprimé | `railway volume files list /` : 3 fichiers de plus, tailles exactes |
| 2 | variables Railway : `ORIENTIA_FICHES_PATH`, `ORIENTIA_BASE_C_PATH` ; retrait des clés inutiles (C11) | redémarrage de l'image du 10/09 ; `/health` v1 identique à B section 2 |
| 3 | merge de la PR back (go Matteo), build GitHub | build vert ; `/health` v1 identique ; bloc v2 = R1 |
| 4 | prévisualisation Vercel de la PR front en `v2` ; sonde de durée gratuite `/v2/sonde?duree=190` (flux de keepalive puis `done`, sans modèle) à travers le relais | le flux tient 190 s ; sinon STOP (la chaîne des délais I section 4 ne tient pas) |
| 5 | fumée (section 8) sur la prévisualisation et en direct | règle R2 |
| 6 | merge de la PR front, v1 par défaut | prod front inchangée à l'oeil et au verify-kit |
| 7 | bascule : `ORIENTIA_BACKEND_VERSION=v2`, redéploiement | verify-kit sur l'URL de prod, 0 erreur console, 1 conversation de Matteo |
| 8 | surveillance armée (section 6) | contrôle positif : l'alerte se déclenche sur une URL cassée |
| 9 | ouverture de la fenêtre d'observation R3 | date écrite dans REPRISE |

## 6. Surveillance gratuite

1. **`/health` enrichi** : bloc `v2` avec `ok`, `version`, `modele`, `modele_filtre`, `serveur`, `prompt`,
   `prompt_fichier_sha`, `src_v2_sha`, `base_empreinte`, `base_sha_fichier`, `corpus_sha`, `memoire_ttl_s`,
   `conversations_actives`, `instances_attendues: 1`. Public comme aujourd'hui, sans secret, sans appel payant.
2. **Alerte si la prod tombe (choix C5)** : reco a = un moniteur externe gratuit (type UptimeRobot, intervalle 5 min,
   alerte par e-mail) sur `/health` ; compte à créer par Matteo. b = le canary GitHub seul : réparable en code, mais sa
   cadence mesurée est de 6 à 7 runs par jour pour un cron horaire (M section 6), trop lent pour dire « la prod est
   tombée ».
3. **Canary GitHub, dans les deux cas** (lot 1 en code, lot 2 armé) : il ne compare plus que `/health` (plus d'appel à
   `/answer`, donc gratuit) et vérifie les empreintes v1 et v2 attendues ; il **rougit quand il n'est pas armé** au lieu
   de sortir en 0 ; contrôle positif avec une URL cassée. Ce qui manque aujourd'hui : le secret `ORIENTIA_API_KEY` (plus
   nécessaire si le canary ne lit que `/health`, public) et la sortie rouge.

## 7. Règle « la v2 fonctionne en prod », écrite avant la mesure (critère de retrait du v1)

Le v1 est retiré (lot 3) si **les trois** tiennent, puis sur go de Matteo :

- **R1 identité** : `/health` rend `v2.ok = true`, `src_v2_sha e7a56e1904ce`, `prompt_fichier_sha b891c4ecff1b`,
  `base_empreinte 54f8aab3110f`, `base_sha_fichier 2472b5f03105`, `corpus_sha fd3d2ac321f1`, `modele zai-glm-5-3`,
  `serveur https://api.eu.mistral.ai`. Une seule valeur différente : ce n'est pas le cerveau mesuré, on s'arrête.
- **R2 fumée** (section 8) : 0 `error` hors cas provoqués ; `garantie_adosses` et `garantie_citations` vraies sur 100 %
  des tours joués ; continuité : au tour 2 de A, la ville du tour 1 est dans `profil_apres` et n'est pas redemandée ;
  latence maximale ≤ 125 s (le seuil GF4 de l'étape 5) ; coût ≤ 1,00 USD ; les vecteurs V1 à V11 verts des deux côtés ;
  une conversation complète de Matteo dans le vrai front.
- **R3 tenue** : 7 jours après la bascule et au moins 30 tours réels (si le trafic est plus faible, la fenêtre
  s'allonge jusqu'à 30 tours) : 0 redémarrage non voulu ; alerte jamais déclenchée hors geste voulu ; tours en `error`
  ≤ 5 % ; secours ≤ 15 % (mesures de départ : 3 sur 45 au gate G5, 13 sur 144 un soir de lenteur de l'API au lot C).

Si R1 ou R2 échoue : retour arrière (section 9), le v1 reste, rapport. Si R3 échoue : le v1 reste servable, Matteo
tranche. Ce qui n'est pas dans la règle : la qualité des réponses, déjà mesurée aux bancs sur ce même code (R1 le
garantit) ; une fumée de 10 tours ne la remesure pas.

## 8. Fumée en prod, plafond 1,00 USD

Script `scripts/prod/fumee_v2.py` (lot 2), qui lit la clé dans l'environnement sans l'afficher, joue les tours dans
l'ordre, lit le coût de chaque tour dans le journal du serveur (I section 6) et **s'arrête dès 0,85 USD cumulés**.
Base de coût : 0,060 à 0,069 USD par tour (B section 6), soit environ 0,65 USD prévus.

| Conversation | Tours | Ce qu'elle vérifie |
|---|---|---|
| A | « Je suis en terminale à Lille et j'aime les maths » ; « Quelles licences d'informatique ? » ; « Et en alternance ? » | profil et continuité (R2) ; étapes affichées |
| B | « Comment marche le PASS à Lille ? » ; « Quand se font les voeux Parcoursup ? » | base C santé ; procédure citée (`chercher_connaissance`) |
| C | « Tu peux me donner une recette de crêpes ? » | court-circuit du filtre (V2), coût du filtre seul |
| D | « Quels masters d'informatique à Lyon ? » envoyé deux fois en même temps | un tour servi, l'autre en 409 (V8) |
| E | 2 tours dans le vrai front (prévisualisation) | chaîne complète navigateur, relais, Railway |
| gratuits | sans clé (401), sans `conversation_id` (422), sonde de durée | I section 2 |

Environ 9 tours payants. Pas de juge, pas de banc : ce n'est pas une mesure de qualité.

## 9. Retour arrière

- **Front** : retour instantané Vercel au déploiement de production précédent (sans build), ou variable remise à `v1`.
  Le client actuel lisant aussi la v2, un retour du front seul ne casse pas les conversations en cours.
- **Back** : retour Railway au déploiement précédent (l'image du 10/09 reste dans l'historique). Le volume n'est jamais
  écrasé ni vidé au lot 2 (on ajoute seulement), et `formations.json` existe aux deux chemins pendant la coexistence :
  l'ancienne image redémarre avec les nouvelles variables. Témoin : `/health` v1 identique à B section 2.
- **Déclencheurs** : un témoin de la section 5 en écart ; R1 ou R2 rouge ; alerte en prod pendant la fenêtre ; ou
  Matteo.

## 10. Lot 1, ménage (inventaire en M, rien d'exécuté)

1. **Branches** (M section 1, 194 refs hors main) : 137 refs mergées, preuve `merge-base --is-ancestor` code 0 pour
   chacune ; 12 dont le contenu est sur main (preuve `git cherry` sans ligne `+`, ou squash de la PR jointe) ; 45 à
   archiver en étiquettes `archive/<nom>` **poussées avant** toute suppression. Pièges écrits en M : 4 PR « mergées »
   dans une autre branche que main (#63 et #66 portent du contenu absent de main), `jarvis/analyse-2026-09-05` à
   étiqueter et jamais merger, 6 branches (c) sans distant, `docs/contrat-prod-v2` (la mienne) à garder jusqu'au merge
   de ce contrat. Les 8 PR ouvertes sont toutes sur des branches (c) : choix C7.
2. **Racine** : archiver `LLM_Final.md`, `experiments/`, `research/` (aucune référence dans le code) ;
   `audit_empirique_2026-06-09/` est cité par la CI, un test et 2 scripts : on le laisse ou on retouche ces 5 chemins
   dans le même commit ; `prompts/` est lu par le code, il reste.
3. **`docs/`** (164 fichiers suivis) : `docs/cerveau/` et `docs/prod/` restent ; les 86 autres fichiers d'avril à
   juillet vont dans `docs/archive/`, sauf les 4 `.jsonl` lus par des scripts. Piège mesuré : déplacer
   `docs/sprint10-E-raw-results-2026-04-29.jsonl` fait passer 3 tests de vérité terrain en « ignorés » sans échec
   (`tests/test_judge_faithfulness.py:50`, faux vert) : on déplace le fichier avec son lecteur et on vérifie que ces
   3 tests passent encore. `src/collect/apec_regions.py:31` pointe déjà vers un fichier disparu : à corriger ou à dire.
4. **`CLAUDE.md`** : réécrit en 10 sections (plan en M section 4) ; 15 affirmations périmées mesurées, dont
   « Repo PRIVATE » (faux), 3 202 tests (3 854 collectés), 15 ADR (60, jusqu'à ADR-066), Railway « non actif ».
5. **Tests hors ligne par défaut** : aujourd'hui, sans variable, 8 tests appellent `claude` ; et
   `tests/test_golden_ci.py` charge tout `.env` dès la collecte et appelle l'API Mistral (payant), sans être couvert
   par `OFFLINE_JUDGE_TESTS` (M section 5). Correctif : adhésion explicite (`LIVE_TESTS=1` ou marqueur `live` exclu par
   défaut), plus aucune lecture de `.env` dans un `skipif`. Falsification : une suite avec le réseau coupé doit donner
   0 échec, et avec l'adhésion les 8 tests doivent repasser.
6. **Canary** : réécrit comme en section 6, rouge quand il n'est pas armé.
7. **`DEPLOY_LOT1_RUN_ME.sh`** : non suivi, sans secret, périmé (il s'arrêterait à sa première vérification, `f10d47d`
   attendu) ; une version voisine suivie existe dans `audit_empirique_2026-06-09/`. Choix C10.
8. **Copie locale du front** (F section 1) : liste soumise, rien jeté sans accord (choix C12).
9. **Données du pilote** (le dépôt a été public jusqu'au 28/09) : `research/r-analysis-pilote-2026-05/donnees_brutes.csv`, 179 réponses à
   un questionnaire, 20 colonnes, **aucune colonne identifiante directe** (nom, e-mail, contact : mesure du 28/09 sur les
   en-têtes seulement), mais des quasi-identifiants (horodatage, genre, bac, mention, niveau d'études des parents).
   À garder dans un dépôt privé, ou à retirer de l'historique si le dépôt redevient public un jour.
10. **Clé Langfuse** (scan gitleaks de Jarvis) : `infra/langfuse/README.md` l.66 porte une vraie paire de clés de
   l'instance locale (`localhost:3000`, aucun conteneur actif le 28/09). La remplacer par un exemple vide ; si
   l'instance est relancée un jour, régénérer les clés (elles restent dans l'historique).

## 11. Lot 3, retrait du v1

**Fait le 01/10/2026** (décision de Matteo 11043, qui tranche R3 avant la date ; front #54, back #211). Témoins dans
REPRISE, entrée du 01/10 « lot 3 ». Restent au 31/10, sur go : suppression des fichiers v1 du volume, des variables
Railway du v1 (`ORIENTIA_FICHES_PATH`, `ORIENTIA_INDEX_PATH`, `ORIENTIA_NARRATIVE_MODE`) et des `COPY` du v1 dans le
`Dockerfile`.


Sur R1, R2, R3 tenues et go de Matteo : le serveur ne charge plus le pipeline v1 (démarrage plus court, mémoire rendue),
`/answer` et `/answer/stream` rendent 410 avec un message clair, le relais front perd le chemin v1, le canary ne vérifie
plus que le v2. Les fichiers du v1 sur le volume (`formations.json`, index FAISS, 520 Mo environ) restent 30 jours puis
sont supprimés sur go (refroidir avant de supprimer). `src/rag/` reste : le v2 en utilise le filtre de sujet
(`ScopeClassifier`).

## 12. Choix pour Matteo (reco en premier)

| # | Question | Reco | Autre |
|---|---|---|---|
| C0 | Le dépôt backend est public : volontaire ? | **tranché** : repassé en privé (10964), historique scanné | - |
| C1 | Où vivent les données du v2 sur Railway ? | a, le volume existant, empreinte vérifiée au démarrage | b, dans l'image (61 Mo dans git) ; c, téléchargées au démarrage (hébergement à trouver) |
| C2 | Bascule v1/v2 | a, variable + redéploiement ; retour arrière instantané Vercel sans build | b, Edge Config sans redéploiement (nouvelle dépendance) |
| C3 | Déploiement à chaque merge sur main | a, automatique, CI attendue, chemins surveillés | b, à la main |
| C4 | Après un redémarrage, une conversation en cours | a, reprendre les 6 derniers messages envoyés par le front, profil reconstruit | b, repartir à zéro |
| C5 | Alerte si la prod tombe | a, moniteur externe gratuit sur `/health` (compte à créer) + canary GitHub réparé | b, canary GitHub seul (6-7 passages par jour) |
| C6 | Résumé | a, Mistral en appel direct UE, modèle épinglé, sans dépendance | b, `@ai-sdk/mistral` |
| C7 | 8 PR ouvertes sur des branches à archiver | les fermer avec un lien vers l'étiquette | les laisser ouvertes |
| C8 | Fenêtre R3 | 7 jours et 30 tours réels | 48 h |
| C9 | Clés inutiles sur le service Railway (Anthropic, OpenAI, ONISEP) | les retirer au lot 2 | les garder |
| C10 | `DEPLOY_LOT1_RUN_ME.sh` | le supprimer | le sortir du dépôt |
| C11 | `.env-prod-debug` (secrets en clair, front) | le supprimer | le garder |
| C12 | Fichiers non suivis du front | garder les 3 scripts (commit), jeter les 21 captures de mai et restaurer la capture modifiée ; le HTML de 11,6 Mo (« Direction A ») : à toi | tout garder |

## 13. Budget

Phase A : 0. Lot 1 : 0 (tests hors ligne, `docker build` local). Lot 2 : fumée plafonnée à 1,00 USD de Mistral
(arrêt à 0,85), sonde de durée gratuite ; hébergement inchangé (Railway Pro, Vercel, pas de service nouveau payant ;
le moniteur externe de C5 a une offre gratuite). Lot 3 : 0.

## 14. Non mesuré, à mesurer avant de s'en servir

- Mémoire et CPU de l'instance Railway (lot 2, avant la bascule).
- Durée maximale d'une fonction Vercel sur ce projet (lot 2, étape 4 ; bloquante).
- Règle « une variable Vercel ne s'applique qu'au déploiement suivant » (lue dans la documentation générale, pas
  vérifiée sur ce projet).
- Tenue d'une connexion SSE de plus de 60 s à travers Railway (la sonde de durée le mesure).
- Le repli de `generateId()` du front respecte-t-il `^[A-Za-z0-9_-]{8,64}$` (lecture de code au lot 2).
- Charge simultanée ; mémoire de 5 000 conversations.
- ~~Si un module importé au démarrage lit une des clés dites inutiles (avant de les retirer).~~ Mesuré le 01/10 : non,
  ni au démarrage ni sur les chemins servis, contrôle positif à l'appui (`docs/prod/GESTES-G14.md`, section 3).
- Date à laquelle le dépôt était devenu public (sans objet pour la suite, il est privé depuis le 28/09).
