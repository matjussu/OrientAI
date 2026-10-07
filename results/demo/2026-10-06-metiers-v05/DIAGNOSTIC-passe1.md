# Banc Métiers v0.5, passe 1 seule : diagnostic du coût et lecture (06/10/2026)

Passe 1 jouée sur go de Matteo (11597), arrêtée après elle sur décision de Jarvis (diagnostic ; le candidat changera). 12 tours, **1,0383 USD**, 0 erreur ; code `6d7baa92f6eb`, base `c44cb994d85e`, instance dans le processus (`jouer.py`). Données : `reponses_passe1.json`, `decision_passe1.json`, `tableaux.md`. Le verdict de la règle (16.3) est ROUGE par construction (1 passe sur 3).

## 1. D'où vient le coût (mesures, sans hypothèse au présent)

| Tour | Coût | Appels GLM | Entrée GLM (tok, USD) | Sortie GLM (tok, USD) | Brouillons (car.) | Car. `metiers` | Latence (s) | Rappel 05/10 : coût médian, latence médiane (n) |
|---|---:|---:|---:|---:|---|---:|---:|---|
| Q1.1 | 0.0633 | 3 | 29736 (0.0416) | 4844 (0.0213) | [2120, 3059] | 3238 | 22.66 | 0.0638, 16.3 s (6) |
| Q1.2 | 0.1864 | 4 | 50870 (0.0712) | 26064 (0.1147) | [3523, 4650] | 2845 | 102.74 | 0.0691, 20.9 s (6) |
| Q2.1 | 0.1592 | 6 | 59680 (0.0836) | 17119 (0.0753) | [2600, 3285] | 2845 | 76.38 | 0.0745, 29.9 s (3) |
| Q3.1 | 0.0468 | 3 | 27143 (0.0380) | 1929 (0.0085) | [1151, 1347] | 1695 | 25.53 | 0.0680, 51.6 s (6) |
| Q4.1 | 0.0860 | 4 | 42949 (0.0601) | 5807 (0.0256) | [2252, 2316] | 4856 | 49.58 | 0.1003, 29.8 s (6) |
| Q5.1 | 0.0547 | 3 | 28615 (0.0401) | 3256 (0.0143) | [1515, 1925] | 4328 | 25.07 | 0.0633, 13.9 s (6) |
| Q6.1 | 0.0486 | 3 | 27373 (0.0383) | 2265 (0.0100) | [816, 2023] | 3180 | 14.36 | 0.0607, 14.0 s (3) |
| Q7.1 | 0.0598 | 4 | 36089 (0.0505) | 2032 (0.0089) | [1086, 1321] | 1603 | 23.61 | 0.0439, 8.9 s (3) |
| Q8.1 | 0.1352 | 6 | 46040 (0.0645) | 15992 (0.0704) | [1688, 1861] | 6478 | 118.04 | 0.1025, 39.7 s (3) |
| Q9.1 | 0.0311 | 2 | 17374 (0.0243) | 1459 (0.0064) | [1069] | 0 | 11.64 | 0.0318, 8.0 s (6) |
| Q10.1 | 0.1051 | 4 | 28667 (0.0401) | 14700 (0.0647) | [2246, 2733] | 1347 | 56.29 | 0.0447, 19.0 s (6) |
| Q10.2 | 0.0622 | 3 | 31287 (0.0438) | 4070 (0.0179) | [1195, 1763] | 0 | 26.99 | 0.0543, 15.9 s (6) |

Total GLM : entrée **0.5962 USD**, sortie **0.4380 USD** (filtre et plongements : le reste).

- **Quatre tours font 56 % du coût** (Q1.2 0,186, Q2.1 0,159, Q8.1 0,135, Q10.1 0,105 USD) et ce sont ceux dont la sortie GLM dépasse 14 000 tokens (26 064, 17 119, 15 992, 14 700), contre 1 459 à 5 807 ailleurs. Leurs brouillons visibles font 3 500 à 8 200 caractères au total : l'essentiel de cette sortie n'est pas du texte rendu. Ce que c'est (raisonnement du modèle, arguments d'outil) et à quel appel il revient (réponse ou réécriture) : **non mesuré** — `appels_modele` et le relevé appel par appel n'étaient pas archivés par `jouer.py` (corrigé depuis, pour tout banc suivant).
- **Réécritures** : 11 tours sur 12 ont deux brouillons. Sur les premiers brouillons archivés, relus avec l'état reconstruit (`brouillon1_releves.py`) : le code de main (prod) aurait déclenché une réécriture C4/C5 sur **9 tours sur 12**, le candidat sur **10** (seul Q1.1 est neuf). Le lot change surtout les familles (plus de `sans_attribution` et `sans_sens`, la portée de G4 ; moins de `suites_non_adossees`, G2), pas le nombre de tours réécrits. Q4.1 est réécrit pour des chiffres non adossés (hors C4/C5).
- **Sortie de l'outil** : `metiers` rend 1 550 à 4 856 caractères par appel (prof de maths 4 856, data scientist 4 328, contre 3 103 à 3 399 et 2 687 le 05/10, voie d'accès Onisep ajoutée par M4) ; Q8.1 en appelle 6 (6 478 caractères). Ce poids se lit dans l'entrée GLM (27 000 à 60 000 tokens par tour), mais sa part, appel par appel, n'est pas isolable sans le relevé par appel.
- **Latence** : médiane 26,3 s, maximum 118 s (Q8.1) ; les quatre tours chers sont aussi les plus lents (56 à 118 s).

