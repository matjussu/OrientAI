# B16 et B17 : certificats de spécialisation d'informatique, insertion du BTS CIEL par le BTS SN (conception, 08/10/2026)

Ordre 2026-10-08-1350 (Jarvis), option A de Matteo (11852 à 11854) : finir le domaine info avant d'en ouvrir un autre.
**Aucun code dans cette partie.** Les critères (section 4) sont commités avant le premier commit de code.

Mesures de départ :
- script `docs/couverture/b16_b17/mesures/etat_b16_b17.py`, lancé sur la base de prod `0174aadc8313` en lecture seule ;
- sortie `etat_b16_b17_0174aadc8313.json` (sha256 `058eee167477`).

Chaque chiffre de cette note vient de cette sortie, sauf mention d'une autre source.

Sources :
- jeux verrouillés du dépôt : `parcoursup_2025`, `parcoursup_apprentissage_2025`, `onisep_ideo_actions_es`,
  `onisep_ideo_fiches_metiers` (XML du 15/09/2026), `inserjeunes_bts` ;
- arrêté du 25/01/2023 (BTS CIEL), lu dans la copie Légifrance de la recherche de Jarvis
  (`~/projets/_orientai-ref/sources-lot4-but-bts-info-2026-10-08/dl/lgf_ciel.json`, RAPPORT § 5).

## 0. Mesures de départ

### 0.1 B16 : les 82 certificats de spécialisation

| Filière | Voie scolaire | Apprentissage | Type | `type_libelle` | Rangement principal | Métier atteint |
|---|---:|---:|---|---|---|---|
| Cybersécurité | 29 | 14 | autre | « Cybersécurité » | info | aucun |
| Services numériques aux organisations | 32 | 7 | autre | « Services numériques aux organisations » | info | aucun |

- **Aucun lien `releve_de`** : ces fiches ne relèvent d'aucun diplôme national dans la base, donc l'outil `metiers` n'a
  rien à lire. Rendu actuel : « je n'ai pas encore relié cette formation à des métiers »
  (`docs/couverture/lot4/mesures/rendus/lot4_cs_sno.apres.txt`).
- Les 82 sont tous les certificats de spécialisation de la base : 82 sur 82 sont rangés en info.
- **Parcoursup les type lui-même** : `form_lib_voe_acc` vaut « Certificat de Spécialisation » et `fil_lib_voe_acc` le
  nom de la filière. Lu dans la ligne brute de psup:40058. Notre `type_libelle` a repris la filière, pas le type.
- **Ce que l'élève et le modèle voient déjà** :
  - l'intitulé porte le type : « Certificat de Spécialisation - Cybersécurité ». C'est l'en-tête de `lire_fiche`, et
    le nom du front (cas par défaut de `noms.ts` : « Certificat de Spécialisation, Cybersécurité ») ;
  - `type_libelle` n'est affiché nulle part dans le front. Il ne sert qu'aux suites des écoles d'ingénieurs
    (`poursuites.ts`) et aux mots de l'index de recherche (`outils.py`, `_indexer`), qui ont déjà ces mots par
    l'intitulé.
- **FOR Onisep**, extraites par libellé (« CS » + filière) : FOR.8513 « CS cybersécurité », FOR.6826 « CS services
  numériques aux organisations ».
- **Idéo-Actions** (33 actions de formation par FOR) : type « certificat de spécialisation », nature « Diplôme
  national ou diplôme d'État », niveau de sortie « bac + 1 », durée « 1 an ». Une exception : 1 action du CS services
  numériques aux organisations dure « 2 ans » (Lycée Félix le Dantec).
- **Métiers** (formations minimales requises des fiches métiers Onisep) :

| FOR | Métier | Nœud dans la base | Lisible | Niveau d'accès Onisep |
|---|---|---|---|---|
| FOR.8513 CS cybersécurité | MET.554 technicien/ne de maintenance en informatique | oui | oui | bac ou équivalent |
| FOR.8513 CS cybersécurité | MET.298 installateur/trice en télécoms | **non, à créer** | non | bac ou équivalent |
| FOR.6826 CS services numériques aux organisations | MET.554 technicien/ne de maintenance en informatique | oui | oui | bac ou équivalent |

