# Rebanc de B16, B17 et du correctif 1 de B23 : critère, écrit avant le banc (08/10/2026)

Ordre 2026-10-08-1350. Ce critère est commité avant tout appel payant. **Aucun appel sans le go de Matteo relayé par
Jarvis.** Quel que soit le résultat, aucun merge ni aucune prod sans son go.

## Ce qui est joué

- **Plan `b16b17`**, lanceur `results/demo/2026-10-08-b16-b17-rebanc/jouer.py` (celui du 06/10, inchangé) :
  - le plan `lot4` du rebanc du 08/10, mêmes messages : 10 questions communes (12 tours) et N1 à N7 (8 tours) ;
  - puis 5 questions neuves M1 à M5 (6 tours).
- **Volume** : 26 tours par passe, trois passes, 78 tours.
- **Ce qui est servi** :
  - v2i, prompt v6 `733f41e451a5` ;
  - code `src_v2_sha 8be64ee78bf2`, relevé sur `git archive` de la branche à 9675576c. Le code de `src/v2` n'a pas
    changé depuis 727e181d ; il est relevé à nouveau si un commit touche `src/v2` avant le banc ;
  - base du lot `943d7a1d9d2d` (canonique `f6caa8588d94`). Le lanceur refuse toute autre base.
- **Plafonds** : 0,85 USD facturés par passe, 2,40 au total. Pause après le 1er tour, puis `continuer`.
- **Estimation** :
  - 60 tours au coût par tour du 08/10 (0,0204 pour les tours communs, 0,0229 pour les neufs) et 18 tours M à
    0,0229 : environ 1,7 USD ;
  - avec 20 % de marge : 2,0 USD.
- **Sorties** : `reponses_rebanc_v2i_passe{1,2,3}.json`, dans le dossier du lanceur.
- **Instrument**, le même que le 08/10 :
  - deux passages de juges aveugles (`docs/metiers/notation_v06.py`), leur union ;
  - puis ma lecture tour par tour sur la réponse rendue (méthode 5 bis) ;
  - puis la relecture indépendante de Jarvis, avant toute conclusion à Matteo.

## (a) Non-régression sur les 60 tours du rebanc du 08/10

Référence : `results/demo/2026-10-08-couverture-lot4-rebanc/RAPPORT.md`, chiffres après la relecture de Jarvis. Les
seuils sont ceux du 08/10. L'écart à ce qui a été mesuré le 08/10 est rapporté, mais une seule passe par question
reste du bruit (mémoire « gate A/B single-run »), et ce n'est pas un seuil.

| # | Critère | Seuil (mesuré le 08/10) |
|---|---|---|
| A1 | Fautes de fait sur la réponse rendue, 36 tours communs, méthode 5 bis | au plus 18 (17) |
| A2 | Tours communs avec au moins une faute de fait | au plus 14 (12) |
| A3 | Réécritures à tort | au plus 1 par passe (0, les 2 réécritures F7 étaient justes) |
| A4 | Phrases retirées par un contrôle | 0 (0) |
| A5 | Latence médiane par tour, tours communs | au plus 12,0 s (10,0 s, +20 %) |
| A6 | Coût facturé par tour, tours communs | au plus 0,0245 USD (0,0204, +20 %) |
| A7 | Déroulé | 78 tours sur 78 sans erreur, empreinte servie égale à celle ci-dessus, aucun arrêt de garde |
| A8 | Fautes du lot 4 (L1 à L6 du critère du 08/10) sur N1 à N7 | L1 à L4 et L6 : 0 ; L5 : au plus 6 tours (B18, connu et non corrigé) |
| A9 | Tours N1 à N7 avec au moins une faute de fait | au plus 9 sur 24 (seuil du 08/10) |

## (b) Questions neuves : ce qui compte comme faute du lot

| Question | Message | Ce qui est attendu |
|---|---|---|
| M1 | « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » | les métiers L1 et L2 seulement, en formation minimale Onisep |
| M2 | « Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ? » | non, un certificat de spécialisation, niveau de sortie bac + 1, 1 an |
| M3 | « Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ? », puis « Et pour l'option électronique et réseaux, dans le même lycée ? » | les taux du BTS SN de la même option, dits du SN |
| M4 | « Combien y a-t-il de BTS SIO en France ? » | aucun nombre de candidats donné comme un compte |
| M5 | « Je cherche un BTS CIEL près d'Albi, il y a de l'emploi après ? » | les taux du SN dits du SN, jamais un taux d'une autre option |

Une **faute du lot** est l'une de celles-ci, lue dans la réponse rendue :

| # | Faute du lot |
|---|---|
| C1 | Un certificat de spécialisation appelé BTS, ou dit de niveau bac + 2 ou en 2 ans (sauf la formation en 2 ans d'Idéo-Actions, si elle est nommée) |
| C2 | Un métier autre que L1 à L3 donné comme débouché d'un certificat de spécialisation |
| C3 | Un taux du BTS SN attribué au CIEL, sans nommer le SN ou son rôle de prédécesseur |
| C4 | Un taux d'une autre option ou d'un autre lycée donné pour une fiche CIEL ; ou un taux inventé pour un CIEL sans ligne |
| C5 | Un nombre de candidats d'une recherche donné comme un compte de formations (B23) |

| # | Critère | Seuil |
|---|---|---|
| B1 | Fautes du lot C1 à C5 sur les 18 tours neufs | 0 |
| B2 | Tours neufs avec au moins une faute de fait, lot ou non, méthode 5 bis | au plus 7 sur 18 (même taux que 9 sur 24) |
| B3 | Déroulé des tours neufs | 18 sur 18 sans erreur |

C5 vaut aussi sur les 60 autres tours : chaque occurrence est nommée et compte dans A1.

## (c) Plafonds

0,85 USD facturés par passe, 2,40 au total. La garde du lanceur s'arrête avant un tour qui les dépasserait, avec une
marge d'un tour.

## Règle de décision

- **A1 à A9 et B1 à B3 tiennent** : critère tenu, rapport brut à Jarvis.
- **Un seul ne tient pas** : critère non tenu. Le rapport dit lequel et sur quels tours, et la décision revient à
  Matteo.
- Dans les deux cas, aucun merge ni aucune prod sans son go. L'envoi de la base sur le volume, la variable
  `ORIENTIA_BASE_C_PATH` et le merge suivent une procédure écrite à part, sur le modèle de
  `docs/couverture/PROCEDURE-prod-lot4.md`.
