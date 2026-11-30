# Train du 01/12 : B733 + B722, puis B725, B704, B724 (rapport, 30/11/2026)

Ordres 2026-11-30-0815 (assemblage) et 2026-11-30-0820 (trois petits chiffres), Claudette 1. Branche
`train/2026-12-01`, partie de `origin/feat/b733-programmes-homonymes` (58f71dac). Rien en prod, aucune PR, aucune
fusion, aucun appel payant. Base de toutes les mesures : `~/projets/clairiere/ref/b733-construction-2026-11-29/base_etape_c.sqlite`
(fichier 9956b97769a3), sauf mention contraire. Mesures et scripts : `mesures/` à côté de ce fichier.

| Commit | Contenu |
|---|---|
| 58f71dac | B733 (Claudette 2), tête de sa branche |
| 4a7c37b8 | merge de `origin/feat/b722-liste-pertinence` (30ff72d5), sans réécriture |
| afe5c36d | B725 : prix des lignes de blocs d'école déclarés au vérificateur |
| 4ea03ca0 | B704 : la borne de coût compte les publiques sans coût renseigné, et plus deux fois une école |
| 161cca18 | B724 : le prix de la 1re année garde la suite que la fiche publie |
| 135cc1dd, 32864a77 | rapport ; test B743, 17 sur 18 reporté, B746 et B747 |
| a039f6c2 | merge de `origin/feat/b763-recherche-nom-parcoursup` (79207194, Claudette 2) |
| b64c77e6 | C6 : 5dbdc299bdc3 |
| 97192b25 | deux commentaires alignés sur leurs mesures (relecture de Jarvis) |
| 512cad91 | C6 refaite : 5948278ef695 |

**État final (section 11) : tête 512cad91, `src_v2_sha` 5948278ef695, base 9956b97769a3 / fa27712ecab1, suite complète
verte (6 940 tests, 0 échec).** Les sections 1 à 8 décrivent l'état du matin, avant B763 et la C6 : les 17 rouges
d'empreinte de la section 8.1 sont levés par la C6 (section 11).

## 1. Assemblage : conflits

Quatre fichiers, un conflit chacun, aucun code mêlé :

- `docs/couverture/BACKLOG.md` : la ligne B732 vient de B722 (« réglé par R1 »), la ligne B733 vient de B733
  (« traité ») ; les deux sections de lot sont gardées (B740 à B759, puis B760 à B779).
- `src/v2/outils.py` : les deux ajouts sont gardés, le levier `homonyme_sans_parcoursup` (B733) en fin de liste, la
  fonction `_ligne_ordre` (B722) à la suite.
- `src/api/v2.py` : `ATTENDU_V2W` de B733 (base 9956b97769a3). Le relevé de B722 (248e8941337d sur 6c6761484548) est
  caduc.
- `docs/prod/empreintes_attendues.json` : le bloc `v2` de B733, et la note complétée de la même réserve.

## 2. Vérification croisée sur la base neuve

### Le jeu de B722 (`mesures/croise.py`)

Les 33 appels de `docs/couverture/b722/mesures/jeu.py` sont rejoués deux fois, avec le message de l'élève :
- la tête de B722 seule (30ff72d5) sur la base servie 6c6761484548 ;
- le train (4a7c37b8) sur la base neuve.

Le script relève le nombre de fiches, le rang des fiches attendues dans l'ordre complet, et la visibilité dans la liste
montrée (`ids[:limite]`). **Les 33 lignes sont identiques** (`diff` vide, `mesures/1_jeu_b722_*.txt`).

**Écart à dire, dans B722, pas dans le train.** La conception de B722 annonçait « 18 cas sur 18 » (section 3). Ce
chiffre venait de la simulation de R1 (`regles.py`), qui trie l'ensemble d'un bloc. Le code, lui, garde le bloc
littéral avant le bloc enrichi (section 7 de la conception). Sur le code, c'est **17 sur 18**. Q18 « bachelor » ne
montre pas l'ESSEC : sa fiche attendue est au rang 222 sur 251, la limite est 30. La simulation la mettait au rang 9.
La raison est mesurée : aucune des 9 fiches ESSEC n'a « bachelor » dans son intitulé (« Formation des écoles de
commerce et de management » ou « ESSEC Business School : diplôme... »), donc elles viennent toutes du bloc enrichi. Le
chiffre de 18 sur 18 n'avait jamais été remesuré sur le code ; il l'est ici.