- Contrôle croisé, à la lecture, hors build : Idéo-Fiches formations du 15/09/2026 (fichier de Jarvis, non verrouillé
  dans le dépôt) donne les mêmes ensembles, `metiers_formation` de FOR.8513 = {MET.554, MET.298} et de FOR.6826 =
  {MET.554}. Le build n'utilise que la source verrouillée.
- **Décisions déjà prises sur MET.554** (`liens_metiers_decides.csv`) :
  - validé pour le BTS SIO option A et le BTS CIEL option A (11821) ;
  - rejeté pour la licence Informatique (11546, R1 : accès sous bac + 2) et pour 6 parcours de BUT (11821).
- **Insertion des CS** : aucune. Notre extrait InserJeunes ne contient que les BTS (filtre `type_diplome = BTS` du
  verrou). Je n'ai pas mesuré si le jeu publie des lignes de CS.

### 0.2 B17 : le BTS CIEL et son prédécesseur

| Option | Voie scolaire | Apprentissage | Insertion dans la base aujourd'hui |
|---|---:|---:|---|
| A informatique et réseaux | 157 | 140 | aucune ligne pour les 459 fiches |
| B électronique et réseaux | 112 | 50 | |

Lignes InserJeunes de la période retenue par `insertion.py` (« cumul 2023-2024 »), jeu verrouillé :

| Diplôme | Lignes | Avec au moins un taux | Avec un taux d'emploi à 6 mois |
|---|---:|---:|---:|
| CIEL option A | 1 | 0 | 0 |
| SN option A « informatique et réseaux » | 147 | 119 | 63 |
| SN option B « électronique et communications » | 109 | 54 | 19 |

Rapprochement par lycée, pour les fiches CIEL en voie scolaire (même UAI, même option) :

| Option | SN même option, avec un taux | SN même option, aucun taux diffusé | SN de l'autre option seulement | Aucune ligne SN |
|---|---:|---:|---:|---:|
| A (157) | 119 | 22 | 3 | 13 |
| B (112) | 56 | 51 | 0 | 5 |

Les 190 fiches en apprentissage n'ont aucune ligne : le jeu CFA est absent de la base (lot 5).

Ce que dit l'arrêté du 25/01/2023, lu dans `lgf_ciel.json` :
- **art. 5** : première session du CIEL en 2025, dernière session du BTS « systèmes numériques » en 2024 ;
- **art. 4 et annexe VI** : un tableau de correspondance d'épreuves par option, SN option A « informatique et
  réseaux » vers CIEL option A « informatique et réseaux », SN option B « électronique et communication » vers CIEL
  option B « électronique et réseaux ». L'annexe précise : « En aucun cas il ne signifie une correspondance point par
  point entre les contenus d'épreuves. »

Le passage d'une option à l'autre est donc **LU** (annexe VI). L'idée que le CIEL d'un lycée succède au SN du même
lycée est **DÉDUITE** : même établissement, diplôme remplacé par l'arrêté.

