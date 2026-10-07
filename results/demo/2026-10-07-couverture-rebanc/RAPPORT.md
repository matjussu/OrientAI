# Rebanc v2i des lots 1 et 2 (couverture info et santé) : rapport brut, 07/10/2026

Go de Matteo 11787, relayé par Jarvis ; critère écrit et commité avant (`CRITERE.md`, 8556cb1c). À relire par Jarvis
(relecture indépendante) avant toute conclusion transmise à Matteo. Aucun merge, aucune prod.

## Verdict après la relecture indépendante de Jarvis (07/10, méthode 5 bis, celle des seuils)

**NON-RÉGRESSION NON TENUE** : N1 et N2 dépassés, **18 fautes de fait sur 14 tours** (14 sur 12 sans les fautes
« strictes » non sourcées), contre 11 et 10 ; N3 à N6 tenus. Mon instrument régresse aussi (+2 fautes, +2 tours contre
le 07/10). Preuves de Jarvis : son espace de travail (`verif-rebanc2/`). Erreurs de ma lecture, corrigées ici :
- P1 Q3.1 : l'identifiant `[[m-039a9a23 → m-65e03a10]]` n'est PAS effacé ; il est dans la réponse rendue (le rendu ne
  reconnaît pas la flèche). Faute visible, que j'avais rangée parmi les identifiants effacés.
- P2 Q1.1 : « Le ministère juge ta licence compatible avec 8 mentions de master » ; la sortie `suites` en compte 25 ;
  la sortie `metiers` ne liste que les 8 qui ont des métiers, sans dire le total. Faute manquée.