### Les 406 paires licence et LAS (B732)

`docs/couverture/b722/mesures/paires.py`, rejoué avec `regles.py` copié hors de l'arbre et pointé sur la base neuve
(`mesures/2_paires_406_sur_9956b97769a3.txt`). Chiffres identiques au 29/11 :
- 406 paires, 13 où la LAS a plus de places ;
- sous R1, 4 licences cachées par leur LAS (49 sous l'ordre des ids) et 18 LAS avant leur licence.

Ce que ce rejeu ne prouve pas : c'est une simulation, sur des tables que B733 ne change pas (17 tables identiques et
`formation` identique hors ses deux colonnes, rapport de B733). L'identité était donc attendue. Elle ne teste pas le
code du train : c'est le jeu précédent qui le fait.

### Les 3 paires de B733, dans une liste rangée par places (`mesures/3_paires_b733.txt`)

| Paire | Appel | Rangs | Places décroissantes | Séparées |
|---|---|---|---|---|
| CY Tech psup:31236 / 31239 | `types` ecole_ingenieur, Cergy | 2 et 3 sur 16 | oui | oui, les deux |
| emlyon psup:26203 / 31992 | « commerce », Lyon | 2 et 21 sur 42 | oui | oui, les deux |
| EDC psup:26106 / 31981 | « commerce », Puteaux | 2 et 7 sur 11 | oui | oui, les deux |

« Séparées » veut dire que la ligne porte « (sur Parcoursup : ...) » et ne dit pas « rien ici ne les distingue ».
Chaque liste porte l'en-tête de B722.

### Une liste qui porte les deux à la fois

Lue sur le train, appel B732 (`types` licence, « LLCER anglais », Paris), lignes 4 et 5 du rendu :

> Ordre de la liste : du plus grand nombre de places (session 2025) au plus petit ; ce n'est pas un classement de
> qualité ni un choix fait pour l'élève ; liste incomplète : pour trouver celles qui lui correspondent, affiner avec
> l'élève (ville, type de formation, spécialité, alternance).
>
> - [psup:47919] Licence - Portail Langues, littératures et civilisations étrangères et régionales - Licence LLCER
>   Anglais (renforcé ou mineures) (sur Parcoursup : Licence - Langues, littératures et civilisations étrangères et
>   régionales - Licence 1 LLCER Anglais renforcé (non débutants)) | Université Sorbonne Nouvelle Paris 3 | Paris :
>   Places : 130 places (session 2025, S1) ; Taux d'accès : 46 % (session 2025, S1)

Sur les 33 appels du jeu, 17 rendent l'en-tête et au moins une ligne marquée dans la même liste.

## 3. B743 : la session de l'appel (`mesures/4_b743_session.txt`)

- **La session par défaut est 2025.** Lu le 30/11 :
  - `ChercherFormations.session` est `Literal["2023", "2024", "2025"] = "2025"` (`src/v2/outils.py`) ;
  - `bc.chercher_formations` refuse toute autre valeur (`src/base_c/outils.py`).
  - Tous les appels de `bc.ordre_places` passent `kw["session"]`, c'est-à-dire ce champ.
- **Un appel sans session range par des places qui existent.**
  - Places publiées par session : 2023 : 12 063, 2024 : 12 623, 2025 : 22 684 ; aucune pour 2026.
  - Appel B732 sans session : filtres `"session": "2025"`, en-tête « session 2025 », 0 fiche sans chiffre sur 29,
    psup:9272 au rang 2.
  - Session 2026 demandée : refusée (`parametres_invalides`).
- **Le risque existe, s'il change un jour.** Contrefactuel sans code changé : `bc.ordre_places(..., "2026")` sur le
  même ensemble rend 29 fiches sans chiffre sur 29. L'ordre retombe alors sur celui des ids, et psup:9272 au rang 23.
  Rien ne le signalerait, sauf l'en-tête (« 29 formation(s) sans chiffre de places »). Aujourd'hui, seuls le `Literal`
  et le contrôle de base_c l'empêchent. Le jour où le catalogue 2026 ouvrira une session 2026, ce sera la première
  chose qu'on élargira.
