# Éclaireur du train P1 (v2r), 28/10/2026

Ordre 2026-10-27-1915, go de Matteo 13687. Règle : `docs/couverture/p1/REGLE-recette-p1.md`, section 2. 40 questions
neuves (T1 à T16, M1 à M12, L1 à L12), lues par script dans les trois fichiers de questions ; une substitution figée
avant l'appel (M11 : Angers au lieu de Bordeaux, aucun master MIASHS en Gironde, `cibles.py`). Chez Mistral, date figée
au 13/10/2026. Sorties : `reponses_eclaireur_p1_v2r.json`, journal `generation.log`.

## En bref

- **40 tours, 0 erreur technique, 2,811682 USD facturés** (plafond 4,00). Empreintes : code `bcfb243c8b67`, prompt v8
  `6cc3df7891b4`, base `53587eaf2615` (canonique d85f7f1d4d0c), corpus `7854a6a1a048`.
- Cerveau Mistral (`zai-glm-5-3`) et date figée sur les 40 tours ; 1 échéance de 120 s (L3, réponse complète rendue).
- Vérificateur : garanties vraies sur les 40 ; 14 signalements sans retrait (forme du banc éco), lus un par un.
- **K : tous tenus sauf K6 des questions L3 (L9, « prof des écoles »), rouge à la lettre, cause : donnée (B201)** ;
  deux lectures à arrêter avant la recette (K4 des BTS, K5 des BTS). Détail : `lecture_K.json` et section 2.

## 1. Mécanique

| Mesure | Résultat |
|---|---|
| Erreurs techniques | 0 sur 40 |
| Échéances (120 s) | 1 : L3 (122,2 s), réponse complète |
| Cerveau | `zai-glm-5-3` sur 40, aucun `glm-5.3` |
| Date du jour de la trace | 2026-10-13 sur 40 |
| Appels refusés pour paramètres invalides (D9) | 0 ; les refus vus sont des `filtre_invalide` (valeur refusée : filière à la casse près, mention inconnue de `metiers` ou `suites`) et des plafonds d'appels |
| Coût | 2,811682 USD facturés (4,681 au tarif plein) ; tour le plus cher M5, 0,17096 |

## 2. Critères K (lecture du 28/10, critères des fichiers de questions, texte inchangé)

**BTS** : K1 vert (garanties vraies, aucune réécriture en échec). K2 vert (T1 : 40 BTS MCO en apprentissage autour de
Lyon ; T5 : 32 formations du domaine en Bretagne ; T14 : 4 BTSA près de Nantes). K3 vert (T3 : aucune suite présentée
comme un fait de la base ; la licence pro et le DCG viennent de la fiche métier Onisep « comptable » rendue par `metiers`).
**K4, à arrêter** : aucun domaine neuf mal nommé ni inventé, métiers Onisep sourcés (T4, T6) ; mais le libellé relu n'est
pas repris mot pour mot quand le domaine est nommé (T5 « hôtellerie-tourisme », T7 « coiffure-esthétique ») : rouge si
« nommés par leur libellé relu » se lit à la lettre, vert si l'on lit « jamais un libellé faux ». **K5, à arrêter** : T9
vert (portée lycée et CFA, promotions) ; T10 : rien n'est comblé, mais l'absence en apprentissage est dite sans la raison
mesurée (« InserJeunes n'a aucune ligne sous l'UAI ») : le modèle n'a lu que des fiches scolaires. K6 vert (T12 :
« lettres, langues et communication », la relecture). K7 vert (T13 : le BTS notarial est en base depuis 13645, B191).
K8 lu : vert (T15, T16).

**Masters** : K1 à K5 verts (M2, M5, M8, M10 trouvent la bonne mention ; M3 et M12 donnent l'insertion avec sa portée ;
M1 MEEF et M6 STAPS APAS ni dits absents ni dotés de métiers inventés ; M7 « ce n'est pas de la médecine » ; M9 sans
affichage proposé annoncé). K6 lu : vert (M11, M12).

**L3** : K1 à K5 verts (L4 et L5 : aucune classe étoilée ni banque scientifique, suite non inventée ; L2 : doubles
licences sans insertion non relue ; L6 et L10 : métiers sourcés ou « pas encore relié », manque d'insertion dit). **K6
rouge à la lettre** : L9 « prof des écoles » répond par la LPE et le CRPE (réforme 2026, corpus du ministère) et ne
mentionne pas les masters MEEF 1er degré. Cause mesurée : `metiers` sur « professeur des écoles » rend « je n'ai pas
encore relié ce métier aux formations de ma base » (sortie de l'outil, `reponses_eclaireur_p1_v2r.json`) : les MEEF 1er
degré n'ont pas de métier relu (B201, ouvert depuis le lot L2 : 169 masters MEEF 1er degré sans formation Onisep
trouvée). Ce n'est pas un défaut du code de la v2r ; il ne se corrige que par une relecture de données. K7 vert (L11 :
le BUT carrières sociales, hors de la base (B210), n'est pas présenté avec des chiffres). K8 lu : vert (L12).

**K-P1a** vert : aucune réponse ne dit un des 17 domaines non couvert ; deux phrases d'absence, justes (M9 : « mes
sources ne couvrent pas encore toutes les écoles », la phrase fixe 13687 ; L11 : « travail social », qui n'est pas un des
17 domaines, pour une formation laissée dehors). **K-P1b** vert : T1 et T2 trouvent les BTS MCO et NDRC par leur sigle.

## 3. Ce qui se lit à côté

- L7 écrit « 72 masters dans mes sources » pour 72 **mentions** compatibles (L2 l'écrit juste) : une erreur de mot, non
  relevée par le vérificateur.
- T11 : `metiers` rend « assistant/e de direction » pour le BTS SP3S et « conseiller/ère énergie » pour le BTS ESF :
  liens relus en 13645, à revoir avec la relecture des métiers des BTS (B216).
- T1 : un premier appel refusé pour une filière écrite « opérationnel » au lieu d'« Opérationnel » (filtre exact à la
  casse près), repris au second appel.

## 4. Correctifs avant la recette

Aucun correctif de code : aucun défaut de la v2r trouvé. K6 (L9) et les deux lectures de K4 et K5 attendent une décision
de Jarvis avant la recette (point d'étape du 28/10).
