# Contrat commun, comptes et abonnements de Clairière (v1, 05/11/2026)

Écrit par Claudette 1, à relire par Claudette 2 et Jarvis. Il fixe ce que le site et le moteur, et ce que les deux Claudette, se
promettent. Code lu : site `origin/main` 3c78744, moteur `origin/main` fd17205a, le 05/11. Ce qui n'a pas de mesure est marqué
« supposé ». Vecteurs : `CONTRACT-vecteurs.json`, généré par `gen_vecteurs_contrat.py`, copié à l'octet dans les deux dépôts sous
`docs/comptes/`, rejoué par leurs tests. **Un écart entre ce texte et les vecteurs est un défaut du texte.**

Ce qui bouge par rapport à l'étude v2 est listé en section 10.

## 1. Qui parle à qui

```
Navigateur --(cookie de session ou de visiteur)--> Site --(Bearer + billet signé)--> Moteur
Navigateur <---------- flux SSE relayé ----------- Site <--------- flux SSE ---------- Moteur
                                                   Site <--(avis signé, fin de tour)-- Moteur
```

- Le site est le seul à parler à la base. Le moteur n'y touche jamais.
- Le site décide qui a droit à quoi. Le moteur tient le budget, le verrou et l'arrêt après le filtre. Le navigateur ne décide de rien.
- **`src/v2` ne change pas** : aucune ligne, donc `src_v2_sha` reste `e9f4e54923d4` et la v2v reste le cerveau mesuré. L'arrêt après le
  filtre se pose depuis `src/api`, autour du classifieur (section 3.3).

## 2. Le billet (site vers moteur)

En-tête sur `POST /v2/answer/stream` et `POST /v2/court` : `X-Clairiere-Billet: v1.<corps>.<sig>`.

- `corps` = base64url sans remplissage du JSON, en UTF-8.
- `sig` = base64url sans remplissage de HMAC-SHA256(secret, `v1.<corps>`). **La signature porte sur les octets du corps** : aucune
  canonicalisation à la vérification.
- Secret : `CLAIRIERE_BILLET_SECRET` des deux côtés, jamais envoyé au navigateur. Rotation : `CLAIRIERE_BILLET_SECRET_PRECEDENT`, accepté
  à la vérification par le moteur, jamais utilisé pour signer.

| Champ | Type | Règle |
|---|---|---|
| `v` | 1 | sinon refus `forme` |
| `tour_id` | `^[A-Za-z0-9_-]{8,64}$` | section 2.2. Sert une seule fois |
| `sujet` | `^[A-Za-z0-9_-]{8,64}$` | opaque, section 2.1. Verrou et limite de débit |
| `cid` | `^[A-Za-z0-9_-]{8,64}$` | égal au `conversation_id` du corps, sinon refus `conversation` |
| `classe` | `sans_compte`, `gratuit`, `premium`, `temoin` | ordre de pause du budget |
| `mode` | `complet`, `quota`, `pause` | section 3.3 |
| `motif_pause` | `quarante`, `blocage`, `indisponible`, absent | facultatif, recopié dans la trame `mur` si `mode` vaut `pause`. Absent : `budget` |
| `sans_cerveau` | `true`, absent | facultatif, section 3.3 : en mode `quota`, un mal-être reçoit l'aide seule. Sans effet dans les autres modes. Pas de vecteur : `tests/api/test_revue_froid.py` |
| `iat`, `exp` | secondes Unix | `exp` passé : `expire`. `iat` à plus de 30 s dans le futur : `horloge`. `exp - iat` > 300 : `duree` |

Champ inconnu : ignoré. Vecteurs : B1 à B6 (valides), R1 à R12 (refus, avec le motif attendu).

### 2.1 Sujet

`sujet` = les 32 premiers caractères du base64url de HMAC-SHA256(`CLAIRIERE_SUJET_SECRET`, entrée), avec `compte:<id du compte>` ou
`visiteur:<id du cookie de visiteur>`. Le moteur ne peut pas retrouver le compte. Vecteurs : `sujets`.

**Avant les comptes (L1 seul en prod) :** entrée `ip:<x-vercel-forwarded-for>:<jour Paris AAAA-MM-JJ>`, classe `gratuit`, mode `complet`. Un appel sans billet, toléré en `verifie`, vaut classe `gratuit`.

