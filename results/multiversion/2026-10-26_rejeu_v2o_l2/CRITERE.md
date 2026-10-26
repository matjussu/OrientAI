# Rejeu ciblé v2l contre v2o-L2 : critère écrit AVANT tout appel (26/10)

Ordre 2026-10-26-1425, décisions de Jarvis du 26/10 après le point d'étape du banc vertical de la v2o
(`../2026-10-26_recette_v2o/point_etape_vertical.json`, verdict ÉCHEC sur D8) : (c) rejeu ciblé, L3 éteint, puis (A)
plafond 3,80 USD. Dernier appel payant du lot.

## 1. La question

Le banc vertical de la v2o (L2 et L3 allumés, code 5da9d893b4fe) a atteint l'échéance sur 16 tours contre 2 pour la v2l.
11 des 16 sont causés par le plafond L3 (mesuré, tour par tour), éteint depuis (7c91b6d4). Restent **5 échéances sans
aucune coupure** (V-INF-01.0, V-INF-05.1, V-INF-21.0, V-SAN-09.0, V-SAN-12.0). Ce rejeu dit :
1. si la liste d'outils compactée seule (L2) fait atteindre l'échéance plus souvent que la v2l sur ces tours ;
2. **lecture inverse** (Jarvis) : si la v2l elle-même atteint nettement plus que ses 2 échéances du 13/10 sur ces tours
   aujourd'hui, c'est le jour (débit de Mistral), et ça éclaire aussi B146 côté éco.

## 2. Ce qui est joué

- **Tours visés** : les 16 tours à l'échéance du banc v2o, dans 13 conversations, jouées en entier (un tour .1 exige son
  tour .0) : V-INF-01, 03, 05, 07, 10, 14, 15, 21, V-SAN-05, 09, 11, 12, 20 ; 19 tours par version.
- **v2l** : `git archive` de main b6e512e1 (src_v2_sha d10e3f72768e, la version servie en prod), dans le scratchpad.
  **v2o-L2** : ce worktree, src_v2_sha 0e6125b541dd (liste d'outils compactée, plafond éteint). Témoin gratuit du
  26/10 : les deux démarrent avec leurs empreintes, prompt v7.1, base 8f1827b322de, corpus d23a444806cd ; catalogue de
  22 754 caractères pour la v2l, 14 125 pour la v2o-L2, aucun plafond des deux côtés.
- **Même environnement** que le banc v2o : cerveau servi par Mistral (`ORIENTIA_CERVEAU=mistral`, témoin `choix()`
  avant le premier appel), date figée 2026-10-13, échéance 120 s, un fil, aucun levier ni gate.
- **Alternance conversation par conversation** (`jouer_rejeu.sh`) : v2l puis v2o-L2 pour la 1re, l'inverse pour la 2e,
  et ainsi de suite, pour que les deux versions voient le même débit.
- **Budget** : plafond **3,80 USD** facturés, un seul registre pour les deux versions (même dossier de tag), réserve
  0,42 par conversation (décision de Matteo 13521). Estimation : ~3,3 USD (la v2l a payé 1,655 sur ces 19 tours le
  13/10, la v2o 1,948 aujourd'hui avec L3). Lot : 5,624 dépensés + 3,80 au plus = 9,42 sur 10.

## 3. Ce qui se mesure

Sur les **16 tours visés** (lecture principale) et sur les 19 joués par version (publiés à côté) :
- **E** : tours qui atteignent l'échéance (`trace.echeance`) ; et parmi eux les secours « fiches » ou « vide » ;
- latence appariée tour par tour (v2o-L2 moins v2l : médiane, p10, p90), débit par appel au cerveau de chaque version
  (jetons de sortie par seconde d'appel, médiane), jetons de sortie par tour ;
- coût facturé et au tarif plein par version ; jetons d'entrée moyens par appel.
Comptage par les fonctions de `../2026-10-26_recette_v2o/controles_code_v2o.py` (`echeances`, `latence_appariee`,
`cout_par_tour`), écrites avant le banc v2o.

## 4. Règle de lecture (écrite avant)

Limite, dite avant : une passe, 16 tours. Au diagnostic de la v2m (`docs/v2/mesures/DIAGNOSTIC-echeances-v2m.md`,
section 1), deux passes du même code ont atteint l'échéance 6 fois chacune, sur 10 tours distincts, dont 2 seulement
dans les deux passes : sur si peu de tours, un
écart de 1 ou 2 échéances est dans le bruit (supposé à partir de cette mesure, non mesuré sur ce banc).

- **L2 non mise en cause** : E(v2o-L2) au plus E(v2l) + 1 sur les 16 tours visés.
- **L2 suspecte** : E(v2o-L2) au moins E(v2l) + 3. Alors L2 n'est pas proposée seule sans nouvelle mesure.
- **Entre les deux** (+2) : non concluant, publié tel quel.
- **Lecture inverse** : E(v2l) au moins 5 sur les 16 tours (contre 2 sur ces mêmes tours le 13/10) : la journée, le
  débit de Mistral au moment du banc, explique une part des échéances du banc v2o, et le dit aussi pour B146. Publiée
  avec le débit par appel de chaque version, aujourd'hui et le 13/10 (239 jetons/s en médiane pour la v2l,
  `docs/vitesse/lot1/mesures/plafond_sur_traces.txt`).

Ce rejeu ne remplace pas un banc : la justesse de la v2o-L2 (D1, juge) n'est pas mesurée ici. Une mise en prod de L2
seule demanderait son banc de recette, sur go.

## 5. Déroulé

1. Ce texte, `jouer_rejeu.sh`, commit et push AVANT le premier appel.
2. C: au-dessus de 10 Go et témoin `choix()` (actif mistral, anomalie None) dans `generation.log` ; puis `sh
   jouer_rejeu.sh <archive v2l> 3.80`.
3. Comptage, `rejeu.json`, rapport court pour Matteo. Aucun autre appel payant du lot sans Jarvis.