**Écart à expliquer, non bloquant** : le RAPPORT de Jarvis (§ 7, LU par l'API) compte 17 lignes CIEL en voie
scolaire, toutes sans taux. Notre extrait verrouillé en compte 1. Aucun taux CIEL n'existe dans aucun des deux cas, donc
rien ne change pour ce lot. L'écart se règle au re-verrouillage du lot 5.

## 1. B16 : relier les certificats à leurs métiers, et dire ce qu'ils sont par la donnée

Même mécanisme qu'au lot 4, sans le niveau d'option.

1. **Fiche vers diplôme national** :
   - lien `releve_de` par une table `correspondance_for_b16.csv`, extraite par script (comme
     `correspondance_for_lot4.csv`) ;
   - clé : `form_lib_voe_acc` = « Certificat de Spécialisation » ET la filière exacte ;
   - nœuds : `dn:cs:CYBERSECURITE` et `dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS`, qui portent leur FOR.
2. **Ce qu'est le diplôme, sur le nœud** :
   - attributs lus dans Idéo-Actions : type (« certificat de spécialisation »), nature (« diplôme national »), niveau
     de sortie (« bac + 1 »), durée ;
   - une valeur qui varie se dit telle quelle : « 1 an (une formation en 2 ans) » ;
   - l'outil `metiers` rend ces attributs dans l'en-tête de sa sortie, comme il rend l'option ou le parcours au lot 4.
     C'est une ligne de l'outil, que le modèle reformule, jamais une phrase de la réponse.

   « Ce n'est pas un BTS » se lit donc dans la donnée : le type et le niveau de sortie bac + 1, là où un BTS est à
   bac + 2. Aucune phrase n'est ajoutée à la réponse.
3. **Diplôme vers métier** :
   - `accessible_avec` par la règle existante (FOR exacte dans les formations minimales requises), statut `propose` ;
   - relu lien par lien, d'abord par Jarvis, puis par Matteo (liste en section 5) ;
   - les rejets passent par `liens_metiers_decides.csv` ;
   - MET.298 est un nœud métier à créer, comme au lot 4.
4. **Contrôle C5** :
   - les deux certificats entrent dans le lexique des diplômes, pour qu'une réponse qui nomme « CS cybersécurité » et
     un métier soit vérifiée ;
   - `mention_normee` n'en retire aucun mot : le mot « certificat » ou « CS » n'est pas un mot de niveau.
5. **Rangement** : inchangé (82 fiches déjà rangées info).

## 2. B17 : l'insertion du BTS SN, nommée comme prédécesseur

1. **Rattachement, dans `insertion.py`** :
   - cas visé : une fiche CIEL en voie scolaire dont le lycée n'a aucune ligne CIEL avec un taux (toutes aujourd'hui) ;
   - elle reçoit la ligne InserJeunes du SN de **même UAI et même option**, avec un rattachement neuf
     `uai_specialite_predecesseur` ;
   - jamais une ligne de l'autre option (les 3 fiches CIEL A dont le lycée n'a que du SN B restent sans insertion) ;
   - jamais une moyenne ni une ligne d'un autre lycée.
2. **Le nom porté par la donnée** :
   - le périmètre de la ligne nomme le diplôme mesuré (« BTS systèmes numériques option A : informatique et
     réseaux ») ;
   - il porte aussi la relation : « prédécesseur du BTS CIEL option A, dernière session 2024 (arrêté du 25/01/2023,
     art. 5 ; correspondance des options, annexe VI) » ;
   - `lire_fiche` rend la ligne avec ce périmètre, comme il rend aujourd'hui le diplôme et l'option d'une ligne SIO
     (« Insertion (InserJeunes, promotion cumul 2023-2024, BTS services informatiques aux organisations option a
     ..., <lycée>, S5) », relu le 08/10 sur la base de prod). La relation de prédécesseur entre dans ce texte, à côté
     du diplôme.
3. **« Jamais comme le CIEL » (Matteo 11815), par mécanisme** :
   - les valeurs de cette ligne portent une portée `predecesseur` ;
   - `_faute_de_libelle` (vérificateur, mécanisme `mal_nommes`, celui du « chiffre national, dis-le national ») relève
     la phrase qui cite le chiffre sans nommer le SN : le diplôme, « SN » ou « prédécesseur » doit figurer dans la
     ligne ou dans l'en-tête du tableau ;
   - le modèle réécrit, et le code n'écrit rien. Si la faute reste après réécriture, la phrase est retirée : c'est le
     chemin existant de `mal_nommes` (`pipeline.py`).
4. **SN sans taux diffusé** (73 fiches) : « InserJeunes ne diffuse aucun taux pour le BTS SN, prédécesseur, dans ce
   lycée ». C'est le motif de non-disponibilité qui existe déjà, avec le nom du SN.

## 3. Ce qui n'est pas dans ce lot

- Insertion en apprentissage (190 CIEL, et les SIO) : jeu CFA, lot 5.
- Insertion des CS : non mesuré si InserJeunes les publie (question Q6).
- Prépas (lot 7) : recherche de Jarvis en parallèle.
- B23 : correctif 1 sur go 11860, en commit séparé, avec son propre critère (`docs/couverture/b23/`).

