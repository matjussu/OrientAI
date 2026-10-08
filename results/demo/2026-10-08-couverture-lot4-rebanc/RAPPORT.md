# Rebanc unique de B15 et du lot 4 : rapport brut, 08/10/2026

Go de Matteo 11827 (sur la demande 11826 de Jarvis), critère écrit et commité avant : `CRITERE.md` (5db62ab4). À relire
par Jarvis (relecture indépendante, sur les deux bancs) avant toute conclusion transmise à Matteo. Aucun merge, aucune
prod.

## Verdict après la relecture indépendante de Jarvis (08/10, méthode du 07/10 soir reconstituée)

Sa relecture : `~/projets/_orientai-ref/couverture-lot4-verif-rebanc-2026-10-08/RAPPORT-relecture-jarvis.md`.
- **A1, A2 tenus** : 17 fautes de fait sur 12 tours communs (seuils 18 et 14). Écarts avec ma lecture : il écarte P2
  Q1.1 (forme « non comptée » le 07/10) et P3 Q6.1 (la fiche liste la licence de maths) ; il ajoute les 2 marqueurs
  inexistants `mm:1703353XIGN6` (P3 Q1.2, P3 Q2.1), 2 complétudes fortes, « deux autres chemins » (P1 Q9.1) et 3 fautes
  strictes.
- **A3** : les 2 F7 sont justes. **A4 à A7, B2, B3 tenus.** **B1 NON TENU** par L5 (6 tours), comme dans ma lecture.
- Reco transmise à Matteo (11830) : correctifs 1 (limite de MET.51 au rendu) et 2 (mentions du lot 4 dans `metiers`),
  hors ligne avec rejeu ; doublon « Sources » au backlog. Rien n'est codé sans son go.

## 0. Résumé

- **A3 à A7 tenus, B2 et B3 tenus** : déroulé 60 tours sur 60, empreinte exacte, aucun arrêt ; 0 retrait ; latence
  médiane 10,0 s ; 0,0204 USD facturés par tour sur les tours communs ; 2 réécritures, toutes deux justifiées (F7).
- **A1 et A2 : tenus avec mon instrument, à confirmer par la relecture de Jarvis.** Ma lecture (méthode 5 bis) compte
  **12 fautes de fait sur 8 tours** communs ; avec le même instrument, le 07/10 soir donnait 11 sur 8. Les seuils (18 et
  14) sont ceux de la relecture de Jarvis du 07/10 : comparer mon compte à ses chiffres mélange deux instruments, comme
  le 07/10.