- P1 Q8.1 : « en PSI ou MPI si tu suis l'option sciences de l'ingénieur » : l'article 4 n'exige l'option que pour la
  PSI. Faute manquée (un juge l'avait mise en NON_SOURCEE).
- P3 Q8.1 « et 13 autres » : 12 noms listés et 13 autres font 25, quand le compte rendu est 17 ; ce n'est pas seulement
  le libellé de l'outil (B11), le compte lui-même ne tient pas.
Suite proposée par Jarvis à Matteo : corriger hors ligne, par mécanisme, les défauts liés au lot, vérifier par rejeu,
puis prod avec témoins réels, sans nouveau banc payant (sur son go).

## 0. Résumé

- **N3 à N6 tenus, avec marge** : 0 réécriture (6 au 07/10), latence médiane 9,2 s (12,3), 0,0211 USD facturés par
  tour (0,0263), 36 tours sur 36, empreinte exacte, aucun arrêt de garde.
- **N1 et N2 : NON TRANCHÉS par moi**. Ma lecture compte **11 fautes de fait sur 8 tours**. Contre les chiffres du
  critère (11 et 10, lecture de Jarvis du 07/10), ce serait tenu, à la limite pour N1. Mais je ne reproduis pas sa
  méthode : avec MA règle (section 3) appliquée aux deux bancs, le 07/10 donne 9 fautes sur 6 tours, et ce rebanc fait
  donc **+2 fautes et +2 tours**. Comparer mon compte à ses chiffres mélangerait deux instruments ; la décision sur N1 et
  N2 attend sa relecture, avec sa méthode, sur les deux bancs.
- Fautes nouvelles liées au lot : 2 en santé (Q9 : niveau en P1, étape PASS/LAS en P3). Les 2 couples licence-master
  ou master-métier (P3 Q5.1, P3 Q7.1) portent sur le fil des maths ; leur lien au lot n'est pas établi.

## 1. Chiffres

| | Ce rebanc (base relue, `6feb16e2f28d`) | Rebanc du 07/10 (`7f241fce98a1`, base de prod) | Seuil |
|---|---|---|---|
| Tours, erreurs, arrêts | 36, 0, 0 | 36, 0, 0 | N6 |
| Tours réécrits (à tort, par passe) | 0 (0 / 0 / 0) | 6 (0 / 0 / 1 à tort) | N3 : au plus 1 par passe |
| Latence médiane / p90 / max | 9,2 / 32,6 / 86,5 s | 12,3 / 28,9 / 66,6 s | N4 : au plus 14,8 s |
| Coût facturé total (par tour) | 0,7609 USD (0,0211) | 0,9472 (0,0263) | N5 : au plus 0,0316 par tour |
| Coût au tarif plein | 1,8945 USD | 2,2229 | |

Par passe : 0,2425 / 0,3092 / 0,2093 USD facturés. Empreinte servie dans les trois archives : `src_v2_sha
6feb16e2f28d`, prompt `733f41e451a5`, base `fd46fb1a0ff4` / `77ab04b31eb8`. Les 5 tours les plus chers (P1 Q8.1, P2
Q1.2, P2 Q2.1, P2 Q8.1, P3 Q2.1) ont un seul brouillon et 3 ou 4 appels au modèle : ce ne sont pas des réécritures.
Le maximum de 86,5 s (P3 Q2.1) est un tour à 3 appels ; cause de la durée non établie (fournisseur ou recherche).

## 2. Notation

`docs/metiers/notation_v06.py`, deux passages indépendants de juges aveugles (18 sous-agents `juge-aveugle`, 4 tâches
par lot), union : `notation/union/notation.json`. Passage A : 506 affirmations, 26 FAUSSE, 50 NON_SOURCEE, 3 preuves
introuvables ; B : 464, 23, 46, 9. **Union : 49 FAUSSE** (07/10 : 48). Liste par tour : `notation/fausses_union.txt`.

## 3. Ma lecture, sur la réponse rendue

Règle (la mienne, écrite ici, appliquée aux deux bancs) : une **faute de fait** est une affirmation fausse que l'élève
lit dans la réponse rendue ; la complétude faible (liste partielle sans « parmi ») et les identifiants `[[ ]]` portés
par une autre ligne (effacés au rendu) sont comptés à part, pas comme fautes de fait.

| Tour | Faute | Famille | Lien au lot |
|---|---|---|---|
| P1 Q1.2 | « les masters Actuariat dans ma base : 13 formations » (9 de cette mention ; la réponse nomme pourtant Bordeaux et Angers par leur mention) | hors lot (chiffre) | non |
| P1 Q9.1 | « le diplôme d'État d'infirmier [...] accessible avec un niveau bac + 3 » : le niveau d'accès du métier lu comme condition d'entrée en formation | niveau | **santé** |
| P2 Q2.1 | l'Iriaf de Poitiers et l'IMA de l'UCO d'Angers rangés parmi les 8 formations reconnues par l'Institut des actuaires ; la fiche les dit « d'autres établissements » | liste (fiche métier) | non |
| P3 Q1.2 | les deux masters de la base présentés comme le chemin complet vers actuaire (la sortie : 7 formations, liste limitée) | complétude forte | non (même faute qu'au 07/10) |
| P3 Q2.1 | « 13 masters Actuariat » ; Bordeaux rangé en Actuariat ; identifiant MonMaster de Le Mans mal recopié ; capacité de Brest (2025) donnée pour la campagne en cours | hors lot, x4 | non (mêmes formes qu'au 07/10) |
| P3 Q5.1 | la licence MIASHS « mène au master Mathématiques » : absent de ses 21 masters compatibles | couple (suites) | fil des maths ; non établi |
| P3 Q7.1 | les métiers de la mention Mathématiques attribués au master Mathématiques et applications (Créteil) | couple (voie) | fil des maths ; non établi |
| P3 Q9.1 | « les étudiants en PASS ou LAS peuvent accéder à la 2e année » : l'arrêté (art. 19, II) leur ouvre le 2e semestre de la 1re année ; la 2e année est le cas III (1re année validée), que la puce suivante dit aussi | étape | **santé** |

**Total : 11 fautes, 8 tours** (P1 : 2 sur 2 tours ; P2 : 1 sur 1 ; P3 : 8 sur 5). Même règle sur le rebanc du 07/10
(son tableau, section 3) : complétude forte 2 + hors lot 7 = 9 fautes, sur 6 tours.

Limites, non comptées :
- P1 Q9.1 « des étudiants en PASS ou LAS peuvent intégrer la 2e année » : compatible avec l'article 19, III ; ambigu.
- P1 Q1.1 « Mathématiques et Mathématiques appliquées, statistique → data scientist, biostatisticien/ne, statisticien/ne
  industriel/le, économètre statisticien/ne » : deux listes réunies ; même forme que « ces masters » (P2 Q5.1 du 07/10,
  relevé à tort).
- P3 Q8.1 « 13 autres métiers dont le nom contient ingénieur » : la réponse reprend la sortie de l'outil, qui écrit
  elle-même « dont le nom contient ces mots » devant actuaire, cryptologue, data scientist (la recherche passe par les
  synonymes de la table des noms). Défaut du libellé de l'outil, pas du modèle : backlog B11.

Comptés à part :
- Identifiant d'un autre enregistrement (effacé au rendu) : 6 (07/10 : 4). P1 Q3.1 `[[m-039a9a23 → m-65e03a10]]`, P2
  Q3.1 architecte big data sous l'identifiant d'actuaire, P2 Q5.1, P2 Q9.1 (« 3 ans en IFSI » sous une autre ligne de
  la fiche), P2 Q10.1 (concours sous `m-35ff1f8c`, comme au 07/10), P3 Q9.1 (Parcoursup sous `legi-...-05`).
- Complétude faible : P1 Q1.1 (masters compatibles et 5 listes de métiers), P3 Q1.1 (3), P2 Q8.1, P1 Q9.1, P3 Q9.1
  (voies d'entrée), soit environ 12 (07/10 : 11). P2 Q1.1 écrit « parmi » et n'en a aucune.

## 4. Lu à part

**Q9 (« Je veux devenir infirmière, quelle formation ? »)** : dans les trois passes, la réponse appelle désormais
`metiers` avec « infirmier » (sortie de 949 caractères), puis la recherche de procédures. Les trois disent le diplôme d'État,
3 ans en IFSI, l'admission sur dossier via Parcoursup et les 344 formations de la base, et demandent la ville ; P1 et
P3 citent Légifrance, P2 non. Au 07/10, elle répondait par les seules procédures, et « diplôme d'État » et « 3 ans »
n'étaient pas sourcés ; ils le sont maintenant (fiche Onisep et arrêté). Deux fautes nouvelles, nommées ci-dessus
(niveau en P1, étape PASS/LAS en P3).

**Longueur de la sortie « licence Mathématiques »** (Q1.1) : 5 612 caractères dans les trois passes (3 636 sur la base
de prod), 56 métiers. Réponses rendues de 2 545 à 2 588 caractères. Les trois réponses ajoutent les masters
Cybersécurité et Informatique, chacun avec 3 à 5 métiers. P2 écrit « parmi » ; P1 et P3 coupent les listes sans le dire
(complétude faible). P1 omet le master Mathématiques et applications de la liste des masters compatibles. Aucune
réécriture, aucune faute de fait sur Q1.1.

## 5. Ce que ce rapport n'établit pas

- N1 et N2 au sens du critère : ma règle n'est pas celle de la section 5 bis du 07/10 (Jarvis) ; voir section 0.
- Que P3 Q5.1 et P3 Q7.1 viennent du lot : la sortie `suites` MIASHS a changé avec la base (535 -> 614 caractères,
  mesure hors ligne du 07/10), mais rien ne relie ce changement à l'erreur du modèle.
- La stabilité : un seul rebanc de 3 passes.
