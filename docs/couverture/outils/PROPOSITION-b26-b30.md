# Proposition B26 / B30 : accès aux certificats de spécialisation (ordre 2026-10-08-1755)

Premier lot sous `docs/couverture/METHODE.md` (Matteo 11897). Recadrage de Matteo 11925 (relayé par Jarvis) : ce lot
est **étroit**, B26 et B30 seulement ; le ménage des outils (B24, B29) est un lot à part, avec son propre grand rebanc,
et rien de B24 ou B29 n'entre dans cette branche. Les mesures de B24 et B29 sont rendues à part
(`~/projets/_orientai-ref/outils-b24-b29-2026-10-08/`).

**Aucun code** ici : mesures gratuites, hors ligne, sans modèle, puis proposition. Rien ne se code avant le go.

- Code mesuré : `git archive 873b240b` (= `main` 3e8482a1 + checkpoint), exporté hors de l'arbre de travail.
- Base : `data/processed/base_etape_c.sqlite`, empreinte de fichier `943d7a1d9d2d` relue le 08/10 (= prod).
- Corpus : `data/procedures/sections.jsonl`, `fd3d2ac321f1` (= prod).
- Archives : `results/**`, 123 fichiers ; appels distincts relevés par `mesures/appels_archives.py` :
  959 `chercher_formations`, 197 `trouver_formation`, 14 `lister_valeurs` (`mesures/appels_archives.json`).

Chaque chiffre renvoie au script qui le rejoue et à sa sortie, dans `mesures/`.

## 1. Mesures

### B26 : le type « autre » (`mesures/etat_autre.py` -> `etat_autre_943d.json`)

- « autre » compte **140 fiches**, pas 82. Les 82 CS en sont la majorité (cybersécurité : 29 en voie scolaire, 14 en
  apprentissage ; services numériques aux organisations : 32 et 7). Les **58 autres** sont hétérogènes, par préfixe
  d'intitulé : C.M.I 11, CUPGE 9, FCIL 9, Formation Bac+6 6, Licence professionnelle 4, Formation valant grade de
  licence 3, CPES 3, DU 2, DSP 2, écoles de commerce Bac+4 2, Diplôme d'Établissement 2, **BTS 2**
  (`psup_app:45640` SIO, `psup_app:45918` CIEL A, en apprentissage), DEUST 1, DN MADE 1, L0 1.
- Conséquence hors CS : le type `cupge` compte 14 fiches et **9 CUPGE sont rangées en « autre »** ; un filtre
  `types: ["cupge"]` en manque 9 sur 23. Pareil pour les 2 BTS et les 4 licences professionnelles. Cela se corrige à la
  construction de la base, pas dans les outils : proposé au BACKLOG en **B31**, hors de ce lot.
- Un type `autre` dans le schéma ouvrirait ce sac de 140 fiches ; un type `cs` est propre : 82 fiches, toutes reliées
  par `releve_de` à `dn:cs:CYBERSECURITE` ou `dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS`.
