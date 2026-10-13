# Fiches non trouvées : correctifs v1, étape 2 (ordre 2026-10-13-1117)

Go de Matteo 12275 (M1, M2, M3, M4), relayé par Jarvis. Branche `fix/fiches-non-trouvees` (main 62e3d0f6 plus le
diagnostic 9459fac2). Mécanismes seulement : ni prompt, ni modèle, ni filtre de sujet, ni base. Aucun appel payant à ce
stade. Diagnostic : `DIAGNOSTIC.md`.

## 1. Ce qui change

| | Correctif | Fichiers | Levier de falsification (`ORIENTIA_SABOTAGE_V2`) |
|---|---|---|---|
| **M1 (B74)** | Le plafond de 6 ne compte que les recherches exécutées sans erreur ; `mettre_a_jour_profil` et les appels en erreur sont gratuits, **au plus 4 par message** (`GRATUITS_MAX`), au-delà ils recomptent. La valeur 6 est inchangée | `src/v2/pipeline.py` | `plafond_compte_tout` |
| **M2 (B75)** | Sigles de diplôme tirés de la base par `python -m src.collect.sigles_base src/v2` vers `src/v2/sigles_base.json` : 52 sigles (« forme longue (SIGLE) »), PCSI et ISI écartés et tracés (écrits seuls dans plus d'intitulés que leur forme longue : PCSI 139 CPGE contre 8 licences) ; `termes()` ajoute la forme longue, le sigle reste une lecture, la table relue à la main garde la main | `src/collect/sigles_base.py`, `src/v2/sigles_base.json`, `src/v2/outils.py` | `sigles_base_ignores` |
| **M3 (B76)** | `trouver_commune` et l'erreur d'homonymie **proposent** aussi les communes au nom composé qui accueillent des formations (« Clermont » : Clermont-Ferrand, à côté des 4 homonymes) ; un complément de lieu écrit par l'élève (« Saint-Denis de La Réunion ») désigne la commune s'il est seul à la désigner. Un homonyme sans complément reste une erreur qui demande de préciser | `src/v2/outils.py` | `commune_stricte` |
| **M4 (B77)** | `comparer` rend par défaut les droits d'inscription et les frais de scolarité (par an, du cycle) ; une ligne n'est écrite que si l'une des fiches porte la notion | `src/v2/outils.py` | `comparer_sans_cout` |

Garde-fou de M1, mesuré avant d'être posé : sur 1 170 tours v2 archivés, au plus 3 appels de profil ou en erreur dans
1 169 tours, 5 dans 1 ; au plus 8 appels au modèle par tour. Sans borne, un modèle qui boucle sur des appels en erreur
atteindrait `MAX_APPELS_MODELE` (14), c'est-à-dire la panne du tour ; avec 4, un message exécute au plus 10 outils.

Les fonctions de M3 ont d'abord été écrites dans `src/base_c`, hors du périmètre de `src_v2_sha` ; elles ont été
ramenées dans `src/v2` (commit 9006c735) pour que l'empreinte lue par `/health` et le canary couvre ce code.
`src/base_c` est identique à main.

## 2. Preuves

- **Tests** : `tests/test_fiches_non_trouvees.py`, 16 tests, écrits avant le code et vus rouges pour la bonne raison
  (M1 : 4 lectures au lieu de 6 ; M2 : MIASHS 0 fiche, STAPS sans psup:48327 ; M3 : pas de Clermont-Ferrand, Saint-Denis
  de La Réunion introuvable ; M4 : pas de « 11780 euros »). Chaque mécanisme a son test de falsification : levier posé,
  le comportement de main revient. Suite complète : **4 683 réussis, 51 sautés, 0 échec** (worktree avec la base 9b47
  et les données brutes copiées).
- **Rejeu à l'octet** (`rejeu/`, sortie `out/rejeu_compare.txt`) : 1 676 appels d'outils archivés uniques
  (`results/**/*.jsonl`, tous les outils hors `chercher_connaissance` et `mettre_a_jour_profil`), rejoués sur
  `git archive` de main et sur la branche, base 9b47. Les classes « peut changer » sont écrites AVANT le rejeu
  (`rejeu/inventaire.py` : M2 = un mot d'argument est un sigle de la table, M3 = commune sans correspondance exacte
  unique ou `trouver_commune`, M4 = `comparer` sans champs).
  - **1 621 identiques à l'octet, 55 changés, 0 hors de leur classe.**
  - M4 : 26 changés sur 26, uniquement des lignes ajoutées (coût et légende de sa source).
  - M3 : 3 changés sur 16 classés : « Clermont » (Clermont-Ferrand proposé), et les deux appels « Saint-Denis de La
    Réunion » de V-MAT-10.0, d'erreur à résultat (3 et 9 fiches).
  - M2 : 26 changés sur 39 classés, tous en gain de fiches. Des fiches « perdues » apparaissent dans 5 appels, tous
    **nationaux sans lieu** et à liste tronquée (« MIASHS », « STAPS ») : plus de fiches correspondent, l'extrait de 10
    ou 20 change, et l'outil le dit (« liste tronquée »). Aucune recherche localisée ne perd une fiche.
  - Le rejeu de la tête 9006c735 est identique à l'octet à celui d'avant le déplacement des fonctions de M3.
- **Empreinte** : `src_v2_sha` **43f463190956**, relevé sur `git archive` de 9006c735 ; témoin : la même fonction
  redonne 027528e40667 sur `git archive` de main 62e3d0f6. `src/api/v2.py` (`ATTENDU`) et
  `docs/prod/empreintes_attendues.json` à jour ; base, prompt et corpus inchangés, aucune variable.
- **Témoin d'image** (13/10, après libération de C: par Matteo 12291 : 23 Go libres, 23 Go encore après le build ; sonde
  toutes les 10 s pendant le build) : image construite sur `git archive` de 5c167f81 ; conteneurs `--network none`, clé
  factice, base 9b47 et son manifeste 808dc9d7c688 montés en lecture seule à
  `data/embeddings/base_c_20261012_insertion/`, `docs/prod` de la branche en `/attendu`.
  - **Positif** : `temoin_image.py health` : `/health` égal à l'attendu sur **9 clés sur 9** (`src_v2_sha` 43f463190956,
    `ok` vrai) ; `temoin_image.py correctifs` : les 6 cas verts dans l'image (M1, M2 MIASHS et STAPS, M3 Clermont et
    Saint-Denis de La Réunion, M4 coût de l'ISRP), et les 4 leviers rougissent.
  - **Négatif** : même image, même base, `src/v2/outils.py` de main 62e3d0f6 monté par-dessus : `v2.ok` faux, « ce n'est
    pas le cerveau mesuré : src_v2_sha = 3e5b9e804963 au lieu de 43f463190956 ». Un code autre que celui mesuré ne
    démarre pas.
  - Conteneurs et image retirés après le témoin.
