# Contrat d'interface `/v2/answer/stream` : backend OrientIA et front OrientAI_Platform (v1.1, 01/10/2026)

> **v1.3 (domaines, marche M2, ordre 2026-10-03-1255)** : ajout seul. Chaque formation de la trame `formations` peut
> porter un bloc `domaines` (`principaux`, `secondaires`, `double_diplome`), présent seulement quand un rangement
> principal est relu. Le champ `domaine` reste. Détail : `docs/panneau/CONTRAT-panneau.md`, section 17. Vecteur
> **V17** (flux V16 avec le bloc), rejoué octet pour octet par la route du back et lu par le client de prod inchangé.

> **v1.1 (lot B « forme », ordre 2026-10-01-1750, validé par Matteo 11080)** : ajouts seulement, décrits dans
> `docs/forme/CONTRAT-forme-lotB.md`, section 3, qui fait foi pour eux. En résumé :
> - ordre : `etape (etape | etape_fin)* -> sources -> formations? -> token -> done` ;
> - `etape` gagne `n` et `outil` (le champ `texte` ne change pas) ; `etape_fin` est nouvelle (`n`, `trouve`,
>   `erreur`, `texte`) ;
> - `formations` est nouvelle (blocs par plateforme, forme choisie par le code, chiffres sourcés, liens,
>   `tableaux_remplaces`) ;
> - `sources` : une entrée par formation, toutes ses sources dans `sources_ids`, chaque entrée nommée ;
> - `done` : `version: "v2f"` et `verification` (étapes, chiffres vérifiés, fiches, pages de procédure, `ouvrir`) ;
> - `token` ne contient jamais de marqueur `[[id]]` ;
> - vecteurs V12 à V15 ; V9 mis à jour (le v1 est retiré).
>
> Le reste de ce document est la v1.0, inchangée.

Ordre 2026-09-28-1525 (phase A). Écrit avant le code. S'applique aux deux dépôts : le backend
(`matjussu/OrientAI`, route à écrire dans `src/api/`) et le front (`matjussu/OrientAI_Platform`, relais Hono et client
SSE). Mesures d'appui : `mesures/back_railway_2026-09-28.md` (B) et `mesures/front_2026-09-28.md` (F).

Principe : **le cerveau ne change pas.** La route appelle `Pipeline.repondre` de `src/v2/` tel que mergé (empreinte
`src_v2_sha e7a56e1904ce`, B section 5). Tout ce qui suit est de la plomberie autour.

## 1. Requête

`POST /v2/answer/stream`, `Content-Type: application/json`, `Authorization: Bearer <ORIENTIA_API_KEY>` (même clé et
même contrôle que `/answer/stream`), `X-Request-Id` facultatif.

```json
{ "question": "…", "conversation_id": "3f1c…", "history": [{"role": "user", "content": "…"}], "audience": "lyceen" }
```

| Champ | Règle | Pourquoi |
|---|---|---|
| `question` | chaîne, 3 à 500 caractères, même nettoyage que le v1 (`_sanitize_question`) | bornes déjà appliquées des deux côtés (`schemas.py:66`, F section 3) |
| `conversation_id` | **obligatoire**, `^[A-Za-z0-9_-]{8,64}$` | l'état du v2 est rangé par cet identifiant (`src/v2/conversations.py`) ; un UUID v4 passe, le repli de `generateId()` aussi (à vérifier sur son code au lot 2) |
| `history` | facultatif, au plus 6 messages ; **ignoré si le serveur a déjà un état pour cet identifiant** | le serveur garde son propre historique (rapport de l'étape 5, section 6) ; l'historique client ne sert qu'à reprendre après une perte d'état (choix C4) |
| `audience` | accepté, ignoré | le v2 ne le lit pas ; le refuser casserait le front actuel |
| autres champs | ignorés (`extra="ignore"`, comme `AnswerRequest`) | tolérance du v1 |

**Qui crée l'identifiant** : le front, au premier message d'une conversation. C'est l'`id` de conversation qui existe
déjà (`generateId()`, `crypto.randomUUID`, F section 5) et qui vit déjà en `localStorage` : rien de nouveau à stocker,
il suffit de l'envoyer. Le backend n'en crée jamais : sans identifiant, 422.

**Ce que l'identifiant n'est pas** : ni une identité, ni une session d'authentification. Il n'ouvre aucune lecture
(aucune route ne rend l'état d'une conversation). Qui le connaît peut seulement ajouter des tours à cette conversation.
Il n'est jamais écrit en clair dans les journaux (seulement ses 8 premiers caractères de sha256, pour relier les tours
d'une même conversation).

## 2. Réponses HTTP avant le flux

Même forme que le v1 (`ErrorResponse {error, code, request_id}`) :

| Statut | `code` | Cas |
|---|---|---|
| 400 | `VALIDATION_ERROR` | question refusée par le nettoyage |
| 401 | `UNAUTHORIZED` | clé absente ou fausse |
| 409 | `CONVERSATION_OCCUPEE` | un tour de cette conversation est déjà en cours (verrou par identifiant) |
| 422 | (corps FastAPI par défaut, comme `/answer` ; le relais du front le convertit en `VALIDATION_ERROR`) | corps invalide, `conversation_id` absent ou mal formé |
| 429 | `RATE_LIMITED` | limite par IP, la même que le v1 |
| 503 | `V2_INDISPONIBLE` | le v2 n'a pas démarré (base absente ou empreinte fausse, CONTRAT-prod section 3), le v1 continue de répondre |

Le 409 est nouveau : l'état d'une conversation n'est pas fait pour deux tours simultanés (`EtatConversation` est
modifié pendant le tour). Le front bloque la saisie pendant une réponse ; le 409 couvre deux onglets, et l'élève qui arrête puis
renvoie : le verrou tient jusqu'à la fin du fil du tour abandonné. Le site n'en montre rien : il attend et renvoie seul, une tentative
toutes les 15 s, plafond 250 s (OrientAI_Platform `src/lib/clairiere/attente-tour.ts`, B365).

