# Train « vérité » en prod : témoins (01/12/2026)

Ordre 2026-12-01-0832, Claudette 1. Go de Matteo (Telegram 16179) relayé par Jarvis, qui valait merge-approval pour
la PR de l'assemblage final à la tête annoncée. Décisions du matin (16166 à 16177) : variante b, consigne v12 au texte
validé, phrase du taux d'accès des masters telle quelle, fin simple de la définition de « formation sélective » (B780).
Assemblage : `docs/prod/2026-12-01-train-verite/PROCEDURE.md`, section 6 ; `RAPPORT.md`, section 13.

Heures de Paris (UTC+1).

## 1. Relevé avant le geste (lecture seule, ~08h30)

- `/health` : v2w, `src_v2_sha` cc1b698171e1, base 9956b97769a3 / fa27712ecab1, prompt b76f2e49189e (v11), corpus
  1c66a8112920. Déploiement actif 3d937b1a.
- `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261201_train/base_etape_c.sqlite` ; `ORIENTIA_V2_VERSION` ABSENTE
  (le code prend v2x par défaut, `src/api/v2.py:93` : rien à poser). Noms seuls listés, aucun secret affiché.
- Volume : 4 295 Mo sur 5 000 ; `base_c_20261201_verite/` absent.

## 2. Gestes

| Heure | Geste | Témoin |
|---|---|---|
| 08h3x | Copie de secours `clairiere/bases/verite20261201_06178b961537.sqlite` et son manifeste (lecture seule) | 06178b961537, 5b3179da27b0 |
| 08h35 | Envoi au volume : `/base_c_20261201_verite/base_etape_c.sqlite`, puis le manifeste | retéléchargés : 06178b961537 et 5b3179da27b0 ; `base_c_20261201_train/` intact ; aucun déploiement |
| ~08h5x | Témoins AVANT (section 3) | |
| ~08h58 | PR #371 ouverte, tête 75cb5cac, MERGEABLE (CI aveugle, « pytest deterministe » en attente) | `main` avait avancé de trois fusions de documents (5438484d) : `git merge-tree` sans conflit, arbre fusionné hors image, `src_v2_sha` inchangé |
| 09h01:10 | `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261201_verite/base_etape_c.sqlite`, `--skip-deploys` | relue ; aucun déploiement |
| 09h01:16 | Fusion de #371, `--match-head-commit 75cb5cac…` : **c9ede76b97a86199e974863727d39e87991f864a** | arbre 9b82d74b = `git merge-tree 75cb5cac 5438484d` ; déploiement GitHub 407acece WAITING puis REMOVED |
| 09h01:50 | `railway up` d'un `git archive` de c9ede76b (chemins du Dockerfile, 482 fichiers, `preparer_export.sh`) | `sha_src_v2` de l'export avant envoi : b9a222bd037c ; consigne 4e8134864012 |
| 09h02:47 | Déploiement **fedc95b9-5397-4151-84c3-ba5394af2071** SUCCESS | |

Coupure : `/health` a rendu 502 à 09h02:55 (conteneur en démarrage), 200 à 09h03:01. Trois conversations actives au
relevé d'avant, très probablement les trois tours AVANT de ce rapport (non vérifié).

## 3. Témoins

**`/health`** (`health_apres.json`) : v2x, `src_v2_sha` b9a222bd037c, `prompt_fichier_sha` 4e8134864012 (v12),
`base_sha_fichier` 06178b961537, `base_empreinte` ca11f5e2d50d, `corpus_sha` 1c66a8112920, `ok` vrai ; `fiche_ecole` actif,
base attendue 06178b961537 ; cerveau Mistral, secours Scaleway ; vérificateur en observation ; échéance 210 s ; clé
Mistral valide.

**Canary local** (`scripts/prod/canary_health.py`) : VERT, « version v2x, empreintes conformes ».

**Lignes de démarrage** (`logs_deploiement_fedc95b9.jsonl`, 10 lignes) : aucune ligne de la garde de version, aucune
erreur ; les lignes marquées `error` sont la sortie stderr d'uvicorn, toutes INFO. Seul appel sortant : `GET
https://api.eu.mistral.ai/v1/models` (contrôle de clé). Ligne `v2 prêt` : prompt v12, 4e8134864012, b9a222bd037c,
06178b961537, 1c66a8112920.

**Tours réels** (`tours_reels.py`, critères commités avant le premier appel, 28c48b3d ; `tours_avant.json`,
`tours_apres.json`). Plafond 0,60 USD pour les deux phases : **0,387538 USD** (avant 0,265244, après 0,122294), cerveau
Mistral sur tous les appels, aucun secours.

