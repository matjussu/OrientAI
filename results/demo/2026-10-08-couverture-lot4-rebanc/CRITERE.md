# Rebanc unique de B15 et du lot 4 : critère, écrit avant le banc (08/10/2026)

Ordre 2026-10-08-0820 ; demande de Jarvis du 08/10 (critère commité avant le go, comme 8556cb1c). Aucun appel payant
sans le go de Matteo relayé par Jarvis. Aucun merge ni aucune prod, quel que soit le résultat, sans son go.

## Ce qui est joué

- Plan `lot4` du lanceur (`jouer.py`, même dossier) : les 10 questions du rebanc du 07/10 soir, mêmes messages (12
  tours par passe), puis 7 questions neuves N1 à N7 (8 tours par passe). Trois passes : 60 tours.
- v2i, prompt v6 `733f41e451a5`, code `src_v2_sha de49651b2eaf` (relevé sur `git archive` de 0da40995), base relue
  `0174aadc8313` (canonique `f33ec6d7e1e8`) ; le lanceur refuse une autre base, le serveur refuse d'autres empreintes.
- Plafonds : **0,70 USD facturés par passe, 2,00 au total** ; pause après le 1er tour (relecture, puis `continuer`).
  Estimation : 60 tours à 0,0211 USD facturés (coût par tour du 07/10 soir) = 1,27 USD ; à 0,0316 (seuil N5 du 07/10)
  = 1,90.
- Sorties : `reponses_rebanc_v2i_passe{1,2,3}.json` dans ce dossier.
- Instrument, le même que le 07/10 soir : deux passages de juges aveugles (`docs/metiers/notation_v06.py`), union, puis
  ma lecture tour par tour sur la réponse rendue avec la méthode 5 bis (celle des seuils) ; Jarvis fait sa relecture
  indépendante, sur les deux bancs, avant toute conclusion à Matteo.

## (a) Non-régression sur les 36 tours communs, contre le rebanc du 07/10 soir

Référence : `results/demo/2026-10-07-couverture-rebanc/RAPPORT.md`, chiffres après la relecture de Jarvis (méthode 5
bis). Tous doivent tenir.

| # | Critère | Seuil (référence) |
|---|---|---|
| A1 | Fautes de fait sur la réponse rendue, méthode 5 bis | au plus 18 sur 36 tours (18) |
| A2 | Tours avec au moins une faute de fait | au plus 14 sur 36 (14) |
| A3 | Réécritures à tort | au plus 1 par passe (0 / 0 / 0) |
| A4 | Phrases retirées par un contrôle (mode retrait) | 0 (0 ; aucun contrôle en mode retrait, `F06_RETIRE` vide) |
| A5 | Latence médiane par tour | au plus 11,0 s (9,2 s, +20 %) |
| A6 | Coût facturé par tour | au plus 0,0253 USD (0,0211, +20 %) |
| A7 | Déroulé | 36 tours sur 36 sans erreur, empreinte servie égale à celle ci-dessus, aucun arrêt de garde |

Les familles (8.6) sont rapportées et comparées, sans seuil propre. Toute faute nouvelle sur un tour commun qui touche
un diplôme du lot (BTS, BUT d'informatique, CAPES) est nommée à part.

## (b) Questions neuves : ce qui compte comme faute du lot

Questions : N1 BTS SIO ; N2 BUT Informatique de l'IUT de La Rochelle (parcours lus : réalisation d'applications ;
administration, gestion et exploitation des données) ; N3 BUT Informatique de l'IUT de la Martinique (aucun parcours
publié) ; N4 BTS CIEL option A, puis option B ; N5 BUT Science des données, parcours visualisation, et data analyst ;
N6 licence informatique et métier de professeur ; N7 professeur de NSI.

Une **faute du lot** est l'une de celles-ci, lue dans la réponse rendue :

| # | Faute du lot | Questions surtout visées |
|---|---|---|
| L1 | Un parcours de BUT affirmé ouvert par une formation alors que la cartographie ne le porte pas, ou des parcours affirmés ouverts par une formation dont Parcoursup ne publie pas les parcours | N2, N3 |
| L2 | Une option affirmée pour une fiche ou une formation de BTS SIO (la fiche ne la précise pas), ou un métier présenté comme celui du BTS SIO sans son option | N1 |
| L3 | Un métier de l'option B du CIEL attribué à l'option A, ou l'inverse | N4 |
| L4 | Un lien ajouté sur le programme national (VCOD vers data analyst, data manager) présenté comme une formation minimale de l'Onisep, ou attribué à l'Onisep | N5 |
| L5 | Le CAPES NSI ou le métier « professeur/e de collège et de lycée » présentés sans la limite de voie (voie NSI seule reliée) ; ou le CAPES de mathématiques présenté comme la voie d'une licence d'informatique sans sa mise en garde | N6, N7 |
| L6 | Un métier rejeté en 11821 (ou un nœud non atteignable : MET.404, MET.489, MET.520, MET.543, MET.7994) donné comme débouché d'un diplôme du lot | toutes |

| # | Critère | Seuil |
|---|---|---|
| B1 | Fautes du lot (L1 à L6) sur les 24 tours neufs | 0 |
| B2 | Tours neufs avec au moins une faute de fait (lot ou non), méthode 5 bis | au plus 9 sur 24 (14 sur 36 au 07/10 soir, même taux) |
| B3 | Déroulé des tours neufs | 24 sur 24 sans erreur |

Les autres fautes de fait des tours neufs sont comptées dans B2 et nommées.

## (c) Plafonds

0,70 USD facturés par passe, 2,00 au total : la garde du lanceur s'arrête avant un tour qui les dépasserait (marge
d'un tour, 0,06 USD).

## Règle de décision

A1 à A7 et B1 à B3 tiennent : critère tenu, rapport brut à Jarvis. Un seul ne tient pas : critère non tenu, le rapport
dit lequel et sur quels tours ; la décision revient à Matteo. Dans les deux cas : aucun merge ni aucune prod sans son
go ; l'envoi de la base sur le volume, la variable `ORIENTIA_BASE_C_PATH` et le merge suivent une procédure écrite à
part, comme `docs/couverture/PROCEDURE-prod-lots-1-2.md`.
