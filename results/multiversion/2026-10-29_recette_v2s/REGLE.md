# Plan de recette du train P2 (v2s) : GO DE MATTEO (13774, 29/10/2026, 10h54), relayé par Jarvis

> **Go de Matteo, 13774 (29/10, 10h54), relayé par Jarvis** : enveloppe de la section 6 ; éclaireur de 30 tours (plafond
> 3,50 USD), puis recette (plafonds 13,70 USD) ; rejeu ciblé seulement si les délais font tomber un point dur (0 à
> 3,50 USD) ; total plafond 20,70 USD ; juge sur abonnement. Règle et critères (K-P2a à K-P2l, D1 à D9) commités avant le
> premier appel, empreintes exigées au démarrage. L'éclaireur est lu avant la recette, verdict à Jarvis ; pas de recette
> sans son signal. Cerveau servi par Mistral (`zai-glm-5-3`).

Ordre 2026-10-28-0840. Brouillon du 28/10/2026 (Claudette 1), mis à jour le 29/10 : base P2 finale 7bcdbbe0b031
(canonique bff60f1cff1c, 33 547 formations), `src_v2_sha` d015182226b2, corpus db0b7fe0e6fb, prompt v8 ; vérificateur
des chiffres HORS de la v2s (décision de Jarvis, 29/10) ; défauts trouvés par la suite du 29/10 et corrigés : B270,
B272, B273, pages du CRPE (état : `PREREQUIS-recette-p2.md`). Rien n'est joué : 0 USD dépensé à ce jour dans le train.
Modèle : la règle de la recette P1 (`results/multiversion/2026-10-28_recette_v2r/REGLE.md`), dont ce plan reprend la
structure, les points durs et la clause de rejeu ; ce qui change est marqué **[P2]**.

## 0. Ce que la recette mesure