### 2.2 Tour

Le navigateur tire un `tour_cle` (UUID) **par question**, et le renvoie à l'identique à chaque tentative de `fluxAvecReprise`.
`tour_id` = les 32 premiers caractères du base64url de HMAC-SHA256(`CLAIRIERE_SUJET_SECRET`, `tour:<sujet>:<tour_cle>`).

- C'est aussi le `x-request-id` envoyé au moteur, donc le `done.tour_id` déjà lu par les signalements (contrat C3). Une seule identité par tour.
- Le navigateur le connaît sans que le relais ait à le lui dire : il a `tour_cle`, le titre le passe tel quel (section 5).
- `tour_cle` absent (onglet ouvert avant le déploiement) : le relais en tire une, le tour part quand même. Sa reprise après 409 sera un autre tour : la réservation est rendue à chaque 409, donc rien n'est consommé deux fois.

### 2.3 Refus par le moteur

| Statut | Code | Cas |
|---|---|---|
| 401 | `BILLET_INVALIDE` | absent en mode `exige`, ou tout refus de la section 2. Le motif va au journal, jamais dans la réponse |
| 409 | `BILLET_DEJA_UTILISE` | ce `tour_id` a déjà lancé un tour |
| 409 | `COMPTE_OCCUPE` | ce `sujet` a déjà un tour en cours, dans une autre conversation |
| 409 | `CONVERSATION_OCCUPEE` | inchangé |
| 429 | `RATE_LIMITED` | 10 par minute **par sujet** dès qu'un billet est présent, par adresse sinon |
| 503 | `V2_INDISPONIBLE` | inchangé |

**Ordre des contrôles :** clé, billet (signature, dates, `cid`), `tour_id` déjà lancé, limite de débit, nettoyage de la question, verrou de
conversation, verrou de sujet, budget. **Un 409 de verrou ne consomme pas le `tour_id`** : la reprise rejoue le même, sans perdre son tour.

### 2.4 Trois états de la vérification, `ORIENTIA_BILLET`

`off` (rien n'est lu), `verifie` (présent : vérifié et refusé s'il est faux ; absent : accepté, journalisé), `exige` (absent : 401). **Variable
absente : `verifie`, pour qu'une fusion seule ne coupe pas la prod. Valeur inconnue : `exige`,** une faute de frappe ne rouvre jamais le service. `exige` sans
secret : tout est refusé et `/health` le dit. Le passage se fait dans l'ordre : moteur (`verifie` par défaut), site qui signe, moteur en `exige`.

## 3. Le flux

### 3.1 Requête du navigateur au relais

`POST /api/v1/ask/stream`, corps actuel plus `tour_cle`. Le relais envoie au moteur `question`, `conversation_id`, `history`, et l'en-tête billet.

### 3.2 Trames : une seule nouvelle

```json
{ "type": "mur", "code": "QUOTA_EPUISE", "motif": null, "aide": false, "request_id": "..." }
```

| `code` | `motif` | Quand | Ce que fait le site |
|---|---|---|---|
| `COMPTE_REQUIS` | null | classe `sans_compte`, mode `quota` | Invitation. Le texte reste dans la barre |
| `QUOTA_EPUISE` | null | classe `gratuit`, mode `quota` | Mur. Le texte reste dans la barre |
| `PAUSE` | `quarante`, `blocage`, `budget`, `indisponible` | mode `pause`, ou budget du jour atteint pour cette classe | Écran de pause. Le texte reste dans la barre |

`mur` est **terminal**, comme `error` : pas de `done`. Il n'arrive qu'après le filtre, **jamais sur un message court-circuité ni sur une détresse**.
`StreamEventSchema` doit l'accepter. Le relais la transmet sans la lire.

**`aide: true` veut dire que le filtre est en panne :** le site affiche l'encart d'aide doux avec le mur (section 3.3). Sinon `aide` vaut false. Vecteurs : `murs`.

`done` gagne, seulement quand le tour a un billet : `sensible` (booléen, section 4.2). Rien d'autre ne change : les vecteurs V1 à V17 restent
valables sans billet.

### 3.3 Que fait le moteur selon le mode

Le filtre tourne **toujours**, quel que soit le mode. C'est la décision D13 = A : refus à l'envoi.