- **Correctif proposé, non codé** (à ta décision) : un test sur la base, sans modèle, qui exige que la session par
  défaut de `ChercherFormations` porte des places pour au moins la moitié des fiches post-bac. Il rougirait sous une
  session sans places. Il est structurel, coûte un appel SQL, et protège le défaut sans changer le comportement. En
  option, une garde dans `_ordre_de` : si aucune fiche de l'ensemble n'a de places dans la session demandée, ranger sur
  la dernière session qui en a, et le dire dans l'en-tête. Cette option change un affichage : elle demande une
  relecture.

## 4. L'écart 323 / 342 de B722

Il n'y en a pas, compté dans les deux journaux de `docs/couverture/b722/suite/` :
- `passe7_7f4c185a.log` : 64 unités ; `rejeu_e5a90090.log` : 278 unités, dont 20 tests de
  `tests/test_eco_gestion_lot1.py` joués un par un ;
- 342 unités en tout, sans doublon. Elles forment 323 fichiers distincts, soit 322 fichiers plus celui qui est joué
  test par test.

SUITE.md le disait (« 323 fichiers (342 unités...) ») ; le tableau, lui, n'additionne que des unités.

## 5. B725 : prix des blocs d'école déclarés (afe5c36d)

`ecoles.valeurs_prix_court` déclare les nombres que `_prix_court` écrit :
- prix par an, prix de la 1re année, prix pour 1 an ;
- les deux bornes d'une fourchette.

Il est appelé par les trois blocs : `bloc_ecoles`, `bloc_d4` (licence et master) et la part réservée de B589. Le libellé
suit la période écrite (« Prix par an, environ », « Prix du cursus, borne basse »...), pour que `_faute_de_libelle` la
lise juste. `ecole_prix_total` n'est écrit sur aucune ligne de bloc, donc il n'est pas déclaré.

**Preuve sans appel payant** (`mesures/b725_rejeu_q08.py`). On rejoue les outils exécutés de la trace du 24/11
(`results/multiversion/2026-11-24_b589_q08_p1` et `_p2`), avec leurs arguments et le message de l'élève, puis le
vérificateur sur le brouillon et la réponse de la trace. L'ordre est celui d'avant (`ordre_par_id`), pour retrouver la
part réservée du banc.

| Code | Passage 1 | Passage 2 |
|---|---|---|
| 4a7c37b8 (avant), témoin | 0 adossé sur 3 (8 600, 11 000, 11 000) | 0 sur 3 |
| 161cca18 (après) | **3 sur 3**, 0 mal nommé | **3 sur 3**, 0 mal nommé |

Le témoin reproduit la trace (0 sur 3) avant de valider le correctif.

**Sous l'ordre de B722, le même rejeu reste à 0 sur 3, et c'est juste** (`mesures/5_b725_corrige_ordre_b722.txt`). Les
trois écoles (270, 135 et 70 places) passent dans la liste principale. Cette liste n'écrit pas de prix, donc l'outil ne
donne plus ces prix, et la part réservée ne les porte plus. Le modèle ne pourrait plus les citer depuis l'outil.

Test `tests/test_b725_prix_blocs_declares.py` : pour chaque bloc, chaque montant écrit sur une ligne doit être déclaré
pour l'id de cette ligne.
- Prix contrôlés : 36 (`bloc_ecoles` 10, `bloc_d4` licence 2, master 19, part réservée 5).
- Le test exige au moins 2 prix par bloc, pour ne pas passer sur un bloc vide.
- Sous le levier `prix_blocs_non_declares`, les 36 manquent.
- Il contrôle aussi le libellé d'une fiche par forme de prix.

## 6. B704 : la borne de coût (4ea03ca0)

Phrase ajoutée : « ; N formations publiques sans coût renseigné, hors du compte ».