## 4. Critères de réussite, écrits avant le code

### B16

1. **M, état relu** : 82 fiches sur 82 avec au moins un métier, si MET.554 est validé pour les deux certificats. Si
   Matteo le rejette pour le CS services numériques aux organisations, ses 39 fiches restent sans métier, et le compte
   attendu est 43 sur 82. Comptes rejoués par c5 sur la base relue.
2. **Non-régression** :
   - rendus de l'outil `metiers` identiques à l'octet sur les 23 questions du lot 4 (`rendus_lot4.py`), sauf la fiche
     CS services numériques aux organisations, qui doit changer ;
   - c5 identique hors des 82 fiches ;
   - `rangement_lu` : 0 ligne changée ;
   - aucune fiche hors des 82 ne reçoit de `releve_de` neuf.
3. **Témoins** :
   - positif : une fiche CS cybersécurité atteint MET.298 et MET.554, et la sortie de `metiers` porte « certificat de
     spécialisation » et « bac + 1 » ;
   - positif : une fiche CS services numériques aux organisations atteint MET.554 seul ;
   - négatif : aucune fiche CS n'atteint un métier du BTS SIO ou du CIEL (pas de `releve_de` vers `dn:bts:`) ;
   - négatif : la sortie `metiers` d'une fiche BTS SIO est inchangée à l'octet.
4. **Falsification** : contrôle T-B16-RELEVE, qui rougit si une fiche CS relève d'un nœud `dn:bts:`. Levier
   `cs_relie_au_bts`, vu rougir sur sa seule cible.

### B17

5. **I** : fiches CIEL en voie scolaire avec un taux, 0 avant, **175 après** (119 option A, 56 option B). Les
   apprentissages restent à 0.
6. **Aucune insertion hors CIEL ne change** : `insertion_lue` identique à l'octet hors des 269 fiches CIEL en voie
   scolaire.
7. **Aucune option croisée** : aucune fiche CIEL ne porte une ligne SN de l'autre option. Contrôle T-B17-OPTION,
   levier `predecesseur_option_croisee`, vu rougir.
8. **Vérificateur** :
   - témoin rouge : « Au lycée X, le BTS CIEL affiche 70 % d'emploi à 6 mois », où 70 est la valeur SN, est relevé
     mal nommé ;
   - témoin vert : « Le BTS SN, qu'il remplace, affichait 70 % » n'est pas relevé ;
   - levier `predecesseur_laisse_passer`, vu rougir.
9. **Suite complète réseau coupé verte**, hors empreintes relevées au moment de la PR.

### Rebanc

Le critère sera commité au point d'étape, avant tout appel payant :
- non-régression contre le rebanc du 08/10 ;
- fautes propres au lot : un CS appelé BTS, un taux SN attribué au CIEL, un métier hors liste ;
- plafond de coût.

## 5. Liens à vérifier (Jarvis, lien par lien), puis à relire (Matteo)

| # | Diplôme | Métier | Source du lien | Niveau d'accès Onisep | Remarque |
|---|---|---|---|---|---|
| L1 | CS cybersécurité (FOR.8513) | MET.554 technicien/ne de maintenance en informatique | fiche métier MET.554, formations minimales requises, FOR.8513 | bac ou équivalent | même métier validé pour SIO A et CIEL A (11821) |
| L2 | CS cybersécurité (FOR.8513) | MET.298 installateur/trice en télécoms (nœud à créer) | fiche métier MET.298, formations minimales requises, FOR.8513 ; la fiche écrit aussi « Niveau bac + 1 Mention complémentaire cybersécurité » | bac ou équivalent | |
| L3 | CS services numériques aux organisations (FOR.6826) | MET.554 technicien/ne de maintenance en informatique | fiche métier MET.554, formations minimales requises, FOR.6826 | bac ou équivalent | seul métier de ce CS |

Les trois métiers ont un accès Onisep « bac ou équivalent », sous le niveau de sortie du certificat (bac + 1). C'est le
cas que la règle R1 rejette pour une licence (accès sous bac + 2). Ici, c'est la fiche métier elle-même qui cite le
certificat comme formation minimale.