| Résultat du filtre | `complet` | `quota` | `pause` |
|---|---|---|---|
| Crise, salutation, identité, hors sujet | Servi | **Servi** | **Servi** |
| Vraie question, sans mal-être | Cerveau | `mur` | `mur` |
| Vraie question avec mal-être, fort ou léger | Cerveau, avec l'aide | **Cerveau, avec l'aide** | **Aide seule, sans cerveau** (D1) |

Le budget du jour atteint pour la classe vaut `pause`, motif `budget`. **Le message de détresse reste servi dans toutes les cases.** Falsifié par
vecteur planté sur chaque case.

**`sans_cerveau` (revue du 05/11) :** un visiteur au mur n'a ni compteur de coût utile ni lendemain, et sans cookie il est un sujet neuf à chaque appel. La case « mal-être en `quota` » ouvrait donc le cerveau sans borne. Au-delà de `CLAIRIERE_VISITEURS_PAR_ADRESSE` tours au mur par adresse et par jour, le billet porte `sans_cerveau` et cette case devient l'aide seule, comme en `pause` (D1). Le mur et la crise ne changent pas.

**Aide seule :** trames `sources` vide, `token` portant le texte de `placer_aide("", ...)`, `done` avec `court_circuit: true`, `aide`, `sensible: true`.

**Si le filtre tombe en panne** (`routeur.py`, `_sans_modele`, lu le 05/11) : une regex vitale ou de mal-être donne la crise seule, servie dans tous les modes. Sans regex, le message retombe sur
`in_scope` sans mal-être, `via = fallback_in_scope`. En `quota` et `pause`, personne ne peut alors dire s'il s'agit d'une détresse : **la trame `mur` porte `aide: true` et le site affiche l'encart d'aide doux avec le mur** (Jarvis, 05/11). Sans cerveau, donc sans coût ni contournement du quota. Une question normale le voit aussi pendant la panne : c'est accepté. En `complet`, rien ne change : le cerveau répond.

### 3.4 Réservation côté site, avant d'appeler le moteur

En une transaction, atomique par condition dans l'écriture (étude v2, 7.3) :

| Situation | Sortie |
|---|---|
| Sans cookie de visiteur, ou visiteur neuf | classe `sans_compte`, mode `complet`, ligne réservée |
| Visiteur qui a déjà sa question, ou plafond du jour | classe `sans_compte`, mode `quota` |
| Connecté sans date de naissance | **403 `ONBOARDING_REQUIS`, sans appel au moteur** |
| Connecté, gratuit, quota restant | classe `gratuit`, mode `complet`, ligne réservée |
| Connecté, gratuit, quota vide | classe `gratuit`, mode `quota` |
| Connecté, premium | classe `premium`, mode `complet`, ligne réservée |
| Compteur de coût à 40 ou plus sur la journée | classe du compte, mode `pause`, motif porté par `pauses` |
| Compte bloqué | classe du compte, mode `pause`, motif `blocage` |
| Base injoignable | classe `sans_compte`, mode `pause`, motif `indisponible`, sujet par adresse, sans réservation. **Le filtre tourne : la détresse reste servie, rien ne part au cerveau sans compter** |
| Sans compte, plus de `CLAIRIERE_VISITEURS_PAR_MINUTE` (30, supposé) appels par adresse et par minute | **Aucun appel au moteur.** Le relais rend lui-même la trame `mur`, code `PAUSE`, motif `indisponible`, `aide: true`, en `text/event-stream`. Le filtre ne peut plus dire s'il s'agit d'une détresse : l'encart d'aide est donc à l'écran, comme quand le filtre est en panne (3.3) |

**Reprise :** `tours` est unique sur (`sujet`, `tour_cle`). Un 409 de verrou du moteur rend la réservation (état `rendu`), la tentative suivante la reprend de
façon atomique, avec le quota du moment. Elle ne consomme jamais deux fois. Un tour déjà `lance` ou `solde` rejoué rend 409 `BILLET_DEJA_UTILISE`.

**Ce qui ne rend jamais la réservation (revue du 05/11) :** le 409 `BILLET_DEJA_UTILISE` du moteur, car ce même tour est lancé par un envoi parti en même temps ; et l'élève qui coupe pendant que le relais attend le moteur, qui a pu lancer le tour. Un avis reçu sur un tour `rendu` fait foi : ce que le tour a coûté se recompte, sans condition de plafond.