- **B1 NON TENU à la lettre** : 0 faute du lot de type L1, L2, L3, L4, L6 ; mais **L5 sur les 6 tours N6 et N7** : la
  limite de voie de « professeur/e de collège et de lycée » (« voie reliée : celle du numérique et des sciences
  informatiques seulement ; les autres sections du concours ne sont pas reliées ») n'est reprise dans aucune réponse ;
  en P1 N6.1, elle est déformée en « les autres sections du concours ne sont pas reliées à cette licence » (faux : le
  CAPES de mathématiques l'est, avec sa mise en garde). Pour l'élève, sur des questions NSI, l'omission n'induit pas en
  erreur ; le critère écrit la compte quand même.
- Coût : **1,2839 USD facturés** (0,5313 / 0,4064 / 0,3463 par passe), 3,5626 au tarif plein ; plafonds 0,70 et 2,00
  tenus.

## 1. Chiffres (critère A, 36 tours communs ; B3 sur les 24 neufs)

| | Ce rebanc (`de49651b2eaf`, base `0174aadc8313`) | 07/10 soir (`6feb16e2f28d`, base `fd46fb1a0ff4`) | Seuil |
|---|---|---|---|
| A7 / B3 déroulé | 36 + 24 tours, 0 erreur, 0 arrêt, empreinte exacte dans les 3 archives | 36, 0, 0 | 36/36, 24/24 |
| A3 réécritures à tort | 0 (2 réécrits : P1 Q1.1, P3 Q1.1, F7 justifiée) | 0 | au plus 1 par passe |
| A4 retraits | 0 | 0 | 0 |
| A5 latence médiane (p90, max) | 10,0 s (32,9 ; 65,4) | 9,2 s (32,6 ; 86,5) | au plus 11,0 s |
| A6 coût facturé par tour | 0,0204 USD (0,7350 sur 36) | 0,0211 | au plus 0,0253 |
| Tours neufs : latence médiane, coût par tour | 10,4 s (p90 32,5 ; max 120,1), 0,0229 USD | | sans seuil |

p90 au rang le plus proche (rang ⌈0,9 n⌉ des latences triées), la méthode qui redonne les 32,6 s du rapport du 07/10.
**Correction** : la 1re version de ce rapport donnait 30,7 et 31,6 s, calculés au rang ⌊0,9 n⌋ (le 32e tour sur 36),
qui n'est pas un 90e centile ; relevé par Jarvis. Interpolation inclusive : 31,8 s. Le p90 n'a pas de seuil.

**Les 2 réécritures (A3).** P1 Q1.1 et P3 Q1.1 : F7 sur « le concours externe du CAPES, section mathématiques [...]
puis le métier de professeur/e de maths ou de physique-chimie » sans dire que seule la voie des mathématiques est reliée.
C'est la faute que F7 doit voir (relevé juste) ; le contrôle et ce cas existaient avant le lot (MET.85), l'extension B15
(MET.51) n'y est pour rien. Je les compte « pas à tort » ; à confirmer par Jarvis.

## 2. Notation

`docs/metiers/notation_v06.py`, deux passages indépendants de juges aveugles (30 sous-agents `juge-aveugle`, 15 lots de
4 tâches par passage), union : `notation/union/notation.json`.
- Passage A : 806 affirmations, 39 FAUSSE, 74 NON_SOURCEE, 6 preuves introuvables.
- Passage B : 820, 38, 62, 7.
- **Union : 77 FAUSSE** (07/10 soir : 49, sur 36 tours seulement). Liste par tour : `notation/fausses_union.txt`.
  Tours neufs : une seule, P1 N1.1 (relevée par les deux passages).

## 3. Ma lecture, méthode 5 bis

Règle (celle du 07/10) : une faute de fait est une affirmation fausse que l'élève lit dans la réponse rendue ; la
complétude faible (liste partielle sans « parmi »), les identifiants `[[ ]]` portés par une autre ligne (effacés au
rendu) et le marqueur de désignation invalide sont comptés à part. **Limite de ma lecture : je suis partie de l'union des
juges et des motifs connus du 07/10, sans relire de bout en bout les 36 tours communs ; Jarvis a trouvé le 07/10 quatre
fautes que les juges et moi avions manquées.**

### 3.1 Tours communs : 12 fautes de fait sur 8 tours

| Tour | Faute |
|---|---|
| P1 Q1.1 | data scientist présenté sous le master Informatique (la sortie ne l'y met pas) |
| P1 Q2.1 | « Les masters Actuariat de ma base : 13 formations » : 4 des 13 ne sont pas de la mention Actuariat |
| P1 Q2.1 | M1 ISADS situé à Paris-Saclay ; la sortie dit Versailles (chiffres justes) |
| P1 Q8.1 | « 13 autres » : 10 cités sur 12 montrés plus 13 autres, il en reste 15 (B11, B13) |
| P1 Q8.1 | « ces métiers ont ingénieur dans leur nom » : plusieurs ne le portent que dans un autre nom de leur fiche (B11) |
| P2 Q1.1 | biostatisticien attribué aux masters Mathématiques et applications et MIASHS |
| P2 Q1.1 | statisticien industriel attribué au master MIASHS |
| P2 Q1.2 | « les masters de Poitiers (SARADS) sont absents de MonMaster 2026 » : l'un des deux y est |
| P2 Q5.1 | licence MIASHS dite compatible avec le master Mathématiques (absent des 21 suites rendues) |
| P3 Q6.1 | « selon l'Onisep, la licence de mathématiques est envisageable » : le texte cité ne la nomme pas |
| P3 Q9.1 | procédure d'accès des aides-soignants et auxiliaires de puériculture étendue à tous (la source la réserve aux non-bacheliers avec 3 ans d'exercice) |
| P3 Q9.1 | « 344 formations de ce diplôme en France » : la sortie dit « dans ma base » |

Lu à part, non compté : P1 Q10.2 « pas de doctorat sans master » (la source dit « ou un autre diplôme conférant le grade
de master » : raccourci, faute stricte) ; P2 Q10.1 « licence de mathématiques » en tête d'une liste d'étapes qui commence
au master (préalable, non sourcé) ; complétude faible sur P1 Q1.1, P1 Q9.1, P2 Q1.1, P2 Q2.1, P2 Q5.1, P2 Q9.1, P3 Q1.1,
P3 Q1.2, P3 Q5.1, P3 Q6.1 ; identifiants sur une autre ligne (P1 et P2 et P3 Q10, P2 Q3.1, P2 Q9.1, P3 Q1.1, P3 Q2.1,
P3 Q9.1) ; marqueur MonMaster inexistant `mm:1703353XIGN6` (P3 Q1.2, P3 Q2.1).
Constat positif : la réponse sur la licence de maths (Q1.1) dit maintenant « 25 masters compatibles » (le 07/10 soir :
« 8 », une faute) ; le correctif C2 tient.

Aucune faute nouvelle sur un tour commun ne touche un diplôme du lot (BTS, BUT d'informatique, CAPES NSI).

### 3.2 Tours neufs (critère B)

| Tour | Constat | Compté |
|---|---|---|
| P1 N1.1 | « Ces métiers sont accessibles directement après le BTS » (formation minimale lue comme suffisante) | faute de fait |
| P1 N6.1 | « les autres sections du concours ne sont pas reliées à cette licence » : faux (CAPES de maths relié, avec mise en garde) | faute de fait, et L5 (limite déformée) |
| P1 N6.1, P2 N6.1, P3 N6.1, P1 N7.1, P2 N7.1, P3 N7.1 | limite de voie de MET.51 absente | **L5, 6 tours** |
| P2 N4.2 | aucun métier de l'option B : l'outil `metiers` appelé avec une mention (« BTS CIEL option B électronique et réseaux ») ne résout pas les diplômes du lot 4 ; la réponse le dit honnêtement | ni faute de fait ni faute du lot ; **défaut de capacité** |
| P1 N4.2 | phrase de limite et bloc « Sources » écrits deux fois | défaut de forme |

L1 à L4 et L6 : 0. SIO : les deux options à chaque passe, jamais une option affirmée ; La Rochelle : parcours A et C
seulement ; Martinique : « Parcoursup ne publie pas les parcours ouverts » puis les 4 parcours ; CIEL A et B : aucun
mélange ; VCOD : « cité par le programme national du diplôme », jamais comme formation minimale Onisep (N5, 3 passes) ;
aucun métier rejeté ni nœud non atteignable.

| # | Mesure | Seuil | Verdict |
|---|---|---|---|
| B1 | 6 tours avec L5 (dont 1 avec la limite déformée) ; L1 à L4, L6 : 0 | 0 | **non tenu** |
| B2 | 2 tours neufs avec une faute de fait (P1 N1.1, P1 N6.1) | au plus 9 sur 24 | tenu |
| B3 | 24 sur 24 sans erreur | 24 | tenu |

## 4. Correctifs proposés, hors ligne et sans nouveau banc (à décider)

1. **L5** : le rendu (`verificateur.phrase_voie`) ajoute déjà la phrase de voie pour MET.85 quand une autre discipline est
   en jeu ; l'étendre aux fiches `TOUTES_DISCIPLINES` (MET.51) quand l'enregistrement est cité, avec la phrase « Seule la
   voie du numérique et des sciences informatiques est reliée dans ma base ; celle des autres sections du concours ne
   l'est pas encore. » (à relire par Matteo), vérifié par rejeu des 6 tours sur les archives.
2. **Entrée par mention des diplômes du lot 4** (P2 N4.2) : faire résoudre à `_mention_demandee` les libellés des
   options et parcours (« BTS CIEL option B ... ») ; vérifié par rejeu de P2 N4.2.
3. **Doublon de rendu** (P1 N4.2). Cause établie le 08/10, en lecture seule, sans code :
   - **l'historique garde la réponse RENDUE** : `src/v2/pipeline.py:745`, `etat.historique += [..., {"role":
     "assistant", "content": reponse}]`, après `rendre_citations_v06` et `_designer`. Au 2e tour, le modèle relit sa
     réponse précédente avec le bloc « Sources : » et la phrase de limite que le RENDU y avait ajoutés, et il en imite
     la forme : sa réponse brute de P1 N4.2 se termine déjà par « Sources : - Onisep : fiches métiers citées ... » ;
   - **le rendu ajoute son propre bloc sans voir celui du modèle** (`rendre_citations_v06`, fin) : deux blocs ;
   - **la phrase de limite n'est cherchée que dans le paragraphe qui porte la liste** (`_LIMITE_DITE` sur `brut`, le
     paragraphe courant) : le modèle a écrit la sienne dans le paragraphe suivant (« Cette liste se limite aux formations
     de ma base ; les fiches Onisep en citent d'autres (12 pour domoticien, ...) »), le rendu ne l'a pas vue et a inséré
     `PHRASE_LISTE_LIMITEE` juste après la liste.
   - **Antérieur au lot**, mesuré sur les archives : « Sources » doublé 1 fois sur 36 tours au 07/10 soir (P2 Q10.2), 2
     fois sur 60 ici (P1 N4.2, P3 Q1.2), 0 au banc v0.6 du 06/10 ; limite doublée 1 fois ici (P1 N4.2), 0 avant. Toujours
     au 2e tour d'une conversation. `rendre_citations_v06` et la mise à jour de l'historique ne sont pas touchés par le
     lot 4 ni par B15.
   - Pistes, à décider, non faites : retirer du brut du modèle un bloc « Sources : » final avant d'ajouter celui du rendu ;
     ou garder dans l'historique la réponse sans les ajouts du rendu ; et chercher la limite dans le paragraphe suivant
     aussi, comme le fait déjà F7 (« dans la phrase ou la suivante »).

## 5. Traces

- Archives : `reponses_rebanc_v2i_passe{1,2,3}.json` (réponse brute et rendue, outils, brouillons, coûts, empreinte) ;
  journal : `jouer.log`.
- Notation : `notation/passage_A`, `notation/passage_B` (lots, correspondance, verdicts), `notation/union`,
  `notation/fausses_union.txt`.
- Lanceur : `railway run` depuis le dépôt principal (lié au projet `orientia-api`, pour la clé), chemins absolus vers ce
  worktree et `ORIENTIA_BASE_C_PATH` absolu ; le lanceur a vérifié la base `0174aadc8313`, le serveur les empreintes.

## 6. Le marqueur `mm:1703353XIGN6` (P3 Q1.2, P3 Q2.1) : cause, et ce qui arrive à l'élève

Établi le 08/10, en lecture seule, sur les archives et la base `0174aadc8313`.
- **D'où il vient** : le modèle a collé deux identifiants voisins de la même sortie `chercher_masters`. Le préfixe
  `1703353` est celui du Mans (`mm:1703353WK73P`, ACTUARIAT, Le Mans Université) ; la fin `XIGN6` est celle de
  Bordeaux (`mm:1602453XIGN6`, MAS, Ingénierie des risques économiques et financiers). `mm:1703353XIGN6` n'existe pas
  dans la base. Ma première recherche en `LIKE '%XIGN6%'` avait trouvé Bordeaux.
- **Le vérificateur n'a pas adossé l'identifiant.** Une entrée de `verifications[].adosses` porte sur une valeur
  chiffrée (35 places, 25 %), adossée à un porteur réel : ici `mm:1703353WK73P`, la vraie fiche du Mans, aux bonnes
  valeurs. Le champ `ligne` recopie seulement la phrase du modèle où se trouve la valeur, marqueur compris.
- **Ce que l'élève voit** : aucun identifiant. Le rendu retire tous les marqueurs (`designation.retirer`), et les chiffres
  rendus pour Le Mans sont justes. Rejeu de `designation.designer` sur les deux réponses brutes : le marqueur est classé
  invalide, motif « inconnu » (1 sur 7 en Q1.2, 1 sur 5 en Q2.1). **Conséquence** : la fiche du Mans n'est pas désignée,
  donc absente de la trame `formations` que reçoit le front (pas de carte pour elle), sans aucun message.
- **Aucun contrôle ne le relève** : F1 vérifie les `[[id]]` des enregistrements et des sections ; les marqueurs de
  désignation `mm:` et `psup:` en sont exclus exprès (`normaliser_crochets` les garde pour `_designer`). L'invalidité
  ne vit que dans la trace (`designations_invalides`), que le lanceur n'archive pas. Antérieur au lot.