## 3. Le flux SSE

`200`, `Content-Type: text/event-stream`, `Cache-Control: no-cache, no-transform`, `X-Accel-Buffering: no`. Trames
`data: <JSON>\n\n`, type dans le JSON, sans champ `event:` ; commentaire `: keepalive\n\n` toutes les 15 s (même
cadrage que `/answer/stream`, `server.py:593-605`).

### Ordre garanti

```
etape*  ->  sources  ->  token  ->  done
etape*  ->  error
```

| Type | Champs | Émis quand |
|---|---|---|
| `etape` | `texte: string` (phrase d'étape du v2, ex. « Je cherche les formations… ») | à chaque appel d'outil (`on_etape`, `pipeline.py:282`) ; 0 à 7 fois |
| `sources` | `sources: Source[]`, chaque source `{source, id, nom?, etablissement?, ville?, provenance?}` ; `source` = identifiant de la donnée officielle, `id` = identifiant de la fiche ; les sources de procédure portent `provenance` (URL officielle) | une fois, juste avant `token` ; liste vide permise |
| `token` | `content: string`, **jamais vide** | **une seule fois**, la réponse entière déjà vérifiée |
| `done` | `latency_ms`, `conversation_id`, `version: "v2e5"`, `secours: "aucun"\|"brouillon"\|"fiches"\|"vide"`, `court_circuit: bool` | fin normale |
| `done.aide` (v2j, `type` depuis la v2k) | `null`, ou `{"niveau": "leger"\|"fort", "type": "complet"\|"doux", "position": "fin"\|"tete", "texte": "..."}` | lot v2 (Matteo 12275, 12305) : un message de mal-être est répondu, et le code ajoute un encart d'aide. v2k (Matteo 12358) : `complet` = numéros d'écoute (fort, ou léger porté par un motif) ; `doux` = une phrase sans numéro, toujours à la fin (léger vu par le seul modèle de filtre). Il est DÉJÀ dans le texte du `token` (en tête si fort, à la fin si léger) ; le champ permet au front de l'afficher autrement (séance du 14/10) sans jamais le retirer. Une détresse vitale reste un court-circuit (`court_circuit: true`), sans ce champ rempli. |
| `error` | `error`, `code`, `request_id` | fin anormale, voir section 4 |

Pourquoi un seul `token` : le v2 n'émet sa réponse qu'une fois vérifiée (contrat du cerveau, étage 4). Découper en faux
jetons n'apporterait rien au contenu ; l'effet machine à écrire, si on le garde, est l'affaire du front.

Pourquoi `sources` juste avant `token` : dans le front actuel, `sources` ouvre une bulle vide avec curseur (F section 4).
Émis tôt, il laisserait l'élève devant une bulle vide jusqu'à 2 minutes. Émis juste avant `token`, le front actuel
affiche la réponse **sans aucune modification** : il ignore `etape` (type inconnu, F section 3) et reçoit sa séquence
habituelle. C'est ce qui rend la bascule réversible sans changer le client (C2).

Pas d'événement `faithfulness` ni `structured` : le v2 n'a pas de score d'honnêteté ni de réponse structurée. Leur
absence est déjà gérée par le front (champs facultatifs) : à vérifier par les vecteurs V1 et V2.

Le texte de `token` est la réponse du v2 telle quelle, en Markdown, avec ses sources de procédure rendues en fin de
texte (`vf.rendre_citations`, étape 6). La route ne réécrit rien.

## 4. Erreurs, secours, délais

| Situation | Ce que voit le front | Mesure ou raison |
|---|---|---|
| Le modèle dépasse l'échéance (120 s par défaut, `ORIENTIA_ECHEANCE_S`) | **pas une erreur** : la réponse de secours arrive en `token`, `done.secours` ≠ `aucun` | lot C : échéance puis secours écrit par le code (`pipeline.py:316-321`) ; maximum mesuré 121,01 s (B section 6) |
| Question hors sujet ou urgence | réponse écrite d'avance en `token`, `done.court_circuit: true` | filtre du v1 inchangé (`pipeline.py:305-310`) |
| Panne du modèle (`PanneModele`) | `error`, `code: "MODELE_EN_PANNE"` | l'état de la conversation n'a pas reçu ce tour dans son historique ; le message de l'élève, lui, est déjà compté (`pipeline.py:303`) : dit ici, non corrigé (le cerveau ne change pas) |
| Réponse vide malgré tout | `error`, `code: "REPONSE_VIDE"`, jamais un `done` sans `token` | protège le défaut mesuré du front (F section 4) |
| Budget total de la route dépassé | `error`, `code: "ORIENTIA_TIMEOUT"` | échéance + 30 s (`src/api/limite_tour.py`), 150 s par défaut ; `ORIENTIA_V2_STREAM_TIMEOUT_S` respecté seulement au-dessus de l'échéance |
| Exception imprévue | `error`, `code: "INTERNAL"`, message tronqué à 200 caractères, sans trace | comme `/answer/stream` |

**Chaîne des délais**, chaque étage au-dessus du précédent (réglée le 02/11, décision de Matteo 14054 et 14056,
`docs/verificateur/CONCEPTION-limite-tour.md`) :

```
échéance v2 210 s  <  route 240 s  <  client du site 270 s  <  fonction Vercel du relais 300 s
```

- L'échéance se règle par `ORIENTIA_ECHEANCE_S`, lue au démarrage (`src/api/limite_tour.py`) : **120 s sans la variable**, route
  150 s. La route suit l'échéance + 30 s. Avant le 02/11 : 120 < 150 < 180 < 200.
- Côté site, le client prend `timeoutMs: 270_000` (`use-tour.ts`) et, à l'expiration, **affiche une erreur** au lieu de traiter
  l'arrêt comme un Stop (défaut mesuré, F section 3).
- La durée de la fonction Vercel est **mesurée le 02/11** sur une prévisualisation avec `maxDuration=300`, depuis un navigateur :
  280 s tenues (`done` reçu), 320 s coupée sans `done`. La limite exacte, entre les deux, n'est pas fixée. Railway en direct : 280 s
  tenues.
- Un abandon côté navigateur **ne coupe pas** le tour côté serveur : le relais ne propage pas l'annulation (F
  section 2) et `repondre` est synchrone dans un fil. Le tour va au bout, son coût est payé, l'état est mis à jour. Le
  front, lui, n'enregistre pas la réponse abandonnée : au tour suivant, le serveur connaît un échange que l'élève n'a
  pas vu. Accepté pour cette mise en ligne, dit ici.

