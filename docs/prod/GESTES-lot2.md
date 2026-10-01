# Lot 2 : gestes de prod, dans l'ordre, chacun avec son témoin et son retour arrière (28/09/2026)

Ordre 2026-09-28-1525. Rien de cette liste n'est fait : elle attend le go de Matteo, relayé par Jarvis, geste par geste
ou en bloc. Tout ce qui ne touche pas la prod est livré : PR back #206 et front #53 (brouillons), compte rendu
`mesures/lot2_hors_prod_2026-09-28.md`.

Règle de conduite : aucun geste ne commence sans le témoin du précédent ; un témoin en écart = on s'arrête et on
applique le retour arrière du geste. **Toute modification de variable Railway redémarre le service** (le v1 recharge en une
vingtaine de secondes, ordre de grandeur relevé en conteneur local le 28/09, non chronométré ; toutes les conversations v2 en mémoire sont perdues) : les variables sont
groupées.

| # | Geste | Qui | Témoin attendu | Retour arrière |
|---|---|---|---|---|
| G1 | Envoyer sur le volume `orientia-api-volume` trois fichiers NOUVEAUX (rien d'écrasé) : `formations.json` (110 013 800 o, sha256 `2e4276e6155b...`), `base_etape_c.sqlite` (61 415 424 o, `2472b5f03105...`), `base_etape_c.manifest.json`. Commande : `railway volume files --volume orientia-api-volume upload <fichier local> /<nom>` | Jarvis ou Matteo (ou moi sur délégation nommée) | `railway volume files --volume orientia-api-volume list /` : les 3 fichiers, tailles exactes ; prod inchangée (`/health` v1 `601adcee86b9`) | `railway volume files --volume orientia-api-volume delete /<nom>` pour chacun des 3 ; aucun effet sur l'image en service |
| G2 | Variables Railway de `production`, **en une fois** : `ORIENTIA_FICHES_PATH=data/embeddings/formations.json`, `ORIENTIA_BASE_C_PATH=data/embeddings/base_etape_c.sqlite` | Jarvis ou Matteo | redémarrage de l'image du 10/09 ; `/health` : v1 `601adcee86b9`, corpus `2e4276e6155b` (lu désormais sur le volume, même fichier) | remettre `ORIENTIA_FICHES_PATH=data/processed/formations.json` (l'image du 10/09 le contient), retirer `ORIENTIA_BASE_C_PATH` |
| G3 | Réglages du service Railway (C3) : « Wait for CI » activé et chemins surveillés `src/**`, `Dockerfile`, `requirements.lock`, `data/procedures/**` | Jarvis ou Matteo (tableau de bord) | un merge de docs seule ne déclenche plus de déploiement (à vérifier au premier) | retirer les chemins surveillés |
| G4 | Merge de #206 (back) sur go : `gh pr merge 206 --merge --match-head-commit <tête>` | moi sur merge-approval | build GitHub vert (déjà mesuré sur l'environnement de PR : 13/13, image exportée) ; `/health` : v1 inchangé + bloc `v2` = R1 (`src_v2_sha e7a56e1904ce`, `prompt_fichier_sha b891c4ecff1b`, `base_sha_fichier 2472b5f03105`, `base_empreinte 54f8aab3110f`, `corpus_sha fd3d2ac321f1`, `modele zai-glm-5-3`, `serveur https://api.eu.mistral.ai`) ; `mistral_cle {"actif": false}` | retour Railway au déploiement `2dc97da8` (image du 10/09 : elle démarre avec les variables de G2, les fichiers existant aux deux chemins) ; puis revert du merge sur main |
| G5 | Sonde Railway gratuite : `GET /v2/sonde?duree=190` en direct sur la prod, avec la clé | moi | flux tenu 190 s, keepalive toutes les 15 s, `done` (moitié Vercel déjà mesurée : 190 s tenues sur la prévisualisation) | aucun (lecture) ; si le flux est coupé avant 190 s : STOP, la chaîne des délais ne tient pas |
| G6 | Variables Vercel de **prévisualisation seulement** : `ORIENTIA_BACKEND_VERSION=v2`, `MISTRAL_API_KEY` ; redéployer la prévisualisation de #53 | Jarvis ou Matteo | la prévisualisation répond ; la sonde front passe | retirer les 2 variables de prévisualisation |
| G7 | **Fumée payante** (plafond 1,00 USD, arrêt à 0,85) : `ORIENTIA_API_KEY=… python scripts/prod/fumee_v2.py --url https://orientia-api-production.up.railway.app --sortie results/prod/fumee_<date>.json`, puis 2 tours dans le vrai front (prévisualisation) | moi sur go | rapport : R2 tenue (0 `error` hors cas provoqués, garanties 100 %, continuité, latence ≤ 125 s, 401 et 422 gratuits, un 200 et un 409 en concurrence), coût ≤ 1 USD | aucun sur la prod (lecture ; les conversations de fumée expirent en 2 h) ; R2 rouge : STOP, le v1 reste, rapport |
| G8 | Mesure de gratuité du contrôle de clé : 10 × `GET /v1/models` avec la clé, puis lecture de la consommation dans la console Mistral avant/après | Matteo (console) + moi | consommation inchangée : alors `ORIENTIA_CONTROLE_CLE=1` au prochain groupe de variables Railway | ne rien activer |
| G9 | Variable Vercel de **production** : `MISTRAL_API_KEY` (le résumé en a besoin dès le merge de #53) | Jarvis ou Matteo | présente (nom seulement) | la retirer |
| G10 | Merge de #53 (front), `v1` par défaut | moi sur merge-approval | déploiement de prod Vercel `READY` ; accueil 200 en vrai navigateur, 0 erreur console ; `x-orientia-backend: v1` | retour instantané Vercel au déploiement `dpl_2ZwnqqrUsrSRwRJnJMRfcLCJJngd` (033aa7d) |
| G11 | **Bascule** : variable Vercel de production `ORIENTIA_BACKEND_VERSION=v2`, redéploiement | Jarvis ou Matteo | verify-kit sur l'URL de prod (`x-orientia-backend: v2`, loader d'étape, 0 erreur console) ; une conversation complète de Matteo | retour instantané Vercel au déploiement de G10 (sans build), puis variable remise à `v1` |
| G12 | Surveillance : moniteur externe gratuit sur `/health` (compte créé par Matteo, C5) ; PR qui remplit le bloc `v2` de `docs/prod/empreintes_attendues.json` (le canary vérifie alors R1 à chaque passage) | Matteo + moi | contrôle positif : le moniteur sur une URL cassée alerte ; le canary vert sur la prod | supprimer le moniteur ; remettre `v2: null` |
| G13 | Ouverture de la fenêtre R3 (7 jours et 30 tours réels) | moi | date écrite dans REPRISE | - |
| G14 | Après G11 stable : retirer `AI_GATEWAY_API_KEY` de Vercel ; C9 : retirer `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `ONISEP_*` du service Railway (mesuré le 28/09 : aucun des 57 modules chargés par le serveur ne les lit) | Jarvis ou Matteo | `/health` inchangé après le redémarrage | reposer les valeurs : **elles doivent être conservées ailleurs avant le retrait** (non réversible sinon). **Remplacé par `docs/prod/GESTES-G14.md`** (01/10 : liste détaillée, test de la synchronisation, conservation mesurée) |

Environnements de PR Railway : chaque PR du back crée un environnement `OrientAI-pr-<n>` (18 recensés au lot 1, en plus de `production`). Avec le
build réparé, celui de #206 démarre puis s'arrête sur « Artefacts volume absents » (volume vide), sans appel au modèle
(mesuré le 28/09). Il disparaît à la fermeture de la PR. Option (non demandée) : s'en servir comme répétition complète
de G1 à G5 sur un volume jetable avant la prod ; coût Railway de quelques minutes d'instance.

## Go C, liste finale (préparée le 28/09 au soir, après A et B)

État mesuré en entrée : prod Railway = déploiement `52beac4c` (main `1e4e455`, v1 + v2 aux empreintes R1) ; fumée G7 tenue
(0,6991 USD) ; front de prod = `dpl_2ZwnqqrUsrSRwRJnJMRfcLCJJngd` (033aa7d, v1). **G9 déjà satisfait** : `MISTRAL_API_KEY`
existe en Production sur Vercel avec la même empreinte que sur Railway (mesuré, synchronisée par l'intégration
« railway »). Les variables posées à la main sur Vercel survivent à une synchronisation (`ORIENTIA_API_URL` et
`AI_GATEWAY_API_KEY` de Production, sans configuration d'intégration, toujours présentes après celle de 16h46).

| # | Geste | Qui | Témoin | Retour arrière |
|---|---|---|---|---|
| C1 (G3) | Tableau de bord Railway : « Wait for CI » et les 11 chemins surveillés | Matteo | lu par moi : `railway status --json`, `serviceManifest.build.watchPatterns` = les 11 chemins ; puis C2 ne redéploie pas | vider les chemins |
| C2 | PR de docs (traces de G7, REPRISE, ce fichier, bloc `v2` de `docs/prod/empreintes_attendues.json`) mergée sur go | moi | aucun nouveau déploiement Railway (`railway status`), canary lancé à la main sur main : vert avec le bloc v2 | revert de la PR |
| C3 (G10) | Merge de #53 (front) sur go, avec `--match-head-commit` | moi | déploiement de prod Vercel `READY` pour le commit de merge ; `ATTENDU=v1 node verify/v2-prod.verif.mjs` vert (gratuit : accueil 200, sonde refusée en 404, 0 erreur console) | `vercel rollback dpl_2ZwnqqrUsrSRwRJnJMRfcLCJJngd` (instantané, sans build) |
| C4 (G11) | Bascule : `printf v2 \| vercel env add ORIENTIA_BACKEND_VERSION production --no-sensitive --yes`, puis `vercel redeploy <URL du déploiement C3> --target production` | moi (ou Jarvis) sur go | `ATTENDU=v2 QUESTION="…" node verify/v2-prod.verif.mjs` (1 tour payant : en-tête `x-orientia-backend: v2`, étape vue par le loader, réponse, 0 bloc d'erreur, 0 erreur console), puis la conversation de Matteo, en desktop et en mobile | `vercel rollback <id du déploiement C3>` (instantané), puis `vercel env rm ORIENTIA_BACKEND_VERSION production` |
| C5 (G12) | Moniteur externe gratuit sur `https://orientia-api-production.up.railway.app/health` (compte de Matteo) | Matteo | contrôle positif : le moniteur, pointé sur une URL cassée, alerte ; remis sur la bonne URL, vert | supprimer le moniteur |
| C6 (G13) | Ouverture de la fenêtre R3 (7 jours et 30 tours réels) | moi | date écrite dans REPRISE (PR de docs, sans redéploiement grâce à C1) | - |

Budget de C : un tour de vérif en C4 (0,03 à 0,17 USD d'après G7), plus la conversation de Matteo. Plafond proposé 1,00 USD
pour C, coût relevé dans le journal Railway (`cout_usd` par `request_id`).
Hors C, plus tard : G8 (gratuité du contrôle de clé, console Mistral) ; test de retrait de la synchronisation Railway vers
Vercel (variable factice) avant G14 ; G14 (retrait de `AI_GATEWAY_API_KEY`, des clés inutiles sur Railway ET de leurs
copies Vercel) ; retrait des variables de prévisualisation de la branche une fois #53 mergée.