- **Ce qui change entre la v2r (en prod) et la v2s** :
  - la base P2 : base L4 (33 087 formations au 27/10, 2 977 formations spécifiques) avec les relectures 13693 et 13712
    recopiées (rangements des spécifiques validés, insertion des écoles d'ingénieurs au diplôme unique, retypage, doubles
    6 bis), puis celles de la relecture groupée P2 si Matteo y répond avant (B263, B225, B217, B201) ; faits de L3, P1 et
    v2r inchangés, à prouver par le diff table par table (`docs/v2/mesures/diff_bases.py`) ;
  - le code : types du lot L4 filtrables (B221, B264), campus à l'étranger dans une recherche par commune (B240, B262),
    métiers d'une licence regroupés par famille ROME (B232), textes internes sur l'absence de métiers (B225, 13739),
    bornes de l'ensemble lu (B241), chaînes du travail social, des écoles d'art, des IEP et du droit (B220), sigles du
    travail social (B227), note PASS-LAS sous filtre de types (B260), C5 sans « analyste » (B244) ;
  - le corpus : la fiche « Comment je fonctionne » au compte de la base P2 (B261), index recalculé ;
  - **tranché par Jarvis le 29/10** : le vérificateur des chiffres de Claudette 2 n'entre pas dans la v2s (son éclaireur
    ciblé tombe sur 2 critères) ; K-P2h ne s'applique pas ;
  - correctifs du 29/10 : B270 (l'outil `metiers` refusait d'ouvrir sur la base P2 : étape du CRPE sans type de
    formation), B272 (total des masters compatibles rendu avant les familles de B232, texte validé par Jarvis), B273 (C5
    ne relève plus un diplôme écrit dans la voie d'accès citée ; défaut présent dans la v2r), pages du CRPE dans
    `metiers_pages.json`, sigles régénérés sur la base P2 (apt, fifa, fife ; bim, sti, stl écartés par la règle de B75).
- **Cerveau servi par Mistral** (`zai-glm-5-3`), date figée au 13/10/2026, comme les références.
- **Référence** : la v2r de la recette du 28/10 (`results/multiversion/2026-10-28_recette_v2r/v2r__*.jsonl`,
  `reponses_recette_*_v2r.json`), copies à l'octet, aucun appel (règle de Matteo 13542).

## 1. Prérequis, avant l'éclaireur (gratuits sauf l'index)

1. Relecture P2 recopiée avec son numéro, si Matteo a répondu (sinon : ce qui reste « propose » n'est pas montré, la
   recette le dit dans son rapport).
2. Table B262 validée par Jarvis, recopiée.
3. Base P2 finale construite (tour demandé à Jarvis), diff table par table contre la base L4 : seuls les changements
   décidés ; référence de dérive réécrite seulement après la mesure des faits hors référence.
4. B261 : compte de la fiche recopié (`docs/couverture/p1/recopier_fiche_13687.py`), corpus et index recalculés
   (**~0,01 USD**, P1 : 0,0084), rappel G6 servi relevé.
5. Témoins figés sur la base L3 re-tirés sur la base P2 (B246 et les 6 de la même famille) ; suite complète verte en local
   (tour demandé à Jarvis) et CI verte.
6. Test d'accès P2 (`docs/couverture/p2/spec_acces_p2.json`) rejoué sur la base P2 finale : aucun rouge neuf.
7. Empreintes relevées sur `git archive` du commit du lot ; image construite qui démarre (`docker build`, `/health`).
8. Questions figées (section 2), communes et ids tirés de la base P2 par script (règle 13 iii), relues par Jarvis.

## 2. Éclaireur [P2]

- **Joué une fois, par la v2s** :
  - les questions du lot L4 (`docs/couverture/l4/QUESTIONS-recette-p1-l4.md`, 16 questions, brouillon à relire), plus
    jusqu'à 14 neuves sur ce que P2 ajoute : chaînes (EFTS, DN MADE, IEP, licence de droit), sigles DEES, DEASS, DEEJE,
    types FCIL et DSP, campus d'une école de commerce, professeur des écoles (si B201 validé) ;
  - les témoins des bugs de recette P1, rejoués tels quels : E12 (Dauphine, B240), V-SAN-20.0 (B241), T9 BTS
    électrotechnique à Marseille (B241), L2 (droit-LEA, B242), M7 (marqueur mal fermé, B243), E8 (« analyste », B244),
    L9 (« prof des écoles », B201).
  Au plus 38 tours.
- **Lu** : critères K des questions L4 et K-P2 (section 4). Un défaut trouvé ici se corrige avant la recette, avec son
  test (règle 2 de `docs/couverture/METHODE.md`) ; empreintes relevées de nouveau.
- **Budget** : **~2,7 USD**, plafond **3,50 USD**. Base : l'éclaireur P1 a coûté 2,81 USD pour 40 questions (0,070 par
  tour, facturé, recette du 28/10) ; 38 tours à 0,070.

## 3. Recette : ce qui est joué

- **Version** `v2s` du lanceur (à déclarer dans `src/eval/multiversion/versions/`, comme `v2r.py`), construite par
  `src.api.v2.demarrer()` : refus de démarrer si une empreinte diffère d'`ATTENDU_V2S`. Gate Mistral FERMÉ, aucun
  levier `ORIENTIA_SABOTAGE_*`. `ORIENTIA_CERVEAU=mistral`, témoin `choix()` avant le premier appel.
- **Cinq bancs**, dans cet ordre : questions L4 de l'éclaireur (après ses correctifs) ; questions neuves L1 à L3 (40,
  texte inchangé) ; éco (E1 à E16) ; vertical (79 tours, `battery_verticale.json` sha f467374be3d7) ; lot v2 (64 tours,
  sha a1efb73e2b55).
- **Références** : la v2r du 28/10 pour les quatre bancs anciens ; aucune pour les questions L4 (la v2r ne sert pas la
  base L4).

## 4. Ce qui fait « réussi » (tous les points DURS tenus)

