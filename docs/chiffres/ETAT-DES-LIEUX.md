# Chiffres de Claire : état des lieux du vérificateur (ordre 2026-10-28-0840, livrable 1)

Rédigé le 28/10/2026 par Claudette 2, sur `main` a0726e11 (v2r en prod), branche `feat/verificateur-chiffres`.
Hors ligne, 0 USD, aucun appel de modèle. Point d'étape demandé par Jarvis avant toute conception.

Rejouer : `.venv/bin/python docs/chiffres/mesures/etat_des_lieux.py` (30 s, écrit `docs/chiffres/mesures/etat_des_lieux/`),
puis `.venv/bin/python docs/chiffres/mesures/relecture_paires.py docs/chiffres/mesures/etat_des_lieux 40` pour
l'échantillon relu en section 5 (graine fixe 20261028). Les tirages relus en section 4 sont ceux de la commande donnée
en annexe A.

## 0. En une page

1. **Le filet tient : aucun chiffre non adossé n'arrive à l'élève.** Sur 1 188 tours d'octobre rejoués avec le
   vérificateur de `main`, une seule réponse servie garde un chiffre non adossé (une v2c, ancienne). Le prix : 218 tours
   sur 1 188 ont au moins un chiffre non adossé au 1er brouillon, 191 sont réécrits pour cela, 17,2 s de cerveau en
   moyenne par réécriture, 7,8 % du temps total du cerveau sur le corpus.
2. **Ce qu'il arrête est presque toujours juste.** 408 chiffres non adossés aux 1ers brouillons. Relus à la main : les
   46 « inexpliqués » et 10 tirés au sort dans chacune des 5 autres familles (96 chiffres). Faux : 12, **tous dans la
   v2q** (variante « sans réflexion », jamais en prod) ; hors v2q, 0 faux dans l'échantillon. Le reste : calculs justes
   (sommes, compléments, coût sur plusieurs années), montants écrits dans le texte d'une fiche sans valeur structurée,
   arrondis, fractions à dénominateur non admis (« 1 sur 7 »), années lues comme effectifs, et 16 qui ne sont pas des
   chiffres de donnée (« sûr à 100 % »). Le constat du 14/10 (0 inventé sur 40) tient sur 10 fois plus de chiffres.
3. **Ce qu'il laisse passer, il ne peut pas le voir : la paire chiffre-formation.** Un chiffre est adossé dès qu'une
   valeur de même unité de la conversation le porte, quelle que soit la formation. Dans le texte libre, la paire n'est
   lisible que pour 44 % des chiffres adossés (un marqueur `[[id]]` dans la même phrase) ; le modèle écrit le marqueur
   tantôt avant, tantôt après les chiffres, ou groupé en fin de ligne. Un contrôle des paires sur ce texte donne 71
   alertes, dont 1 vraie sur 40 relues. **Les erreurs de fait chiffrées des derniers bancs sont toutes de ce type ou
   d'une généralisation** (Saint-Charles 47 %, Beaune, « 710 places et 21 % », « entre 0 et 175 € ») : chaque chiffre y
   est adossé, aucune n'a été vue.
4. **Environ 4 000 nombres « autres » ne sont lus par personne**, en plus des années, durées et rangs : bornes basses de fourchette sans unité
   (120), « candidatures » (191), « sortis » et « sortants » (170), distances (530), comptes de formations, etc.

Conclusion pour la suite (constat, pas encore conception) : le mécanisme actuel est un bon filet contre l'invention,
coûteux et aveugle à la paire. Les faux qui comptent sont des chiffres justes attachés à la mauvaise formation, ou
généralisés. C'est exactement ce que le principe du 14/10 (le modèle désigne, le code écrit) supprime par construction :
la paire devient une donnée (`id`, notion) et non une position dans une phrase.

## 1. Corpus et instrument

- Lignes de `results/**/*.jsonl` dont le chemin porte une date d'octobre 2026 et qui ont une trace v2 (outils, valeurs
  structurées, brouillons) : 40 fichiers, **1 188 tours** après dédoublonnage sur le texte du 1er brouillon (961
  doublons : les bancs recopient les réponses de référence à l'octet), 339 tours sans brouillon (crise, court-circuit,
  secours) écartés.
