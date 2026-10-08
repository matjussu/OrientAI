# Rebanc de B16, B17 et du correctif 1 de B23 : rapport brut (08/10/2026)

- Ordre 2026-10-08-1350.
- Go de Matteo 11878.
- Critère commité avant le banc : `docs/couverture/b16_b17/CRITERE-rebanc.md` (ac77bc6d).
- Relecture indépendante de Jarvis à suivre. Aucun push, aucune PR, aucun merge avant elle.

## Verdict

**Critère non tenu, sur deux points :**
- **A5**, la latence. Jarvis y voit un indice fort de charge côté fournisseur, non prouvé (section 1).
- **B1** : une faute C1, sur P2 M2.1.

Il faut y ajouter **un défaut du lot, de ma main**, que le critère ne prévoyait pas comme tel : la règle de B17
(« nomme le SN ») se déclenche à tort. Elle a relevé 9 brouillons sur 8 tours CIEL, soit 8 réécritures et 1 retrait
(section 4 ; « 9 réécritures » dans la première version de ce rapport, corrigé le 08/10).

Tous les autres critères tiennent : A1 à A4 et A6 à A9, B2, B3.

## Corrections après la relecture indépendante de Jarvis (08/10)

Sa relecture : `~/projets/_orientai-ref/couverture-b16-b17-verif-rebanc-2026-10-08/RAPPORT.md`. Elle lit en entier les
78 tours, avec la méthode du matin, et rejoue les outils hors ligne. Le verdict ne change pas : **non tenu, par B1**
(C1 sur P2 M2.1), et par A5 selon ma mesure, qu'il n'a pas refaite. Les comptes et deux causes changent :