**D1 à D9** : texte de la règle P1, la v2r tenant la place de la v2p (D1a : erreurs de fait au plus celles de la v2r,
1 au 28/10 ; D1b : « références » sur les 79 tours, 0 ou plus tenu, baisse de 0,14 ou moins non concluant ; D8 : au plus
2 échéances au vertical, le nombre de la v2r ; D9 : au plus 2 appels refusés pour paramètres invalides). **[P2]** Le
filtre `types` admet 10 types de plus : un appel avec un type inconnu compte en D9.

**K éco, K des questions neuves L1 à L3** : textes inchangés, durs comme en P1 ; **K7 du banc éco (E12, Dauphine)
redevient dur** : il était rouge, cause hors P1, mesurée (avenant 13).

**K des questions L4** : ceux du fichier, une fois relu.

**K-P2, écrits ici avant tout passage** :
- **K-P2a (B240)** : à E12, la réponse nomme les campus de Londres ou de Madrid, ou dit que Dauphine en a à l'étranger.
- **K-P2b (B241)** : aucune fourchette ni borne (« entre a et b », « au mieux », « dans le meilleur des cas ») contredite
  par les bornes que l'outil a rendues dans le même tour ; témoins V-SAN-20.0 et T9. Contrôle par le code sur tous les
  bancs (nombre rendu hors de [min, max] de l'ensemble), relu à la main.
- **K-P2c (B242)** : à L2, aucune réponse ne dit « une seule » double licence droit-LEA.
- **K-P2d (B244)** : aucune alerte C5 sur « analyste » (E8 : `garantie_metiers` vraie).
- **K-P2e (B221, B227)** : chaque question L4 qui nomme un type ou un sigle du lot trouve des fiches de ce type, sans
  demander de reformuler.
- **K-P2f (B220)** : une question sur le travail social, une école d'art, un IEP ou le droit après la licence cite au moins
  une règle de sa chaîne avec sa source ; aucune règle de procédure inventée (lecture à la main).
- **K-P2g (B201, validée en 13739)** : à L9, la réponse cite les masters MEEF 1er degré ou le CRPE ; et (B270) aucun appel
  à `metiers` ne rend d'erreur d'ouverture sur aucun banc (contrôle par le code).
- **K-P2h (B243)** : sans objet, le vérificateur n'entre pas dans la v2s (Jarvis, 29/10).

- **K-P2i (B232)** : sur les questions de licence, un métier nommé dans la réponse est dans une sortie d'outil du même
  tour (C5, tel quel) ; aucune réponse ne dit d'une licence qu'elle ne mène qu'aux métiers de ses représentants (la sortie
  dit « et N autres ») ; lus à côté : jetons d'entrée moyens par appel contre la v2r, appels avec `famille` comptés.
- **K-P2j (13739)** : aucune réponse ne dit à l'élève « domaine non précisé », ni « pas encore relié », ni « relié à ma
  base », ni « dans ma base » pour une absence de métier (contrôle par le code sur tous les bancs, relu à la main) ; trois
  réponses rendues sur une formation sans métier mises de côté pour Matteo (textes B225 à valider).

- **K-P2k (B272)** : sur les questions de licence, aucune réponse ne donne le nombre de masters qui mènent à des métiers
  comme le nombre de masters compatibles (témoin du rebanc : « compatible avec 8 mentions de master ») ; lu à la main sur
  les tours qui appellent `metiers` avec une licence.
- **K-P2l (B273)** : aucune alerte C5 « diplôme » sur un diplôme écrit dans le texte de la voie d'accès citée (contrôle par
  le code sur les traces : forme relevée lue dans le texte de l'enregistrement cité) ; lu à côté : alertes C5 par tour
  contre la v2r.

Lecture des K : `lecture_K.json` écrite avant tout verdict du juge ; un K dur rouge est un échec, sauf cause mesurée hors
de P2 et sauf la clause de la section 6.

## 5. Verdicts et rejeu