- **Témoins réels** (accord de Jarvis, garde 0,30 USD ; `results/multiversion/2026-10-13_temoins_fiches/`, code
  3e3edbd2, `src_v2_sha` 43f463190956, base 9b47) : 2 tours, 0 erreur, **0,180 USD facturés**.
  - V-INF-06.0 (M1) : 7 outils exécutés (le profil et 6 recherches), plafond non atteint ; le 7e appel
    (`chercher_formations` à Villeurbanne) aurait été refusé sous l'ancien compte. Non discriminant sur le défaut
    d'origine : cette fois le modèle a lu psup:8343 dès le 5e appel, ce qui serait passé avant aussi.
  - V-SAN-12.0 (M3) : le modèle a pris de lui-même « Clermont » pour Clermont-Ferrand, sans appeler `trouver_commune` ;
    PASS et LAS de l'UCA trouvés. **Le chemin de M3 n'est pas exercé par ce tour** : M3 reste prouvé par les tests et
    le rejeu, pas par ce témoin.
  - L'en-tête du run porte `base_empreinte` 367e5dd24c7e : le manifeste du worktree était une copie périmée (la base
    lue est bien 9b47, `base_sha_fichier`) ; remplacé depuis par celui de la sauvegarde v1 avant le témoin d'image.

## 3. Reste avant la prod

1. Témoin d'image : fait (section 2).
2. Témoins réels : joués (section 2).
3. PR, puis prod sur go de Matteo ; étiquette `v1.1-fiches` au merge. Retour arrière : revert du merge, rien d'autre.