## 6. Questions à trancher avant le code, avec mes recommandations

- **Q1, niveau des métiers** : L1 à L3 sont sous le niveau du certificat. Ma recommandation : les proposer tous les
  trois à la relecture. Le lien vient de la fiche métier qui nomme le certificat, et c'est le cas le plus direct du lot.
  Matteo tranche lien par lien.
- **Q2, `type_libelle`** : le remplacer par « Certificat de Spécialisation », le type que Parcoursup publie
  (`form_lib_voe_acc`), sur les 82 fiches. Ma recommandation : **non dans ce lot**.
  - Le front ne l'affiche pas (0.1).
  - L'index de recherche a déjà ces mots par l'intitulé.
  - Le changer toucherait la fonction commune du corpus (`decrire`, pour toute la filière « Autre formation »), pour un
    effet que je ne sais pas montrer.
  - Le type est déjà dit par les attributs du nœud (section 1, point 2).
- **Q3, durée du prédécesseur** : montrer le SN seulement tant que le lycée n'a aucune ligne CIEL avec un taux, et
  basculer sur la ligne CIEL dès qu'un taux est publié. Ma recommandation : oui. Aucune date tapée, la règle se lit dans
  la donnée.
- **Q4, CIEL A dont le lycée n'a que du SN B** (3 fiches) : rien. Ma recommandation : oui, aucune option croisée.
- **Q5, écart CIEL 17 contre 1** (0.2) : non bloquant. À re-verrouiller au lot 5.
- **Q6, insertion des CS** : mesurer au lot 5 si InserJeunes les publie. Ma recommandation : hors de ce lot.

## 7. Écarts à la conception, au moment du code

Tous ont été annoncés à Jarvis avant ou pendant le code.

- **Table** : C1 et C2 sont dans `correspondance_for_lot4.csv`, avec un mode neuf `diplome`, et non dans une table
  neuve. Le mécanisme, les preuves et T-LOT4-RELEVE sont les mêmes (accord de Jarvis). C1 et C2 ont été relues à part
  par Matteo (11874), après L1 à L3 (11869).
- **Clé** : le préfixe de l'intitulé « Certificat de Spécialisation » s'ajoute à la filière et au type. Dans cette
  base, la filière exacte « Cybersécurité » de type autre ne porte que les 43 certificats, mais d'autres types portent
  aussi « Cybersécurité » (relevé de Jarvis).
- **C5 (point 4 de la section 1) retiré** : C5 ne reconnaît un diplôme que par un mot de niveau (licence, master, BUT,
  BTS, DUT : `_NIVEAU_MOT`). Y faire entrer les certificats changerait l'expression centrale de C5 pour toutes les
  réponses. Les deux nœuds `dn:cs:` entrent dans le lexique par construction, mais sans mot de niveau C5 ne les lit
  pas. Les métiers d'un certificat restent contrôlés par l'adossement des métiers (`metiers_non_adosses`).
- **T-FIL-NIVEAU** admet le lien d'une fiche de type autre vers un nœud `cs`, par la règle du lot 4. Sans cela, la
  construction s'arrêtait (mesuré : 5 fautes sur les fiches CS SNO).
- **T-COHERENCE et le prédécesseur** : T-COHERENCE exige qu'un lien d'insertion `exact_code` relie le même diplôme ; le
  lien vers le prédécesseur relie par construction un autre diplôme, et la construction s'arrêtait (mesuré : 5
  fautes). Je n'ai pas passé ces liens en « relu », car Matteo a validé la règle (Q3, Q4) et non chaque lien. La règle
  `uai_specialite_predecesseur` sort donc de T-COHERENCE, et **T-B17-OPTION** vérifie pour elle tout ce que
  T-COHERENCE vérifiait : même lycée (UAI), fiche CIEL (clé fine), ligne du SN (libellé officiel normé), même option.
  Le levier `predecesseur_option_croisee` est vu rougir.