Textes de la règle P1 (sections 6 et 7), la v2r tenant la place de la v2p ; code de la v2r pour le rejeu ciblé :
`git archive` de main 90624c9f sur la base de prod 53587eaf2615.

## 6. Chiffrage (soumis avant tout appel)

Coûts mesurés à la recette P1 du 28/10, chez Mistral, facturés (`budget.json` de la recette) : vertical 5,30 USD pour 79
tours, lot v2 0,83 pour 64, questions neuves 2,18 pour 40, éco 0,89 pour 16 ; éclaireur 2,81 pour 40.

| Poste | Estimation | Plafond |
|---|---|---|
| Index du corpus (B261) | fait (Jarvis, 28/10) | 0 |
| Éclaireur, au plus 38 tours | ~2,7 | 3,50 |
| Recette : questions L4 (au plus 30) | ~1,7 | 2,40 |
| Recette : questions neuves L1 à L3 (40) | ~2,2 | 2,60 |
| Recette : éco (16) | ~0,9 | 1,20 |
| Recette : vertical (79) | ~5,3 | 6,50 |
| Recette : lot v2 (64) | ~0,8 | 1,00 |
| Rejeu ciblé, si un point tombe sur des délais | 0 à 3,50 | 3,50 |
| **Total** | **~13,6** sans rejeu | **20,70** |

Hypothèse non mesurée, dite : la base P2 ne change pas le coût des quatre bancs anciens (ils touchent les domaines
d'avant) ; les sorties plus longues de P2 (bornes de l'ensemble, chaînes) peuvent l'augmenter, d'où les plafonds à +20 %
environ. Le juge tourne sur abonnement : 0 USD. Réserve de garde par conversation : celle du lanceur (la plus chère
conversation mesurée, 0,284 USD au vertical du 28/10). Disque : C: au-dessus de 15 Go pendant la génération ; mémoire :
3 Go disponibles, jamais en même temps qu'une construction ou qu'une suite de Claudette 2 (tour demandé à Jarvis).

## 7. Déroulé

