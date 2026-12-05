# OrientAI (dépôt OrientIA) : backend de l'assistant d'orientation

Assistant d'orientation pour lycéens et étudiants, chaque chiffre vérifiable dans une source officielle. Python 3.12,
FastAPI sur Railway, modèles Mistral (point d'accès UE) ; le cerveau (GLM 5.3) est servi par Scaleway (Paris) depuis le
20/10, Mistral en secours. Le front est un autre dépôt (`~/projets/clairiere/site`, dépôt GitHub `OrientAI_Platform`,
Next.js sur Vercel). Réécrit le 28/09/2026 (ordre 2026-09-28-1525, lot 1) : l'ancien fichier décrivait l'état d'avril.

## 1. Statut (01/12/2026, 11h53)

- **B784 en prod depuis le 01/12 à 11h52 Paris** (`docs/prod/2026-12-01-verite-b784/RAPPORT.md`, ordre
  2026-12-01-0950, option A de Matteo 16191 ; fusion de #374 `169226ec`, **déploiement Railway `5d4650bb` lancé seul
  par la fusion**, `src_v2_sha` 1df4e873b122, consigne, base et corpus de la v2x inchangés) : `lire_fiche` dit
  l'effectif inconnu des parts de 2023 et 2024 des fiches à 0 admis en 2025 (54 fiches). B714 fermé par la mesure, sans
  code. Témoins : /health, canary local, démarrage sans garde ni erreur, `lire_fiche psup:10891` 0 ligne avant et 1
  après. **Une fusion sur `main` peut désormais déployer seule** (rapport, section 4 ; ce qui la déclenche, mesuré :
  section 7). Retour arrière : section 5 du rapport (export de `c9ede76b`, `railway up` avec `--path-as-root`, non
  joué). L'export est dans `ref/train-verite-2026-12-01/export_c9ede76b/` (482 fichiers, `sha_src_v2` b9a222bd037c
  recalculé le 01/12) ; le dossier que cite le rapport, `ref/verite-b784-2026-12-01/`, est vide le 01/12 à 12h20.
  La prod est depuis le déploiement `e152fad3` (fusion de #373 `78986780`, créé à 12h02, SUCCESS et /health
  inchangé relus par Jarvis à 12h08) : même code, redéployé par la fusion (section 7).

- **Train « vérité » en prod depuis le 01/12 à 09h03 Paris, version v2x** (`docs/prod/2026-12-01-train-verite/`,
  procédure section 6, rapport section 13 ; ordre 2026-12-01-0832, go de Matteo 16179, décisions 16166 à 16177 ; fusion
  de #371 `c9ede76b`, déploiement Railway `fedc95b9` par `railway up`, `src_v2_sha` b9a222bd037c, consigne v12 VALIDÉE
  4e8134864012, base NEUVE 06178b961537 / ca11f5e2d50d dans `data/embeddings/base_c_20261201_verite/`, corpus inchangé) :
  taux d'accès dit par la phrase validée (Parcoursup et masters), B765, B711, B490, B496, B510, B647, rendus vérité 2 et
  3 (B771/B794, B38, B772/B795), définition de « formation sélective » (B780, fin simple). Témoins : /health et canary
  verts, démarrage sans garde ni erreur, T1 rouge avant et vert après, 0,39 USD
  (`results/demo/2026-12-01-train-verite-prod-temoins/RAPPORT.md`). Retour arrière : variable remise sur
  `base_c_20261201_train/`, puis `railway up` de `ref/metiers-image-2026-11-30/export_71c8bdff/`, puis revert de
  `c9ede76b`. **Depuis B784 (01/12, 11h52), ce retour arrière retire aussi B784**, servi sur ce code ; le revert de
  `c9ede76b` sur un `main` qui porte `169226ec` n'a pas été essayé, et à CI verte il déploierait seul (section 7).

