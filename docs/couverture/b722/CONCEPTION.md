# B722 : ranger la liste de `chercher_formations` par une règle écrite (conception, temps 1)

Ordre 2026-11-29-1625 (Jarvis, go de Matteo 16071). Conception seule : aucune ligne de `src/` n'est changée par ce
document. Base mesurée : `base_etape_c.sqlite` servie, empreinte de fichier 6c6761484548 (celle de la prod, lue dans
`~/projets/clairiere/moteur` le 29/11), code a8f8cbfe (main). Toutes les mesures sont gratuites : l'outil est rejoué
sur la base, sans modèle. Scripts et sorties : `mesures/` (section 6).

## 1. Où se décide l'ordre, où se fait la coupure (lu le 29/11 sur a8f8cbfe)

| Lieu | Ce qu'il fait |
|---|---|
| `src/base_c/outils.py:284` | `ORDER BY f.id` : l'ordre de départ. C'est un ordre de **chaîne** : `psup:9272` passe après `psup:47911` (mesuré, cas B732). |
| `src/base_c/outils.py:334-352` | re-tri seulement si `tri` est donné ou si `pres_de` est donné (distance) ; sinon l'ordre des ids reste. |
| `src/base_c/outils.py:356` | coupure `lignes[:limite]` pour les recherches sans intitulé. |
| `src/v2/outils.py:1936-1940` | recherche par intitulé (le chemin servi dès qu'il y a `intitule_contient`) : plusieurs appels à la base, puis « on rétablit l'ordre de la base » par un tri sur l'id. |
| `src/v2/outils.py:1980-1987` | enrichissement B72 : correspondances littérales d'abord, puis id. |
| `src/v2/outils.py:1943` et `1492` | coupure `gardes[:p.limite]` (intitulé, voie santé). |
| `src/base_c/outils.py:220` | `_rechercher` sert AUSSI `chercher_masters` : y changer l'ordre par défaut change les masters. |

Appelants qui dépendent de l'ordre actuel :

- **Part réservée de B589** (`src/v2/ecoles.py:722`) : elle prend les fiches d'école de l'ensemble que la liste ne
  **montre pas**. Ranger la liste change donc son contenu (une école remontée dans la liste quitte la part réservée),
  pas son mécanisme. Son propre ordre (`classer_par_texte`, BM25 puis id) ne dépend pas de celui de la liste.
- **Blocs d'école et D4** (`bloc_ecoles`, `bloc_d4`) : blocs séparés, ajoutés après la liste ; non touchés.
- **LAS secondaires** (`_las_secondaires`, 10 premières par l'ordre de la base), **prépas secondaires** (compte seul),
  **bornes de l'ensemble** (`ids_tous`, ensemble sans ordre) : le premier suit l'ordre de la base, les deux autres non.
- **Comptes** (`_compter_cs`, appels `limite=1` du modèle) : `nb_resultats` seul, insensible à l'ordre.
- **Site et console** : `/v2/recherche` (console) rend la même liste ; l'ordre affiché y changera aussi.
- **Tests** : 8 fichiers de `tests/` combinent `chercher_formations` et une lecture par position (grep du 29/11 :
  `test_eco_gestion_lot1`, `test_forme_pipeline`, `test_lecture_office_v2j`, `test_v2`, `test_etape_c`,
  `test_b72_enrichissement`, `test_couverture_lot4`, `api/test_recherche_route`). Combien rougissent vraiment : à
  mesurer au temps 2 par la suite complète, non établi ici.

## 2. Le jeu de mesure

Source : les 187 appels à `chercher_formations` des bancs du 15 au 24/11 (`results/multiversion/2026-11-1[5-9]*`,
`2026-11-2*`, réponses ChatGPT exclues), extraits par `mesures/extraire.py`. 60 sont tronqués ; on garde ceux dont
l'ordre est celui des ids (ni `tri` ni `pres_de`), sans doublon par question : **32 appels réels de 17 questions**, plus
le cas B732 (33). Chaque appel est rejoué sur la base servie avec le message de l'élève (`mesures/mesurer.py`) ; l'ordre
complet (avant coupure) est capturé.

Fiches attendues : fixées par un critère écrit dans `mesures/jeu.py` AVANT toute règle candidate, pour les questions
qui en désignent une ; les autres appels (« licences de lettres », « BUT info », comptes à `limite` 1) n'ont pas de
fiche attendue et servent à mesurer ce qu'une règle dégrade.

Rang actuel de la première fiche attendue (`mesures/1_rangs_actuels.txt`) :

| Cas | Attendu | Résultats | Limite | Rang actuel |
|---|---|---|---|---|
| B732 | licence LLCER anglais Sorbonne, psup:9272 (145 places) | 29 | 20 | **23** |
| V3B-Q08 (4 appels) | Strate, Camondo | 423 à 430 | 10 ou 20 | **277** |
| Q18 « bachelor » | ESSEC | 251 | 30 | **219** |
| V3B-Q04, Q06 « commerce » (3 appels) | un programme « écoles de commerce » | 565 à 582 | 20 | **34 à 35** |
| V3B-Q03, Q04, Q10 (8 autres appels) | idem | 59 à 280 | 20 | 1 à 4 |
| Q01 | licence d'éco à Lyon 2 | 27 | 20 | 3 |
| FJ-03 | école de commerce de Troyes | 34 | 30 | 9 |
| V-INF-15 | licence à Montpellier (ville de l'élève) | 89 | 50 | 9 |

Hors du décompte : Q18 avec un filtre de types (l'ESSEC n'est pas dans l'ensemble), V3B-Q04 `titre_pro` (idem) et
V3B-Q08 à `limite` 1 (un compte). Aucun ordre ne peut les régler : c'est un manque de rappel ou un appel de compte.
Restent **18 cas mesurables ; la fiche attendue est visible dans 10 aujourd'hui.**

## 3. Règles candidates et leur effet

Simulées sur l'ordre complet de chaque appel, avant la coupure (`mesures/regles.py`, `comparer.py`, sortie
`2_regles.txt`). Aucune n'est dans `src/`.

| Règle | Attendue visible (sur 18) | B732 | Q08 Strate | Q18 ESSEC | « commerce » | Ce qu'elle recule |
|---|---|---|---|---|---|---|
| R0 actuel (id) | 10 | 23 | 277 | 219 | 35 | |
| R3a id, licence avant sa LAS | 11 | **2** | 277 | 219 | 35 | règle seulement B732 |
| R3b id, LAS sur la ligne de sa licence | 10 | 21 | 277 | 219 | 35 | presque rien seule |
| **R1 places (session 2025) décroissantes, puis id** | **18** | **2** | **6** | **9** | **2** | Montpellier 9 → 18 (sur 50) |
| R1c candidats décroissants | 15 | 2 | 102 | 1 | 2 | Strate hors liste |
| R2 mots de l'élève, puis places | 15 | 2 | 24 | 10 | 1 | Q01 3 → 12, Strate hors liste |

**Correction du 30/11 (train 2026-12-01, `docs/couverture/train-2026-12-01/RAPPORT.md`, section 2) : remesuré sur le code livré, R1 rend 17 cas sur 18, pas 18.** Le code garde le bloc littéral avant le bloc enrichi (section 7), la simulation triait l'ensemble d'un bloc. Q18 « bachelor » : l'ESSEC est au rang 222 sur 251 (limite 30), pas 9 ; aucune de ses 9 fiches n'a « bachelor » dans l'intitulé, toutes viennent du bloc enrichi. Item ouvert : B746.

B732 sur **toutes** les paires (`mesures/paires.py`, sortie `4_paires_b732.txt`). Paire : même intitulé, même
établissement, types licence et las ; 406 paires sur la base servie (388 LAS, 397 licences ; Jarvis comptait 387 le
28/11, définition à rapprocher). Liste « licences » de la commune de la licence, limite 20 :

| Règle | Licence cachée alors que sa LAS est visible | LAS rangée avant sa licence |
|---|---|---|
| R0 id | 49 | 159 |
| R3a licence avant sa LAS | 10 | 18 |
| R1 places | 4 | 18 (13 paires où la LAS a plus de places) |
| R1 + LAS rattachée à sa ligne | **0** | 0 |

Ce que R1 dégrade (`mesures/degrade.py`, sortie `3_degradations.txt`) :

- **Les formations sans chiffre de places passent en fin de liste.** Sur la base servie, 2 645 fiches post-bac sur
  25 329 n'ont pas de places 2025, dont 2 560 « nouvelle au catalogue 2026 » (raison lue dans `valeur_lue`) ; aucune
  ne porte de places 2026 (`places_annee_en_cours` vide pour elles). Dans le jeu, l'ensemble en contient jusqu'à 16 %
  (95 sur 582) ; R1 n'en montre aucune, l'ordre actuel 0 à 4.
- **La plus grande d'abord n'est pas la plus proche.** Le seul cas où la fiche attendue est petite (V-INF-15,
  Montpellier) recule de 9 à 18. La diversité des régions montrées bouge dans les deux sens (Q10 : 11 → 8 ; Q25 : 2 → 5).
- **Biais du jeu, à dire** : la plupart des fiches attendues sont de grandes formations (145, 135 places, ESSEC,
  écoles de commerce). Un jeu à petites formations attendues favoriserait moins R1. Non mesuré au-delà de ce jeu.

R2 (mots du message) recule Q01 et Q08 : c'est la famille de règles lexicales qui avait cassé quatre fois sur Q09 au
lot B589 (`docs/couverture/fiches_recherche/MESURES.md`, sections 7 et 8). Je ne la recommande pas sans B723.

## 4. Recommandation

**R1 : sans tri demandé, la liste sort des formations aux places les plus nombreuses aux plus petites (places de la
session 2025), puis par id ; les formations sans chiffre de places à la fin, et l'en-tête le dit.** Un mécanisme, sans
cas par intitulé, sans prompt. Le `tri` explicite et `pres_de` (distance) gardent la main, comme aujourd'hui.

Pourquoi : 18 cas sur 18 contre 10 en simulation (17 sur 18 sur le code livré, correction du 30/11 plus haut) ; B732 réglé dans son cas et à 4 près sur 406 paires ; la règle tient en une
phrase pour l'élève (« les plus grandes d'abord ») et le modèle peut la dire, ce qu'aucun ordre d'ids ne permet.

Ce qu'il faut écrire avec, au temps 2 :

1. **Une ligne d'en-tête** : « liste rangée par nombre de places (session 2025), les plus grandes d'abord ; N
   formation(s) sans chiffre de places, dont les nouvelles de 2026, rangées à la fin ». Sans elle, le modèle peut
   lire un classement de qualité.
2. **Les trois lieux d'ordre** (base, recherche par intitulé, enrichissement B72) appellent la même clé ; la littérale
   avant l'enrichie reste (B72).
3. **`chercher_masters` hors de ce lot** : même défaut probable (même `_rechercher`), non mesuré ; l'ordre par défaut
   des masters ne change pas (B740, à ouvrir au backlog dans le lot).

LAS rattachée à sa licence (R3b) : elle ferme les 4 derniers cas et libère des lignes, mais elle change le **rendu**
de la ligne de liste (`_rendu_recherche`, `_nom_liste`), là où Claudette 2 travaille sur B733 (intitulé
des fiches, rendu des homonymes). Je propose de la faire **après** B733 (B741, à ouvrir au backlog dans le lot), et je ne
touche pas ces fonctions sans le signaler.

Ce que R1 ne règle pas : une fiche absente de l'ensemble (Q18 avec filtre de types, Q04 `titre_pro`) ; une fiche
petite et pertinente pour l'élève (Montpellier) ; les formations nouvelles de 2026, reléguées faute de chiffre ; le sens
des mots de l'élève (B723).

## 5. Banc

Le rejeu prouve l'ordre de la liste, pas ce que le modèle en fait. Proposé après le code, avant la PR : éclaireur sur
V3B-Q08, V3B-Q04 et Q18 (une fois chacune), environ 0,15 à 0,25 USD (Q08 seule a coûté 0,085 USD pour 2 tours le
24/11, journal de Claudette). Sur go seulement.

## 6. Rejouer

Depuis la racine du worktree, base servie lue en lecture seule :

```
.venv/bin/python docs/couverture/b722/mesures/extraire.py docs/couverture/b722/mesures/appels.json
.venv/bin/python docs/couverture/b722/mesures/mesurer.py /chemin/avant.json    # rangs actuels
.venv/bin/python docs/couverture/b722/mesures/comparer.py /chemin/avant.json   # règles candidates
.venv/bin/python docs/couverture/b722/mesures/degrade.py /chemin/avant.json    # ce qu'elles reculent
.venv/bin/python docs/couverture/b722/mesures/paires.py                        # B732, toutes les paires
```

Le rejeu depuis le dépôt a rendu les mêmes ordres que la première passe (comparaison des listes d'ids, 29/11).

## 7. Temps 2 : ce qui est livré (29/11, GO de Matteo 16077 relayé par Jarvis)

R1 telle qu'écrite en section 4, sur feat/b722-liste-pertinence (82381a7d).

- **Une clé** : `bc.ordre_places` (`src/base_c/outils.py`). Elle range par places de la session de l'appel en ordre
  décroissant, les fiches sans chiffre à la fin, puis par id. Elle est appliquée par `_rechercher` pour
  `chercher_formations` seulement (`ordre_places=True`), par la recherche par intitulé quand elle fusionne plusieurs
  appels, et par l'enrichissement B72, à l'intérieur de chaque bloc (le littéral reste avant l'enrichi). La voie santé
  filtre la liste de la base, donc garde son ordre. Les masters ne changent pas (B740).
- **La session** : c'est celle de l'appel, 2025 par défaut. Ce choix est le mien : la conception disait « 2025 », mais
  un appel en 2024 montre les chiffres de 2024 et doit être rangé par eux. Je ne l'ai pas mesuré : sur les 187 appels
  extraits des bancs du 15 au 24/11, je n'ai pas compté ceux qui portent une autre session.
- **L'en-tête** (`_ligne_ordre`, `src/v2/outils.py`), quand la liste a au moins 2 fiches : « Ordre de la liste : du
  plus grand nombre de places (session 2025) au plus petit ; ce n'est pas un classement de qualité ni un choix fait
  pour l'élève ; N formation(s) sans chiffre de places, dont M nouvelle(s) au catalogue 2026, rangée(s) à la fin ;
  liste incomplète : pour trouver celles qui lui correspondent, affiner avec l'élève (ville, type de formation,
  spécialité, alternance). » La dernière partie n'apparaît que si la liste est coupée. Il n'y a pas de règle de
  prompt. Les comptes portent sur tout l'ensemble, avant la coupure. Le mot « nouvelle au catalogue 2026 » est lu
  dans la raison que la base écrit (2 560 des 2 645 fiches sans places 2025, relevé du 29/11).
- **Le levier** `ordre_par_id` (`ORIENTIA_SABOTAGE_V2`) rend l'ordre et l'en-tête d'avant.
- **Tests** (`tests/test_b722_ordre_places.py`) :
  - 7 sans base (mini-base, ils tournent en CI), dont 4 rouges avant le code ;
  - 8 sur la base servie. B732 et V3B-Q08 rougissent sur a8f8cbfe, joués dans une copie jetable par `git archive`,
    à la première assertion : psup:9272 absente des 20 montrées, ni Strate ni Camondo dans la liste. Ils sont verts
    sur la tête, et rouges sous le levier dans le même test ;
  - `tests/test_etape_c.py::test_part_bac_pro_min_inclusif` est aligné : il porte sur le seuil, et l'ordre change.
- **Un piège d'instrument, relevé en route** : `Resultat.ids` porte aussi les blocs d'école ajoutés après la liste
  (part réservée de B589). Sous l'ordre d'avant, Camondo y figure déjà. On lit donc la liste par
  `ids[:limite]`, comme `mesurer.py` au temps 1.

### Jeu complémentaire : fiche attendue petite (point 4 de l'order-unblock)

Le critère est dans `mesures/jeu_petites.py`, commité avant toute mesure (428eb908). Une fiche est « petite » quand ses
places 2025 sont sous la médiane de son type. Il y a 12 tirages fixes (graine 722) sur six types. L'appel est
« <spécialité> en <région> », limite 20. Un tirage n'est gardé que si la liste est coupée.

| Passe | Cas | Attendue vue, ordre des ids | Attendue vue, R1 | Trace |
|---|---|---|---|---|
| 1 | 11 | 5 | 2 | `mesures/5_petites.txt` |
| 2 (correction d'instrument, 6901afcb) | 11 | 5 | **3** | `mesures/6_petites_passe2.txt` |

La passe 1 avait un défaut, visible dans le texte des appels sans regarder un rang : pour les 4 BTS tirés, des
fiches en apprentissage, la « spécialité » prise était « en apprentissage ». La passe 2 saute ce segment ; le reste du
critère ne change pas.

En passe 2, R1 perd trois petites fiches que l'ordre des ids montrait par hasard :
- licence LLCER, Auvergne-Rhône-Alpes : rang 14 → 40 ;
- CPGE option technologique, PACA : rang 16 → 42 ;
- DN MADE graphisme, Île-de-France : rang 13 → 24.

Elle en gagne une : BUT GEA en apprentissage, Île-de-France, rang 22 → 20. Cinq fiches sur 11 (les 4 BTS et la CPGE ECG) sont invisibles dans les
deux ordres. Le type « autre » n'a donné aucun cas : sur 578 tirages, aucune liste n'était coupée.

**Lecture** : c'est le biais nommé en section 3, maintenant mesuré. Quand la fiche attendue est petite, R1 fait moins
bien que l'ordre des ids, qui n'avait aucun rapport avec la pertinence mais la montrait parfois. Sur le jeu du temps 1
(grandes fiches attendues), R1 passe de 10 à 18 cas sur 18 en simulation, 17 sur le code (section 3, correction du 30/11). Sur celui-ci (petites fiches), il passe de 5 à 3 cas sur
11. L'en-tête le compense en partie, sans que ce soit mesuré ici : il dit au modèle que la liste est incomplète et
qu'il faut affiner avec l'élève, et un filtre de ville ou de spécialité ramène une petite fiche dans une liste courte.
Le banc éclaireur dira ce que le modèle en fait.

### Tests d'avant réalignés par la suite complète (29 et 30/11)

La suite complète a été jouée par `docs/catalogue/v3b/construction/suite_locale.sh`, un fichier par processus, sur la
base servie 6c6761484548 copiée dans le worktree (avec `cp -L`, sans lien). Elle a trouvé cinq tests qui ne tenaient que
par l'ordre des ids, et la garde de version. Aucun ne montrait un défaut de R1 :

| Test | Ce qui ne tenait que par l'ordre des ids | Réalignement |
|---|---|---|
| `test_etape_c::test_part_bac_pro_min_inclusif` | l'ordre de deux fiches passant un seuil | ordre de R1 (40 places, puis 30) |
| `test_b72_enrichissement::test_litteral_avant_enrichissement_chercher` | sous `litteral_apres`, psup:4591 sortait des 20 seulement parce que « psup:4591 » se range après « psup:2... » | le témoin porte sur la propriété : sous le levier, psup:4591 n'est plus en tête |
| `test_b183_recherche` (7 tests) | l'oracle de la réécriture SQL compare à l'ordre des ids | joué sous `ordre_par_id`, ensemble vérifié sans le levier |
| `test_b589_fiches_recherche` (2 tests) | à la limite 10 du banc, Strate entre dans la liste principale (21 écoles à part au lieu de 31) | garanties de la part réservée à la limite 3 (sonde du 29/11 : seule limite mesurée où le message montre Strate et l'ordre des ids non) ; test du gain B722 sur l'appel réel ; le levier `ecoles_liste_par_id` trie par id (`src/v2/ecoles.py`, levier seul) |
| `test_v2_etape4::test_intitule_par_mots_pas_de_distanciel` | psup:20780, vrai BTS CIEL « entièrement en distanciel », hors des 20 par l'ordre des ids | chaque fiche rendue est un BTS CIEL, et aucune fiche « distanciel » qui ne l'est pas ; le levier `intitule_sous_chaine` le fait toujours rougir |
| garde de version (`test_metiers`, `test_fiches_c5_base`) | `src/v2` change | C6 : `src_v2_sha` 248e8941337d relevé sur `git archive` de 14c6e4dc, témoin a8f8cbfe = ce6cfdaf490a, dans `ATTENDU_V2W` et `docs/prod/empreintes_attendues.json` |

Le décor a aussi coupé la suite deux fois : il manquait le catalogue 2026, puis 8 fichiers bruts (dont
`data/raw/metiers`). Ils ont été copiés depuis `ref/v3b-construction-2026-11-19/code/data/raw`, le code qui a construit
la base servie. `moteur/` ne les a pas.