| Recherche | Formations | Renseignées | Privées sans coût | Publiques sans coût | Somme |
|---|---|---|---|---|---|
| BTS SIO (filière) | 409 | 130 | 244 | **35** | 409 |
| licences, Lyon | 122 | 64 | 41 | **17** | 122 |
| BUT, Île-de-France | 149 | 113 | 1 | **35** | 149 |
| dn_made, dna, ecole_art (avec 5 écoles sans prix) | 423 | 57 | 55 | 306 | 423 |

**Second défaut, antérieur, trouvé par le même compte.** Sur la dernière recherche, l'ancien compte donnait
57 + 5 + 60 + 306 = 428 pour 423. Les 5 écoles sans prix annuel, déjà dites (« 5 écoles sans prix annuel publié »),
étaient aussi comptées parmi les privées : 372 des 379 fiches d'école sont privées. Elles ne le sont plus.

Leviers :
- `publiques_muettes` : la phrase d'avant ; le compte ne tombe plus juste.
- `ecoles_comptees_deux_fois` : le compte des privées d'avant ; la somme dépasse le total d'exactement 5.

Test `tests/test_b704_borne_cout_publiques.py`. Erreur de mon instrument, corrigée avant le commit : ma première
expression coupait le compte à la parenthèse « (fourchette du cursus ou non publié) », lisait 0 privée sur ce cas, et
passait. C'est la somme stricte qui l'a montré.

## 7. B724 : le prix de la 1re année (161cca18)

La proposition du backlog (« dire que les années suivantes ne sont pas publiées ») est démentie par la base. Les
3 fiches à prix « 1re année » publient toutes la suite, et la ligne la coupait. La formule validée par Jarvis (30/11)
est une règle générale (`ecoles.SUITE_PRIX`) : ce qui suit le premier « ; », jusqu'à la parenthèse de source, est
recopié mot pour mot. Une fiche sans suite garde sa ligne. Levier `prix_1re_annee_seule`.

Textes exacts de la fin de ligne (`mesures/6_b724_lignes_avant_apres.txt`, lignes complètes) :

| Fiche | Avant | Après |
|---|---|---|
| psup:12047 EGC Guyane | prix de la 1re année : 5 500 euros | prix de la 1re année : 5 500 euros ; 2e et 3e années gratuits en apprentissage |
| psup:48261 ESTA | prix de la 1re année : 4 500 euros | prix de la 1re année : 4 500 euros ; gratuit en apprentissage la 2e et 3e années |
| univ:ee9fea88dcd EM Normandie | prix de la 1re année : 10 500 euros | prix de la 1re année : 10 500 euros ; tarif année 2 en fonction du MSc choisi |

À ta relecture : « 2e et 3e années gratuits » porte un accord fautif dans la source, recopié tel quel comme convenu.
Aucune suite n'écrit un montant : un montant y serait affiché sans être déclaré (B725 ne déclare que le prix
structuré). Le test l'exige, sur toutes les fiches « 1re année » de la base.

## 8. Tests joués

Pas de suite complète (avenant de Jarvis, 30/11). Elle passe une fois, à la fin du train. Toutes les séries passent par
`docs/catalogue/v3b/construction/suite_locale.sh` : un fichier par processus, gardes mémoire et disque, base neuve,
catalogue `ref/v3b-construction-2026-11-19/out`.

| Série | Arbre | Fichiers | Verts | Échecs |
|---|---|---|---|---|
| B725 : blocs, vérificateur, B722, B733 | 4a7c37b8 + B725 (commité ensuite en afe5c36d, sans autre changement) | 13 | 214 | 0 |
| B704 : borne de coût, relecture, eco_gestion test par test | afe5c36d + B704 (commité en 4ea03ca0) | 9 + 20 tests | 229 | 0 |
| B724 : écoles, rendu, contrôles | 4ea03ca0 + B724 (commité en 161cca18) | 10 | 159 | 0 |
| Ensemble, sur la tête 161cca18 | 161cca18, aucun fichier suivi modifié | 72 (91 unités) | 1 751 | 17, tous dus à la C6 non faite (8.1) |
| Les 5 fichiers rouges, sur une copie jetable | `git archive` de 161cca18, empreinte attendue posée à aaff6bdf4d15 | 5 | 215 | 0 |

### 8.1 Série d'ensemble