- **Correctif métiers en prod depuis le 30/11 à 19h24 Paris** (`docs/prod/2026-11-30-metiers-image/`, ordre
  2026-11-30-1855, go de Matteo 16141 ; fusion de #368 `71c8bdff`, déploiement Railway `3d937b1a` par `railway up`,
  `src_v2_sha` cc1b698171e1, base, prompt et corpus du train) : `metiers` appelé sur une fiche plantait
  (`inclusion.csv` absent de l'image, B749). Garde : `tests/api/test_image_outils_servis.py` (fichiers lus par le code
  servi contre l'image). Témoins : `results/demo/2026-11-30-metiers-image-prod-temoins/RAPPORT.md`. Retour arrière :
  `railway up` de `ref/train-2026-12-01-prod/retour/export_ca577030/`, puis revert de `71c8bdff`.

- **Train du 01/12 en prod depuis le 30/11 à 13h37 Paris** (`docs/couverture/train-2026-12-01/RAPPORT.md`, ordre
  2026-11-30-1300, go de Matteo 16121 ; fusion de #364 `ca577030`, déploiement Railway `64c51df1` par `railway up`,
  `src_v2_sha` 5948278ef695, base NEUVE 9956b97769a3 / fa27712ecab1 dans `data/embeddings/base_c_20261201_train/`,
  prompt et corpus inchangés) : B733 (nom Parcoursup des programmes d'une même école), B722 (liste rangée par places),
  B763 (`trouver_formation` lit le nom Parcoursup), B704, B725, B724, B743, et #361 (garde de version), jamais servie
  avant. Témoins : /health et canary verts, lignes de démarrage sans garde ni erreur, outils discriminants avant/après
  par `/v2/recherche`, 3 tours réels verts (0,19 USD) (`results/demo/2026-11-30-train-prod-temoins/RAPPORT.md`).
  Retour arrière : variable remise sur `base_c_20261119_v3b/`, puis `railway up` d'un `git archive` de a8f8cbfe
  (21a18aa8 si le démarrage est en cause), puis revert de `ca577030` (section 5 du rapport des témoins).

- **B685 en prod depuis le 25/11 à 08h38 Paris : un Mistral principal muet ou lent bascule chez Scaleway**
  (`docs/fiabilite/b685/`, ordre 2026-11-24-1805, phrase de Matteo du 25/11 et sa réponse « Fusionner » sur la CI
  aveugle ; fusion de #356 `21a18aa8`, déploiement Railway `ec99a5ef` par `railway up`, `src_v2_sha` ce6cfdaf490a
  inchangé, celui de B589). Le cerveau chez Mistral passe en flux : muet 15 s, sous 20 jetons par seconde sur 20 s de
  temps actif ou sous 10 sur 60 s réelles, il bascule, et le reste du tour va chez Scaleway. Témoins : /health (blocs
  `silence_s` et `debit`) et canary verts, 1 tour réel dont les 3 appels Mistral portent `premier_octet_s`
  (`results/demo/2026-11-25-b685-prod-temoins/RAPPORT.md`). Retour arrière : revert de `21a18aa8`. Surveillance : les
  bascules pour lenteur se comptent à part (B706).

- **Cerveau chez Mistral, Scaleway en secours appel par appel, depuis le 24/11 à 12h05 Paris** (`docs/prod/PROCEDURE-cerveau-mistral.md`,
  ordre 2026-11-24-0720, go de Matteo 15952, 15963 et phrase du 24/11 ; fusions de #350 `0289e080` et #351 `1b9f37f4`,
  déploiement Railway `68cdc6c8` par `railway up`, `src_v2_sha` 48e853905c25 inchangé ; `ORIENTIA_CERVEAU=mistral`,
  `ORIENTIA_CERVEAU_SECOURS=scaleway`). Pourquoi : 0,042 USD par question contre 0,106 chez Scaleway, aux mêmes jetons
  (B683). Témoins : /health et canary verts, 4 tours dont **1 à l'échéance** (Mistral lent à midi, 171 s sur un appel) ; Mistral gardé par Matteo (15986) après un 4e tour de 132,6 s (raisonnement de 23 000 jetons) ; prix réaliste à trafic clairsemé 0,074 USD par question, cache froid (B683)
  (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`) ; **surveillance de la semaine ouverte**, seuils (a) à
  (d) de la procédure, section 6. Un Mistral lent ou muet ne basculait pas (P1) jusqu'à B685, le 25/11. Retour arrière sans code : section 5.
  Site : Confidentialité « Mistral rédige, Scaleway en secours » (OrientAI_Platform #195, `5045ae81`).

Ce qui suit est l'état du 02/11, gardé pour la trace.

- **Prod : v2v (vérificateur en observation, tour de 210 s) depuis le 02/11 à 19h39 Paris** (`docs/verificateur/PROCEDURE-prod-v2v.md`,
  ordres 2026-11-02-1515, 1710 et 1820, go de Matteo 14073 ; merge de #307 `26e15aad`, déploiement Railway `8a7a980f`, `src_v2_sha
  e9f4e54923d4`, prompt, base et corpus de la v2t ; `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`). Le vérificateur note
  et n'agit plus : le premier brouillon est servi. Site : OrientAI_Platform #121 `dafafff6`, client 270 s, relais 300 s, badge
  « D'après N fiches officielles », phrases d'attente (B364), renvoi après arrêt (B365). Témoins : /health 9/9, canary vert, 1 tour réel du
  lanceur, chaîne Chrome de Jarvis (`results/demo/2026-11-02-v2v-prod-temoins/RAPPORT.md`). **Non établi : la chaîne entière sur un flux
  long, le tour réel le plus long par le navigateur dure 43 s. Non joués, garde de budget, décision de Jarvis : places en M1 MIAGE et
  campus de Londres.** Retour arrière : `ORIENTIA_VERIFICATEUR=actif` ou `ORIENTIA_ECHEANCE_S=120`, sans code, un déploiement chacune ;
  revert de `26e15aad` si la v2v est en cause (section 6 de la procédure).
- **v2t (lot Dauphine et F1), du 30/10 à 19h11 au 02/11 à 19h39 Paris** (`docs/prod/PROCEDURE-prod-v2t.md`, ordre
  2026-10-30-1840, go de Matteo 13908 ; merge de #303 `2a48941f`, déploiement Railway `e244b5f1`, `src_v2_sha
  f9853139b994`, prompt v10 `8c50fd5d2442`, base NEUVE `2e86c1b31161` / `47892be34907` dans
  `data/embeddings/base_c_20261030_v2t/`, corpus `feb4fb4806ed`) : 130 fiches `univ:` nées du site de Dauphine (valeurs
  « selon l'université », poursuites par année, métiers cités, capacité du site), alias MIDO, prompt v10. Cerveau
  Scaleway. Recette non concluante sur D1b seul, en prod en connaissance de cause. Témoins : /health 9/9, canary vert, 3
  tours réels (`results/demo/2026-10-30-v2t-prod-temoins/`). Défaut vu en prod : un id recopié à un crochet n'est pas
  désigné (B336 ; texte nettoyé par le front, OrientAI_Platform #120). Retour arrière : revert de `2a48941f` ET variable
  `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261029_v2s/`, d'un bloc (section 7 de la procédure).
- **v2s (P2), du 29/10 à 17h39 au 30/10 à 19h11 Paris** (`docs/prod/PROCEDURE-prod-v2s.md`, ordre 2026-10-29-1707, go de
  Matteo 13803 ; merge de #297 `32abb9bb`, déploiement Railway `2021cee0`, `src_v2_sha 6bc4f7b1fc4a`, prompt v8
  `6cc3df7891b4`, base NEUVE `a54f69f9a042` / `2384ae0c4182` dans `data/embeddings/base_c_20261029_v2s/`, corpus
  `a553acf4db99`) : couverture L4 (33 547 formations, formations spécifiques), chaînes de procédure, campus à
  l'étranger, bornes de l'ensemble. Cerveau Scaleway. Témoins : /health 9/9, canary vert, 3 tours réels
  (`results/demo/2026-10-29-v2s-prod-temoins/`). Retour arrière : revert de `32abb9bb` ET variable
  `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261028_v2r/`, d'un bloc (section 7 de la procédure).
- **v2r (P1), du 28/10 à 08h05 au 29/10 à 17h39 Paris** (`docs/prod/PROCEDURE-prod-v2r.md`, ordre 2026-10-28-0720, go de
  Matteo 13691 ; merge de #296 `90624c9f`, déploiement Railway `78416130`, `src_v2_sha bcfb243c8b67`, prompt v8
  `6cc3df7891b4`, base NEUVE `53587eaf2615` / `d85f7f1d4d0c` dans `data/embeddings/base_c_20261028_v2r/`, corpus
  `7854a6a1a048`) : couverture L3 (30 043 formations, 17 domaines : BTS, masters, licences et BUT, CPGE littéraires),
  filets B172 et B174 compris. Cerveau Scaleway. Témoins : /health 9/9, canary vert, 3 tours réels
  (`results/demo/2026-10-28-v2r-prod-temoins/`). Retour arrière : revert de `90624c9f` ET variable
  `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261026_v2p/`, d'un bloc (section 7 de la procédure).
- **Filets B172 et B174 en prod depuis le 27/10 vers 18h57 Paris** (SUCCESS constaté à 18h57:40) (`docs/prod/PROCEDURE-prod-filets.md`, ordre
  2026-10-27-1515, go de Matteo 13669 ; merge de #294 `fd84ccac`, déploiement Railway `90768cda`, `src_v2_sha`
  inchangé 1fdc4860dbb1) : garde de rendu (`src/api/garde_rendu.py`, jamais `</think>` ni un bloc « Sources » du
  modèle) et appel à Scaleway en flux (`src/api/flux_scaleway.py`, aucun octet pendant 15 s : bascule chez Mistral).
  Témoins : `results/demo/2026-10-28-filets-prod-temoins/RAPPORT.md`. Retour arrière : revert de `fd84ccac`, rien
  d'autre.
- **Prod : v2p depuis le 26/10 à 22h41 Paris** (`docs/prod/PROCEDURE-prod-v2p.md`, ordre 2026-10-26-2215, décision de
  Matteo 13581, go 13584 ; merge de #282 `f4d8b68f`, déploiement Railway `f36e44c1`, `src_v2_sha 1fdc4860dbb1`, prompt
  v8 `6cc3df7891b4`, base NEUVE `2389eda134b9` / `1fe4c7040102` dans `data/embeddings/base_c_20261026_v2p/`, corpus
  `d23a444806cd`) : domaine économie-gestion (lot 1) et liste d'outils compactée (L2 du lot vitesse ; L3 éteint).
  Cerveau toujours Scaleway. Banc de recette en échec sur D1a seul, en prod en connaissance de cause
  (`results/multiversion/2026-10-26_recette_v2p/RAPPORT.md`). Témoins : /health 9/9, canary vert, 3 tours réels
  (`results/demo/2026-10-26-v2p-prod-temoins/`). Retour arrière : revert de `f4d8b68f` ET variable
  `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261013_v2j/`, d'un bloc (section 7 de la procédure).
- **Cerveau servi par Scaleway depuis le 20/10 à 10h49 Paris** (`docs/prod/PROCEDURE-cerveau-scaleway.md`, ordre
  2026-10-20-1015, go de Matteo 13103 et 13104 ; merge de #280 `55296bc3`, déploiement Railway `3afb5d76` après la pose de
  `SCALEWAY_API_KEY` et `ORIENTIA_CERVEAU=scaleway` ; `src_v2_sha` inchangé `d10e3f72768e`, toujours la v2l). Le cerveau
  `glm-5.3` part chez `https://api.scaleway.ai` ; le filtre et l'embedding restent chez Mistral ; un appel refusé par
  Scaleway (5xx, 429, 423, 401, 403, réseau) est rejoué chez Mistral `zai-glm-5-3` (`src/api/cerveau.py`). Témoin :
  `/health`, bloc `v2.cerveau` (`actif`, `anomalie`, `sabotage`), et champ `cerveau` de la ligne de journal d'un tour ;
  la variable posée seule ne prouve rien. Témoins du 20/10 : 3 tours réels VERTS, 10 appels sur 10 servis par Scaleway
  (`results/demo/2026-10-20-eclaireur-scaleway/prod_scaleway.json`). Retour arrière : `ORIENTIA_CERVEAU=mistral` (un
  déploiement), ou revert de `55296bc3`.
- **Prod : v2l depuis le 13/10 à 22h40 Paris** (`docs/v2/PROCEDURE-prod-v2l.md`, ordre 2026-10-13-1305, go prod de
  Matteo 12398 puis 12404 ; merge de #271 `4f632b4f`, déploiement Railway `1cc32b76`, `src_v2_sha d10e3f72768e`, prompt
  v7.1 `e1c46652af9e`, base NEUVE `8f1827b322de` / `8b2cd7faadd4` dans `data/embeddings/base_c_20261013_v2j/`, corpus
  `d23a444806cd`) : routeur à trois niveaux (crise seule sur une phrase vitale ; encart d'aide complet ou doux ajouté
  par le code, aussi en `done.aide`), prompt v7.1, fiche « Comment je fonctionne » (gate Mistral FERMÉ, aucune
  `ORIENTIA_GATES_LEVES`), date calculée par le code. Témoins : /health 9/9, canary vert, 3 tours réels verts
  (`results/demo/2026-10-13-v2l-prod-temoins/`). Retour arrière : revert de `4f632b4f` ET variable
  `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261012_insertion/`, d'un bloc (section 7 de la procédure).
- **v1.1-fiches, du 13/10 à 12h55 au 13/10 à 22h40 Paris** (`docs/couverture/fiches_non_trouvees/`, ordre 2026-10-13-1117,
  go de Matteo 12275 puis go prod 12295 ; merge de #268 `28390b1a`, déploiement Railway `ee35e506`, étiquette
  `v1.1-fiches`, `src_v2_sha 43f463190956`, base `9b47dad5f5e5` / `5b35c7eeebe1`, prompt et corpus inchangés) : le plafond
  de 6 ne compte que les recherches (B74), sigles de diplôme tirés de la base (B75), commune tolérante qui propose
  (B76), coût dans `comparer` (B77). Code seul. Retour arrière : revert de `28390b1a`, rien d'autre. Avant, le même
  13/10 : B72 en prod à 09h12 (`docs/couverture/b72/`) puis gel v1 « corpus restreint » (`docs/LIMITES-v1.md`) ; le
  détail est dans REPRISE.
- **Lot « rendu propre », du 12/10 à 16h43 au 13/10 à 09h12 Paris** (`docs/couverture/PROCEDURE-prod-rendu.md`, ordre
  2026-10-12-1535, go de Matteo 12157 ; merge de #258 `c37a315c`, déploiement Railway `721aed21`, `src_v2_sha
  3a3fc50237e5`, base, prompt et corpus inchangés ; `docs/couverture/rendu/`) : le rendu écrit le nom de la fiche au lieu
  d'un trou (B28, B40, B51), absorbe les séparateurs entre marqueurs (B52), fusionne les blocs « Sources » (B20),
  étiquette d'étape juste sur une chaîne servie (B57). Code seul. Retour arrière : revert de `c37a315c`, rien d'autre.
- **Lot insertion, du 12/10 à 15h12 au 12/10 à 16h43 Paris** (`docs/couverture/PROCEDURE-prod-insertion.md`, ordre
  2026-10-12-1120, go de Matteo 12129 ; merge de #256 `43ed85d0`, déploiement Railway `6eafe1fe`, `src_v2_sha
  395490e8e6d1`, base NEUVE `9b47dad5f5e5` / `5b35c7eeebe1` dans `data/embeddings/base_c_20261012_insertion/`, prompt
  v6 ; `docs/couverture/insertion/`) : insertion des BTS santé par l'ancien BTS (prédécesseur), des BTS en apprentissage
  par InserJeunes CFA, chiffre national InserSup de la mention (licences, BUT, masters), raison mesurée du manque des
  masters (D-1). Toujours la v2i. Retour arrière : revert de `43ed85d0` ET variable `ORIENTIA_BASE_C_PATH` remise sur
  `base_c_20261012_passlas/`, d'un bloc (section 7 de la procédure).
- **Lot PASS/LAS, du 12/10 à 10h08 au 12/10 à 15h12 Paris** (`docs/couverture/PROCEDURE-prod-pass-las.md`, ordre
  2026-10-10-0815, go de Matteo 12076 ; merge de #254 `9b375eea`, déploiement Railway `6c5787eb`, `src_v2_sha
  1f5a81990e68`, base NEUVE `3b0cd297de49` / `38c6f29d2d17` dans `data/embeddings/base_c_20261012_passlas/`, prompt
  v6 ; `docs/couverture/pass_las/`) : chaîne d'une voie santé (PASS, LAS, kiné ; règles d'accès, places en 2e année,
  chiffres nationaux SIES), B47 dans le vérificateur, définition de L612-3, IV dans `lire_fiche` (non sélectives à taux
  d'accès sous 100 %). Toujours la v2i. Retour arrière : revert de `9b375eea` ET variable `ORIENTIA_BASE_C_PATH` remise
  sur `base_c_20261008_b16b17/`, d'un bloc (section 7 de la procédure).
- **Lot prépas, du 09/10 à 19h40 au 12/10 à 10h08 Paris** (`docs/couverture/PROCEDURE-prod-prepas.md`, ordre
  2026-10-09-1335, go de Matteo 12016 ; merge de #251 `5d5b92da`, déploiement Railway `b26c87ad`, puis `6de47062`
  relancé par Matteo le 10/10 à 20h48 après un problème de stockage sur le serveur (même commit), `src_v2_sha
  edd5e5192553`, base inchangée `943d7a1d9d2d` / `f6caa8588d94` dans `data/embeddings/base_c_20261008_b16b17/`, prompt
  v6 ; `docs/couverture/prepas/`) : chaîne d'une prépa (2e année, banques, écoles de SCEI citées, jamais un métier
  attaché à la prépa), données à plat dans `src/v2` sous `src_v2_sha`, B31 dans le code, accès des CS (B36). SCEI isolé
  dans `src/v2/prepas_scei_2025.json`, retrait en un geste (section 7 de la procédure). Toujours la v2i. Retour
  arrière : revert de `5d5b92da`, aucune variable.
- **Lot ménage des outils, du 09/10 à 11h39 au 09/10 à 19h40 Paris** (`docs/couverture/PROCEDURE-prod-menage.md`,
  ordre 2026-10-09-0820, go de Matteo 11968 ; merge de #249 `36814989`, déploiement Railway `128ad861`, `src_v2_sha
  088cfd5ed5d8`, base `943d7a1d9d2d`).
- **B26 et B30 (type `cs`, CS voisins, CS nommé, nature et durée d'un CS), du 09/10 à 08h00 au 09/10 à 11h39 Paris**
  (`docs/couverture/PROCEDURE-prod-b26-b30.md`, ordre 2026-10-08-1755, go de Matteo 11939 ; merge de #247 `d9742b76`,
  déploiement Railway `6e58755e`, `src_v2_sha 2d580ad92793`, base `943d7a1d9d2d`).
- **B16, B17, correctif 1 de B23 et suite du rebanc, du 08/10 à 17h40 Paris** (`docs/couverture/PROCEDURE-prod-b16-b17.md`,
  ordre 2026-10-08-1350 ; merge de #245 `21105ab4`, déploiement `5dca2f03`, `src_v2_sha 1f2ad237465a`, base
  `943d7a1d9d2d`). Retour arrière : section 6 de la procédure.
- **B15 (CAPES NSI), lot 4 (BTS et BUT d'informatique) et correctif 2, du 08/10 à 11h59 au 08/10 à 17h40 Paris**
  (`docs/couverture/PROCEDURE-prod-lot4.md`, ordre 2026-10-08-0820, go de Matteo 11836 ; merge `d10daf51`, déploiement
  Railway `7cc4141f`, `src_v2_sha 87e8d08850af`, base `0174aadc8313` (canonique `f33ec6d7e1e8`) dans
  `data/embeddings/base_c_20261008_lot4/`, prompt v6 inchangé). Toujours la v2i. Retour arrière : revert de `d10daf51`
  ET variable `ORIENTIA_BASE_C_PATH` remise sur `base_c_20261007_couverture/`, d'un bloc (section 6 de la procédure).
- **Couverture info et santé, lots 1 et 2, du 07/10 à 20h03 Paris au 08/10** (`docs/couverture/`, ordre
  2026-10-07-1611, go de Matteo 11795 ; merge `30c681f4`, déploiement Railway `0198c832`, `src_v2_sha 2c02078a5e79`,
  base `fd46fb1a0ff4` (canonique `77ab04b31eb8`) dans `data/embeddings/base_c_20261007_couverture/`, prompt v6
  inchangé). Toujours la v2i. Retour arrière : revert de `30c681f4` ET variable `ORIENTIA_BASE_C_PATH` remise sur
  `base_c_20261005_metiers/`, d'un bloc (`docs/couverture/PROCEDURE-prod-lots-1-2.md`, section 6).
- **Version v2i depuis le 07/10 à 15h59 Paris** (Métiers v0.6, sources citées par lien,
  `docs/metiers/CONTRAT-metiers-v06.md` ; go de Matteo 11753 ; merge `e22929fc`, déploiement Railway `f5a6a405`,
  `src_v2_sha 7f241fce98a1`, prompt v6 `733f41e451a5`, base inchangée `c44cb994d85e`). **Ce code ne sert que la v2i** :
  `ORIENTIA_V2_VERSION=v2h` refuse de démarrer ; retour arrière = revert du merge `e22929fc` (procédure :
  `docs/metiers/PROCEDURE-prod-v06.md`, section 6 ; l'ancien déploiement `8e7d565c` est retiré par Railway).
- **v2h du 05/10 à 20h52 au 07/10** (métiers du fil des maths, `docs/metiers/CONTRAT-metiers.md` v0.4 ter,
  délégation de Matteo 11567 ; back `8e7d565c`, merge `97413b24`, `src_v2_sha 1bcaad534375`, base `c44cb994d85e` dans
  `data/embeddings/base_c_20261005_metiers/`). La v2h = v2g + outil `metiers`, contrôle C5. Retour arrière : REPRISE,
  entrée du 05/10 à 20h52. Ce qui suit décrit la v2g puis la v2f.
- **v2g du 04/10 à 20h34 au 05/10** (fil des maths, F4 :
  `docs/debouches/fil_maths/CONTRAT-F2.md`, décision de Matteo 11375 ; back `53636b42`, `src_v2_sha 5433d6b5a824`,
  base `a49826ee3c9f` dans `data/embeddings/base_c_20261004_fil/`). La v2g = v2f + filtre `domaines`, outil `suites`,
  contrôle C4. Ce qui suit décrit la v2f (lot B « forme », `docs/forme/`), servie du 01/10 au 04/10.
  `https://orientia-api-production.up.railway.app` sert `/v2/answer/stream` (v2f : GLM 5.3, prompt v4, point d'accès
  Mistral UE). Le front Vercel le relaie depuis le 28/09. Témoin : `GET /health` (public), dont le bloc `v2` porte les
  empreintes que le canary exige (`docs/prod/empreintes_attendues.json`). Relu le 02/10 à 17:55Z, après le correctif
  des bachelors d'écoles d'ingénieurs : `version` v2f, `prompt_fichier_sha` 380505e5c9ff, `src_v2_sha` 54c2ee199c5c,
  base `338a2e7c6482` lue dans `data/embeddings/base_c_20261002/` (déploiement Railway 2a2fe9bb).
- **Lot du panneau en prod depuis le 02/10/2026** (`docs/panneau/`, go de Matteo 11191) : route de lecture
  `GET /v2/fiches` (bearer, 1 à 50 ids, aucun modèle) et trame `formations` v1.2 (`type`, `type_libelle`, `domaine`).
  Le cerveau mesuré ne change pas. Front : Vercel `dpl_5L1oQZYCU75Hvt7h7s5Usq1AtaMN` (panneau de fiche, « Mes
  possibilités »).
- **Retour arrière du lot du panneau : back et front ensemble** (back 669c5c42, front `dpl_7F7x4S81`), commandes dans
  `docs/panneau/CONTRAT-panneau.md`, section 9, et sur la PR #220. Derrière lui, celui du lot B (back 669d3974, front
  `dpl_F8av`, `docs/forme/CONTRAT-forme-lotB.md`, section 7).
- **Le v1 est retiré depuis le 01/10/2026** (lot 3, décision de Matteo 11043, PR #211) :
  - `/answer` et `/answer/stream` rendent 410 ;
  - le serveur ne charge plus le pipeline v1, et ne construit aucun client Mistral hors UE.
  - Le code du v1 (`src/rag/`) reste : le v2 en garde le filtre de sujet, et les bancs le rejouent.
  - Les fichiers du v1 sur le volume restent jusqu'au 31/10.
- **Chantier mise en prod : CLOS le 01/10/2026.** Détail et témoins : `results/jarvis_analyse_2026-09-05/REPRISE.md`.

## 2. Par où reprendre

1. `results/jarvis_analyse_2026-09-05/REPRISE.md` : journal de reprise, le plus récent en haut.
2. `docs/cerveau/README.md` puis `docs/cerveau/CONTRAT-cerveau.md` : le plan du cerveau v2 (fait foi en cas d'écart) ;
   `docs/forme/` pour la forme des réponses (contrat et rapport du lot B).
   `docs/panneau/` pour le lot du panneau (fiche en panneau, « Mes possibilités », route `GET /v2/fiches`).
3. `docs/prod/` : contrat de la mise en prod, interface back/front, mesures.

## 3. Carte du dépôt

| Chemin | Contenu |
|---|---|
| `src/api/` | serveur FastAPI : `/health`, `/v2/answer/stream` (le v2), `/answer` et `/answer/stream` en 410 depuis le lot 3 |
| `src/v2/` | cerveau v2 : pipeline 4 étages, outils, profil, vérificateur, mémoire des conversations |
| `src/base_c/` | outils de la base SQLite C (`data/processed/base_etape_c.sqlite`, hors git) |
| `src/rag/` | pipeline v1 ; le v2 en garde le filtre de sujet (`ScopeClassifier`) |
| `src/eval/` | instruments de mesure (`multiversion` = lanceur des bancs, gates F, G5, G6) ; le v2 en importe des modules |
| `src/collect/` | construction de la donnée (`python -m src.collect.pipeline_donnee`) |
| `data/procedures/` | corpus de procédures sourcées de l'étape 6 (suivi) |
| `docs/cerveau/`, `docs/prod/`, `docs/forme/` | contrats vivants ; `docs/archive/` : l'historique d'avril à juillet |
| `results/` | rapports et traces de chaque banc |

## 4. Fichiers porteurs (ne pas modifier sans contrat)

- `docs/cerveau/etape*/prompt_conseiller_v*.txt` et `docs/cerveau/forme/prompt_conseiller_v4.txt` (le prompt de
  prod) : **lus par le code** (`src/v2/prompt.py`, dictionnaire `CHEMINS`), sha256 figés ; un octet changé et le v2
  refuse de démarrer. Le prompt v2.1 est refusé (Matteo, 10889).
- **Tout prompt lu au démarrage doit figurer dans le `Dockerfile` (COPY) ET dans le `.dockerignore` (ligne `!chemin`)**.
  `prompt.py` lit tous les prompts de `CHEMINS` à l'import : un seul fichier absent de l'image coupe tout le v2
  (incident du 01/10, 9 min 18 s, REPRISE entrée de 20h15). `tests/api/test_image_prompts.py` le garde pour les
  prompts de `CHEMINS`, et pour eux seulement ; les autres fichiers lus au démarrage n'ont pas été inventoriés contre
  l'image (non vérifié). Les
  tests lisent le dépôt, pas l'image : le témoin reste une image construite qui démarre (`docker build` puis `/health`).
- `data/processed/formations.json` (sha `2e4276e6155b`) : corpus de la prod v1, ne pas toucher.
- `data/processed/base_etape_c.sqlite` : empreinte canonique `3e14bdda5f3d` (fichier `76d1a9dd51df`) depuis les
  domaines, marche M1, en prod depuis le 03/10 à 15h04 (`docs/domaines/m1/`, merge b51087c6, déploiement
  e66ef565, volume `base_c_20261003_m1/`) ; avant `8d8779ae7e31` (socle des
  débouchés, `docs/debouches/socle/`, en prod le 03/10) et `6e6200d75985` (correctif des bachelors du 02/10) ;
  reconstruite par `python -m src.collect.pipeline_donnee`.
- `prompts/persona_conseiller_v1.txt` : lu par `src/agents/hierarchical/empathic_agent.py`.
- **Reconstruire la base C : le corpus d'entrée d'abord.** `python -m src.collect.base_etape_c` lit par défaut
  `data/processed/formations_etape_b2.json`, qui peut différer de celui de la base servie (un worktree du 13/10 avait
  116ea8... au lieu de 034c48...) : la base reconstruite perd alors des faits sans erreur. Lire `entrees.corpus` du
  manifeste de la base servie, passer ce fichier en `--corpus`, et prouver par un diff table par table
  (`docs/v2/mesures/diff_bases.py`) que seuls les ajouts voulus apparaissent.
- `docs/sprint10-E-raw-results-2026-04-29.jsonl` et 3 autres `.jsonl` de `docs/` : lus par des tests et des scripts
  (`docs/prod/mesures/inventaire_menage_2026-09-28.md`, section 3). Un test ignoré parce que son fichier a bougé est un
  faux vert.
- Empreinte du cerveau mesuré au re-banc du lot B (v2f) : `src_v2_sha 54c2ee199c5c` (`docs/forme/RAPPORT-forme-lotB.md`,
  `docs/prod/empreintes_attendues.json`) ; la changer, c'est servir autre chose que ce qui a été mesuré. Celle de
  l'étape 5 (v2e5, `e7a56e1904ce`) n'est plus servie.

## 5. Tests

```bash
cd ~/projets/clairiere/worktrees/moteur-<nom> && .venv/bin/python -m pytest tests/ -q   # hors ligne par défaut
ORIENTIA_TESTS_RESEAU=1 .venv/bin/python -m pytest tests/...        # adhésion : appels réels (Haiku, Mistral), payants
```

- Mesure du 28/09, réseau coupé (`unshare -rn`) : 3 812 réussis, 44 ignorés, 0 échec, 74 s.
- Sans adhésion, aucun test n'appelle le réseau ni ne lit `.env` ; `tests/test_hors_ligne.py` le garde.
- `OFFLINE_JUDGE_TESTS=1` (posée par la CI) l'emporte toujours sur l'adhésion.
- Chaque garantie livrée a son test de falsification (levier `ORIENTIA_SABOTAGE_*`, jamais posé en prod).
- Références hors dépôt : lues par `src/chemins.py` seulement (`CLAIRIERE_REF`, défaut `~/projets/clairiere/ref`).
  Absente en local, le test échoue ; en CI GitHub, il est sauté et compté en fin de run (`tests/references.py`).

## 6. Mesurer (bancs, juge, budget)

- Lanceur : `python -m src.eval.multiversion run|juger|rapport` ; versions dans `src/eval/multiversion/versions/`.
- Chaque étape : contrat écrit avant le code, règle de décision, budget, gates (F, G5, G6), rapport dans `results/`.
- **Aucun banc payant, aucun juge, aucun rejugement sans go de Matteo relayé par Jarvis.** Le juge tourne en `claude -p`
  par un `judge_v2/juge_stdin.sh` écrit dans le dossier du tag (ex. `results/multiversion/2026-09-26_v2e4/`), qui
  refuse une `ANTHROPIC_API_KEY` dans l'environnement.
- Ne jamais sourcer `.env` dans un shell : il contient des clés. La version v2 lit seulement `MISTRAL_API_KEY`.

## 7. Prod et déploiement

- Tout geste de prod (Railway, Vercel, variables, volume, déploiement) se fait sur go de Matteo, par Jarvis ou sur
  délégation nommée. Plan et témoins : `docs/prod/CONTRAT-prod.md`.
- Une seule instance et `--workers 1` : la mémoire des conversations du v2 vit dans le processus.
- Lancer Claire en local à l'identique de la prod : `scripts/run_api.sh --comme-prod` depuis `~/projets/clairiere/moteur`
  (reflet de la prod, règle du 28/11). Au démarrage hors Railway, la garde de version (`src/api/garde_version.py`)
  journalise commit, branche, base, et avertit si la branche n'est pas `main` ou si une empreinte ou un réglage
  diffère du `/health` de prod.
- Canary : `.github/workflows/canary-answer.yml` lit `/health` et compare le bloc `v2` à
  `docs/prod/empreintes_attendues.json` (le v1 n'est plus vérifié depuis le lot 3) ; rouge s'il n'est pas armé, et rouge
  si le contrôle de clé (bloc `mistral_cle`) dit la clé Mistral refusée.
- **Ce qui fait déployer une fusion sur `main`, mesuré le 01/12** (`railway deployment list --json` et
  `gh api repos/<dépôt>/commits/<sha>/check-runs`, lus le 01/12 vers 12h20, ordre 2026-12-01-1205). Chaque fusion crée
  un déploiement Railway, qui est ensuite :
  - sauté, « CI check suite failed », quand la CI GitHub du commit échoue : fusions de #361 (a8f8cbfe, 28/11), #364
    (ca577030, 30/11) et #368 (71c8bdff, 30/11), pytest en échec sur les trois (raison de l'échec non lue) ;
  - sauté, « No changes to watched files », quand aucun commit apporté par la fusion ne touche un fichier surveillé :
    #366, #367, #369, #372, #375, qui ne touchent que `docs/`, `results/` et `CLAUDE.md` ;
  - lancé sinon, après la CI : #371 (c9ede76b, 407acece, remplacé 28 s après par le `railway up` fedc95b9), #374
    (169226ec, 5d4650bb SUCCESS) et #373 (78986780, e152fad3 SUCCESS, même code redéployé). La tête de #373 ne changeait
    que `docs/couverture/BACKLOG.md`, mais sa branche portait une fusion de `main` (3e1dc86f) dont le diff touchait
    `src/` et `tests/`.
  - **Non établi** : la liste des fichiers surveillés (réglage du service Railway, aucun `railway.json` dans le dépôt)
    et la règle exacte de comparaison. Ce qui précède est l'accord des 11 fusions avec la lecture « chaque commit apporté,
    contre son premier parent ».
- Conséquences :
  - une fusion à CI verte qui touche `src/` EST le geste de prod : base au volume et variable (`--skip-deploys`) AVANT
    la fusion, jamais après ;
  - une PR de documents peut redéployer si sa branche contient une fusion de `main` : recréer la branche depuis `main`
    plutôt que d'y fusionner `main`, sinon prévenir que la fusion redéploiera ;
  - les procédures qui disent « la fusion ne déploie pas » (`docs/catalogue/apres-prepa/PROCEDURE-prod-lot-a.md`,
    `docs/catalogue/revue/PROCEDURE-prod-moteur-relecture.md`, `docs/catalogue/v3b/PROCEDURE-prod-v3b.md`,
    `docs/catalogue/train1/PROCEDURE-prod-train1.md`, `docs/memoire/PROCEDURE-prod-v2w.md`,
    `docs/fiabilite/b685/PROCEDURE-prod.md`) le disaient d'une CI en échec ou qui ne démarrait pas, à leur date (non
    revérifié ici) : historique, à ne pas recopier.
- `railway up` d'un export, lancé hors de son dossier : `railway up <export absolu> --path-as-root -p <projet> -e
  production -s orientia-api --ci`. Sans `--path-as-root`, l'archive part avec la racine du dossier courant et le build
  échoue (a10a635f, 01/12, `docs/prod/2026-12-01-verite-b784/RAPPORT.md`, section 4). La forme avec l'option n'a pas
  encore été jouée.
- Les exports de retour arrière vivent dans `~/projets/clairiere/ref/`, sur ce PC seulement (B807). Relire leur
  `sha_src_v2` avant de s'en servir.
- Moniteurs externes (UptimeRobot) : ils cherchent `"v2":{"ok":true,` et `"mistral_cle":{"actif":true,"ok":true,` dans
  le JSON brut de `/health`. Ne pas changer l'ordre des clés de ces blocs : `tests/api/test_lot3_retrait_v1.py` le garde.

## 8. Git

- Branches `feat/`, `fix/`, `chore/`, `docs/` ; commits conventionnels ; jamais de push sur `main`, merge par
  `gh pr merge` après go de Matteo relayé par Jarvis, tête vérifiée.
- Commits étroits (`git add <chemins>`). Toute opération sur `.git` (réécriture, suppression de branche ou d'étiquette,
  remote) s'annonce avant au peer.
- Branches non mergées : archivées en étiquettes `archive/<nom>` (27 au 28/09), puis supprimées.
- PR empilée : re-cibler sa base sur `main` avant de la merger (4 PR mergées dans une autre branche n'ont jamais atteint
  `main`).

## 9. Confidentialité

Dépôt **public** (`matjussu/OrientAI`) depuis le 04/12/2026 vers 12h18 UTC, par décision de Matteo (16494 : « pour les
repo en public c'est moi, ne touche pas »). Historique : public jusqu'au 28/09/2026, privé du 28/09 (go 10964) au
04/12. Dernier scan gitleaks connu de l'historique : 28/09 (Jarvis, `docs/prod/CONTRAT-prod.md`) ; les commits suivants
n'ont pas été scannés.

- La visibilité est l'affaire de Matteo seul : aucun agent n'y touche.
- Tout ce qui est poussé est lisible par tous, commits, textes de PR et extraits de journaux compris. Aucun secret,
  aucune donnée personnelle. D'un journal de prod, ne citer que des comptes et des durées : jamais un `request_id`,
  jamais le texte d'un élève.
- Relire `gh repo view --json visibility` avant un push n'est plus une garde : la règle ci-dessus vaut quelle que soit
  la visibilité, puisque le dépôt est public.

## 10. Historique

L'état d'avril à juillet (Run F+G, matrice 7 systèmes, stratégie V2 et RAFT, observabilité Langfuse et Ragas de mai,
ADR-001 à 015) est dans `docs/archive/` et `docs/DECISION_LOG.md` (60 ADR, jusqu'à ADR-066). Ce n'est plus la méthode.
