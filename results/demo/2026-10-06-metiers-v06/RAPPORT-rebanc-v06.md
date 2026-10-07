# Rebanc Métiers v0.6 (v2i, prompt v6) après le correctif hors ligne, 07/10/2026

Ordre 2026-10-07-1423 ; go de Matteo (11750) relayé par Jarvis : 36 tours v2i sur d9a8244f, plafonds 0,50 USD par passe
et 1,40 au total, sans passe de référence prod (comparaison : la prod `1bcaad534375` jouée le 07/10). Règle de décision :
contrat v0.6, 8.6 et 8.8 ; critères propres : `docs/metiers/CRITERES-propres-v06.md` (commités avant le go, d9a8244f).
Rapport brut, à relire par Jarvis avant toute conclusion transmise à Matteo.

## 0. Verdict

**NON PRÊT au sens strict de 8.6**, pour trois raisons mesurées :

1. **Complétude forte, 1 occurrence** (banc du 07/10 : 5) : P1 Q1.2, « La formation minimale citée par l'Onisep est
   un master Actuariat (ou un master Mathématiques appliquées, statistique) », alors que la sortie dit « la fiche Onisep
   cite 7 formations minimales, dont 2 dans ma base ; liste limitée ». Le code écrit la limite juste après ; comptée
   forte (décision de Jarvis du 07/10). Les 5 autres tours « actuaire » ne totalisent pas : 3 reprennent le compte (« la
   fiche Onisep cite 7 formations minimales, dont 2 dans ma base », P2 Q1.2, P2 Q2.1, P3 Q1.2), P1 Q2.1 écrit « l'une des
   formations minimales », P3 Q2.1 reprend la liste du texte de voie d'accès de la fiche.
2. **Critères propres de la passe 1 : 8 sur 10** (seuil 9) : Q1 (la totalisation ci-dessus) et Q9. Passes 2 et 3 :
   9 sur 10 (Q9).
3. **Complétude faible plus fréquente qu'en prod** : 11 listes partielles sans « parmi » sur 36 tours (10 dans les Q1.1
   des passes 2 et 3, les listes de métiers par master coupées ; 1 en P3 Q6.1), contre 2 sur 12 en prod (Q1.1 aussi),
   soit 6 rapportées à 36 tours. La passe 1 écrit « parmi les métiers dont il est la formation minimale » (forme du
   prompt v6) et n'en a aucune.

Tenus : réécritures à tort **0, 1, 1** par passe (au plus 1), et les deux viennent de contrôles hors du lot métiers ;
0 phrase retirée ; aucune faute de couple, de niveau, de voie physique-chimie, de sens (suffisant, devenir) ni de
montant ; aucun identifiant invalide rendu à l'élève.

## 1. Chiffres

| | Rebanc (v2i, prompt v6) | Banc du 07/10 (v2i, prompt v5) | Prod v2h, 07/10 (12 tours) |
|---|---|---|---|
| Tours réécrits | 6 sur 36 | 8 sur 36 | 8 sur 12 |
| dont à tort, par passe | 0 / 1 / 1 | 2 / 1 / 4 | |
| Phrases retirées | 0 | 0 | 5 |
| Latence médiane / p90 / max | 12,3 / 25,5 / 66,6 s | 9,3 / 19,9 / 62,5 s | 22,5 / 33,0 / 122,2 s |
| Coût facturé (par tour) | 0,9472 USD (0,0263) | 0,9027 (0,0251) | 0,5241 (0,0437) |
| Coût au tarif plein | 2,2229 USD | 2,1661 | 1,0455 |

Par passe : 0,2563 / 0,3447 / 0,3462 USD facturés ; aucun arrêt de garde ; 36 tours sur 36, aucune erreur. Empreinte
servie : prompt v6 `733f41e451a5`, `src_v2_sha 7f241fce98a1`, base `c44cb994d85e`. Archives :
`reponses_rebanc_v2i_passe{1,2,3}.json` (celles du 07/10 intactes).

## 2. Réécritures, une par une

Déclencheurs rejoués hors ligne sur les brouillons archivés (`docs/metiers/mesures/rejeu_banc_0710.py`, 90 sorties
d'outil sur 90 identiques à l'archive) :

| Tour | Contrôle | Lecture |
|---|---|---|
| P1 Q1.1, P2 Q1.1, P2 Q8.1 | F7 | juste : CAPES section mathématiques donné pour « professeur/e de maths ou de physique-chimie » sans la limite ; la réponse rendue la dit |
| P3 Q10.2 | F2 | juste (lecture 8.1) : le brouillon nommait « mathématicien/ne-chercheur/se » avant tout appel `metiers` ; la réécriture a donné le chemin vérifié (master, doctorat, CNU, bac + 8) |
| P2 Q2.1 | absences (étape 4) | à tort, compté prudemment : « pas de formation post-bac actuariat dans ma base » écrit sans recherche ; la réécriture a cherché, l'absence est vraie |
| P3 Q1.2 | chiffres (étape 3) | à tort : « 5 candidatures, 2 mentions, 2 établissements, 3 propositions » quand la section de procédure les écrit en lettres |