- **65 fichiers d'éclaireurs et rebancs** (`results/demo/2026-10-*/reponses_*.json`, 936 tours) **ne gardent pas les
  valeurs structurées des outils** : le vérificateur n'y est pas rejouable (tout y paraît non adossé). Leurs verdicts
  enregistrés au moment du tour sont lus à part : 4 379 adossés et 68 non adossés aux 1ers brouillons, 32 au dernier.
  Les tours de prod (`results/demo/2026-10-20-eclaireur-scaleway/tours_*.jsonl`) n'ont pas de trace : hors mesure.
- Valeurs : celles des outils de la conversation jusqu'au tour (même règle que `docs/v2/mesures/rejeu_verificateur.py`).
- Textes : 1er brouillon (écriture libre du modèle), dernier brouillon (après réécriture), réponse servie (son corps :
  la liste « Sources » est écrite par le code et ses URL encodées, « %20 », se lisent comme des pourcentages ; 72 des
  83 « non adossés servis » du premier passage venaient de là).
- Vérificateur : `src/v2/verificateur.py` de `main` (a0726e11), importé tel quel. Les archives anciennes ont été
  produites par des vérificateurs plus anciens ; les verdicts ci-dessous sont ceux d'aujourd'hui.

Par version (dernier brouillon, `resume.json`, `par_version`) :

| Version | Tours | Chiffres (1er brouillon) | Non adossés 1er | Non adossés dernier | Non adossés servis |
|---|---|---|---|---|---|
| v2c, v2e5, v2f | 185 | 2 526 | 14 | 1 | 1 |
| v2i, v2j, v2k | 223 | 1 718 | 46 | 6 | 0 |
| v2l | 148 | 1 346 | 64 | 3 | 0 |
| v2n, v2o | 202 | 1 918 | 87 | 25 | 0 |
| v2p | 224 | 2 109 | 89 | 18 | 0 |
| v2q (jamais en prod) | 79 | 819 | 52 | 25 | 0 |
| v2r (prod) | 127 | 1 153 | 56 | 8 | 0 |
| **Total** | **1 188** | **11 589** | **408** | **86** | **1** |

Le dernier brouillon garde 86 non adossés ; le nettoyage retire leurs phrases (95 phrases retirées sur le corpus).

## 2. Le vérificateur actuel, ce qu'il fait et ce qu'il ne regarde pas

Lu dans `src/v2/verificateur.py` (`chiffres`, `verifier`, `_porteurs`) et `src/v2/pipeline.py` (`_controler`, réécriture,
`_nettoyer`) :

- **Lit** : pourcentages, euros, places (`src/eval/battery/numbers.py`), effectifs suivis de candidat, vœu,
  proposition, admis, inscrit, diplômé, et fractions orales à dénominateur 2, 3, 4, 5, 10 (« 1 candidat sur 2 », « la
  moitié des admis »), avec leur qualificatif (« environ », « plus de », « presque »).