Jouée sous `/tmp/clairiere-lourd.lock` le 30/11 à partir de 9h25, après la série de Claudette 2. Elle passe par
`mesures/serie_sans_arret.sh` : mêmes réglages que `suite_locale.sh`, mais elle ne s'arrête pas au premier rouge et
relève chaque échec avec son message. Journal : `mesures/7_serie_ciblee_161cca18.log`.

- 86 unités vertes : 1 552 tests, 10 sautés.
- 5 fichiers rouges, 17 tests, tous de `tests/api/`. **Chacun des 17 messages nomme les deux mêmes empreintes** :
  « src_v2_sha = aaff6bdf4d15 au lieu de 673597207c53 », ou `assert 'aaff6bdf4d15' == '673597207c53'`. La cause est
  l'empreinte de B733 seule, laissée dans `ATTENDU_V2W` en attendant la C6 :
  - `test_comptes_l1.py` : 1 ;
  - `test_fiches_c5_base.py` : 1 ;
  - `test_recherche_route.py` : 11 erreurs au montage, donc 11 tests qui n'ont **pas** tourné ;
  - `test_v2_route.py` : 2 ;
  - `test_v2g_instance.py` : 2.
- Pour lire ces 5 fichiers sans faire la C6 dans l'arbre, je les ai joués sur une copie jetable de 161cca18
  (`git archive`, hors de l'arbre). Seul `src_v2_sha` y est posé, dans `src/api/v2.py` et dans le JSON, à la valeur que
  cette copie calcule. Résultat : **215 verts, 7 sautés, 0 rouge** (`mesures/7_cinq_fichiers_copie_empreinte_posee.log`).
  Une réserve : `test_gc5_4_src_v2_intact` est sauté sur la copie (7 sautés contre 6 dans l'arbre). Ce test reste donc
  non vérifié jusqu'à la C6.
- Valeur que la copie calcule : **`sha_src_v2` = aaff6bdf4d15 sur `git archive` de 161cca18**. Ce n'est pas la C6 : elle
  n'est ni posée ni témoin, et elle sera refaite quand B763 aura rejoint le train.

Choix des fichiers (72). Les fichiers de test touchés par B733 ou B722, plus ceux qui lisent ce que les deux lots
changent. On les trouve par une recherche dans `tests/` de `chercher_formations`, `_grouper_homonymes`, « rien ici ne
les distingue », `homonyme`, `ordre_places`, `_rechercher`, `bloc_ecoles` et `lire_fiche`. S'y ajoutent tout
`tests/api/` (demande de Jarvis) et les trois tests neufs. Liste : `mesures/cibles.txt`.

Hors série, avec la raison :
- `tests/test_metiers.py` : il compare aussi l'empreinte, rouge tant que la C6 n'est pas faite. Joué à part avec les
  quatre tests d'empreinte de `tests/api/`, il n'a pas fini dans les 10 minutes allouées : il n'est compté ni vert ni
  rouge ;
- `tests/test_v2_lotC.py` (environ 40 min) : il lit `lire_fiche` en détail sur toutes les fiches. B722 ne touche aucune
  méthode de `lire_fiche` (hunks de `src/v2/outils.py` lus le 30/11 : `_rendu_recherche`, `_chercher_sante`,
  `_chercher_par_intitule`, `_enrichir_recherche`), et B733 l'a joué sur sa tête et sa base le 29/11. Il passera à la
  suite complète.

## 9. Backlog

Mis à jour dans le lot : B704, B724 et B725 (statut et mesure). Les numéros B746 à B759 restent libres : aucun
défaut neuf n'a demandé de numéro. Le double compte de B704 est corrigé dans B704 même. L'écart « 18 sur 18 » est dit
ici, et doit être reporté sur B722 s'il est retenu.

## 10. Ce qui n'est pas fait

- PR, fusion, prod : sur message de Jarvis puis go de Matteo (section 12).
- `comparer` écrit aussi le prix d'une école (`ecoles.apres_outil`), hors des trois blocs de B725. Je n'ai pas mesuré
  s'il le déclare.

## 11. Fin du train (30/11, de 11h à 12h45)

**Merge de B763** (a039f6c2) : un seul conflit, le tuple `SABOTAGES` de `src/v2/outils.py`. Les deux côtés sont
gardés : les leviers du train (B725, B704, B724), puis `nom_parcoursup_non_lu`. Le backlog fusionne sans conflit. B745 y
est réconcilié avec la mesure de B763 : la sortie porte « Global BBA » sur la base neuve, effet de B733. Ce que le modèle
en tire n'est pas vérifié, faute de banc.

**C6.** Relevé sur `git archive` de `src`, témoin sur `origin/main` a8f8cbfe, qui rend ce6cfdaf490a, l'empreinte
servie :
- 5dbdc299bdc3 sur a039f6c2 ;
- puis **5948278ef695 sur 97192b25**, après une retouche de docstring dans `src/v2/outils.py`. L'AST des deux fichiers
  retouchés est identique une fois les docstrings retirées ; témoin : un seuil changé en mémoire, de 3 à 4, est vu
  comme différent.

Base 9956b97769a3 / fa27712ecab1, prompt b76f2e49189e, corpus 1c66a8112920, version v2w, posés dans `ATTENDU_V2W` et
`docs/prod/empreintes_attendues.json`. Les références de la fiche d'école ont été régénérées hors de l'arbre avec le
code de a039f6c2 sur la base neuve : `src/api/fiche_ecole_ref.json` et `docs/catalogue/v3b/fiche_ecole_b/vecteurs.json`
sont identiques à l'octet, donc non modifiées.

**Passe de contrôle** avant la suite (14 fichiers : tests neufs des cinq lots, `test_fiches_c5_base`, les quatre
fichiers d'empreinte de `tests/api`, `test_fiche_ecole_b`, `test_v2_etape4`) : 330 verts, 6 sautés, 0 rouge.
Rejouée sur 512cad91 avec `test_metiers.py` : 412 verts, 6 sautés, 0 rouge.

**Suite complète** (`suite_locale.sh`, sous `/tmp/clairiere-lourd.lock`, de 11h10 à 12h41, tête b64c77e6, base
9956b97769a3, catalogue 2026) : **348 unités (329 fichiers, dont `test_eco_gestion_lot1.py` en 20 tests),
6 940 tests verts, 67 sautés, 0 échec** (`mesures/8_suite_complete_b64c77e6.log`).
- `test_domaines.py` : 30 verts en 3 min 33 ; point bas de C: à 14,1 Go, au-dessus de la garde de 10 Go.
- `test_metiers.py` : 82 verts. `test_v2_lotC.py` : 22 verts en 27 min.

Pourquoi la suite n'est pas rejouée sur 512cad91 : entre b64c77e6 et 512cad91, seuls changent deux commentaires (AST
identique), l'empreinte attendue et sa note. Les tests qui lisent l'empreinte sont rejoués et verts (ci-dessus).

Décor ajouté au worktree avant la suite (liens, chemins ignorés par git) :
- `data/raw/couverture_l4` vers `sauvegardes/worktrees-2026-11-05/couv` ;
- `data/raw/pass_las` vers `ref/sources-pass-las-2026-10-10` ;
- `data/raw/prepas/scei2026` vers `ref/apres-prepa-lot-a-2026-11-21/sources/scei2026`.

Ils lèvent 4 sauts (`test_chaines_l4`, `test_pass_las`, `test_prepas_lot_a`).

**Les 67 sautés, par raison** (raisons relues avec `-rs` le 30/11, sauf `test_v3b_controles_globaux`, relue par B733
le 29/11) :

| Raison | Tests | Fichiers |
|---|---|---|
| Bruts absents du disque, introuvables (recherche dans `clairiere/`, `ref/`, `sauvegardes/`) | 31 | base de C5 8f1827b322de (`test_fiches_c5_base` 6) ; corpus France compétences et ROME (`test_fact_card_multi_domain` 11) ; ZIP RNCP (`test_textualize_formations` 5, `test_rncp` 1) ; `rome_4_0.zip` (`test_rome` 4, `test_rome_mobilite` 1) ; `formations_v5.json` (`test_bm25_index` 3) |
| Adhésion lourde | 14 | `V3B_BASE_CONSTRUITE` (`test_v3b_controles_globaux` 6, `test_fiches_v3b` 6) ; `RUN_FULL_MERGE_V3` (`test_run_merge_v3` 2) |
| Adhésion réseau, payante | 9 | Haiku (`test_judge_faithfulness` 8) ; Mistral (`test_golden_ci` 1) |
| Voulus par le test ou ses données | 10 | règles retirées du prompt le 05/05 (`test_system_prompt_tier2` 5) ; un cas par test qui n'a pas d'objet ici (`test_data_integrity`, `test_metiers_v05`, `test_reprise`, `test_fact_card_multi_domain`, `test_scenario_reel`, 1 chacun) |
| Base locale autre que celle d'un banc mesuré (v2s, v2r) | 2 | `test_corpus_v2`, `test_v2i_recette` |
| Module absent (`langchain_mistralai`) | 1 | `test_observability_usage_combine` (rc 5, aucun test collecté) |

## 12. Ce que la mise en prod demandera (rien n'est fait)

Calquée sur `docs/catalogue/v3b/PROCEDURE-prod-v3b.md` (dernier changement de base, 20/11), à réécrire en procédure
datée si Jarvis le demande. **Base et code partent ensemble** : le code exige la base 9956b97769a3
(`verifier_empreintes`), l'ancien code refuse la nouvelle base. Une seule fusion côté back, une PR `train/2026-12-01`
vers `main`, ouverte sur message de Jarvis. Aucun geste sans la phrase de Matteo.

1. **Relevé, en lecture seule** :
   - `/health` de prod (empreintes de `main` : `src_v2_sha` ce6cfdaf490a, base 6c6761484548) ;
   - id complet du déploiement actif, qui sert d'**ancre de retour** ;
   - valeur de `ORIENTIA_BASE_C_PATH`, qui sert de valeur de retour ;
   - au moins 500 Mo libres sur le volume, et C: local au-dessus du seuil de la copie de secours ;
   - aucun tour en cours ; hors des minutes :15 à :35 (canary).
2. **Front** : aucun changement requis d'après le diff. La route `/v2/fiches` (`src/api/fiches.py`) n'est pas
   touchée, et `fiche_ecole_ref.json` ne change que son empreinte de base. Non vérifié côté site.
3. **Base sur le volume, sans déploiement** :
   - Fichier et manifeste de `~/projets/clairiere/ref/b733-construction-2026-11-29/` (`sha256sum` relu : 9956b97769a3).
   - Copie de secours dans `~/projets/clairiere/bases/`.
   - Envoi dans un dossier neuf :
     `railway volume $P files --volume orientia-api-volume upload <f> /base_c_20261201_train/base_etape_c.sqlite`,
     et le manifeste à côté.
   - Témoins : tailles listées, empreinte des fichiers retéléchargés, aucun déploiement nouveau.
4. **Variable** :
   `railway variables $P --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261201_train/base_etape_c.sqlite --skip-deploys`.
   Témoins : variable relue, aucun déploiement, `/health` inchangé.
5. **Fusion de la PR** à sa tête vérifiée (`--match-head-commit`), puis `railway up` depuis le commit de fusion. La voie
   du 20/11 était un `git archive` des chemins du Dockerfile, après avoir vérifié que `sha_src_v2` vaut 5948278ef695.
   Suivre jusqu'à SUCCESS.
6. **Témoins après déploiement** :
   - `/health` = `src_v2_sha` 5948278ef695, `base_sha_fichier` 9956b97769a3, `base_empreinte` fa27712ecab1, `ok` vrai,
     `fiche_ecole.actif` vrai ;
   - canary local (`scripts/prod/canary_health.py`) ;
   - une liste qui porte l'en-tête de B722 et une ligne « (sur Parcoursup : ...) » ;
   - `trouver_formation` « emlyon Global BBA » ;
   - un tour réel seulement sur go, car payant.
7. **Retour arrière, un déploiement** : remettre la variable à sa valeur notée (`--skip-deploys`), puis « Redeploy » de
   l'ancre au tableau de bord. Base et code reviennent ensemble. Ensuite, revert de la fusion.
8. **Après** : `clairiere/moteur` en `git pull --ff-only`, sa base pointée vers la neuve avec son manifeste, puis
   comparaison des cinq empreintes du `/health` local et du commit déployé (règle « moteur = prod »).
