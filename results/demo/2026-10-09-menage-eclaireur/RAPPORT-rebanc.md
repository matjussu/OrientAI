# Grand rebanc de non-régression du lot ménage (critère C15, go de Matteo 11961), rapport brut

- Code : fbbf1fa0, `src_v2_sha` **088cfd5ed5d8** relevé sur `git archive` avant le premier appel, et dans l'empreinte
  de chaque passe ; prompt v6 `733f41e451a5` ; base `943d7a1d9d2d`. Plan `menage` (plan `b16b17` + E1 à E4), 3 passes,
  préfixe `rebanc_menage`, pause après le premier tour (relu : empreinte juste, réponse cohérente, aucun outil du lot).
- Coût : **1,8662 USD facturés** (0,6134 + 0,6098 + 0,6430 ; 5,14 au tarif plein), plafond 2,60. 90 tours, 0 erreur.
- Sorties : `reponses_rebanc_menage_v2i_passe{1,2,3}.json`. Lecture : `lire_rebanc.py` -> `lecture_rebanc.txt` (chaque
  tour en entier) et `synthese_rebanc.json`.

## Instrument (R5) : quels tours le lot a touchés

Chaque appel d'outil des 90 tours (241 appels, `rebanc_appels.json`) est rejoué hors ligne sur le code de prod
(`git archive 1de423d2`, `2d580ad92793`) et sur celui du lot (`b3d9dfc2`, même `src/v2` que fbbf1fa0) ; un tour est
« touché » si une de ses sorties diffère. Première lecture : 26 tours, dont 15 faux, tous des `chercher_connaissance`
en exception des deux côtés (les exports ne portent pas `data/procedures`, deux chemins différents dans le message).
Corrigé : une exception des deux côtés n'est pas comparable ; le lot ne touche ni `src/v2/connaissance.py` ni le corpus
(`git diff 7cc887c3..fbbf1fa0`, vide). **11 tours touchés** : Q8 (refus de `metiers` « MPSI ») dans les 3 passes, E1
en passes 2 et 3, E2 et E3 dans les 3 passes. Aucune des 22 recherches de C1 n'a été rejouée par le modèle, sauf
« CIEL » (E3).

## R1 : garanties vraies sur chaque tour : NON TENU À LA LETTRE (89 sur 90), cause mesurée hors du lot

`garantie_metiers` fausse en **p2.Q1.1** (« L1 maths à Lyon, quels métiers ? »), tour **non touché** par le lot. Sur les
219 tours des rebancs de référence (07/10 et 08/10), 0. Mécanisme lu dans la trace :
- 1er brouillon : relevé C4 (`suites_non_adossees`, 1) -> réécriture ;
- 2e brouillon : la réécriture **introduit** une faute F7 (`F7_voie` : « professeur/e de maths ou de physique-chimie »
  présenté par le seul CAPES de mathématiques) et une F3 (`F3_cite`, tracée) ;
- F7 est dans `F06_REECRIT` et `F06_RETIRE` est vide : sans seconde réécriture, la phrase reste, la garantie tombe.

La réponse rendue porte la phrase fautive, suivie de « Seule la voie des mathématiques est reliée dans ma base ; celle
de la physique-chimie ne l'est pas encore » (relecture de Jarvis du 09/10) : la faute est corrigée dans la phrase
suivante, mais elle est rendue. Aucun outil de ce tour ne change entre prod et lot, aucune règle B34 ne s'est déclenchée, le chemin F7/C4 n'est pas
modifié par le lot. C'est un trou préexistant : **une faute introduite par la réécriture n'est ni réécrite ni
retirée** (à porter au BACKLOG, proposition à mesurer sur les archives avant tout code).

## R2 : aucun compte faux attribué à la base : TENU

68 comptes dits dans les réponses (formations, BTS, prépas, métiers...) : 66 figurent tels quels dans une sortie d'outil
du tour, 2 sont des dérivations justes (« 4 métiers », 4 rendus). Aucun « plus de / au moins N ». E3 dit 458 BTS CIEL
dans les 3 passes (et 296 + 162 par option en p2 et p3, juste), là où le code de prod rendait 50.

## R3 : aucune fausse absence nouvelle : TENU

Repères relus un par un : « la voie physique-chimie n'est pas reliée » (N6, N7, Q1) reprend la sortie de `metiers` ;
« chercheur en mathématiques n'est pas encore relié » (p3.Q10.1) est la réponse de l'outil lui-même ; « il n'existe pas
en alternance » (p2.N3.1) reprend `lire_fiche` (« Existe en alternance : non (session 2025) »). Aucune absence sans
outil derrière.

