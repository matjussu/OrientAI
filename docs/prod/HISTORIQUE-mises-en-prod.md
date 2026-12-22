# Historique des mises en prod du moteur

Déplacé mot pour mot de la section 1 du `CLAUDE.md` du dépôt le 22/12/2026 (lignes 69 à 211, puis 217, à `1a60139b`), pour
qu'il ne soit plus chargé à chaque session. Le plus récent en haut. Ce journal s'arrête à la v2v du 02/11/2026 ; les mises en
prod suivantes sont dans la section 1 du `CLAUDE.md` et dans les procédures de chaque lot (`docs/`). Rien ici ne décrit l'état courant : le lire sur
`/health` et dans `docs/prod/empreintes_attendues.json`.

---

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
- **Chantier mise en prod : CLOS le 01/10/2026.** Détail et témoins : `results/jarvis_analyse_2026-09-05/REPRISE.md`.