## 4. L'avis de fin de tour (moteur vers site)

`POST {CLAIRIERE_SITE_URL}/api/v1/moteur/avis`, en-tête `X-Clairiere-Avis: t=<unix>,v1=<hex>`.

- Signature : HMAC-SHA256(`CLAIRIERE_AVIS_SECRET`, `<t>.<corps brut>`), en hexadécimal. Refus au-delà de 300 s d'écart. Vecteurs A1 à A4.
- Secret distinct de celui du billet : le moteur ne doit pas pouvoir signer de billet.
- **Part toujours à la vraie fin du tour, y compris si l'élève est parti** (accroche : `_journal` et `_journal_fin_apres_flux`). Jamais de texte.
- `CLAIRIERE_SITE_URL` absente : aucun envoi (L1 seul en prod, où il n'y a pas de base).
- Essais : 3, à 1 s, 5 s, 30 s (supposé suffisant), dans un fil. Échec : journalisé. Le site solde en panne après 10 minutes, **en faveur de l'élève**.

### 4.1 Corps

```json
{ "v": 1, "tour_id": "...", "sujet": "...", "fin": "normale", "court_circuit": false, "erreur": null,
  "secours": "aucun", "sensible": false, "texte_envoye": true, "cout_usd": 0.1834, "version": "v2v", "latence_s": 21.4 }
```

| Champ | Valeurs |
|---|---|
| `fin` | `normale` (`done` émis), `erreur` (trame `error`), `quitte` (flux quitté avant `done`), `mur`, `aide_seule` |
| `erreur` | null, ou le code de la trame `error` |
| `secours` | `trace.secours` |
| `texte_envoye` | Vrai dès que la trame `token` de la réponse est partie, même si le flux est quitté ensuite. Absent : faux, en faveur de l'élève |
| `cout_usd` | `cout_facture`, ou null si un tarif manque. **Le moteur compte alors 0,50 USD dans son budget** (supposé pessimiste, 0,16 à 0,23 mesuré sur 3 témoins le 02/11) |

Réponse : 200 si traité ou déjà traité, 404 si le tour est inconnu (le moteur n'insiste pas), 401 si la signature est fausse. **Idempotent : le premier
avis solde, les suivants ne changent rien.** Un avis arrivé après le solde de panne met à jour le coût, jamais le compteur commercial.

### 4.2 `sensible`

Vrai si `filtre.label == "urgent"` ou `filtre.mal_etre` vaut `leger` ou `fort` (D4 : crise, fort et léger, toute la conversation). **Vrai aussi quand le filtre n'a rien pu dire** (`via = fallback_in_scope`, ou réponse illisible, section 3.3) : personne ne peut dire que ce n'était pas une détresse, et ce qu'on ignore ne va pas en base (revue du 05/11). Un tour qui casse après le filtre garde ce que le filtre a dit, quelle que soit l'exception.

### 4.3 Le solde : la règle, dans un seul fichier de chaque côté

`commercial` = 1 si et seulement si `fin == normale`, ou `fin == quitte` avec `texte_envoye`, et pas de `court_circuit`, pas d'`erreur`, `secours == aucun`, pas `sensible`.
`cout` = 1 sauf si `fin` vaut `mur` ou `aide_seule`, ou si `court_circuit` est vrai. Table complète : vecteurs `soldes` (16 cas).

Conséquence, D2 tranchée par Matteo (14329, 05/11) : une question quittée **compte dès que du texte de réponse a été envoyé**, et compte dans le coût dans tous les cas. Quittée avant, elle ne compte pas pour l'élève. Une panne de notre côté ne compte pas, la détresse non plus. Un tour se solde une seule fois : une reprise ou un second avis ne comptent pas deux fois. **Le plafond par adresse et le plafond global suivent `cout`, pas `commercial`** : ils bornent la dépense (revue du 05/11). Un avis perdu sur un tour lancé (solde de panne) rend la question à l'élève, et garde le compteur de coût et les plafonds.

## 5. Budget, titre, résumé

**Budget par jour civil de Paris, tenu par le moteur, écrit sur le volume** (`ORIENTIA_ETAT_DIR`, sinon `etat/` sous le volume).

| Réglage | Défaut | Effet |
|---|---|---|
| `ORIENTIA_BUDGET_JOUR_USD` | 30 (D8) | Le plafond. Absent ou illisible : 30, et `/health` le dit |
| `ORIENTIA_BUDGET_PARTS` | `sans_compte=0.5,gratuit=0.8,premium=1,temoin=1` | Part du budget à laquelle chaque classe passe en pause |
| `ORIENTIA_TOURS_MAX` | 20 (supposé) | Tours en vol. Au-delà : 503 `V2_INDISPONIBLE` |

- Dépense comptée : le coût facturé de tout ce qui part chez un fournisseur, filtre arrêté compris, titre et résumé compris.
- **Le budget réserve 0,50 USD par tour en vol**, rendu au solde : sans ça, 20 tours partis ensemble dépassent d'autant.
- Alertes au franchissement de 50 %, 80 %, 100 % et à chaque classe en pause, une fois par jour et par seuil : Telegram par un bot dédié en envoi seul
  (`ORIENTIA_ALERTE_TELEGRAM_JETON`, `ORIENTIA_ALERTE_TELEGRAM_CHAT`), et journal. Absentes : journal seul, et `/health` le dit.
- `/health` gagne `budget` et `billet`, **ajoutés en dernier** (les moniteurs cherchent l'ordre des clés de `v2` et `mistral_cle`).

**Titre et résumé passent par le moteur :** `POST /v2/court`, Bearer et billet, corps `{ "usage": "titre" | "resume", "systeme": "...", "texte": "...", "max_tokens": 350 }`.
Réponse `{ "texte": "...", "modele": "...", "cout_usd": ... }`.

- `titre` : le `tour_id` du billet doit avoir lancé un tour, il y a moins de 10 minutes, jamais titré. Sinon 409 `BILLET_DEJA_UTILISE` ou 403 `TOUR_INCONNU`.
- `resume` : au plus 5 par jour et par sujet (supposé), tant que Rendez-vous est visible en prod. `tour_id` libre. **Sujet du résumé : le compte, sinon toujours l'adresse** (revue du 05/11) : un cookie de visiteur s'obtient d'un simple appel.
- Budget atteint : 429 `PAUSE`. Le site garde alors la question coupée, comme aujourd'hui en cas d'échec.
- **Le titre part à la première trame du flux**, pas avant : le moteur ne le connaît qu'une fois le tour lancé. Il reste affiché à la fin du tour.

## 6. `GET /api/v1/moi`, sans cache

```ts
{
  connecte: boolean,
  offre: "gratuit" | "mois" | "pack",
  reste: number | null,        // gratuit : 0 à 5 ; sans compte : 0 ou 1 ; premium : null
  retour_le: string | null,    // ISO 8601, prochain samedi 06:00 Paris ; null en premium et sans compte
  pause: null | { motif: "quarante" | "blocage" | "budget" | "indisponible", leve_le: string | null },
  mineur: boolean | null,      // null : âge inconnu (sans compte, ou onboarding pas fini)
  payeur: "eleve" | "parent" | null,
  resiliation_le: string | null,
  fin_le: string | null,       // pack, ou fin de période après résiliation
  onboarding: "naissance" | "classe" | "filiere" | "prenom" | null,  // étape à reprendre, null si fini
  email: string | null,
  prenom: string | null,
  classe: Classe | null,
  voie: Voie | null,
  notifications: boolean,
  appareil_marque: string | null  // sujet du compte, pour « un autre compte a servi sur l'appareil »
}
```

**Lue au montage, au retour sur l'onglet, à chaque `done` et à chaque `mur`, après un paiement. Inconnue ou en panne : la barre reste ouverte, le serveur tranche.** Dernière valeur gardée dans une nouvelle clé de `CLES_STOCKAGE`.

**Listes fermées, relevées dans `gen_inscription9.py:565-574` le 05/11, par script dans le code du site :**
- `Classe` : Seconde, Première, Terminale, BTS, BUT, Prépa, Licence 1, Licence 2, Licence 3, Master 1, Master 2, Autre.
- `Voie` : Générale et technologique, Professionnelle (Seconde) ; Générale, Technologique, Professionnelle (Première, Terminale) ; Sciences et techno, Santé, Droit, Économie, gestion, Lettres, langues, Sciences humaines, Arts, Autre (après le lycée).

## 7. Routes : qui écrit quoi

Toutes sous `/api`, Hono, `basePath` existant. **C1** = Claudette 1, **C2** = Claudette 2.

| Route | Auteur | Note |
|---|---|---|
| `/api/auth/*` | C1 | Better Auth 1.7.17. `POST /api/auth/email-otp/send-verification-otp` `{email, type:"sign-in"}`, `POST /api/auth/sign-in/email-otp` `{email, otp}`, `POST /api/auth/sign-out`. **Joué sur PostgreSQL le 05/11.** Codes d'échec : section 8 |
| `GET /v1/moi` | C1 | Section 6 |
| `PATCH /v1/profil` | C1 | `{naissance?, classe?, voie?, prenom?, notifications?, fini?}`, `naissance` au format `AAAA-MM-JJ`, `fini: true` clôt l'étape du prénom, qui reste facultatif. Rend le même corps que `/moi`. Plusieurs champs à la fois sont acceptés. Moins de 15 ans : **compte supprimé dans la transaction**, session révoquée, 403 `AGE_REFUSE`. Date déjà posée : 409 |
| `POST /v1/compte/email` `{email}`, `/v1/compte/email/confirmer` `{email, code}` | C1 | Code à la nouvelle adresse par le greffon (`changeEmail`, présent en 1.7.17, contrairement à l'étude v2), avis à l'ancienne. Une adresse déjà prise reçoit la même réponse, sans code. Stripe suit par événement (C2 s'y branche) |
| `POST /v1/session/deconnexion` | C1 | `/api/auth/sign-out` suffit, le site efface l'appareil |
| `DELETE /v1/compte` | C1 | Résiliation par `resilierPourSuppression()`, écrite par C2. Parent prévenu |
| `GET /v1/conversations`, `PUT /v1/conversations/:id`, `DELETE /v1/conversations/:id`, `DELETE /v1/conversations`, `POST /v1/conversations/import` | C1 | Section 7.2 |
| `GET /v1/donnees/export` | C1 | Le côté serveur. L'assemblage avec les conversations locales est à l'écran (C2) |
| `POST /v1/moteur/avis` | C1 | Section 4 |
| `POST /v1/codes/utiliser` | C1 | Saisie d'un code premium |
| `POST /v1/rendez-vous/prevenir` | C1 | Table `me_prevenir` |
| `GET`, `POST /v1/rappels/desinscription?c=&s=` | C1 | Lien des rappels, signé (HMAC de `desinscription:<id>` par `CLAIRIERE_SUJET_SECRET`), sans session. GET rend une page et ne change rien, POST décoche la case. Signature fausse : 404 |
| `GET /v1/taches/quotidienne` | C1 | La tâche du cron, derrière `CRON_SECRET`. 200 si tout passe, 500 si une étape échoue. `src/lib/comptes/taches.ts` |
| `GET`, `POST /v1/taches/effacements` | C1 | Même secret. Export avant une restauration, remise après : `docs/comptes/PROCEDURE-mise-en-service.md` du site, section 8 |
| `GET /v1/offres` | C2 | Lit prix et dates de campagne dans `config.ts` et `campagnes` : `/moi` ne les porte pas. Porte aussi `rappels` (booléen, C1) : vrai si `CLAIRIERE_RAPPELS=on` et s'il reste une date. L'écran garde « bientôt » sinon, et pour toute classe sans rappel (`rappelsPourClasse`) |
| `/v1/paiement/*`, `/webhooks/stripe`, `/v1/abonnement/*`, `/v1/recus*`, `/v1/parent/*` | C2 | Écrivent dans `droits` **seulement** par `droits.ts` (section 7.1) |
| Pages et gardes de navigation | C2 | La garde de reprise lit `moi.onboarding` |

**Schéma : un seul auteur, C1.** C2 demande une colonne par Jarvis, je la pose, ou C2 ajoute un fichier de migration numéroté sans toucher aux précédents.

### 7.1 Ce que C2 appelle (`src/lib/comptes/droits.ts`)

```ts
ouvrirDroit({ compteId, source: "paiement" | "code" | "attribution", offre: "mois" | "pack", finLe?: Date, payeur: "eleve" | "parent",
              stripeAbonnement?: string, stripeClient?: string, cleIdempotence: string }): Promise<Droit>
fermerDroit({ compteId, motif: "resilie" | "rembourse" | "litige" | "fin", cleIdempotence: string }): Promise<boolean>  // vrai si cet appel a fermé le droit
programmerFin({ compteId, finLe: Date | null }): Promise<void>   // cancel_at_period_end, reprise
compteDepuisSession(headers): Promise<Compte | null>
evenementDejaTraite(idStripe: string): Promise<boolean>          // écrit la ligne de façon atomique, vrai si déjà là
```

Tables pour C2 : `droits`, `evenements_stripe`, `liens_parent`, `campagnes`, `consentements`. Prix et identifiants Stripe : `src/lib/comptes/config.ts`, lus dans l'environnement.

### 7.2 Conversations

`PUT /v1/conversations/:id` : `{ donnees: <JSON accepté par StoredConversationSchema>, modifie_le: ISO }`. Réponse 200, ou **423 `TOUR_EN_ATTENTE`** si le dernier tour n'a pas d'avis (l'appelant réessaie), ou **409 `CONVERSATION_SENSIBLE`**, définitif : le site la marque locale et n'écrit plus, ou **410 `CONVERSATION_EFFACEE`**, définitif, même geste : elle a été effacée depuis un autre appareil, ou existait avant un « tout effacer ». Dernier écrit gagnant, plafond de 50.

Une conversation sensible n'est jamais en base : dès l'avis `sensible: true`, la ligne est **supprimée**. **Aucune trace ne relie l'élève à la détresse (revue du 05/11) :** `conversations_sensibles` ne garde qu'une clé opaque, HMAC du hachage de l'id par `CLAIRIERE_SUJET_SECRET`, sans colonne de compte, et la ligne de `tours` perd son compte, son sujet, sa conversation et son adresse. Cette clé vaut aussi pour une détresse posée avant l'inscription.

**Une question sans réponse ne s'écrit jamais (revue du 05/11) :** le serveur la retire avant de chiffrer. Moteur en panne, mur, flux coupé : elle n'a peut-être jamais vu le filtre, et rien ne dirait que c'était une détresse. Une réponse arrivée porte ses marques : `crise`, `aide`, ou `sensible` si le filtre est resté muet (section 4.2). L'avis perdu ne change donc rien à cette garantie.

**Appareil partagé (05/11, décision 14331) :** un compte ne voit pas ce que le précédent a laissé. Déconnexion et suppression rechargent la page (`quitterAppareil`). Session morte sans déconnexion : au chargement ou après la connexion, les données de l'appareil **s'effacent, détresse comprise**, puis la page recharge. Une conversation synchronisée revient du serveur au retour du compte, une locale est perdue. Restent le réglage d'accessibilité et la file d'effacements, sans aucun texte, qui ne part que sur ce compte.

**Effacer (revue du 05/11) :** le navigateur appelle `DELETE`, et rejoue avant toute relecture ce qui n'est pas passé (`effacerSurLeServeur`). **Cette file est rangée par compte, sous sa marque, et survit à la déconnexion (05/11) :** un effacement en attente ne part que sur le compte qui l'a demandé. Le hachage de l'id reste tant que vit le compte, 2 000 au plus par compte.

## 8. Codes d'erreur à ajouter à `ApiErrorSchema`

`COMPTE_REQUIS`, `QUOTA_EPUISE`, `PAUSE`, `COMPTE_OCCUPE`, `BILLET_INVALIDE`, `BILLET_DEJA_UTILISE`, `TOUR_INCONNU`, `ONBOARDING_REQUIS`, `AGE_REFUSE`, `SESSION_REQUISE`, `CONVERSATION_SENSIBLE`, `CONVERSATION_EFFACEE`, `TOUR_EN_ATTENTE`, `CODE_INVALIDE`, `CODE_EXPIRE`, `TROP_D_ESSAIS`, `TROP_DE_CODES`.

C'est C1 qui les ajoute dans `src/lib/api/schemas.ts`, premier commit sur le site, avec `mur` et `tour_cle`. `fluxAvecReprise` traite `COMPTE_OCCUPE` comme `CONVERSATION_OCCUPEE`.

| Code | Statut | Écran |
|---|---|---|
| `CODE_INVALIDE`, `CODE_EXPIRE`, `TROP_D_ESSAIS` | 400 | Code erroné, expiré (300 s), 3 essais dépassés |
| `TROP_DE_CODES` | 429 | Limite par adresse et par IP |
| `SESSION_REQUISE` | 401 | Retour à la connexion, puis à l'écran d'origine |

## 9. Environnement local, sans compte réel

- **Base :** conteneur `clairiere-dev`, postgres 17, port 5433, posé par C1. `postgres://clairiere:clairiere@localhost:5433/<base>`. C1 : `clairiere_serveur`. C2 : `clairiere_ecran`. Tests : une base jetable par passe. Migrations : `pnpm db:migrer`.
- **E-mails affichés sans envoi :** `CLAIRIERE_COURRIEL=affiche`, seul mode possible hors prod, par défaut hors prod. `GET /api/dev/courriels?a=<adresse>` rend les derniers messages, code compris. **Fermée par défaut, préversions comprises : elle n'ouvre qu'avec `CLAIRIERE_DEV_COURRIELS=1` (05/11), et jamais quand `VERCEL_ENV=production`. Chaque refus a son test.** Tout harnais local pose ce drapeau. Le mode réel exige `CLAIRIERE_COURRIEL=scaleway` et sa clé.
- **Faux moteur :** `scripts/comptes/faux_moteur.py` du dépôt moteur, port 8901. C'est le vrai serveur de `src/api`, filtre et cerveau doublés : vrai billet, vrais verrous, vrai budget, vrai avis signé, aucun appel payant. La question règle le scénario : « faux:crise », « faux:mal_etre », « faux:leger », « faux:bonjour », « faux:panne », « faux:lent », « faux:filtre ». `ORIENTIA_API_URL=http://localhost:8901`.

## 10. Ce qui bouge par rapport à l'étude v2

| Étude | Contrat | Raison |
|---|---|---|
| Billet : `reste` | `mode` et `motif_pause` | D13 = A et D1 demandent trois comportements, un entier ne les distingue pas |
| Trame `mur` « selon D13 » | Chemin normal, un seul type avec `code` | D13 = A tranchée, 14254 |
| Titre : « exiger un `tour_id` vivant » côté site | Via `POST /v2/court` | Le site n'a pas d'état en L1 sans base. Le moteur est le seul à connaître les tours lancés et à tenir le budget, et le coût y est compté |
| Résumé : « couper tant que Rendez-vous est masqué » | Plafonné par sujet | `/rendez-vous` reste visible en prod jusqu'à LD (`BarreLaterale.tsx:85`). Le couper en L1 casserait un parcours servi |
| Modification de `pipeline.py` pour l'arrêt | Aucune | Elle changerait `src_v2_sha`, donc la version mesurée, et bloquerait L1 sur un banc |
| `sessions` et `codes` Better Auth à part | Tables de Better Auth renommées | Même chose, en moins de code |

## 11. Ce que ce contrat n'établit pas

- **Boîtes réelles :** aucun vrai e-mail n'est parti. Le transport Brevo est écrit d'après sa doc, jamais joué.
- **Vercel Preview protégée :** l'avis du moteur vers une préversion protégée n'a pas été essayé (supposé : jeton de contournement). Le faux moteur couvre le local.
- **Délais de l'avis et plafond de 20 tours en vol :** supposés.
- **Cron :** aucun appel réel de Vercel, les crons ne partent que sur la production. Le témoin local imite son `GET`, son en-tête et son absence de redirection, d'après sa doc lue le 05/11.
- **Restauration :** jouée sur une vraie copie de base, jamais sur une sauvegarde Railway. `effacements` vit dans la base restaurée : base perdue sans export, les effacements faits après l'instantané reviennent.
- **Rappels de dates :** aucun envoi réel, et rien n'est lu chez Brevo sur `List-Unsubscribe` ni sur la réécriture du lien.
- **Stripe :** rien ne dépend de lui dans ce contrat, hormis les signatures de `droits.ts`.
- **Mémoire du moteur après un effacement :** l'état d'une conversation reste en mémoire jusqu'à 2 h après le dernier tour. Depuis la revue du 05/11 il n'est plus lisible que par son sujet (clé `sujet:cid`), mais rien ne l'efface plus tôt. Le site n'appelle pas le moteur à l'effacement.