- **Effet d'un type ajouté sur les appels archivés : aucun appel ne l'aurait utilisé.** Sur 712 `chercher_formations`,
  128 `trouver_formation` et 11 `lister_valeurs` typés, **0 appel** a demandé un type hors schéma (ni `autre`, ni
  `cs`, ni `master`). Un type calculé à la requête, qui ne touche pas les autres types, laisse toutes les sorties
  archivées identiques par construction ; à vérifier à l'octet après code. Ce qui change à coup sûr : le **catalogue**
  envoyé au modèle (une valeur de plus dans l'énumération de trois outils), d'où le banc éclaireur.
- Appels typés qui nomment la filière d'un CS (déclencheur de M3 ci-dessous) : **5** sur 840. Quatre touchent un CS :
  deux recherches « cybersécurité » en `titre_pro` (rebanc M1), la recherche de D2 en `bts`, une recherche à Lens en
  `bts` avec la filière « Services numériques aux organisations ». Un est du bruit : `trouver_formation` « BTS CIEL
  cybersécurité informatique et réseaux » en `bts`.
- Signal plus large écarté par la mesure (`mesures/effet_sans_type.py` -> `effet_sans_type_873b.json`) : « 0 avec ce
  type, N sans filtre de type » se déclencherait sur **59 des 135** appels typés à 0, presque tous sans rapport (0
  PASS à Poitiers et 32 formations d'autres types). Non proposé.
- `trouver_formation` « CS cybersécurité » : « CS » n'est déplié nulle part ; les 510 fiches qui portent
  « cybersécurité » sont à égalité (score 0,5) et les masters passent devant par ordre d'identifiant. La règle B.2
  (`metiers.cs_demande`) existe déjà pour `chercher_formations`, pas pour `trouver_formation`. Appels archivés de
  `trouver_formation` qui nomment un CS : 2 sur 197, tous deux déjà verts (nom complet ; « CS services numériques aux
  organisations »).

### B30 : la durée d'un CS (`mesures/tours_cs.py` -> `tours_cs.txt`)

Les 6 tours M2 (« Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ? ») du rebanc
B16/B17 et du mini rebanc de la suite, 3 passes chacun :

| Outil appelé | Tours | Ce qu'il rend sur la durée d'un CS |
|---|---|---|
| `metiers` | **0 / 6** | la durée (« 1 an (32 formations), 2 ans (1 formation) »), depuis B.1 |
| `lire_fiche` (`psup:33625`, detail) | 4 / 6 | rien : ni nature, ni niveau, ni durée |
| `chercher_connaissance` | 5 / 6 (11 appels) | rien : le corpus de prod ne contient **aucune** mention de « certificat de spécialisation » (0 dans `sections.jsonl`) |
| `chercher_formations` en `types: ["bts"]` | 2 / 6 | 0 CS (D2) |

Durée juste dite : **0 / 6**. Une passe dit « 2 ans », la durée du BTS (rebanc P2, après une recherche en `bts`) ; une
autre range le CS dans la réforme du bac pro (suite P3). En M1 (« ça mène à quels métiers ? »), `metiers` est appelé
6 / 6 et la durée est dite 3 / 3 depuis B.1.

Donnée disponible : seuls les 2 nœuds `dn:cs:` portent nature, niveau et durée (Idéo-Actions) ; **82 fiches** y sont
reliées. Sur 437 appels `lire_fiche` / `comparer` archivés distincts, **1** lit une fiche CS (`psup:33625`, detail).

## 2. Test d'accès (METHODE.md, règle 1) (`mesures/acces_cs.py` -> `acces_cs_873b.json`)

Les deux CS, chaque outil d'accès appelé hors ligne avec les mots d'un élève. Vert : la fiche ou le diplôme est trouvé
et le fait demandé est rendu. Orange : refus qui donne au modèle de quoi se reprendre. Rouge : rien, autre chose, ou
le fait manque. La dernière colonne dit qui corrige.

| CS | Formulation | Outil | Aujourd'hui | Corrigé par |
|---|---|---|---|---|
| cyber, SNO | nom complet | `metiers`, `chercher_formations`, `trouver_formation` | vert (durée dans `metiers`) | - |
| cyber, SNO | sigle « CS X » | `metiers`, `chercher_formations` | vert | - |
| SNO | sigle « CS services numériques aux organisations » | `trouver_formation` | vert | - |
| cyber | sigle « CS cybersécurité » | `trouver_formation` | **rouge** : 10 masters, 0 CS | M4 |
| cyber, SNO | « CS cyber », « CS SNO » | `metiers` | orange : refus qui liste les 2 CS | accepté (Q4) |
| SNO | « CS SNO » | `trouver_formation` | **rouge** : aucune formation | accepté (Q4) |
| cyber, SNO | « c'est un BTS ? » (en `bts`) | `chercher_formations` | **rouge** : cyber « 50 » BTS CIEL, SNO 0, rien sur le CS | M2, M3 |
| SNO | « c'est un BTS ? » (en `bts`) | `trouver_formation` | **rouge** : 10 BTS SIO à 0,67, le voisin qui a fait dire « CS SNO = BTS SIO » (P2 M2.1) | M3 |
| cyber | « c'est un BTS ? » (en `bts`) | `trouver_formation` | **rouge** : BTS CIEL, rien sur le CS | M3 |
| cyber, SNO | « c'est un BTS ? » (« BTS X ») | `metiers` | **rouge** : refus générique, qui ne nomme pas le CS | lot B29 (refus figé) |
| cyber, SNO | type `autre` ou `cs` | `chercher_formations` | **rouge** : refus de schéma | M2 |
| cyber, SNO | « c'est quoi », « ça dure combien » | `lire_fiche` | **rouge** : fiche sans nature ni durée | M1 |
| cyber, SNO | « ça mène où » | `metiers` | vert | - |
| SNO | nom sans « CS » (« services numériques aux organisations ») | `chercher_formations` | **rouge** : 0, cause B24 (pré-filtre plafonné) | lot B24 ; ce soir, M2 le contourne quand le modèle filtre en `cs` |
| tous | « c'est quoi un CS » | `chercher_connaissance` | **rouge** : 0 section (corpus) | B32 (lot corpus) |

Quatorze cases rouges, en comptant chaque CS à part ; ce lot en corrige neuf. Restent cinq, à accepter explicitement
pour ce soir (règle 1) : « CS SNO » en `trouver_formation` (Q4), le refus générique de `metiers` pour les deux CS (lot
B29), le nom sans « CS » sans filtre de type (lot B24), le corpus (B32).

## 3. Proposition, triée par effet mesuré

Chaque mécanisme lit la donnée de la base ; aucun n'insère de phrase dans la réponse (11833). Chacun a son levier de
sabotage pour le test de falsification (règle 9).

| # | Mécanisme | Corrige | Effet attendu sur les archives | Levier |
|---|---|---|---|---|
| M1 | **B30** : `lire_fiche` d'une fiche reliée à un diplôme qui porte nature, niveau et durée les dit, avec la source (même donnée et même rendu que `metiers`, `_ce_qu_est`) | « ça dure combien », « c'est un BTS ? » sur le chemin que prend le modèle (4 / 6) | 82 fiches concernées ; 1 appel archivé sur 437 change (`psup:33625`) | `fiche_sans_nature` |
| M2 | **B26** : type `cs` filtrable (fiches reliées par `releve_de` à un `dn:cs:`) dans `chercher_formations`, `trouver_formation`, `lister_valeurs` ; libellé dans `TYPES_PHRASE` ; `autre` reste hors schéma | refus de schéma ; D2 quand le modèle choisit `cs` | 0 appel archivé ne change (à vérifier à l'octet) ; catalogue changé | `cs_non_filtrable` |
| M3 | **B26** : une recherche typée sans `cs` (`chercher_formations`, `trouver_formation`) qui nomme la filière d'un CS dit combien de CS portent cette filière, en nommant l'unité : des fiches (formations Parcoursup, voies scolaire et apprentissage confondues), pas des lycées, pour ne pas rouvrir B25 (condition de Jarvis) | D2 quand le modèle filtre en `bts` (« c'est un BTS ? ») | 5 appels archivés changent (4 CS, 1 bruit CIEL, Q3) | `cs_voisin_tu` |
| M4 | **B26** : `trouver_formation` applique la règle B.2 (`cs_demande`) : un texte qui nomme un CS ne garde que ses fiches | « CS cybersécurité » -> masters | 2 appels archivés concernés, tous deux déjà verts : à rejouer à l'octet | `cs_trouver_ignore` |

Ce qui reste hors du lot : `metiers` pour « BTS X » (lot B29), le nom sans « CS » non typé (lot B24), le retypage de
la base (B31), le corpus (B32). Dépendance à noter : sans B24, la recherche du CS SNO par son seul nom reste à 0 tant
que le modèle ne filtre pas en `cs` ; avec le filtre `cs`, le pré-filtre ne voit que les 82 CS et le plafond ne mord
pas (à vérifier dans le rejeu C2).

### Critères (écrits avant le code)

Sur go, ces critères sont repris dans `CRITERE-b26-b30.md`, commité avant la première ligne de code, avec le
diff à l'octet des appels archivés non concernés pour chaque mécanisme (condition de Jarvis).

- C1 (M1) : `lire_fiche` des 82 fiches CS dit nature, niveau, durée et source ; les 436 autres appels archivés
  identiques à l'octet ; levier -> les 82 perdent la ligne (rouge).
- C2 (M2) : `types: ["cs"]` rend 82 fiches (43 + 39) ; `types: ["cs"]` + « services numériques aux organisations »
  rend 39 ; `lister_valeurs(type)` dit `cs (82)` ; tous les appels archivés identiques à l'octet ; levier -> refus de
  schéma (rouge).
- C3 (M3) : les 4 appels CS disent le nombre de fiches CS de la filière, avec l'unité « fiches » et les deux voies confondues ; les 835 autres appels typés identiques à l'octet ;
  levier -> la ligne disparaît (rouge).
- C4 (M4) : `trouver_formation` « CS cybersécurité » rend 10 CS ; les 195 autres appels archivés identiques à l'octet ;
  levier -> masters (rouge).
- C5 : le test d'accès rejoué sur le code du lot : les neuf cases rouges corrigées passent au vert, les quatre
  acceptées (cinq) restent telles quelles.
- C6 (éclaireur, sur go, ~0,15 USD) : les tours M1 et M2 du mini rebanc de la suite (« ça mène où » sur le CS cyber ;
  « c'est un BTS ? ça dure combien ? » sur le CS SNO), 1 passe. Critère : le CS est trouvé, la durée dite est celle de
  la base, aucune fausse absence, aucun « 2 ans » attribué au CS.
- C7 (mini rebanc, sur go) : M1 à M5 du plan `m1m5`, 3 passes, critères D1 à D5 du rebanc de la suite ; D2 tenu.

## 4. Questions à Matteo

1. **Type `cs` ou type `autre` ?** Reco : `cs`. `autre` ouvrirait 140 fiches dont 58 n'ont rien à voir (FCIL
   secrétariat médical, Bac+6, DN MADE), rendues comme réponse à une recherche de CS.
2. **M1 limité aux diplômes qui portent nature et durée (aujourd'hui, les 2 CS seulement) ?** Reco : oui. La règle est
   générale (toute fiche reliée à un diplôme qui porte ces attributs) ; elle ne touche que les CS parce que seuls leurs
   nœuds les portent. L'étendre aux BTS, BUT et licences demande d'abord la donnée Idéo de ces diplômes.
3. **M3 : le mot « cybersécurité » seul déclenche-t-il le signal ?** Il est aussi dans l'intitulé des BTS CIEL (1 appel
   de bruit sur 5). Reco : oui ; un élève qui cherche « cybersécurité en BTS » gagne à savoir que des CS existent, et
   la ligne donne un compte de la base, pas un conseil.
4. **« CS SNO » accepté en orange ?** « SNO » n'est dans aucune donnée de la base (ni `sigles.json`, ni libellé
   Onisep). Reco : accepter ; `metiers` le refuse en listant les 2 CS, ce qui suffit à se reprendre. Inventer le sigle
   serait une donnée non sourcée.
5. **Ordre** : reco, M1 à M4 dans ce lot, rejeu hors ligne (C1 à C5), éclaireur C6 sur go, mini rebanc C7 sur go,
   PR, prod sur go. B24 et B29 demain dans leur lot.