## 5. Mémoire et perte d'état

- L'état vit en mémoire du processus, 2 h d'inactivité (`ORIENTIA_V2_TTL_S`), 5 000 conversations au plus, rien sur
  disque (`src/v2/conversations.py`). Condition : **une seule instance et un seul worker** (mesuré : `numReplicas: 1`,
  `--workers 1`, B section 1). Passer à 2 instances casse la mémoire sans erreur visible : interdit tant que cette
  mémoire est en processus (règle écrite dans CONTRAT-prod, section 3).
- Un redéploiement ou un redémarrage efface toutes les conversations en cours. Au tour suivant, l'état est neuf :
  choix C4 (reprendre l'historique client ou repartir à zéro).
- `ORIENTIA_SABOTAGE_V2` ne doit jamais être posée en prod ; la route refuse de démarrer le v2 si elle l'est
  (`V2_INDISPONIBLE`), pour qu'un levier de test oublié ne dégrade pas la prod en silence.

## 6. Journaux

Une ligne JSON par tour, sans la question ni la réponse : `request_id`, empreinte courte de l'identifiant de
conversation, `latence_s` (filtre, cerveau, total), nombre d'outils, `secours`, `court_circuit`, `garantie_adosses`,
`garantie_citations`, jetons et coût estimé par modèle (le relevé existe dans le lanceur, `ClientCompte`). Ces lignes
sont la matière de la règle de la section 7 de CONTRAT-prod et de la fumée.

## 7. Vecteurs de test

`vecteurs_sse_v2.json` (même dossier) : séquences de trames exactes, chacune avec ce que le back doit émettre et ce
que le front doit afficher et enregistrer. **Validés des deux côtés** au lot 2 :

- back : un test pytest par vecteur, pipeline v2 remplacé par une doublure qui rejoue la situation (pas d'appel
  payant), trames comparées octet pour octet au vecteur ;
- front : un test Vitest par vecteur sur le client SSE et le reducer de `home-chat`, flux simulé à partir du même
  fichier (copié dans le front avec son sha256 ; un test du front échoue si la copie diverge) ;
- falsification (règle 9) : pour chaque garantie, un levier qui la casse et le test qui doit rougir (un `done` sans
  `token` doit rougir côté back ; un message vide enregistré doit rougir côté front ; un `etape` qui fait planter le
  vieux client doit rougir).

Le vecteur V1 est aussi joué contre le **front de production actuel** (client inchangé) : c'est la preuve que la bascule
peut se faire, et se défaire, sans toucher au client.
