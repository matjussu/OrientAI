# Lot du vérificateur des chiffres : rapport (29/10, Claudette 2)

Décision de Jarvis du 29/10, après l'éclaireur ciblé (`results/multiversion/2026-10-28_eclaireur_chiffres_cible/
RAPPORT.md` : critère (1) tenu, (2) et (3) tombés) : le vérificateur n'entre pas dans P2 ; il devient son propre lot,
avec sa propre recette (P2.1 ou P3). Ce rapport dit ce que le lot a corrigé depuis, sans dépense, et ce qui reste avant
sa recette. Branche `feat/verificateur-chiffres`, poussée.

## 1. Portée (critère 3 de l'éclaireur ciblé) : FAIT

- **Défaut** : B285 accolait le nom d'une formation à un chiffre national (PIE-02.0 : « 65 % ... (chiffre national)
  (Université Toulouse Capitole) » ; V-MAT-02.0, deux effectifs nationaux).
- **Règle** (`chiffres.classe_portee`, portées relevées dans les traces du 28/10) :
  - nationale, national, université : la valeur ne dit rien d'une formation ; hors de la règle de même proposition,
    jamais nommée ;
  - formation, et `insertion.*` sans portée (InserSup de la mention dans l'établissement : le chiffre de la formation,
    raffinement validé par Jarvis) : la règle s'applique, B285 nomme ;
  - prédécesseur, SCEI, procédures : jamais nommés ; hors de sa proposition, la valeur est suspecte (réécriture, puis
    retrait). L'ajout « gardée si son bloc parle de sa formation » a été essayé puis retiré (section 3 bis, B292).
- **Preuve** :
  - témoins sur les 2 phrases réelles, rouges sur le code d'avant (10a64a91, copie `git archive`) ;
  - levier `portee_nationale_nommee` rouge ;
  - témoin du prédécesseur, dans son bloc et hors de son bloc.

## 2. Forme : FAIT

- **Un nom par bloc : essayé, puis RETIRÉ** (section 3 bis, B292). Le nom reste écrit à chaque proposition.
- **Nom distinctif, à la place** (accord de Jarvis, d82d6252) :
  - le nom court s'il est unique dans la réponse ;
  - sinon le segment de l'intitulé qu'aucune rivale ne porte, suivi du nom court (« Parcours DEFI Mathématiques,
    Université de Rennes (EPE) » au lieu de l'intitulé complet) ;
  - jamais un nom ambigu.
  Mesuré avant le code sur 431 réponses (`mesures/nom_distinctif.json`) : médiane de 50 à 44 caractères, 90e centile
  de 139 à 100. 43 formations sur 2 108 ont des attributs publics identiques à une autre de la même réponse (EPITA x3,
  Lyon 2, PASS de Rennes, MIAGE de Nantes) : aucun nom ne les sépare, déjà avant le lot. Le code n'écrit pas leur nom,
  et leur valeur hors proposition suit la règle stricte. Levier `nom_ambigu_ecrit` rouge.
  Falsification sur le code (`resultat_nom_distinctif.json`) :
  - marqueurs retirés : 0 paire fausse acceptée en silence ;
  - marqueurs gardés : 1, l'artefact de fabrication connu ;
  - coût du refus : 17 et 24 paires vraies de plus relevées (marqueurs retirés, puis gardés).
  L'instrument a été corrigé pour lire les relevés de `controler` (sa 1re version comptait en silence les valeurs au nom
  ambigu, que le contrôle rend suspectes).
- **Jamais au milieu d'une phrase** : plusieurs formations dans une proposition donnent « (dans l'ordre : A ; B) » en fin
  de proposition, au lieu de « 82 % (IUT ...) des admis à Aix ».
- **Forme orale nommée** : « 1 diplômé sur 2 » au lieu de « 1 sur 2 des diplômés » pour une table fermée de noms. Hors
  de la table, le pourcentage (« 40 % des lycéens »). Levier `fraction_des_brute` rouge.
- Tests : 83 verts ; chacun des 18 leviers du module fait rougir au moins un test (vérifié le 29/10).

## 3. Rejeu des 24 + 10 tours (`docs/chiffres/mesures/rejeu_b285.py`)

0 USD, lecture seule de ~150 fiches, garde mémoire à 1 500 Mo (tour donné par Jarvis). Code final du lot (après B292).

| | Code d'avant B285 | Code du lot |
|---|---|---|
| Phrases retirées (25 tours avec brouillon) | 27 | **2** : « un diplômé sur deux » (chiffre écrit à la main) ; V-INF-03.0, une valeur de prédécesseur hors de sa proposition, juste, retirée par la règle stricte (dans le pipeline, une réécriture la précède) |
| Paires contrôlées par le nom écrit | | 23 |
| Paires fausses | | **0** |
| Chiffres nationaux | | 4, aucun nommé |

**Le contrôle des paires lit la portée** de chaque valeur dans les sorties d'outils. Il est calculé sans `nommer` ni
`classe_portee`. Sous le levier `portee_nationale_nommee`, il relève 3 paires fausses
(`rejeu_b285_levier_portee.json`) : il voit le défaut que le contrôle d'avant ne voyait pas. Deux défauts du contrôle
lui-même, vus au 1er run et corrigés avant le résultat retenu, sont écrits dans le script :
- le « ; » placé entre parenthèses coupait la proposition ;
- il ne recevait pas les chiffres de l'élève.

## 3 bis. B292 : falsification du « nom par bloc » et du « prédécesseur gardé par son bloc » : les deux tombent

`docs/chiffres/mesures/falsification_bloc.py` (tour de Jarvis, garde 1 500 Mo, pic 156 Mo, 30 s), matériau du 28/10
inchangé. Une paire est acceptée en silence quand elle n'est pas relevée et que le code n'écrit pas son nom.

| Paires fausses, marqueurs retirés (2 557) | Relevées | Nommées | **En silence** |
|---|---|---|---|
| Un nom par proposition (témoin) | 1 002 | 1 555 | **0** |
| Un nom par bloc | 1 002 | 1 273 | **282 (11,0 %)** |
| Prédécesseur strict (témoin) | 2 557 | 0 | **0** |
| Prédécesseur gardé par son bloc | 2 275 | 0 | **282 (11,0 %)** |

Marqueurs gardés : 1 paire fausse en silence dans toutes les configurations, témoins compris (l'artefact de fabrication
du 28/10 : le jeton tombé juste après le marqueur de sa propre formation). La règle du bloc acceptait même plus de paires
fausses (282) que de vraies (13) en silence : sous une liste, la formation la plus proche au-dessus est souvent une
autre.

**Décision appliquée** (critère de Jarvis : proportion non nulle) : les deux règles sont retirées du code avec le
levier `nom_par_proposition`. Le témoin `test_un_nom_a_chaque_proposition_meme_dans_le_bloc_de_sa_formation` est rouge
sur 4558bad8 et empêche leur retour. Coûts acceptés :
- la répétition du nom complet (V-MAT-02.1) revient ;
- la phrase de prédécesseur de V-INF-03.0 repasse par la réécriture, puis par le retrait.

## 4. Latence (`docs/chiffres/mesures/latence_v9.py`, `latence_v9.json`)

Hors ligne, traces seules. Mêmes tours en v2r (prompt v8) et en v2r9 (prompt v9), même cerveau (Mistral), même date
figée.

| Mécanisme | 28/10 (24 tours) | 29/10 (10 tours) | Lecture |
|---|---|---|---|
| Prompt système | 11 181 contre 13 330 caractères (+19 %) | idem | sur ~45 000 jetons d'entrée par tour |
| Jetons d'entrée du tour (rapport médian) | 0,96 | 1,05 | **pas en cause** |
| Sorties d'outils lues | 1,06 | 1,09 | faible (valeurs calculées) |
| Raisonnement de la 1re rédaction | **1,44** | **1,65** | **le mécanisme mesuré** |
| Texte écrit | 1,07 | 1,22 | faible ; les jetons prennent ~450 caractères contre ~120 pour les marqueurs, ~100 jetons de sortie |
| Débit du serveur (caractères par seconde) | **0,68** | 1,07 | le 28/10, Mistral était plus lent |
| Durée de la 1re rédaction | 2,21 | 1,63 | |

- Le 29/10, à débit égal, la 1re rédaction dure 1,63 fois plus longtemps, et le raisonnement est 1,65 fois plus long :
  **c'est le raisonnement qui allonge**.
- Il ne croît presque pas avec le nombre de jetons écrits. Sur 25 tours, la corrélation est de 0,3 ; le rapport médian
  est de 1,56 à 5 jetons ou moins, contre 1,62 au-delà. Il augmente même sans aucun jeton (V-SAN-19.0, 1,68 et 4,81).
- **Supposé, non établi** (le texte du raisonnement n'est pas dans les traces) : c'est la charge des règles de la v9 qui
  coûte, et non la recherche du libellé de chaque jeton.

**Pistes, une par mécanisme (aucune codée, aucune sans mesure)** :
1. **Raisonnement (règles du v9)** : alléger la section des chiffres, maintenant que le code répare ce que le modèle
   oublie. B285 nomme une valeur hors proposition, un chiffre national est hors règle, le jeton invalide devient un
   repère. Les lignes « chaque puce reprend l'identifiant, un intertitre ne suffit pas », B286 et « fais deux phrases
   pour comparer » peuvent sortir. Mesure : longueur du raisonnement de la 1re rédaction, v9 contre v9 allégée, sur
   les 10 tours du ciblé (banc payant, à proposer avec budget).
2. **Conditions de mesure** : les trois passages ont été joués chez Mistral (conditions de la recette v2r), alors que la
   prod sert le cerveau chez Scaleway depuis le 20/10. La recette du lot devrait mesurer la latence chez Scaleway, là où
   elle compte.
3. **Échéance avant le 1er brouillon** : le repli existant (`REPLI_EFFORT = "low"`) n'aide pas chez Mistral (sonde du
   26/10 : `low` y raisonne autant que le défaut) ; chez Scaleway, `low` n'écrit aucun raisonnement (Q5 du 26/10, un seul
   cas mesuré). Une rédaction qui dépasse un seuil pourrait être rejouée en repli avant l'échéance. Cela relève du lot de
   vitesse et d'une décision sur la qualité d'une rédaction `low` : à soumettre, pas à coder ici.
4. **Prompt et texte écrit** : pas de piste ; leur effet mesuré est faible.

## 5. B241 et la ligne du v9 de la v2s : prêts

`[[ens:XXXXXXXX#libellé]]` codé, testé (4 tests, levier `portee_absente` rouge), hors de la règle de même proposition,
jamais nommé (`nommer` ignore les ensembles). Ligne proposée pour le v9 de la v2s :
`docs/chiffres/RAPPORT-implementation-rejeu.md`, section 1 quater, à ajouter à son intégration (le v9 est désormais
b403fa4aefd9).

## 6. Reste avant la recette du lot

- B289 : piste 1 de la latence, à mesurer sur banc, sur go.
- Défauts de forme restants (B290, B291) : nom de jeton de fiche très long (l'option recopiée deux fois, V-INF-10.1), et
  parenthèse du modèle redondante après un nom rendu (« ... Saint Charles (60 places ...) (Saint-Charles) »).
- La recette du lot : proposée dans `docs/chiffres/PROPOSITION-recette-lot.md` (trois bras le même jour chez Scaleway :
  v2r, v9, v9 allégée ; 24 tours ; plafond 11 USD), à porter par Jarvis à Matteo.
