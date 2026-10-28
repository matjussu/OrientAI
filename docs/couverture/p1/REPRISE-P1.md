# Point de reprise de Claudette 2 : train P1 (v2r), 28/10/2026

> **Clos le 28/10 à 08h05 Paris : la v2r est en prod** (fusion de #296 `90624c9f`, déploiement `78416130`, filets
> compris ; `results/demo/2026-10-28-v2r-prod-temoins/RAPPORT.md`). PAUSE demandée par Matteo, aucun ordre actif ;
> prochain chantier probable : le vérificateur des chiffres dans P2 (proposé, pas ordonné). Point de reprise à jour :
> `results/jarvis_analyse_2026-09-05/REPRISE.md`, entrée du 28/10. Ce qui suit est l'état d'avant, gardé tel quel.

Écrit avant un /clear, à la demande de Jarvis, après le go de Matteo 13691 (mise en prod de P1 et fusion de #295).
**Aucun geste de prod n'a été fait.** Tout ce qui suit a été relevé le 28/10 (commandes citées) ; ce qui n'est pas
relevé est marqué « à vérifier ».

## 1. Où on en est

- **Ordre 2026-10-27-1915 livré** (order-done envoyé à Jarvis) : la v2r, version P1 qui sert la base L3.
- **Recette P1 : réussie selon la règle** (`results/multiversion/2026-10-28_recette_v2r/RAPPORT.md`), K7 du banc éco
  (Dauphine) inscrit « rouge, cause hors P1, mesurée » (avenant 13). D1a 1 erreur contre 3 pour la v2p ; D1b tenu après
  rejeu ciblé ; D2 à D9 tenus. Coût du train : 13,617471 USD sur 20,20.
- **PR #296** (`feat/v2r-moteur-p1` vers `feat/couverture-l3-licences-but`), brouillon, tête
  `ea31d5ab28f8bc3ddac178047c1e62382d6703ff` avant ce fichier, CI « pytest deterministe » verte, description à jour
  (`gh api -X PATCH`, car `gh pr edit` échoue sur ce dépôt : erreur GraphQL « Projects (classic) »).
- Empreintes de la v2r (`ATTENDU_V2R`, `docs/prod/empreintes_attendues.json` de la branche) : version `v2r`,
  `src_v2_sha` **bcfb243c8b67**, prompt v8 **6cc3df7891b4**, corpus **7854a6a1a048**, base fichier **53587eaf2615**,
  canonique **d85f7f1d4d0c**.

## 2. La chaîne de PR (relevée par `gh pr view` le 28/10)

| PR | Branche | Base | État | Tête |
|---|---|---|---|---|
| #289 | feat/couverture-l0 | main | MERGED | 920808bd |
| #290 | feat/couverture-l1-bts | main | brouillon | d8199e38 |
| #291 | feat/couverture-l2-masters | feat/couverture-l1-bts | brouillon | e694b41f |
| #293 | feat/couverture-l3-licences-but | feat/couverture-l2-masters | brouillon | 258d461a |
| #296 | feat/v2r-moteur-p1 | feat/couverture-l3-licences-but | brouillon | ea31d5ab |
| #295 | docs/filets-temoins | main | prête, MERGEABLE | eaea9224 (docs seulement) |

#296 contient tous les commits de #290, #291 et #293. Règle du dépôt (CLAUDE.md, section 8) : une PR empilée se
re-cible sur `main` avant d'être fusionnée (4 PR fusionnées dans une autre branche n'ont jamais atteint `main`).

## 3. PIÈGE PRINCIPAL : la branche de la v2r ne contient pas `main`