- **Adosse** un chiffre si une valeur de même unité rendue par un outil de la conversation l'égale à la tolérance
  (0,5 ; 0,51 point pour un %), ou si un pourcentage justifie la fraction (2,5 points ; la notion de la fraction filtre
  les clés : candidats vers taux d'accès, diplômés vers insertion, admis vers répartition).
- **Agit** : un non adossé au 1er brouillon déclenche une réécriture (une seule) ; au 2e, la phrase est retirée ; si
  tout part, réponse de secours.
- **Ne regarde pas** :
  - la **formation** : n'importe quelle valeur de la conversation adosse le chiffre (B93, B111 de `main`) ;
  - la **notion** et l'**année** d'un chiffre écrit (sauf la classe d'une fraction et la période d'un montant) : un
    taux d'accès dit pour une part de boursiers, ou la valeur de 2023 dite pour 2025, passe ;
  - la **généralisation** : « les formations publiques coûtent entre 0 et 175 € » s'adosse nombre par nombre (B241) ;
  - les **nombres sans unité contrôlée** (section 6).

## 3. Paires et généralisations : les erreurs de fait que les bancs ont trouvées

Vérité terrain : les erreurs de fait chiffrées classées par les juges et relues à la main depuis le 13/10.

| Erreur | Banc | Type | Vue par le vérificateur |
|---|---|---|---|
| « à Semur-en-Auxois et Beaune, plus d'un admis sur 3 venait d'un bac techno » (Beaune 31 %) | v2l V-SAN-19.1 | fraction dite pour deux formations, une seule la porte (B93) | non : adossée par Semur ; la phrase n'a aucun marqueur |
| « Marseille Saint-Charles : 60 places, taux d'accès 47 % » (44 % ; 47 % est Aix) | v2p V-INF-11.0 | paire fausse | non |
| « 710 places et 21 % » (la formation à 710 places a 29 %) | rejeu du 20/10, Q5 | paire fausse (B111) | non |
| « les formations paramédicales publiques coûtent entre 0 et 175 € par an » | v2r V-SAN-20.0 | généralisation depuis 3 fiches (B241) | non : chaque borne est adossée |

Aucune de ces 4 erreurs ne contient un chiffre absent des données. Les 12 chiffres inventés trouvés au 1er brouillon
(section 4) sont tous arrêtés par le vérificateur avant l'élève.

## 4. Non adossés du 1er brouillon : ce que le vérificateur arrête

408 chiffres, 218 tours. Classement automatique (`famille_non_adosse`, grossier par construction) puis relecture à la
main : les 46 « inexpliqués » en entier, 10 tirés au sort dans chacune des 5 autres familles.

| Famille automatique | Nombre | Relus | Juste (calcul, arrondi, texte, lecture) | Au-delà de la règle | Pas un chiffre de donnée | Faux |
|---|---|---|---|---|---|---|
| nombre écrit dans le texte d'un outil (montants EPITA, Croix-Rouge...) | 123 | 10 | 8 | 1 | 1 | 0 |
| proche d'une valeur rendue (« arrondi ») | 80 | 10 | 9 | 0 | 0 | 1 (v2q) |
| total ou multiple d'une valeur (« total ») | 79 | 10 | 9 | 0 | 0 | 1 (v2q) |
| fraction à plus de 2,5 points | 70 | 10 | 1 | 8 | 1 | 0 |
| année | 10 | 10 | 10 | 0 | 0 | 0 |
| inexpliqué | 46 | 46 | 22 | 0 | 14 | 10 (v2q) |
| **Total** | **408** | **96** | **59** | **9** | **16** | **12** |

Détail de la relecture : annexe A. Ce que la colonne « juste » recouvre, par ordre de fréquence :
- **lectures fautives du vérificateur** : « 1 candidat sur 7 » lu comme l'effectif « 1 candidat » (dénominateurs 7, 8,
  9, 25 : 55 fractions au 1er brouillon) ; « 29 admis pour 100 inscrits » ; « près de 2 000 candidats » lu comme une
  année ; « en 2022 » lu comme un effectif ;
- **calculs justes** : 178 + 105 = 283, dit « environ 280 € par an » ; « environ 850 € pour les 3 ans » ; 100 - 92 = 8 % ;
  46 % + 38 % = 84 % « avec mention bien ou mieux » ; 1 044 € sur 5 ans (3 x 178 + 2 x 255) ;
- **montants écrits dans le texte publié par la source** et absents des valeurs structurées (« 10 400 € en 1re année,
  9 900 € en 2e et 3e ») : la plus grosse famille (B108 de la branche v2m) ;
- **arrondis** : « environ 400 candidats », « près de 1 400 », « environ 7 600 », CVEC « environ 100 € ».

« Au-delà de la règle » : fractions à plus de 2,5 points (« près de 9 sur 10 » pour 87 %, « 9 sur 10 » pour 84 %). Les
élisions trompent aussi la lecture : « plus d'1 sur 2 », « moins d'1 sur 2 », « près d'un sur deux » ne sont pas lus
comme qualifiés (le motif attend « plus de ») et la fraction est contrôlée comme « environ » (129 élisions dans les 1ers
brouillons).

Faux : 12, tous dans la v2q (banc du 27/10, « none » au premier appel) : coûts du cycle ingénieur EPITA et Efrei
(9 890 €, 12 000 € par an, totaux 60 030 € et 62 530 € qui en découlent), « 1 022 candidats » (899), CVEC « 202 € »,
coût de l'INSA. Tous arrêtés (réécriture puis retrait).

## 5. Paires chiffre-formation : ce que le vérificateur ne voit pas