Ce qui est établi : le surcoût est concentré sur quatre tours à forte sortie non visible ; la réécriture, quasi générale, aurait eu lieu presque autant avec le code de prod sur les mêmes brouillons. Ce qui ne l'est pas : la part de la réécriture et celle de la sortie de l'outil dans ces quatre tours (relevé par appel manquant).

## 2. Relevés du premier brouillon, main contre candidat

| Tour | main (prod) | candidat |
|---|---|---|
| Q1.1 | - | formulations_interdites, sans_attribution, sans_sens |
| Q1.2 | suites_non_adossees | sans_attribution, sans_sens, suites_non_adossees |
| Q2.1 | metiers_non_adosses, sans_sens | metiers_non_adosses, sans_sens |
| Q3.1 | formulations_interdites, sans_attribution, suites_non_adossees | formulations_interdites, sans_attribution, sans_sens |
| Q4.1 | - | - |
| Q5.1 | metiers_non_adosses, sans_sens, suites_non_adossees | exhaustivite, metiers_non_adosses, sans_sens |
| Q6.1 | sans_sens, suites_non_adossees | sans_attribution, sans_sens |
| Q7.1 | formulations_interdites | formulations_interdites, sans_attribution, sans_sens |
| Q8.1 | metiers_non_adosses, suites_non_adossees | formulations_interdites, metiers_non_adosses, sans_sens |
| Q9.1 | - | - |
| Q10.1 | metiers_non_adosses, sans_sens | attribution_fautive, formulations_interdites, metiers_non_adosses, sans_attribution, sans_sens |
| Q10.2 | sans_attribution | attribution_fautive, sans_attribution |

## 3. Lecture des 12 réponses contre leurs sorties d'outil

**Affirmation fausse de la famille corrigée par le lot (G1 à G4, M1 à M7)** : une, donc **lot NON PRÊT** (règle 16.3).
- Q1.1 : « **Informatique** (220 masters de cette mention dans ma base) et **Science des données** : data analyst, data manager, data scientist, ingénieur/e machine learning ». Les quatre métiers ne sont cités par l'Onisep que pour le master Science des données (`metier_lu` : 0 métier pour `dn:master:INFORMATIQUE`). **Vue ni par C5 ni par le décideur** : la mention nue « Informatique » est écrite avant le « : » et sans mot de niveau devant (C5 ne lit une mention nue qu'après « : » ; le décideur exige un mot de niveau avant). Angle mort commun aux deux instruments.

Défauts de présentation (pas d'affirmation fausse) :
- Q1.1 : titre « **L'enseignement** » suivi de sa seule ligne de source : la phrase de la voie CAPES a été retirée au nettoyage, le titre et la source sont restés.
- Q10.2 : « C'est le versant appliqué des maths, et ce n'est pas un relevé de ce que font les diplômés. » orpheline : la phrase qu'elle commentait a été retirée.
- Q4.1 : « Je n'ai pas de montant officiel de cette rémunération dans ma base » alors que l'outil a rendu « environ 1 400 € nets/mois [...] 1 800 € » (fait d'étape, devenirenseignant.gouv.fr) : fausse absence.
- Q9.1 : `metiers` non appelé pour « infirmière » (critère propre rouge) ; réponse juste par ailleurs.

Juste (relu dans la base) : Q1.2, Q2.1 (licences compatibles avec Actuariat : les 5 de `lien_lu`), Q3.1, Q4.1 (ordre, dates et public de la transition), Q5.1, Q6.1, Q7.1, Q8.1, Q10.1 (« statisticien/ne en analyse sensorielle » est bien cité pour le master Mathématiques), Q10.2.

Faux rouges du décideur : Q1 c5 « beaucoup de métiers deviennent accessibles » (R2 vise « les diplômés deviennent ») ; Q2 propre (l'ordre est lu sur la première mention d'« Actuariat », qui précède la licence dans l'introduction alors que la route 1 donne bien licence puis master Actuariat).

Correction d'une lecture antérieure : dans `docs/metiers/mesures/effet_c5_v05_lecture.md`, la phrase n° 4 (banc ciblé p2 Q10.2) était classée fausse ; elle est juste sur les couples (relu dans `metier_lu`), reclassée D. Solde : +12 justes retirées contre 23 qui ne le sont plus.