Relevé le 28/10 : `git merge-base --is-ancestor fd84ccac HEAD` est faux, `origin/main` = **fd84ccac**. Manquent à la
v2r : les **filets B172 et B174 en prod depuis le 27/10** (`src/api/garde_rendu.py`, `src/api/flux_scaleway.py`,
`src/api/cerveau.py`, `src/api/v2.py`, leurs tests), et la clôture du chantier vitesse 2 (#292). Conséquences :
- **la recette a été mesurée sans les filets** (chez Mistral : le flux Scaleway de B172 ne joue pas ; la garde de rendu
  B174 n'était pas là). Fusionner `main` dans la branche avant la prod est obligatoire, sinon la prod perdrait les
  filets ;
- `src_v2_sha` ne bouge pas (les filets sont dans `src/api`, pas `src/v2`) : à revérifier après la fusion ;
- simulation `git merge-tree --write-tree --name-only HEAD origin/main` (rien écrit) : `src/api/v2.py` se fusionne
  seul ; **conflits** dans `docs/couverture/BACKLOG.md` (sections ajoutées en fin des deux côtés) et
  `results/jarvis_analyse_2026-09-05/REPRISE.md`. À résoudre en gardant les deux ;
- à vérifier après la fusion : `docs/prod/empreintes_attendues.json` (version v2r, ma ligne) et
  `docs/prod/vecteurs_sse_v2.json` (« version » v2r dans les 6 trames `done`) ne reviennent pas à v2p ; tests api,
  `test_v2r_p1.py`, `test_corpus_v2.py` ; CI verte.
- La fusion de `main` dans la branche est une opération sur `.git` d'une branche partagée : l'annoncer au peer avant
  (règle 12).

## 4. Base L3 à déployer

- Fichier : `/home/matteo_linux/projets/OrientIA-wt-vitesse2/data/processed/base_etape_c.sqlite`, **364 068 864 octets**,
  sha256 **53587eaf261573a97067fac14acd964d7d10761675f93ab47994908364c09e12** ; manifeste
  `.../data/processed/base_etape_c.manifest.json`, **1 300 037 octets**, sha **1fcc3e7a0a9f**. C'est CE fichier qui a
  servi à la recette : jamais une base reconstruite (le sha du fichier ne se reproduit pas d'une construction à l'autre).
  Copie lue en lecture seule depuis le scratchpad de Claudette 1 (`.../812a0fe3-.../scratchpad/l3/c6/`).
- Base v2p gardée à côté : `data/processed/base_etape_c_v2p.sqlite` (2389eda134b9) ; sert aux tests de décor.
- **Ne rien écrire dans `data/embeddings/` de ce worktree** : c'est un lien vers le worktree de la v2m
  (`~/projets/OrientIA-wt-v2m/data/embeddings`). J'y ai copié la base par erreur le 27/10, retirée aussitôt.
- Chemin proposé sur le volume (à décider) : `/base_c_20261028_v2r/` ; variable
  `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite`.
- Non établi : un upload de 364 Mo en une fois (68 Mo passés le 13/10, 103 Mo le 26/10, jamais plus) ; la place du
  volume (1 682 Mo sur 5 000 relevés le 26/10, plus la v2p : à relever) ; la mémoire du service Railway (B184 : 260 Mo
  pour le processus des outils sur une base de 394 Mo le 27/10, limite du service non relevée).

## 5. Ce que la procédure de la v2p impose (`docs/prod/PROCEDURE-prod-v2p.md`, à décliner en PROCEDURE-prod-v2r)

1. **État relevé avant le go, lecture seule** : `/health` (v2p 1fdc4860dbb1, 6cc3df7891b4, 2389eda134b9 / 1fe4c7040102,
   d23a444806cd, cerveau Scaleway) ; noms des variables et valeur de `ORIENTIA_BASE_C_PATH` seulement ; déploiement
   actif ; volume ; `origin/main` ancêtre de la tête ; PR MERGEABLE et CI verte sur la tête ; dépôt PRIVATE ; aucun tour
   en cours ; hors des minutes :15 à :35 (canary à :23). `P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s
   orientia-api` (projet non lié), placé avant la sous-commande pour `railway volume`.
2. **PR** : titre et description réécrits pour la prod par `gh api -X PATCH`, `gh pr ready`, CI verte.
3. **Témoin d'image, gratuit, avant tout geste Railway** : `git archive <tête>` puis `docker build`, conteneur
   `--network none`, clé factice, base L3 et manifeste montés au futur chemin : positif 9 clés sur 9 ; **négatif** avec la
   base de prod v2p : refus « ce n'est pas le cerveau mesuré ». C'est ce refus qui impose le déploiement unique
   (variable et fusion ensemble). Le corpus a changé (fiche, index) : l'image copie `data/procedures/` (Dockerfile).
4. **Base sur le volume** : commandes seules et littérales (chemins absolus), sha avant l'upload, upload de la base et
   du manifeste, puis tailles et **sha relus sur le volume** (download), aucun déploiement nouveau.
5. **Variable puis fusion, un seul déploiement** : `railway variables ... --set ORIENTIA_BASE_C_PATH=... --skip-deploys`,
   aussitôt `gh pr merge --merge --match-head-commit <sha complet>` ; suivre `railway deployment list` jusqu'à l'état
   final SUCCESS (le montage du volume a pris 11 min le 26/10). Un build en échec laisse servir l'ancien avec
   l'ancienne variable : retour arrière.
6. **Témoins après déploiement** (budget à fixer, 0,50 USD en v2p) : `/health` égal aux empreintes de `main` ; canary
   (`gh workflow run canary-answer.yml`) vert sur le sha de la fusion ; 3 vraies questions servies par Scaleway (lanceur
   `results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py`, à copier pour la v2r ; proposer une question d'un domaine
   neuf, un BTS par exemple) ; lignes de journal (une par tour, version v2r, Scaleway, jetons du 1er appel) ; réponses
   relues en entier ; `/health` encore après.
7. **Retour arrière, un déploiement aussi** : revert de la fusion ET `ORIENTIA_BASE_C_PATH` remise sur
   `data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite`, ensemble (la v2p refuse la base L3 et inversement). À
   jouer à sec avant (clone jetable, `git revert -m 1`, arbre identique à `main`).

## 6. Autres pièges connus

- **Ouverture** : avec 30 043 formations, toute lecture de la vue récursive `rangement_lu` par fiche est à proscrire
  (175 s à l'ouverture avant B230). Mesure du 28/10 : ouverture des outils 3,0 s ; le contrôle d'empreinte hache en plus
  les 364 Mo de la base au démarrage (durée non mesurée en prod).
- **La fiche « Comment je fonctionne »** cite 29 649 formations ; le démarrage refuse une base dont le compte diffère
  (12283). Toute nouvelle base change ce compte : fiche, corpus et index à refaire (index : 0,0084 USD le 28/10).
- **pytest** : un fichier à la fois, `--basetemp` dans le scratchpad, vidé ; `test_domaines` et `test_socle_debouches`
  écrivent 6,5 et 7 Go (pas joués) ; disque C: arrêt sous 15 Go (20 Go libres le 28/10) ; RAM 5,9 Go.
- **`pgrep -f` sur un motif présent dans sa propre ligne de commande** tue son propre shell (fait le 28/10) : `pgrep`,
  lire la liste, `kill` du PID nommé.
- **Plafond d'un banc** : la garde s'arrête si total + marge (0,42) dépasse le plafond ; un plafond doit valoir au moins
  coût attendu + marge (arrêt du banc éco le 28/10, avenant 12).
- **Bancs** : `railway run` hérite de `ORIENTIA_CERVEAU=scaleway` et de la base de prod ; toujours passer
  `ORIENTIA_CERVEAU=mistral`, `ORIENTIA_BASE_C_PATH`, `ORIENTIA_V2_VERSION`, `ORIENTIA_DATE_FIGEE` explicitement.
- **Claudette 1** travaille sur `feat/couverture-l4-specifiques` (L4, train P2), empilée sur L3 : intersection avec moi
  dans `docs/couverture/BACKLOG.md`, `src/collect/inclusion.py` (hunks distincts) et `tests/test_inclusion_l0.py`
  (mêmes tests de transition) ; conflit attendu au rebase de L4 sur P1, signalé à Jarvis.

## 7. Ce qui reste ouvert après la prod

B240 (priorité haute P2 : recherche par commune qui exclut les campus à l'étranger, Dauphine), B201 suite (priorité P2 :
MEEF 1er degré vers professeur des écoles), B235 (phrase fixe des écoles spécifiques à retirer en P2), B241 à B244,
B232 et B236 ; relectures de données de L1 à L3 restées ouvertes (B201, B210, B211, B213, B214, B216, B217).
