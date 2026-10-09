# Mesure T3, B33, B34, M3 (lot ménage des outils, ordre 2026-10-09-0820, go de Matteo 11950)

Mesures gratuites, hors ligne, sans modèle, faites le 09/10 **avant tout code** sur ces quatre points. Code :
`git archive 40aae973` (T1 et T2 compris ; T3, B33, B34 et M3 ne dépendent pas de T1/T2) et `git archive 1de423d2` (=
prod) pour M3. Base `943d7a1d9d2d` (= prod). Archives : `results/demo/**/reponses_*.json` et `mesures/appels.json`.
Rien n'est proposé au code sans réponse de Matteo.

## T3 : refus générique de `metiers` (`mesures/t3_refus_generique.py` -> `t3_refus_generique_40aa.json`)

Sur les 90 appels `metiers` archivés, **8 reçoivent le refus générique** (« précise le niveau et la mention, ex. ... ») ;
le test d'accès de B26 en ajoute 2. Règle sondée pour une liste « diplômes proches » : les noeuds `dn:` reliés par
`metier_lu` qui partagent au moins un mot plein avec la demande, rangés par nombre de mots partagés, 5 au plus.

| Demande | Ce que la liste nommerait en tête | Lecture |
|---|---|---|
| BTS Diététique | BTS diététique et nutrition (1 candidat) | juste |
| BTS informatique et réseaux | BTS CIEL option A, option B, BTS SIO option A... | juste (CIEL A en tête) |
| BTS cybersécurité informatique et réseaux | BTS CIEL option A, option B, BUT R&T cyber... | juste |
| BTS Cybersécurité, informatique et réseaux, option A : informatique et réseaux | BTS CIEL option A en tête | juste ; c'est le nom exact moins « électronique » : `_lot4_demande` exige la spécialité en entier |
| BTS cybersécurité (accès B26) | BTS CIEL A et B, BUT R&T cyber, CS cybersécurité | juste, nomme le CS et le BTS CIEL |
| BTS services numériques aux organisations (accès B26) | CS services numériques aux organisations, BTS SIO A et B | juste |
| doctorat Mathématiques | « Mathématiques » (deux fois), « Informatique, mathématiques »... | **ambigu** : libellés sans niveau ; le doctorat est relié mais l'expression régulière n'accepte que licence et master |
| MPSI, CPGE MPSI, diplôme d'ingénieur | rien | non reliés : la liste serait vide, le refus devrait alors dire ce qui est relié (`phrase_relies`) |

Lecture : la règle nommerait le bon diplôme dans 6 cas sur 10, serait ambiguë dans 1 (libellés sans niveau) et vide
dans 3. Proposition à trancher : refus qui liste les diplômes proches **avec leur niveau** (« BTS ... », « master ... »),
et, s'il n'y en a aucun, la phrase de ce que la base relie. Levier `refus_generique`. Effet attendu sur les archives :
ces 8 sorties seulement.

## B33 : la ligne T2 de `trouver_formation` lue comme un compte (`mesures/b33_ligne_t2.py` -> `b33_ligne_t2.json`)

66 tours archivés ont une sortie `trouver_formation` portant « N candidats ont le même score que le 10e, dont K non
montrés ». **5 réponses reprennent un nombre de cette ligne, 1 est fausse** : « plus de 50 dans ma base » pour 43
(C9, M1 p1, le cas connu). Les 4 autres sont justes (« 124 prépas MPSI », « 39 formations de ce CS », « j'en trouve
39 ») ou fortuites (« 29 places »). Proposition : ne pas coder B33 seul (1 sur 66) ; il est couvert par B34 ci-dessous
si Matteo retient la règle étroite. Alternative à faible coût : nommer l'unité dans la ligne (« N fiches ont le même
score »), comme M3 le fait déjà ; elle change les 66 sorties archivées.

## B34 : comptes que le vérificateur ne contrôle pas (`mesures/b34_comptes_non_controles.py` -> `b34_comptes_40aa.json`)

Familles contrôlées par `verificateur.chiffres` : pourcentages, euros, places (`numbers.py`) et effectifs (candidats,
vœux, propositions, admis, inscrits, diplômés). **Les comptes de formations, lycées, prépas, métiers, mentions n'entrent
dans aucune famille** : « plus de 50 » n'avait aucune chance d'être relevé.

Sur 372 réponses distinctes archivées : **466 comptes relevés, 2 contrôlés**, 453 présents tels quels dans une sortie
d'outil du tour. 13 absents :
- 7 « au moins 17 ans » (condition d'âge, fait de procédure, pas un compte) ;
- 5 dérivations justes du modèle : « 14 métiers » (4 fois, 14 lignes rendues par `metiers`), « 23 autres mentions de
  master » (25 rendues par `suites`, 2 nommées à part) ;
- **1 faux : « plus de 50 » pour 43.**

Proposition à trancher : (a) ne rien coder (1 faute sur 466) ; (b) règle étroite : un compte précédé de « plus de »,
« au moins » ou « près de » et suivi d'un nom de compte ou de « dans ma base », absent des sorties d'outils du tour, est
traité comme un chiffre non adossé (réécriture, puis retrait). Sur les archives, (b) relèverait le seul faux et aucun
des 12 autres absents. Une famille « compte » générale relèverait aussi les 5 dérivations justes : déconseillée.

## M3 : la ligne « CS voisins » (B26) sans effet observé (`mesures/m3_effet.py` -> `m3_effet.json`)

- Dans les archives, **la ligne n'apparaît dans aucun tour** depuis sa création : l'éclaireur et le mini rebanc de B26
  cherchaient en `cs` (la ligne ne se déclenche pas), et le témoin de prod du 09/10 n'archive pas les sorties d'outils.
- Témoin de prod « Il y a un BTS en services numériques aux organisations ? » rejoué sur le code de prod (`1de423d2`) :
  les deux formes d'appel compatibles avec l'étape affichée (`types: ["bts"]` avec la filière ou avec l'intitulé)
  rendent 0 **et** la ligne « 39 fiche(s) de la filière ... leur type est « cs » ». La ligne a donc très probablement
  été servie, et le modèle a suivi la consigne qui la précède (« 0 ... Élargis ou reformule la recherche ») en
  cherchant le BTS SIO.
- Hypothèse, **non établie** : l'ordre. La ligne arrive après la consigne d'élargir. Proposition : sur un résultat vide,
  la ligne CS passe avant `PERIMETRE_VIDE` et dit l'appel qui les rend (`types: ["cs"]`) ; à juger à l'éclaireur sur
  ce témoin (une question, quelques centimes), sans quoi M3 reste une ligne sans effet mesuré et peut être retirée.

## Trouvé en route (T2), pour décision

2 fiches reliées à un BTS portent le type `autre` dans la base (`psup_app:45640`, BTS SIO en apprentissage ;
`psup_app:45918`, BTS CIEL option A en apprentissage) : `types: ["bts"]` ne les rend pas. C'était déjà connu au lot 4
(`src/collect/correspondance_lot4.py`, l. 51, contourné pour la correspondance des métiers seulement). Correction
possible : à la construction de la base (nouvelle base, procédure de prod avec variable) ; non faite.
