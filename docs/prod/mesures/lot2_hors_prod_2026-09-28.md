# Lot 2, partie hors prod : compte rendu mesuré (28/09/2026)

Ordre 2026-09-28-1525, go de Matteo 10973 (« tout ce qui ne touche pas la prod »). Aucun geste de prod, aucun appel
payant. La prod sert toujours le v1 (`/health` v1 `601adcee86b9`, déploiement actif `2dc97da8`, relu après chaque push).
Gestes de prod restants : `../GESTES-lot2.md`.

## 1. Back (PR #206, brouillon)

- `src/api/v2.py` : service v2 construit comme la version `v2e5` du lanceur ; `src/v2/` intouché, `src_v2_sha`
  relu `e7a56e1904ce`. Démarrage vérifié par empreinte (code, prompt, base C, corpus) ; en cas d'écart le v2 ne démarre
  pas (`V2_INDISPONIBLE`) et le v1 sert.
- `POST /v2/answer/stream` (trames du contrat, verrou par conversation rendu par le fil du tour, reprise des 6 derniers
  messages du front sur un état neuf, journal sans contenu), `GET /v2/sonde`, `/health` avec `v2` et `mistral_cle`.
- Contrôle de clé (`src/api/controle_cle.py`, `GET /v1/models`) : **désactivé par défaut**, gratuité non établie
  (documentation Mistral muette ; mesure G8). Le canary rougit sur une clé refusée.
- `scripts/prod/fumee_v2.py` : plan de la section 8 du contrat, coût lu tour par tour, arrêt à 0,85 USD.
- Dockerfile : plus de `formations.json` dans l'image ; procédures et prompts copiés (exceptions du `.dockerignore`).

| Mesure | Résultat |
|---|---|
| Tests (réseau extérieur coupé, `unshare -rn` + interface locale, témoin `Network is unreachable`) | 3 851 réussis, 44 ignorés, 0 échec |
| Vecteurs V1 à V10 côté back, 3 leviers `ORIENTIA_SABOTAGE_PROD` (garde réponse vide, verrou, empreinte) | verts ; chaque levier casse sa garde |
| Démarrage réel hors ligne (vraie base, clé factice) | 0,5 s ; bloc v2 = R1 ; un tour sans réseau finit en `MODELE_EN_PANNE` et rend la conversation |
| `docker build` depuis un clone propre (sans fichier ignoré, comme GitHub) | vert, image 1,19 Go ; contient procédures et 4 prompts, pas `formations.json` |
| Conteneur `--network none`, volume factice | v1 aux empreintes de prod + v2 aux empreintes R1 ; RSS v1 + v2 : 1 060 236 kB au repos, v1 seul (base absente) : 1 046 524 kB |
| Conteneur sans base | `/health` v2 `{"ok": false, "raison": "base C absente"}`, `/v2/answer/stream` 503 `V2_INDISPONIBLE`, v1 intact |
| Build Railway (environnement de PR `OrientAI-pr-206`) | **vert** : 13/13 étapes, image exportée ; démarrage arrêté sur « Artefacts volume absents » (volume de PR vide) : exactement ce que ferait un merge avant G1 et G2 |
| Script de fumée contre le vrai serveur local, pipeline doublé | vert sur serveur sain ; rouge sur garantie rouge et sur profil perdu ; arrêt au seuil ; plafond > 1 USD refusé |

Le commentaire du `.dockerignore` affirmait qu'un fichier ne se ré-inclut pas sous un dossier exclu (règle de
gitignore) : mesuré faux pour Docker (les 4 prompts ré-inclus sous `docs/` sont dans l'image).

## 2. Front (PR #53, brouillon)

- Relais : amont v2 si `ORIENTIA_BACKEND_VERSION=v2` (v1 par défaut), id de conversation transmis, `maxDuration = 200`,
  annulation propagée à l'amont, 409 et 503 transmis.
- Client : délai de 180 s, expiration affichée comme une erreur ; étape du backend affichée par le loader ; jamais de
  message vide enregistré ; id de conversation fixé avant la mise à jour d'état React.
- Résumé : appel direct `https://api.eu.mistral.ai/v1/chat/completions`, `mistral-small-2603`, plus de Vercel AI Gateway.
- Sonde `/api/v1/sonde-duree`, refusée en production.

| Mesure | Résultat |
|---|---|
| Vitest complet | 216 réussis (dont 15 sur les vecteurs, copie vérifiée par sha256 `e048dfb36997`) |
| Rejeu du test de délai sur le client de `main` | rouge (seul ce test), vert sur la branche |
| E2E Playwright (v2 et flux existants) | 8/8 ; rejeu du test « done sans texte » sur le `home-chat` de `main` : rouge |
| verify-kit, vérif d'interactions (vrai relais, faux backend v2 local, desktop et 375 px) | tout vert : loader d'étape, `/v2/answer/stream` appelé, même id aux 2 tours, historique transmis, 409 lisible, 0 erreur console avant le 409 et exactement la ligne réseau du 409 après |
| Régression visuelle (baselines existantes) | 3/3 |
| Oracle vision (6 captures) | pass, 0,9 ; mineur : sur mobile, le toast d'erreur recouvre quelques secondes la saisie (comportement existant, hors lot) |
| Gate statique | typecheck, tests, build verts ; lint : 3 erreurs, identiques sur `main`, hors des fichiers touchés |
| **Sonde de durée sur la prévisualisation** (vrai navigateur, le point de contrôle anti-bot de Vercel refuse `curl` en 429) | flux tenu **190 s** : keepalive toutes les 15,5 s environ, `done` reçu à 197,4 s côté navigateur. Moitié Railway : G5 |

Piège d'outillage mesuré : en local, corepack fournit pnpm 11, qui lance une installation avant chaque script et échoue
sur des scripts de build non approuvés (`ERR_PNPM_IGNORED_BUILDS`) en réécrivant `pnpm-workspace.yaml`. C'est la
signature du changement trouvé à 16h53 dans le front (cause de 16h53 non établie). La CI utilise pnpm 10. Localement :
binaires directs (`./node_modules/.bin/next`, `vitest`, `playwright`), jamais `pnpm <script>`.

## 3. Non mesuré

- Tenue d'un flux de 190 s à travers Railway (G5).
- Mémoire en charge et avec des conversations en mémoire.
- Gratuité de `GET /v1/models` (G8).
- Comportement réel du modèle en prod : c'est la fumée (G7).