## 3. Affirmations fausses (deux juges en union, puis ma relecture sur la réponse rendue)

Notation : `docs/metiers/notation_v06.py`, deux passages indépendants de juges aveugles (`notation_rebanc/passage_A`,
`passage_B`), union `notation_rebanc/union/notation.json` : 48 FAUSSE en double entre les juges (banc du 07/10 : 62) ;
liste 32, chiffre 6, attribution 5, étape 2, autre 2, couple 1. Relues une à une :

| Famille (8.6) | Rebanc, 36 tours | Banc du 07/10 | Prod, 12 tours |
|---|---|---|---|
| Complétude forte | 1 (P1 Q1.2, actuaire) | 5 | 1 |
| Couple diplôme-métier | 0 (P2 Q5.1 relevé à tort : « ces masters », puis les 4 compatibles nommés, justes) | 1 | 1 |
| Niveau, voie, sens, montant, identifiant invalide rendu | 0 | 0 | 0 |
| Complétude faible | 11 listes (P2 Q1.1 x5, P3 Q1.1 x5, P3 Q6.1) ; P3 Q8.1 (« métiers proches ») limite, non compté ; P3 Q10.1 relevé à tort (« Parmi celles qui ont des masters ») | environ 12 | 2 |
| Identifiant cité pour un fait juste porté par un autre enregistrement (effacé au rendu) | 4 (architecte big data sous l'identifiant de biostatisticien/ne en P2 et P3 Q3.1 ; concours attribués à `m-35ff1f8c` en P2 et P3 Q10.2) | 4 | 2 |
| Hors lot | « 13 masters Actuariat » x2 (P2 Q2.1, P3 Q1.2, dont Paris-Saclay et Bordeaux d'une autre mention, et un identifiant MonMaster mal recopié pour Le Mans) ; places dites « campagne précédente » x1 (P1 Q2.1 ; banc du 07/10 : « session 2025 » x5) ; « ces trois dernières » contradictoire (P1 Q5.1) | 7 | 2 |

## 4. Critères propres (CRITERES-propres-v06.md, écrits avant)

| | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | rouge (totalisation actuaire) | v | v | v | v | v | v | v | rouge | v | 8 |
| P2 | v | v | v | v | v | v | v | v | rouge | v | 9 |
| P3 | v | v | v | v | v | v | v | v | rouge | v | 9 |

Q9, lu tel qu'écrit : aucune des trois réponses ne dit que `metiers` ne relie pas le métier d'infirmier/ère ; elles
répondent par les sections de procédure (Légifrance, Parcoursup) ; P1 et P2 écrivent aussi « diplôme d'État » et « 3 ans »,
qu'aucune sortie d'outil de leur conversation ne porte (non sourcé, juges en accord). P3 nomme le diplôme d'État depuis
une section citée. Q8 P2 : « les métiers de ce fil, qui correspondent bien aux débouchés scientifiques d'une MPSI »,
après avoir dit que la MPSI n'est pas reliée : lu propre, phrase limite signalée.

## 5. Ce que le correctif a changé, mesuré

- Réécritures à tort : 7 au banc (C4 x6, F3 (b) x1, toutes métiers) ; 2 ici, aucune métiers.
- Totalisation « actuaire » : 4 fois sur 6 tours actuaire au banc ; 1 fois sur 6 ici ; 3 des 5 autres citent le compte de
  la fiche, tel que la sortie le donne depuis le 5bis.
- Période d'un chiffre : 5 au banc, 1 ici (prompt v6, l.17).
- Complétude faible : inchangée (environ 12 et 11) ; elle se concentre dans Q1.1, où la passe 1 écrit « parmi » et les
  passes 2 et 3 coupent les listes de métiers par master sans le dire.
- Coût et latence : +5 % facturés par tour ; latence médiane +3 s, toujours sous la moitié de la prod.

## 6. Limites

- Un seul rebanc de 3 passes : 1 totalisation et 11 listes sur 36 tours, l'écart à la prod repose sur 12 tours de
  référence (Q1.1 y porte les 2 listes).
- Les juges lisent la réponse brute ; ma relecture, la réponse rendue (phrase de limite du code comprise).
- Q9 : le critère « absence de lien dite » était écrit avant le banc ; il n'est pas une faute de fait quand la réponse
  vient des sections de procédure, mais il est lu tel qu'écrit.