Règle de mesure (écrite dans `etat_des_lieux.py`) : pour chaque chiffre adossé hors tableau, candidats = le marqueur
`[[id]]` qui précède et celui qui suit dans la même phrase. Une première règle (le marqueur qui précède seulement) a
donné 383 alertes ; un premier tirage de 20 relues : 20 fausses alertes. Elle a été remplacée avant le tirage ci-dessous.

Dernier brouillon, 11 199 chiffres adossés :

| Paire | Nombre | Part |
|---|---|---|
| juste (un candidat porte la valeur) | 4 878 | 43,6 % |
| dont ambiguë (deux candidats différents, un seul la porte) | 282 | |
| sans marqueur dans la phrase (formation nommée en clair, ou pas du tout) | 5 755 | 51,4 % |
| nationale (portée non formation : SIES, InserSup national, procédures) | 495 | 4,4 % |
| alerte (aucun candidat ne porte la valeur, une autre formation la porte) | 71 | 0,6 % |

Relecture de 40 alertes tirées au sort parmi les 55 des versions v2l à v2r (annexe B) : **1 vraie paire fausse**
(Saint-Charles 47 %, V-INF-11.0, déjà connue) ; 30 artefacts (marqueurs groupés en fin de ligne, comparaison « contre
175 au portail », formation nommée en clair, fourchette « de 7 à 40 % selon la mention ») ; 3 fractions au-delà de la
règle ; 2 lectures fautives (élision) ; 4 non tranchées (2 en v2q, non servies ; une voie sœur EPITA ; une fiche
d'apprentissage non désignée). Beaune n'est pas dans les alertes : sa phrase n'a aucun marqueur.

Ce que cela établit : sur ce texte, **un contrôle des paires serait une machine à fausses alertes** (précision de 1 à
5 sur 40) **et resterait aveugle sur la moitié des chiffres**. Le défaut n'est pas l'instrument : le texte libre ne
porte pas l'information. C'est la mesure qui ferme la voie « ajouter un contrôle de paires au vérificateur actuel ».

## 6. Nombres que le vérificateur ne lit pas

Derniers brouillons, hors marqueurs, URL et liste « Sources », hors chiffres lus par le vérificateur :

| Famille | Nombre |
|---|---|
| années | 4 340 |
| autres | 4 059 |
| durées (ans, mois, semaines, heures) | 1 904 |
| rangs (1re, 2e) | 831 |
| crédits ECTS | 385 |
| niveaux (bac + 3) | 342 |
| listes numérotées | 144 |
| dates | 97 |
| notes sur 20 | 79 |
| % , € ou places non lus (motif du vérificateur manqué) | 29 |

Dans « autres », relevés sur les mêmes textes : distances (530 « km »), effectifs non reconnus (191 « candidatures »,
170 « sortis » ou « sortants »), bornes basses de fourchette sans unité (« de 1 454 à 6 335 € » : 120), comptes de
formations, de mentions, de parcours. Exemple vu au banc v2k : « 378 ont été en position de recevoir une proposition »
(constat 4 du banc v2k, REPRISE du 13/10) n'est pas lu.

## 7. B108 à B116 : deux numérotations

L'ordre cite « BACKLOG B108-B116 ». Ces numéros sont ceux du BACKLOG de la branche `feat/v2m-mecanismes-back`
(worktree `OrientIA-wt-v2m`, jamais fusionnée, relevé : `git merge-base --is-ancestor ebda4447 origin/main` faux) : B108
montants du texte de la source, B109 arrondis et fractions hors règle, B111 notion large d'une fraction d'admis, B113
mesure manquante, B115 le chantier des chiffres désignés. Dans le BACKLOG de `main`, les mêmes numéros désignent autre
chose (B108 filtre chez Scaleway, B111 contrôle des paires, B116 « hacker éuse »). Les items de `main` qui touchent ce
chantier : **B93** (fraction pour plusieurs formations), **B111** (paires), **B121** (faux positif « Lyon 1 150 places »),
**B241** (fourchette généralisée), **B34** (« plus de 50 » non relevé). Les nouveaux items de ce lot partent de B247.

## 8. Ce que cela donne pour la conception (à soumettre, rien n'est décidé)

- 96 % des chiffres écrits sont déjà des valeurs structurées de la conversation (11 176 sur 11 589 au 1er brouillon) :
  la désignation peut s'appuyer sur ce qui existe (`valeurs` : `id`, `cle`, `valeur`, `unite`, `source_id`, `portee`).
- Le reste a trois sources qu'un mécanisme doit couvrir sans retomber dans le texte libre : calculs (sommes,
  compléments, totaux sur plusieurs années), montants du texte publié non structurés, arrondis et fractions (que les
  règles du 14/10 bornent).