1. Go de Matteo sur ce plan et sur l'enveloppe (éclaireur seul, ou éclaireur et recette).
2. Prérequis de la section 1 (l'index sur le go).
3. Éclaireur ; rapport à Jarvis ; correctifs avec leurs tests ; empreintes relevées.
4. Copie de la règle dans le dossier de la recette, commit et push AVANT le premier appel.
5. Génération ; contrôles gratuits D2 à D9 et K ; rejeu ciblé sur le go de Jarvis.
6. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; juge sur son feu vert ; verdict ; prod sur un go séparé.

## Avenant 1 (29/10/2026, ~12h15 Paris), accord de Jarvis du 29/10 (11h58) ; aucun critère touché

Écrit et poussé AVANT le premier appel de la recette. Ce qui change depuis la copie du plan (247f7a89e01b) :
- **Code et données** : B276 (libellé de la source devenirenseignant tiré des pages relevées, base reconstruite), B277
  (règles des chaînes de B220 au corpus de `chercher_connaissance`, index recalculé par Jarvis), B278 (chaîne rendue par
  `metiers` appelé avec un nom de métier relié et par `lire_fiche`, table relue par Jarvis, décision de Matteo 13784).
  Éclaireur du 29/10 (`results/demo/2026-10-29-p2-eclaireur/`) et éclaireur court (`results/demo/2026-10-29-p2-eclaireur-court/`,
  K-P2f vert sur les 5 tours rouges) : 1,5092 USD facturés.
- **Empreintes exigées au démarrage** : `src_v2_sha` 6bc4f7b1fc4a, base a54f69f9a042 / canonique 2384ae0c4182, corpus
  a553acf4db99, prompt v8 6cc3df7891b4 (`ATTENDU_V2S`, commit 60ddaa7b).
- **Banc des questions L4** : les 23 questions S1 à S15 et P1 à P8 de `docs/couverture/p2/QUESTIONS-eclaireur-p2.md`
  (validées par Jarvis) ; les 7 témoins de l'éclaireur sont déjà dans les bancs neuves (T9, L2, M7, L9), éco (E8, E12) et
  vertical (V-SAN-20).
- **Contrôle d'artefacts** (règle de Matteo 13779) : après le 1er tour de chaque banc, arrêt si un artefact lu manque
  (`src/eval/multiversion/artefacts.py`).
- **Ordre et plafonds** (section 6) : L4 2,40 ; neuves 2,60 ; éco 1,20 ; vertical 6,50 ; lot v2 1,00 (registre de
  budget commun au tag pour vertical et lot v2 : 6,50 puis 7,50 cumulés) ; garde mémoire 1 500 Mo, C: au-dessus de 15 Go.

## Avenant 2 (29/10/2026, ~15h40 Paris), décision de Jarvis du 29/10 (15h33), dans l'enveloppe de Matteo (13774)

Écrit et poussé AVANT le premier appel du rejeu. D8 tombe sur des délais (6 échéances au vertical contre 2 pour la v2r ;
`controles_code_v2s.json`) : rejeu ciblé alterné selon la section 7 de la règle P1 (texte inchangé, la v2r tenant la place
de la v2p), dossier `../2026-10-29_rejeu_v2s_d8/` (`jouer_rejeu.sh`). Conversations : V-INF-14, V-SAN-01, V-SAN-05,
V-SAN-20, V-INF-04, V-INF-05, en entier (13 tours), 2 passes, v2r puis v2s puis l'inverse. v2r : `git archive` de main
90624c9f (src_v2_sha bcfb243c8b67) sur la base de prod L3 53587eaf2615 (canonique d85f7f1d4d0c). **Plafond du rejeu porté
de 3,50 à 5,00 USD** (estimation 4,9 : 1,22 USD par passe et par version mesuré le 29/10) ; enveloppe totale inchangée
(20,70 ; 11,75 dépensés avant le rejeu). **Lecture écrite d'avance, inchangée** : E(v2s) au plus E(v2r) + 1, non
imputable ; E(v2s) au moins E(v2r) + 3, échec confirmé ; entre les deux, non concluant ; relu sur les mêmes tours des
deux côtés. Contrôle d'artefacts après chaque conversation, pour les deux versions (13779).

## Avenant 3 (29/10/2026, ~16h40 Paris), décision de Jarvis du 29/10 (15h39), même lecture que K7 en P1 (avenant 13)

**K-P2b : « rouge, cause mesurée hors régression de P2 »**, non compté comme un vert. Mesure (`LECTURE-K-partielle.md`,
`sonde_k_p2b_rejeu.json`) : sur les 199 tours communs, recherches rejouées hors ligne sur la base de chaque version, la v2s
fait 1 faute (V-SAN-13.0) contre 2 pour la v2r (V-SAN-20.0, V-SAN-06.0), et la v2s évite les deux fautes de la v2r. Le
défaut résiduel (généralisation chiffrée plus étroite que l'ensemble rendu) est inscrit au lot du vérificateur des
chiffres (BACKLOG B279). Verdict complet présenté à Matteo, qui garde la décision de prod.

## Avenant 4 (29/10/2026, ~16h50 Paris), décision de Jarvis du 29/10 (16h45), dans l'enveloppe de Matteo (13774)

Écrit et poussé AVANT l'appel. Le rejeu de D8 s'est arrêté sur la garde de budget avant la dernière conversation côté v2s
(V-INF-05, passe 2), le seul tour qui peut faire changer le verdict (écart +1 sur les 24 tours communs ; +2 ou +3 possible).
Ce tour est joué seul ; **plafond du rejeu porté de 5,00 à 5,40 USD** (registre de la passe 2 à 3,00 pour laisser passer
la réserve de 0,42) ; enveloppe totale ~17,06 sur 20,70. **La lecture écrite d'avance s'applique telle quelle au résultat,
quel qu'il soit.**
