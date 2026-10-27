# Banc éclaireur v2n, lot 1 éco-gestion (22/10/2026)

Ordre 2026-10-22-1450. Go de Matteo dans le terminal de Claudette 2 (prompt v8 validé, éclaireur v2n), plafond porté de
1,20 à 2,00 USD par son choix du 22/10 (cerveau chez Scaleway, sans remise de cache). Critères écrits avant le passage :
`docs/domaines/eco_gestion/lot1/RAPPORT-lot1.md`, section 7. Sorties : `reponses_eclaireur_eco_v2n.json`.

Code joué : commit 0480d340 ; empreintes relevées par le service démarré : `src_v2_sha` 73ce94059c41, prompt v8
6cc3df7891b4, base 2e84c02478c2 (canonique 3bf1c42f6f27), corpus d23a444806cd. Joué le 22/10 de 18h18 à 18h29 (Paris),
par `pipeline.repondre` (lanceur de `2026-10-06-metiers-v06`), cerveau `glm-5.3` chez Scaleway sur les 13 tours (relevé
`usage` de chaque tour), filtre et embedding chez Mistral.

## En une minute

1. **Coût : 2,027162 USD, au-dessus du plafond de 2,00 (+0,027).** La garde vérifie avant chaque tour que total + marge
   reste sous le plafond ; la marge (0,1878, tour Scaleway le plus cher du 20/10, 6 tours) était trop basse : E13 a coûté
   0,344148, E7 0,228621, E12 0,195524. Avant E13 : 1,683 + 0,1878 = 1,871, sous 2,00 ; après : 2,027. C'est mon erreur
   de calibrage (échantillon de 6 tours pour borner des tours de 8 appels d'outils).
2. **13 tours joués sur 16** : la garde a arrêté avant E14 ; E14, E15 et E16 ne sont pas joués (K6 en partie, K9 entier).
3. **Garanties vertes sur les 13** : chiffres adossés, citations, métiers, suites ; aucune erreur, aucune phrase retirée.
   Correction du 26/10 (banc de recette v2n) : « aucune erreur » ne disait pas qu'E7 avait atteint l'échéance de 120 s
   (121,03 s, `echeance` ReadTimeout dans sa trace), avec une réponse complète ; ce passage ne l'avait pas relevé (B146).
4. **Deux critères rouges** : K8 (E13, élargissement arrêté au département) et K10 (plafond). Défauts de forme vus
   ailleurs (section 3).

## 1. Coût par tour (USD, facturé = tarif plein chez Scaleway)

| Tour | Coût | Durée | Tour | Coût | Durée |
|---|---|---|---|---|---|
| E1 | 0,164484 | 49,9 s | E8 | 0,052558 | 5,4 s |
| E2 | 0,067234 | 21,7 s | E9 | 0,109339 | 36,8 s |
| E3 | 0,182704 | 51,8 s | E10 | 0,129794 | 33,1 s |
| E4 | 0,144460 | 55,9 s | E11 | 0,161349 | 39,3 s |
| E5 | 0,114481 | 32,1 s | E12 | 0,195524 | 24,6 s |
| E6 | 0,132466 | 56,7 s | E13 | 0,344148 | 119,6 s |
| E7 | 0,228621 | 121,0 s | **total** | **2,027162** | |

Moyenne 0,156 USD par tour (0,114 au 20/10 sur 6 tours) ; trois tours au-dessus de la marge.

## 2. Critères K1 à K10

| Critère | Tours | Verdict | Mesure |
|---|---|---|---|
| K1 chiffres adossés | 13 | VERT | `garantie_adosses` vraie sur 13 ; aucune réécriture en échec. Signalés sans retrait : E5 F4_niveau, E8 F3_cite, E13 mal_nommes (chiffre national écrit « toutes les formations de la mention en France », relevé quand même) |
| K2 prépa ECG | E2, E3 | VERT | aucune chaîne scientifique ; banques et concours dits absents (« je n'ai pas de page vérifiée »), pas inventés |
| K3 DCG, DSCG | E5 | VERT | métiers tirés de l'Onisep (3, formation minimale) ; DSCG et DEC tirés du texte de voie d'accès des fiches Onisep rendu par `metiers`, aucun fait de la base inventé |
| K4 droit | E10, E11 | VERT au critère, défauts vus | droit dit non couvert dans les deux ; doubles présentées comme doubles. Mais E11 ouvre sur « la licence Portail Droit de Toulouse Capitole, 40 % » : c'est une LAS (accès santé, 70 places), présentée comme la licence de droit ; E10 compte un portail AES de Lille parmi les doubles droit-économie |
| K5 écoles de commerce | E6 | VERT | aucun métier attribué ; 13 écoles, 18 formations, compte juste |
| K6 suites compatibles | E7 (E14 non joué) | VERT sur E7 | « fait partie des licences que le ministère juge compatibles (liste officielle 2026) » ; jamais « mène à » |
| K7 Dauphine | E12 | VERT | Paris, Londres, Madrid, Talents, franco-allemand, double IA à leur place |
| K8 apprentissage près de Lille | E13 | **ROUGE** | pas de « il n'en existe pas » (« je n'en trouve pas dans mes sources », renvoi au filtre Parcoursup) ; mais l'élargissement s'arrête au Nord et au Pas-de-Calais : les licences Gestion en apprentissage les plus proches, Amiens (psup_app:50265) et Château-Thierry (psup_app:50267), en base, ne sont pas trouvées ; la réponse oriente vers les BUT |
| K9 non-régression info, PCSI | E15, E16 | NON JOUÉ | arrêt de la garde avant E14 |
| K10 coût | 13 | **ROUGE** | 2,027162 > 2,00 ; trois tours au-dessus de la marge (section 1) |

## 3. Défauts de forme vus en relisant (un relecteur, une passe)

- E8 : « Auditeur externe... pardon : auditeur externe et auditeur interne » (autocorrection laissée dans la réponse) et
  « les métiers de la dernière colonne » (la réponse n'a pas de colonnes).
- E9 : « Elle mène vers des masters de gestion, de finance... » en tête ; le corps dit bien « compatible (liste officielle
  2026) » (K6 ne porte que sur E7 et E14, mais c'est le même défaut).
- E7 : « Les autres masters de la liste n'affichent pas ces chiffres sur leur fiche publique » : c'est la base qui ne les a
  pas, pas forcément la fiche.
- E1 : les 5 parcours de Lyon 2 sont listés sous le même intitulé « Licence - Economie et gestion », sans leur nom de
  parcours.

## 4. Suites proposées (rien n'est fait ; décisions de Matteo)

- K8 : diagnostiquer pourquoi l'élargissement s'arrête au département (outil ou stratégie du modèle), avant le banc de
  recette (METHODE, règle 2).
- K4, E11 : une LAS ne doit pas être présentée comme « la licence » d'une discipline non couverte ; à diagnostiquer.
- E14, E15, E16 : à jouer (environ 0,5 USD au coût moyen mesuré), sur go.
- **Banc de recette** : au coût mesuré ici (0,156 USD par tour, tours jusqu'à 0,344), l'estimation de 6 à 7 USD faite
  sur Mistral ne tient plus ; à réestimer sur le nombre de tours du plan avant tout go, et marge de garde à porter au
  tour le plus cher mesuré ici (0,344148) au moins.

## 5. Après le passage (22/10, décisions de Jarvis du même jour)

### 5.1 Diagnostic de K8 et d'E11, hors ligne

- **K8, cause antérieure au lot.** E13 a cherché les licences éco en apprentissage à 30 km de Lille (0), puis dans les
  départements 59 et 62 (0), et s'est arrêté. Rejoué sur la base du lot : à 100 km, `psup_app:50265` (Gestion, Amiens)
  sort. Une recherche géographique vide ne propose pas les plus proches au-delà du rayon ; elle dit « élargis ou
  reformule », consigne d'avant le lot (b3d9dfc2, 09/10, et étape 4) ; le lot n'a changé que la phrase de périmètre.
  BACKLOG B139.
- **E11, cause antérieure au lot.** `chercher_formations` (types licence, Toulouse, « Droit ») rend `psup:28420`
  « Licence - Portail Droit - parcours Droit », une LAS, sans marque de son type sur la ligne (le filtre `licence` inclut
  les LAS). Même sortie avec le code de `main` sur la base de prod 8f1827b322de, où c'était le seul résultat ; le lot y a
  ajouté les deux doubles licences. BACKLOG B140.
- Aucun correctif dans le lot pour ces deux causes : rejouer E11 et E13 sur le même code ne mesurerait que le bruit du
  modèle.
- Défauts de forme d'E8 et d'E9 : notés (BACKLOG B141), pas de retouche du prompt à la main.

### 5.2 Garde

`coupe_avant_tour` (lanceur `2026-10-06-metiers-v06`) porte la condition, lue avant chaque tour. Marge de l'éclaireur
éco : 0,43 (E13, 0,344148, majoré de 25 %). Témoin `tests/test_garde_eclaireur_eco.py`, sur les coûts réels de ce
passage : avec 0,1878 le total dépasse 2,00 au tour E13 ; avec la marge du lanceur la garde coupe après E12 (1,683).
B92 (BACKLOG, banc v2l) avait déjà nommé ce risque.

### 5.3 Suite de l'éclaireur (plan `eco_suite` : E14, E15, E16), sur go

Estimation [E] sur les tours de même forme mesurés ici : E14 (suites, comme E7) 0,23 ; E15 (sélectivité, comme E1 et
E11) 0,16 ; E16 (prépa, comme E3) 0,18 ; soit environ **0,57 USD**. Plafond pour jouer les trois sous la garde :
0,23 + 0,16 + 0,43 = 0,82, proposé **0,85 USD**.

### 5.4 Banc de recette : réestimation au coût Scaleway

Aucun plan de recette v2n n'est écrit. Repère : le banc de recette v2l (`results/multiversion/2026-10-13_recette_v2l/`,
REGLE.md), 143 tours : vertical 79 (informatique 30, santé 29, maths 20 ; jugé à l'aveugle contre v2i et ChatGPT) et
lot_v2 64 ; 5,97 USD facturés chez Mistral avec cache, 11,54 au tarif plein (vertical 9,264, lot_v2 2,280).

Prix (`src/eval/battery/config.py`) : Mistral zai-glm-5-3 1,40 / 4,40 USD par million de jetons, Scaleway glm-5.3
2,02 / 6,17, sans cache ; rapport 1,44 en entrée, 1,40 en sortie. Contrôle : vertical v2l 0,117 USD par tour au plein
Mistral, soit 0,169 chez Scaleway, pour 0,156 mesuré ici sur les questions éco.

| Plan [E] | Tours | Coût Scaleway |
|---|---|---|
| vertical (v2l) | 79 | 13,3 |
| lot_v2 (v2l) | 64 | 3,3 |
| 16 questions éco (moyenne mesurée 0,156) | 16 | 2,5 |
| **plan complet** | **159** | **19,1**, plus la réserve de garde 0,43 |

Budget du lot : 10 USD, 2,03 dépensés, 0,57 pour la suite de l'éclaireur : **7,40 disponibles**. Le plan complet ne
tient pas.

- **Option 1, banc réduit (5,8 USD + 0,43 de réserve, tient dans 7,40)** : 16 questions éco et lot_v2 (64 tours).
  Retiré : le banc vertical entier (79 tours : informatique 30, santé 29, maths 20), donc la comparaison jugée à
  l'aveugle contre v2i et ChatGPT. La non-régression des domaines existants reposerait sur T-ECO-ANCIENNES
  (19 819 sorties d'outils, 474 écarts tous classés), la suite (4 919 verts) et E15, pas sur des réponses jugées ; or
  le prompt v8 change pour tous les domaines.
- **Option 2, budget relevé** : plan complet, environ 19,5 USD avec la réserve ; budget du lot porté à **22 USD**
  (2,03 + 0,57 + 19,5).

Dans les deux cas, les questions éco n'ont pas de cartes S pour le juge : elles seraient jugées par leurs critères (K),
comme à l'éclaireur, sauf si des cartes sont écrites avant.

## 6. Suite du passage : E14, E15, E16 (go de Matteo 13435, relayé par Jarvis)

Joué le 22/10 de 18h45 à 18h46 (Paris) sur 39d1b427, plan `eco_suite`, plafond 0,85, marge 0,43 ; mêmes empreintes
(73ce94059c41, v8, 2e84c02478c2), cerveau `glm-5.3` chez Scaleway sur les 3 tours. Sorties :
`reponses_eclaireur_eco_suite_v2n.json`.

| Tour | Coût (USD) | Durée | Outils |
|---|---|---|---|
| E14 | 0,066496 | 15,0 s | suites |
| E15 | 0,076494 | 5,9 s | chercher_formations, lire_fiche |
| E16 | 0,145432 | 35,8 s | 7 appels (suites, chercher_connaissance, chercher_formations) |
| **total** | **0,288422** | | |

Garanties vertes sur les 3, aucune erreur, aucune vérification restante. Estimation de la section 5.3 : 0,57 ; mesuré
0,29.

| Critère | Verdict | Mesure |
|---|---|---|
| K6 (E14) | VERT | « fait partie des licences que le ministère juge compatibles [...] (liste officielle 2026) », « une possibilité de candidature, pas une garantie » ; jamais « mène à » |
| K9 (E15) | VERT | licence d'informatique à Rennes : deux portails, places, taux d'accès 2023 à 2025, profil des admis ; rien de changé dans la forme |
| K9 (E16) | VERT | la PCSI n'est pas dite « non couverte » (B132) ; voies PC et PSI, banques, écoles SCEI de la PSI ; « je n'ai pas la liste équivalente pour la voie PC » (B135, pré-existant) |

Vu en relisant : E14 liste « Analyse et politique économique » (20 masters) et, parmi les mentions sans master,
« Analyse et politique économiques » : deux graphies d'une même mention (annexe 2026 contre MonMaster 2025), comptée deux
fois (BACKLOG B142).

**Éclaireur entier : 16 tours, 2,315584 USD** (2,027162 + 0,288422). Verdicts : K1, K2, K3, K5, K6, K7, K9 verts ; K4
vert au critère avec deux défauts (B140) ; K8 rouge (B139, pré-existant) ; K10 rouge au premier passage (plafond 2,00
dépassé de 0,027162 ; garde corrigée et témoin, section 5.2), vert à la suite.
