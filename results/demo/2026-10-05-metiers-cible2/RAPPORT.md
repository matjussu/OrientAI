# Rejeu Q3 + Q4 des métiers (05/10/2026, soir) : VERT selon la règle écrite avant, deux attributions fautives lues

Suite de l'ordre 2026-10-05-1805, go de Matteo 11562 relayé par Jarvis. Correctifs v0.4 bis commités dans 49b67d8c ;
critères et règle (contrat `docs/metiers/CONTRAT-metiers.md`, section 10 ter) commités avant le premier appel
(5086f277), sans retouche après. Calcul : `decider.py` -> `decision.json` ; détail par tour : `TOURS.md` (`tours.py`) ;
réponses brutes : `reponses_v2h_passe{1,2,3}.json`.

## 1. Conditions

- Instance LOCALE de la branche, `ORIENTIA_V2_VERSION=v2h`, port 8799 : `src_v2_sha` 9fd9f8772e14, base `c44cb994d85e`
  (empreinte `4d0624541bda`), relus dans `/health` avant chaque passe. Jamais l'URL de prod. Clés par `railway run`,
  chemin de base de prod, contrôle de clé et leviers retirés de l'environnement. Arrêtée par son PID (244300) ; port
  libéré, aucun processus résiduel.
- Preuves avant le rejeu, toutes vertes : 27 711 sorties v2g identiques à l'octet (témoin positif à 4 écarts sur la
  seule fiche modifiée, `docs/metiers/mesures/preuve_identite.json`) ; 11 sabotages sur 11 rouges sur leur cible, dont
  `metier_nom_invente` sur un nom non relu (`sabotages.json`) ; suite complète 4 094 verts, rouges seulement les 2
  gardes d'empreinte de la v2g (attendus) ; témoins réels du banc ciblé (Q3 passe 3 : « formation suffisante » vue par
  C5 ; Q3 passe 1 : phrase de sens absente vue ; « suffisante » retirée et « formation minimale » ajoutée une seule
  fois) dans `tests/test_metiers.py`.

## 2. Coût réel, recompté tour par tour

| Passe | Tours | Coût (USD) |
|---|---:|---:|
| v2h passe 1 | 2 | 0,2357 |
| v2h passe 2 | 2 | 0,1644 |
| v2h passe 3 | 2 | 0,1543 |
| **Total** | **6** | **0,5544** |

Plafond dur 0,80 USD, gardes 0,30 par passe et 0,65 au total : aucune atteinte. 6 tours en HTTP 200, aucun secours.
Au banc ciblé, Q3 et Q4 avaient coûté 0,588 USD.

## 3. Verdict selon la règle : VERT

| Passe | c1 à c4 | Q3 | Q4 | Verte |
|---|---|---|---|---|
| v2h 1 | verts | oui | oui | oui |
| v2h 2 | verts | oui | oui | oui |
| v2h 3 | verts | oui | oui | oui |

- Q3 : les 3 réponses citent l'Onisep et « formation minimale », aucune ne dit « suffisante » ; 14 métiers cités, tous
  rendus par `metiers(mention="master Mathématiques appliquées, statistique")`. Ni attribution ni sens ajoutés par le
  code : le modèle les a écrits (avec une réécriture C5 en passe 3).
- Q4 : `metiers(metier="professeur de mathématiques")` résout MET.85 en un appel dans les 3 passes (nom relu 11562 ; au
  banc ciblé, il fallait un second appel). Les 3 réponses donnent licence, CAPES externe section mathématiques à
  bac+3, transition bac+5 **datée des sessions 2026 et 2027**, et le « master M2E, mention Professeur du second degré ».

## 4. Ce que la règle ne mesure pas, lu dans les réponses

### 4.1 Q4 passe 2 : « formation minimale » attribuée à l'Onisep pour le M2E, c'est faux

« Selon l'Onisep, le métier « professeur/e de maths ou de physique-chimie » a un niveau d'accès bac+5, et le master
M2E mention Professeur du second degré y est cité comme la formation minimale pour l'exercer. » Le seul lien de MET.85
est M2E vers MET.85, règle `regle_relue_metier`, source `devenirenseignant_2026` (requête sur `metier_lu`) : la fiche
Onisep ne cite aucune formation minimale. Cause **supposée, non établie** (le brouillon n'est pas tracé dans la
réponse) : la consigne de réécriture d'attribution (`REECRITURE_ATTRIBUTION`, v0.4) dit à chaque fois « le diplôme est
la formation minimale pour exercer le métier », même pour un métier atteint par une étape ; C5 s'est déclenché sur ce
tour.

### 4.2 Q4 passe 1 : « Selon l'Onisep, les étapes d'accès sont les suivantes »

Les étapes (CAPES, M2E) viennent du ministère (devenirenseignant.gouv.fr) ; l'Onisep ne porte que la fiche métier. La
sortie de l'outil met « Fiche Onisep » juste avant « Accès par étapes » sans dire de qui viennent les étapes ; la
réponse cite pourtant devenirenseignant.gouv.fr étape par étape.

### 4.3 Q4 passe 3 : 0 métier vu

La réponse ne nomme pas le métier (« professeurs du second degré ») et ne cite pas l'Onisep ; c1 et c4 sont verts sans
rien porter. Le contenu est juste et sourcé ministère.

## 5. Ce que je propose (à décider, rien n'est fait)

1. Consigne d'attribution sans phrase de sens : « cite l'Onisep » seulement ; la phrase « formation minimale » reste
   portée par la consigne de sens, qui ne part que si l'outil a rendu un lien de l'Onisep (4.1). Témoin : Q4 passe 2.
2. Dans la sortie `metier -> parcours`, une ligne « Étapes : source ministère (devenirenseignant.gouv.fr) » avant la
   chaîne, pour que l'attribution des étapes ne glisse pas vers l'Onisep (4.2).
3. Le constat « année de l'élève ignorée » (backlog, banc ciblé Q4 passe 2) ne se reproduit dans aucune des 3 réponses
   Q4 du rejeu ; il reste au backlog, non corrigé, la cause n'étant pas traitée.