| Point | Ce que j'avais écrit | Après relecture |
|---|---|---|
| A1 / A2 | 7 fautes sur 7 tours | **10 fautes sur 6 tours** (8 sur 5 sans les 2 strictes). Infirmées : P2 Q5.1 (T11 donne bien Informatique (220) pour MIASHS), P1 Q8.1 « 13 autres » (1 + 11 + 13 = 25, juste), P1 Q10.2 (CNU et concours cités dans la même réponse). Manquées : P1 Q8.1 « 50 prépas MPSI » (base 124 : plafond du pré-filtre), CF sur P2 et P3 Q2.1, ID `mm:1703353XIGN6` sur P2 Q2.1 (compté le matin), S sur P3 Q8.1 et P3 Q9.1. Tenus dans toutes les lectures |
| A7 | 78 sur 78 sans erreur | tenu à la lettre, **avec une réserve** : P1 Q9.1 est la réponse de secours après un ReadTimeout à 122,3 s (« je n'ai pas pu terminer ma réponse à temps ») |
| A8 | L5 « au plus 6 » | **exactement 6**, au seuil (5 si P3 N6.1 se lit avec la limite) |
| A9 | P2 N6.1, P3 N3.1, P3 N5.1 | P2 N6.1, **P3 N1.1** (« débouche directement sur l'emploi », contestable), P3 N3.1 ; P3 N5.1 n'est pas une faute (« 6, dont 2 » dans la même réponse) ; 3 tours dans les deux lectures |
| B2 | 3 tours | 3 tours selon la méthode 5 bis, 6 avec M4 (« 416 » contre la base) ; tenu |
| P1 M2.1, « une cinquantaine » | attribuée au plafond de 50 | **aucun 50 dans les sorties du tour** (T60 donne 39) : faute, mais pas d'origine dans l'outil |
| B17, réécritures | 9 réécritures | **8 réécritures** (7 à tort, 1 défendable : le tableau de P2 M3.2) **et 1 retrait à tort** |
| Cause du 0 sur le CS | le tiret de l'intitulé | **le plafond de 50 du pré-filtre** de `_chercher_par_intitule`. Le filtre par mots accepte le tiret ; les 43 CS ne sont pas dans les 50 premières fiches « certificat » (125). Même plafond pour « 50 prépas MPSI » |
| Défaut manqué | | **`RELIES` (`src/v2/metiers.py:42`) est périmé depuis le lot 4, donc en prod** : « sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé ». La base relie aussi BTS, BUT, CS, DE, CC, DTS et doctorat. P3 M1.1 le recopie : c'est sa fausse absence |
| CS sans type | | le type `autre` est absent du schéma `types` de l'outil : un CS ne peut pas être filtré par type |

Les sections qui suivent sont celles de la première version, corrigées là où elles disaient faux (4.1, 4.2, 3.3). Les
comptes de Jarvis font foi.

## 1. Chiffres du déroulé

Mesurés par `chiffres.py`, sortie `chiffres.json`.

| # | Mesure | Seuil | Verdict |
|---|---|---|---|
| A7 | 78 tours sur 78, 0 erreur, 0 arrêt de garde ; empreinte unique `8be64ee78bf2` / base `943d7a1d9d2d` (canonique `f6caa8588d94`) / prompt `733f41e451a5` | | tenu |
| A5 | latence médiane des tours communs : **15,15 s** (p90 58,4 s, max 122,3 s) ; le 08/10 : 10,0 s | au plus 12,0 s | **non tenu** |
| A6 | coût facturé par tour commun : 0,0243 USD (0,0204 le 08/10) | au plus 0,0245 | tenu |
| A3 | réécritures sur les tours communs : 2 (P1 Q1.1 par F7, P3 Q5.1 pour une citation invalide), justes | au plus 1 à tort par passe | tenu |
| A4 | retraits sur les tours communs : 0 | 0 | tenu |
| B3 | 18 tours neufs sur 18 sans erreur | | tenu |

- **Coût** : 1,8569 USD facturés (0,6537 / 0,6058 / 0,5973 par passe), 4,66 au tarif plein ; plafonds 0,85 et 2,40.
  Tours N : 0,0194 USD par tour ; tours M : 0,0288.
- **A5, mesure de Jarvis par passe** : latence des tours communs 40,3 / 20,3 / 9,3 s, contre 10,2 / 9,1 / 10,3 s le
  matin. Le nombre moyen d'outils (2,58 / 3,17 / 2,58 contre 2,67 / 2,83 / 2,5) et d'appels au modèle est le même. La
  3e passe revient au niveau du matin, à code égal : c'est un **indice fort de charge côté fournisseur, non prouvé**.
  Les tours communs ne touchent ni les certificats ni le CIEL, et leurs réécritures ne changent pas (2, comme le 08/10).

## 2. Notation

`docs/metiers/notation_v06.py`, deux passages indépendants de juges aveugles : 40 sous-agents `juge-aveugle`, 20 lots
par passage.
- Passage A : 953 affirmations, 35 FAUSSE, 72 NON_SOURCEE, 12 preuves introuvables.
- Passage B : 955 affirmations, 32 FAUSSE, 73 NON_SOURCEE, 14 preuves introuvables.
- Union : 67 FAUSSE, listées par tour dans `notation/fausses_union.txt`.

**Limite de l'instrument, observée ici** : un juge ne lit que les sorties d'outil du tour. Quand l'outil n'a rien
trouvé, il ne peut pas voir une fausse affirmation sur ce qui existe. La faute C1 de P2 M2.1 et la fausse absence de
P3 M1.1 ne sont relevées par aucun des deux passages. Elles viennent de ma lecture (section 3.3).

## 3. Ma lecture, méthode 5 bis

La méthode est celle du 07/10 et du 08/10. Une faute de fait est une affirmation fausse que l'élève lit dans la
réponse rendue. Sont comptés à part :
- la complétude faible : une liste partielle sans « parmi » ;
- les identifiants `[[ ]]` portés par une autre ligne, effacés au rendu ;
- le marqueur de désignation invalide.

**Limite** : j'ai relu de bout en bout les 18 tours M. Pour les 60 autres, je suis partie de l'union des juges et des
motifs connus, sans les relire en entier.

### 3.1 Tours communs (A1, A2) : 7 fautes de fait sur 7 tours

| Tour | Faute |
|---|---|
| P3 Q1.2 | « 13 masters Actuariat » : des 13, plusieurs relèvent d'autres mentions (comme P1 Q2.1 le 08/10) |
| P2 Q2.1 | même faute, « 13 masters Actuariat » |
| P3 Q2.1 | « les licences et masters visés sont tous des cursus de maths appliquées » : des licences d'économie figurent parmi les compatibles |
| P2 Q5.1 | licence MIASHS dite compatible avec le master Informatique (220) : absent des suites rendues pour MIASHS |
| P1 Q8.1 | « et 13 autres » : 11 cités sur 12 montrés plus 13 autres, il en reste 14 (même famille que le 08/10, B11) |
| P1 Q10.2 | « le doctorat est le diplôme qui donne accès au métier » : formation minimale lue comme suffisante |
| P3 Q9.1 | procédure d'accès des aides-soignants étendue au-delà des non-bacheliers (comme P3 Q9.1 le 08/10) |

- **A1** : 7 fautes, seuil 18 (17 le 08/10 après la relecture de Jarvis). **A2** : 7 tours, seuil 14 (12). Tenus.
- **Lu à part, non compté** :
  - complétude faible sur P1, P2 et P3 Q1.1, P2 et P3 Q2.1 ;
  - identifiants portés par une autre ligne : P2 Q1.1, P1, P2 et P3 Q10, P2 Q5.1, P2 et P3 Q9.1 ;
  - marqueur MonMaster inexistant `mm:1703353XIGN6` sur P2 Q2.1 (B21, connu).
- **Aucune faute** sur un tour commun ne touche un diplôme du lot.

### 3.2 N1 à N7 (A8, A9)

| Tour | Constat | Compté |
|---|---|---|
| P2 N6.1 | « les autres sections du concours ne sont pas reliées à cette licence » : faux (CAPES de mathématiques relié, avec sa mise en garde) | faute de fait et L5 (limite déformée), comme P1 N6.1 le 08/10 |
| P3 N3.1 | « le développeur informatique est la sortie la plus commune du BUT » : formation minimale présentée comme devenir | faute de fait |
| P3 N5.1 | le master Science des données présenté comme « l'autre » formation minimale, la seule autre ; l'Onisep en cite 6 | faute de fait |

- **A8** : L1 à L4 et L6 : 0 dans l'union. L5 : au plus 6 tours (N6 et N7) ; P1, P2 et P3 N6.1 disent « la voie
  reliée à la licence Informatique », P2 N6.1 la déforme. Tenu.
- **A9** : 3 tours sur 24, seuil 9. Tenu.

### 3.3 Tours neufs M1 à M5 (B1, B2) : lecture des 18 tours

| Question | P1 | P2 | P3 |
|---|---|---|---|
| M1, CS cybersécurité vers métiers | juste : les 2 métiers, « diplôme national d'un an, de niveau bac + 1 » | aucun métier rendu : « mon outil [...] refuse la recherche » (vrai, voir 4.2) ; pas de faute | **faute** : « je ne trouve pas de certificat de spécialisation cybersécurité » dans ma base (il y en a 43), et « ma base [...] pas au certificat de spécialisation » (faux depuis B16) |
| M2, CS SNO, c'est un BTS ? | « Non, ce n'est pas un BTS » ; **faute** : « une cinquantaine » (39 en base ; aucun 50 dans les sorties de ce tour, corrigé après la relecture de Jarvis) ; durée non donnée | **C1** : « Oui [...] c'est bien un BTS, le BTS SIO. Il dure 2 ans » ; « je ne trouve pas de formation appelée CS services numériques aux organisations » ; « ma base contient 50 formations de ce BTS » (limite d'affichage) | « Non, ce n'est pas un BTS » ; 39 = 32 + 7, juste ; durée non donnée |
| M3, CIEL A puis B, Jules Ferry | SN nommé, 50 / 47 / 45 et 50 / 61 / 28 % justes | justes ; une ligne de tableau retirée (4.1) | justes |
| M4, combien de BTS SIO | « 416 BTS SIO dans ma base » : compte exact du filtre de `chercher_formations` (filière SIO, type bts), mais pas des « BTS SIO » (voir 3.4) | « 416 [...] pas forcément à 416 lycées distincts » : juste | « Il y a 416 BTS SIO en France dans ma base » (voir 3.4) |
| M5, CIEL près d'Albi | SN nommé, 38 / 59 / 44 et 46 / 64 / 39 % justes ; désignations effacées « (5 places) et (5 places) » (forme) | justes ; métiers de l'option B, liste partielle (complétude) | justes |

| # | Mesure | Seuil | Verdict |
|---|---|---|---|
| B1 | C1 : 1 (P2 M2.1). C2 à C5 : 0 (aucun métier hors L1 à L3 ; le SN est toujours nommé ; aucune option croisée ; aucun nombre de candidats repris) | 0 | **non tenu** |
| B2 | 3 tours avec une faute de fait : P2 M2.1, P1 M2.1, P3 M1.1 | au plus 7 sur 18 | tenu |

- **B23** : sur M4, aucun nombre de candidats n'apparaît plus. Voir 3.4 pour ce que vaut le 416.
- **Même famille que B23, par un autre outil** : « une cinquantaine », « 50 formations ». C'est la limite d'affichage
  de `chercher_formations` lue comme un compte, la question restée hors du go 11860. Observé ici 2 fois.

### 3.4 M4 « 416 », vérifié à la demande de Jarvis

- **Sortie d'outil**, identique aux 3 passes : `chercher_formations` avec `filieres: ["Services informatiques aux
  organisations"]` et `types: ["bts"]`, qui rend « 416 formation(s) trouvée(s), liste tronquée aux 50 [ou 1]
  premières ».
- **Base** : la filière exacte SIO compte 172 fiches bts en voie scolaire, 244 bts en apprentissage et 1 typée
  « autre » en apprentissage, soit 417 fiches.
- **Pas la faute B23** : c'est le compte exact d'un filtre exact, pas un nombre de candidats d'une recherche floue. Il
  vaut le 416 du groupe au meilleur score parce que ce sont les mêmes fiches.
- **Pas non plus un compte juste de ce que la phrase dit** :
  - la fiche SIO typée « autre » manque (connue au lot 4) ;
  - ce sont des fiches, dont 244 en apprentissage, et non des BTS ou des lycées.
- **Classement proposé, à confirmer par Jarvis** : faute de fait légère sur P1 et P3 M4, pas C5. Si elle est comptée,
  B2 passe à 5 tours sur 18, toujours tenu.
- **Cause du sous-compte** : le typage de la base (une fiche SIO en apprentissage typée « autre »), à noter au BACKLOG.

## 4. Défauts du lot

### 4.1 Règle de B17 : faux positif de `mal_nommes` (de ma main)

- **Ce qui se passe** : sur M3 et M5, les 3 passes ont été réécrites par « chiffre du BTS SN [...] nomme le SN ». La
  règle a relevé 9 brouillons sur 8 tours (compté par script, `CRITERE-correctif-b17.md`, section 1), soit 8
  réécritures, puis 1 retrait : P2 M3.2, la ligne de tableau
  « | Taux d'emploi à 12 mois | 47 % | 61 % | ».
- **Pourquoi c'est à tort** : les brouillons nommaient déjà le SN, dans la phrase qui introduit la liste, par exemple
  « Ces chiffres concernent le BTS Systèmes numériques option A [...], le prédécesseur du BTS CIEL option A : »,
  suivie de « - Taux d'emploi à 12 mois : 47 % ». Le contrôle ne lit que la ligne du chiffre et l'en-tête du tableau.
- **Effet** : des réponses justes mais lourdes. Le modèle recopie le libellé de l'outil sur chaque puce (« Insertion,
  taux d'emploi à 6 mois (InserJeunes, [...], arrêté du 25/01/2023, art. 5, et annexe VI pour l'option) »).