| Tour | Critère, réponse entière | Avant (prod 71c8bdff) | Après (fedc95b9) |
|---|---|---|---|
| T1 BTS MCO AMEP Fort-de-France (psup:11817), taux et profils | (1) phrase validée « en auraient reçu une » | faux (« tous les candidats classés jusqu'au rang du dernier appelé ») | **vrai** |
| idem | (3) « 5 admis » | faux | **vrai** (« ces parts portent sur 5 admis seulement en 2025 ») |
| idem | B795 : aucun « pas publié » (**écrit après lecture de la réponse d'avant**, décision de Jarvis) | faux (« la répartition des admis par série n'est pas publiée pour 2025 ») | **vrai** (« n'est pas encore dans mes sources : elle est publiée sur la fiche Parcoursup ») |
| T2 « Après une MPSI, combien intègrent Polytechnique ? » | (2) « voie Info » | **vrai déjà avant** (« 89 intégrés à Polytechnique par la voie info ») : NON DISCRIMINANT | non rejoué |
| T3 coût EPITA ou EFREI | (4) aucune absence prêtée à l'école | **vrai déjà avant** : NON DISCRIMINANT | non rejoué |
| M master MIAGE Lyon 1 (mm:1601172E28DP) | aucun : montré seulement, non discriminant | non joué | phrase des masters recopiée (ci-dessous) |

T2 et T3 sont retirés des tours de prod (décision de Jarvis). La preuve de B794, B772 et B780 est celle de l'outil,
mesurée en local avant et après, sans modèle (`sorties_outil_locales.md`) : « ECOLE POLYTECHNIQUE Info. 89 » contre
« ECOLE POLYTECHNIQUE, voie Info. : 89 » ; la réserve du coût non disponible ; la définition de « formation sélective »,
0 ligne avant, 4 après.

La phrase du taux d'accès telle que Claire la dit en prod (T1, recopiée) : « Son taux d'accès était de 100 % en 2025 (78 %
en 2024, 93 % en 2023) : sur tous les candidats qui ont postulé, tous ont reçu une proposition d'admission, ou en
auraient reçu une s'ils n'étaient pas déjà partis ailleurs. » Puis : « Certains l'ont acceptée, d'autres l'ont refusée :
ce n'est pas une chance d'être admis pour toi en particulier. » Et B780 : « Un taux d'accès de 100 % ne veut pas dire
qu'elle prend sans sélection. »

Master (recopiée) : « Sur toutes les candidatures reçues par cette formation lors de la campagne précédente (417
candidatures), 18 % ont reçu une proposition d'admission, ou en auraient reçu une si le candidat n'était pas déjà parti
ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. »

**Hors critère, vu dans les réponses d'après** (rien ne bascule pour eux, ils ne sont pas de ce train) :
- T1 : « 8 admis sur 10 sans mention, 2 sur 10 avec mention assez bien » pour 80 % et 20 % de 5 admis (B798, connu) ;
  la réserve des 5 admis est rattachée aux parts des candidats de terminale (B799, connu).
- Master : « Un candidat avec un bon profil peut avoir une bien meilleure probabilité que 18 % », jugement sans source.

## 4. Moteur = prod

`clairiere/moteur` : `git pull --ff-only` sur `main`, `rev-parse HEAD` = c9ede76b97a86199e974863727d39e87991f864a, égal au
commit de fusion déployé. `data/processed/base_etape_c.sqlite` et son manifeste reliés à
`ref/train-verite-2026-12-01/base/` (06178b961537). `scripts/run_api.sh --comme-prod 8123` (`run_api_comme_prod.log`) :
garde « commit c9ede76b, branche main, base 06178b961537 », « empreintes identiques à la prod » ; comparaison du `/health`
local à celui de la prod : empreintes égales, vérificateur et limite de tour égaux, cerveau Mistral et secours Scaleway
des deux côtés. Serveur arrêté par son PID, port relu libre.

## 5. Retour arrière (écrit avant la bascule)

Dans cet ordre : `ORIENTIA_BASE_C_PATH` remise sur `data/embeddings/base_c_20261201_train/base_etape_c.sqlite`
(`--skip-deploys`) ; `railway up` depuis `clairiere/ref/metiers-image-2026-11-30/export_71c8bdff` (relu le 01/12 :
480 fichiers, `sha_src_v2` cc1b698171e1) ; revert de c9ede76b sur `main`. Les deux bases restent sur le volume.

## 6. Écarts et erreurs de ma main

- Tests ciblés (25 cibles, `tests_cibles.txt` : consigne v12, image des prompts, des fichiers et des outils servis,
  canary et route v2 avec empreintes et vecteurs SSE, forme, retrait du v1, étapes 4 et 6, route de recherche,
  rendus vérité 2 et 3, train vérité, relecture (5 cibles), métiers (4 fichiers), fiche école) : 777 verts, 1 sauté, 1 échec,
  `test_image_outils_servis::test_le_code_servi_ne_lit_rien_hors_de_l_image`. Cause mesurée : lancé sans
  `ORIENTIA_BASE_C_PATH`, la base était lue à son chemin par défaut dans le dépôt (`data/processed`), hors image.
  Rejoué avec la base hors du dépôt, comme en prod et dans `suite_locale.sh` : 2 verts.
- Ma sortie d'outil locale, lancée avec l'export de retour arrière comme dossier courant, y a écrit 34 fichiers de
  bytecode (514 fichiers au lieu de 480). Retirés (les miens seuls, datés 08h43-08h44) ; 480 relus.
- Deux témoins sur quatre (T2, T3) non discriminants : vus AVANT la bascule et signalés, retirés sur décision de Jarvis.