- La réécriture coûte 17,2 s par tour réécrit ; 191 tours sur 1 188 la déclenchent pour des chiffres : un mécanisme qui
  rend le non adossé impossible à écrire la supprime en grande partie.
- Les tableaux désignés sont déjà écrits par le code (R7) : le même principe existe pour une forme.

## 9. Limites

- Corpus de bancs, pas de prod : les tours de prod n'ont pas de trace.
- Familles automatiques grossières (« année » contient « près de 2 000 candidats ») : les parts de la section 4 viennent
  de la relecture, sur échantillon de 10 par famille.
- La relecture est d'un seul relecteur (moi), sans second avis.
- Paires : la mesure ne voit ni les paires des phrases sans marqueur, ni les échanges entre deux formations voisines
  quand les deux sont candidates (Saint-Charles n'est vu que dans la phrase où il est seul).
- 65 fichiers d'éclaireurs non rejoués (pas de valeurs) ; leurs verdicts enregistrés sont cités, pas recalculés.

## Annexe A. Relecture des non adossés

Tirage : `non_adosses_b1.json`, familles mélangées par `random.Random(20261028).shuffle`, 10 premiers ; inexpliqués en
entier dans l'ordre du fichier.

- Nombre écrit dans un texte d'outil (10) : 1, 2, 4, 5, 10 justes (montants du texte de la fiche) ; 3 (« pour 100
  inscrits, 29 admis »), 7 (« 1 sur 9 »), 9 (« 2 inscrits sur 100 ») justes mal lus ; 6 au-delà de la règle (« 9 sur 10 »
  pour 46 % + 38 %) ; 8 pas un chiffre de donnée (seuil « ≥ 10 % » du filtre de l'outil).
- Arrondi (10) : 1, 5, 7, 8, 9, 10 arrondis justes ; 4, 6 calculs justes ; 3 juste mal lu (« 98 sur 100 ») ; 2 faux (v2q,
  « 9 % » en L2).
- Total (10) : 3, 6, 7, 8, 9, 10 justes mal lus (dénominateurs 7, 8, 100) ; 1, 4, 5 calculs justes ; 2 faux probable
  (v2q, « 10 places en L2, 34 candidats »).
- Fraction (10) : 1, 2, 3, 4, 5, 7, 8, 9 au-delà de la règle ; 6 pas un chiffre de donnée (« pas 3 sur 4 », repris de
  l'élève) ; 10 calcul juste.
- Année (10) : 1, 3, 5 années lues comme effectif ; 2, 4, 6 à 10 « près de 2 000 candidats ».
- Inexpliqués (46) : pas un chiffre de donnée 1, 4, 5, 6, 12, 13, 14, 15, 17, 20, 21, 22, 42, 43 ; arrondis 2, 27, 28 ;
  calculs justes 3, 7, 8, 9, 10, 11, 16, 18, 19, 23, 24, 25, 26, 29, 33, 40, 44, 45, 46 ; faux 30, 31, 32, 34, 35, 36, 37,
  38, 39, 41 (tous v2q).

## Annexe B. Relecture des 40 alertes de paire

Sortie de `relecture_paires.py ... 40`, numéros de la sortie :
- vraie paire fausse : 25 (v2p V-INF-11.0) ;
- artefacts : 3, 5, 6, 7, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 26, 27, 30, 31, 32, 33, 34, 36, 37, 38,
  39, 40 ;
- au-delà de la règle : 2, 4, 29 ; lectures fautives (élision « plus d'1 », « moins d'1 ») : 1, 8 ;
- non tranchées : 10 et 35 (v2q, non servies, formation désignée sans aucune valeur lue), 20 (5 places en
  apprentissage, fiche d'apprentissage non désignée), 28 (30 260 € porté par une voie sœur de l'EPITA).