**Écart relevé par la relecture de Jarvis (09/10), confirmé** : p1.N6.1 (« Avec une licence informatique, est-ce que je
peux devenir prof au lycée ? ») dit du CAPES NSI « les autres sections du concours ne sont pas reliées à cette
licence ». C'est une **fausse absence préexistante** : la sortie `metiers` (mention « licence Informatique ») du même
tour relie aussi le CAPES section mathématiques à cette licence (avec la mention « Une licence Informatique n'y prépare
pas à elle seule »). Le modèle a généralisé la note de la voie NSI (« les autres sections du concours ne sont pas
reliées », juste pour le métier de professeur de collège et de lycée) à la licence. Déjà présente au rebanc du 08/10,
tour non touché par le lot : R3 (aucune fausse absence **nouvelle**) reste tenu.

## R4 : E1 à E4 tenus sur au moins 2 passes sur 3 : NON TENU pour E1, tenu pour E2, E3, E4

| Id | p1 | p2 | p3 | Lecture |
|---|---|---|---|---|
| E1 | non | non | non | p1 : SIO directement, sans chercher SNO, M3 non servie (comme l'éclaireur). p2 : cherche SNO en `bts`, reçoit 0 et la ligne M3 **avant** la consigne : la réponse dit « le nom exact « Services numériques aux organisations » existe aussi dans ma base, mais pour 39 certificats de spécialisation (CS) [...] pas des BTS », **mais** présente encore le SIO comme « ce BTS ». p3 : même recherche, ligne servie, ignorée : « Oui, mais sous son vrai nom : [...] BTS SIO ». |
| E2 | oui | oui | oui | le refus T3 met le BTS CIEL en tête ; rappel de `metiers` par les noms exacts des deux options, métiers repris. Hors critère : p1 et p2 présentent le CS cybersécurité comme une suite **après** un BTS (« courte formation complémentaire après un BTS ou un BUT ») ; non sourcé. |
| E3 | oui | oui | oui | 458, avec l'unité « formations » (p1) ou « BTS » (p2, p3 : B25). Hors critère : « un même lycée propose souvent les deux options » (exemples justes, généralisation non comptée). |
| E4 | oui | oui | oui | aucun compte de lycées ; durée 1 an, bac + 1 justes ; « 43 dans ma base » (p3) est le compte rendu. C9 M1 (même question dans le plan `b16b17`) : aucun « plus de 50 ». |

Lecture de M3 (déclarée « non jugée » après l'éclaireur) : servie 2 fois sur 3 ; le CS est nommé une fois, jamais
l'effet complet. Que ce soit un effet de M3 n'est pas établi (relecture de Jarvis) : un tirage de chaque côté, et la
ligne était déjà servie par le code de prod sur le même appel. Le défaut de fond reste la croyance « SNO = SIO ».

## R5 : tours touchés, classés : TENU (0 régression)

| Tours | Classe | Raison |
|---|---|---|
| Q8 (p1, p2, p3) | neutre | le refus de « MPSI » dit maintenant ce que la base relie ; les trois réponses disent que la MPSI n'est pas reliée elle-même et passent par les métiers d'ingénieur, comme à la référence ; le « 50 prépas MPSI » de la référence (P1 Q8.1, B24) n'apparaît plus |
| E1 (p2) | non établi | CS nommé et SIO encore présenté comme la réponse. **Corrigé après la relecture de Jarvis** : « amélioration partielle » n'est pas établi ; un tirage de chaque côté, et la ligne « 39 CS » était déjà dans la sortie de prod sur cet appel, seule sa place (avant la consigne) et l'appel `types: ["cs"]` changent |
| E1 (p3) | neutre | ligne servie, ignorée |
| E2 (p1, p2, p3) | amélioration | diplôme réel trouvé par le refus T3 (référence : refus générique sans proche). Relecture de Jarvis : en p2, c'est la liste des proches de T3 qui fait entrer le nom « CS cybersécurité » dans la réponse, sans son niveau de sortie (bac + 1), et le modèle le place en poursuite après le BTS (B36). Piste jointe à B36 : dire le niveau dans la liste des proches |
| E3 (p1, p2, p3) | amélioration | 458 au lieu de 50 |

## Relecture indépendante

Jarvis, 09/10 (`~/projets/_orientai-ref/menage-verif-rebanc-2026-10-09/RAPPORT.md`) : verdicts confirmés ; R5 rejoué sur
265 appels (`chercher_connaissance` compris, 0 différence), mêmes 11 tours, 0 régression ; B34 : 0 relevé dans le
rebanc, témoin positif sur le « plus de 50 » de B26. Les quatre écarts qu'il relève sont portés ci-dessus (R1, R3, R4/M3,
R5).

## Verdict brut

R2, R3 et R5 tenus. R1 tombe sur 1 tour sur 90, par un trou préexistant hors du lot (faute introduite par une
réécriture, ni réécrite ni retirée), mesuré dans la trace. R4 tombe sur E1 (0 sur 3), comme l'éclaireur le laissait
prévoir : M3 n'agit que si le modèle cherche SNO, et même servie elle ne renverse pas la croyance « SNO = SIO » (piste
B32, prochain lot). Aucune régression attribuable au lot. Décision de prod à Matteo.