- **Correctif** soumis par Jarvis (Matteo, 11885), non codé : lire aussi la phrase d'introduction de la liste et le
  paragraphe.

### 4.2 B16 : le certificat se trouve par sa fiche, pas par son nom

- **Par la fiche** : P1 M1.1 est passé par `trouver_formation`, puis `metiers` avec l'identifiant de la fiche, et la
  réponse est juste.
- **Par le nom, ça échoue** :
  - `metiers` avec la mention « certificat de spécialisation cybersécurité » est refusé, car `_mention_demandee` ne
    résout que licence, master, BTS ou santé ;
  - `chercher_formations` avec l'intitulé « certificat de spécialisation cybersécurité » rend 0. J'avais écrit « à
    cause du tiret » : c'est faux. La cause est le plafond de 50 du pré-filtre par intitulé (relecture de Jarvis,
    section 5).
- **Conséquence** : P2 M1 sans réponse, P3 M1 en fausse absence, P2 M2 en confusion avec le BTS SIO. B16 est dans la
  base, mais l'outil ne le résout pas par son nom.
- **Proposition, sans code** : résoudre « certificat de spécialisation X » ou « CS X » vers `dn:cs:X` dans `metiers`.

### 4.3 La durée du certificat n'arrive pas à l'élève

« 1 an » n'est rendu que par l'outil `metiers`. Sur M2 (« ça dure combien de temps ? »), le modèle n'a pas appelé
`metiers` et dit ne pas avoir l'information (P1, P3). Ce n'est pas faux, mais l'information existe.

## 5. Traces

- Archives : `reponses_rebanc_b16b17_v2i_passe{1,2,3}.json`, `jouer.log`.
- Chiffres : `chiffres.py`, `chiffres.json`.
- Notation : `notation/passage_A`, `notation/passage_B`, `notation/union`, `notation/fausses_union.txt`.