- **Levier d'option croisée** : il agit dans le graphe, sur une copie de la base construite, et non dans
  `insertion.py`, où le voir rougir aurait demandé de reconstruire le corpus.

## 8. Construit et mesuré (08/10, branche `feat/b16-b17-cs-ciel-b23`)

Code : 727e181d, puis tests et mesures en 9675576c. Base reconstruite hors du worktree : B-1 et B-2 avec le code de la
branche, sur `formations_etape_a.json` de `main` (02/10), puis C.

| Empreinte | Valeur |
|---|---|
| Base, fichier | `943d7a1d9d2d` |
| Base, canonique | `f6caa8588d94` |
| `src_v2_sha` (git archive) | `8be64ee78bf2` |
| Copie de la base | `~/projets/_orientai-ref/couverture-b16-b17/bases/base_b16b17_f6caa8588d94.sqlite` |

Mesures, rejouables :
- `mesures/comparer_bases.py`, sortie `comparer_bases_0174aadc8313_943d7a1d9d2d.json` (sha256 `d545183766c3`) ;
- `mesures/COMPARAISON-rendus.md`, rendus du lot 4 rejoués sur `git archive` de 9d0bbf7b contre HEAD ;
- `tests/test_couverture_b16_b17.py`.

| Critère (section 4) | Mesure | Verdict |
|---|---|---|
| 1, M | 82 certificats sur 82 avec un métier ; MET.298 et MET.554 pour la cybersécurité, MET.554 seul pour SNO | tenu |
| 2, non-régression | rendus `metiers` : 23 questions, seule la fiche CS SNO change ; recherche par domaine et bloc des domaines (3 945 formations) identiques ; `rangement_lu` identique ; 82 `releve_de` neufs (certificats), 0 retiré ; seules les 82 fiches gagnent un métier ; 7 tables comparées, 0 ligne hors du périmètre du lot | tenu |
| 3, témoins | sortie `metiers` du CS cybersécurité : « certificat de spécialisation ; Diplôme national ou diplôme d'État ; niveau de sortie : bac + 1 ; durée : 1 an ; Onisep, Idéo-Actions » et ses deux métiers ; CS SNO : « 1 an (32 formations), 2 ans (1 formation) » ; aucun lien d'un certificat vers `dn:bts:` ; sortie SIO inchangée | tenus |
| 4, falsification | `metier_cs_relie_au_bts` fait rougir T-LOT4-RELEVE ; `cs_sans_nature` fait taire la nature | tenu |
| 5, I | CIEL en voie scolaire avec un taux : 0 avant, **175 après** (119 A, 56 B) ; 73 avec une ligne SN sans taux, et la raison le dit ; 21 sans ligne SN de leur option (13 + 5 + 3), raison dite ; apprentissage : 0, inchangé | tenu |
| 6, insertion hors CIEL | `insertion_lue` : 175 fiches changées, toutes CIEL en voie scolaire ; résumé `insertion` : 269 changés, tous CIEL | tenu |
| 7, option croisée | T-B17-OPTION vert sur la base ; `predecesseur_option_croisee` le fait rougir | tenu |
| 8, vérificateur | « le BTS CIEL affiche 61 % » relevé mal nommé ; « le BTS systèmes numériques, qu'il remplace, affichait 61 % » et « le BTS SN » passent ; `predecesseur_laisse_passer` fait passer la faute | tenu |
| 9, suite réseau coupé | 4358 réussis, 55 ignorés, 5 échecs. 4 portent sur les empreintes servies (`src_v2_sha` `8be64ee78bf2`, base `943d7a1d9d2d`, à relever à la PR) ; le 5e comptait les clés d'enregistrement (1555, devenu 1560 : +3 liens L1 à L3, +2 faits de MET.298, aucune clé retirée ni changée), test aligné | tenu, hors empreintes |

**Clés d'enregistrement** : 1555 avant, 1560 après. Les 5 clés neuves sont les 3 liens L1 à L3 et les 2 faits du
nœud créé MET.298 ; aucune clé n'est retirée ni changée, comparé à `0174aadc8313`.

**Rebanc** : critère `CRITERE-rebanc.md`, commité avant tout appel, sur go de Matteo.
