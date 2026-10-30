# Chantier vitesse de Clairière : phase 0 (où part le temps et le coût) et plan en lots

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Pour Jarvis et Matteo. **0 USD dépensé**, aucun code de prod touché,
aucun banc. Mesures : `mesures/phase0.py` (rejouable), sorties `mesures/phase0.txt` et `mesures/phase0.json`. Chaque
chiffre ci-dessous renvoie à une section de `phase0.txt` (§n).

## En une minute

1. **Le temps part dans les jetons que le modèle écrit, surtout ceux qu'il ne montre pas.** 89 % des jetons de sortie
   sont du raisonnement (§2). La durée d'un appel suit ses jetons de sortie (R² de 0,65 à 0,95 selon le jour), à un
   débit qui va de 119 à 228 jetons par seconde selon le jour (§8 et section 2 ci-dessous). Réduire les jetons gagne du
   temps quel que soit le débit ; le reste est le hasard de Scaleway.
2. **Le coût part dans l'entrée, pas dans la réflexion.** L'entrée fait 62 % du coût du cerveau ; 72 % de cette entrée
   est le même début de conversation (prompt, liste d'outils, historique) renvoyé à chaque appel, et Scaleway ne publie
   aucun tarif réduit pour l'entrée en cache (§9). **Le levier du coût est le nombre d'appels**, pas leur longueur : les
   appels de recherche font 50 % du coût (§2).
3. **Un quart des tours finit à l'échéance de 120 s** (43 sur 165), sauf le 29/10 sur la v2s, jour de débit haut (0 sur
   27) (§1). **La moitié de ces tours avaient déjà un brouillon fini** et ont été coupés pendant la réécriture (22 sur
   43, §8). Une garde de temps avant la réécriture (B305, déjà codée sur la branche du vérificateur) en aurait sauvé 14
   à 30 s, sans sauter une seule des 43 réécritures finies à temps (§8). **C'est la piste la plus nette du chantier.**
4. **Les réécritures viennent des chiffres** : 46 tours sur 165 en ont une, 37 pour les seuls chiffres (§3). Un tour
   avec réécriture dure 71 s en médiane, 51 s sans.
5. **Ce que la capture disait se retrouve, mais pèse moins qu'attendu en temps** : les appels qui ne font que lire des
   fiches déjà rendues font 3,7 % du temps et 9,1 % du coût (§4) ; les relances après une recherche vide 1,5 % et
   2,7 % (§10) ; le décompte des recherches est évoqué dans 16 raisonnements sur 235 (§7).

## 1. Données

- Bancs servis par Scaleway (la prod depuis le 20/10), bras de référence seulement, prompt v8, sans voie (b) : v2p
  (27/10, banc et éclaireur de la v2q), v2r (29/10 : capture, éclaireur (b), recette du lot des chiffres), v2s (29/10,
  éclaireur (b) 2, la prod). 165 tours, 596 appels au cerveau, tous appariés à leur relevé.
- Écartés : la recette v2s et la recette v2r (jouées chez Mistral, `ORIENTIA_CERVEAU=mistral` dans leur règle : autre
  débit, autre prix) ; les bras (b), v2q, v9.
- Rôle de chaque appel : `docs/vitesse/lot2/mesures/commun.py`, repris tel quel (outils rattachés aux appels par la
  taille de l'entrée, méthode étalonnée le 26/10). Coût au prix publié de Scaleway (`PRICES["glm-5.3"]`), filtre et
  embedding au prix de Mistral. Un appel coupé à l'échéance n'a pas de jetons relevés (B171) : son temps compte, son
  coût non.
- Journaux de prod : non lus (trop peu de tours avec le détail par appel, constat du lot 2 ; la lecture des journaux
  Railway est un geste de Jarvis). Les ordres de grandeur se recoupent : 0,131 USD par tour ici en médiane, 0,113 USD
  par question mesurés le 26/10.
- Contrôle d'instrument fait : l'entrée relevée est parfois plus petite qu'à l'appel précédent (30 fois sur 431 appels
  consécutifs). Les 30 sont des appels envoyés sans la liste d'outils, après un appel qui l'avait (6e recherche faite) :
  pas une erreur de relevé (§11).

## 2. Où part le temps et le coût

| Étape | Appels | Part du temps | Durée méd. / p90 | Raisonnement méd. / p90 (jetons) | Part du coût |
|---|---|---|---|---|---|
| Rédaction (1er texte) | 144 | **36 %** | 25,9 s / 62,0 s | 2 784 / 7 703 | 35 % |
| Recherche (choisit des outils) | 382 | **34 %** | 6,9 s / 25,9 s | 768 / 2 702 | **50 %** |
| Appels coupés à l'échéance | 43 | **15 %** | 39 s (médiane) | non relevé | non relevé |
| Réécriture (et ses recherches) | 56 | 10 % | 24,0 s / 42,5 s | 2 559 / 5 829 | 13 % |
| Profil seul | 14 | 3 % | **18,5 s** / 55,6 s | 1 626 / 5 286 | 2 % |
| Filtre, outils, code, réseau | | 2,5 % | | | |

- Le tour : 77,9 s en médiane, 121,8 s au p90 (au plafond de 120 s), 4 appels au cerveau en médiane (p90 5, max 7).
- Le plafond des 6 recherches est atteint dans 32 % des tours (§5).
- Longue traîne : 25 appels de 60 s ou plus, dont 18 rédactions ; 18 appels de 8 000 jetons de raisonnement ou plus,
  1 300 s, 10 % du temps total (§6).
- Débit et échéances par jeu : 121 à 138 jetons/s et 19 à 42 % d'échéances les 27 et 29/10 ; 199 jetons/s et 0 échéance
  sur la v2s le 29/10 au soir. Régression de la durée d'un appel sur ses jetons de sortie, par jeu : constante de 1 à
  4 s, débit de 119 à 228 jetons/s, R² de 0,65 à 0,95 (§11).

Ce que la capture du 29/10 ajoute, à l'intérieur du raisonnement (`results/multiversion/2026-10-29_capture_reflexion/
RAPPORT.md`) : dans les recherches, le choix d'outil prend 52 % ; dans les rédactions, aucun poste ne domine
(brouillon 21 %, relecture des résultats 21 %, structure 19 %, savoir hors données 18 %) ; dans les réécritures, la forme
des chiffres prend 35 %.

## 3. Les pistes : gain mesuré, risque, coût de banc

Gains lus sur les 165 tours (bornes hautes sauf mention). « Temps » = part du temps total des 165 tours.

| # | Piste (mécanisme) | Gain mesuré sur les traces | Risque sur la justesse | Banc |
|---|---|---|---|---|
| P1 | **Garde de temps avant la réécriture** (B305) : s'il reste moins de N s, servir le brouillon nettoyé au lieu de lancer une réécriture qui finira coupée | N = 30 s : **14 des 43 échéances évitées**, 0 des 43 réécritures finies sautées ; N = 20 s : 12 et 0 ; N = 45 s : 18 et 3 (§8). Le tour sert un brouillon nettoyé au lieu de la réponse de secours | Faible et borné : ne change que des tours qui finissaient au secours. Le brouillon nettoyé retire ses phrases non adossées (à mesurer hors ligne sur ces 14 brouillons, 0 USD) | aucun nécessaire pour décider ; mini-éclaireur possible |
| P2 | **Réécriture des seuls chiffres sans réflexion** (`reasoning_effort: "none"` chez Scaleway, seulement sur l'appel que le code sait être une réécriture pour chiffres, sans outils) | 37 tours sur 165 (22 %) ; réécritures 9,5 % du temps et 12,8 % du coût ; médiane 25 s par réécriture. Attendu : quelques secondes (sonde du 26/10 : 0 jeton de réflexion en « none ») | **Moyen** : le raisonnement d'une réécriture est pour 35 % la forme des chiffres ; sans lui, des chiffres faux peuvent revenir. Le contrôle et le nettoyage restent derrière | éclaireur puis banc |
| P3 | **Moins d'appels de recherche** : lecture d'office des premiers résultats avec la recherche, et outils qui résolvent le nom de filière au lieu de rendre 0 | Appels de lecture seule : 74, 3,7 % du temps, 9,1 % du coût ; les fiches lues sont dans les 3 premiers résultats 39 fois sur 74 (§4). Relances après une recherche vide : 21 appels, 1,5 % et 2,7 % ; 30 outils en erreur, dont 22 `chercher_formations` (§10) | Faible ; mais lire d'office des fiches que le modèle n'aurait pas lues **ajoute** de l'entrée : le gain net de coût est à mesurer hors ligne (taille des fiches lues d'office et non citées) | hors ligne d'abord, puis éclaireur |
| P4 | **Plafond de sortie par appel, repli « none » chez Scaleway** (B295, B149) | 18 appels de 8 000 jetons ou plus, 1 300 s (10 % du temps), dont 12 rédactions ; 5 au-delà de 12 000 (403 s) | **Élevé, et déjà payé une fois** : L3 a échoué chez Mistral (couper jette un raisonnement payé ; 16 échéances contre 2). Chez Scaleway, « none » répond vraiment (B152), mais la v2q a montré qu'un appel « none » peut répondre sans chercher et servir son raisonnement (B173 ; le filet B174 est en prod depuis) | banc |
| P5 | **Profil enregistré par le code** (B120), en parallèle du filtre | 14 appels « profil seul », 2,7 % du temps, 18,5 s en médiane ; le reste du profil est mêlé aux recherches (non séparable dans les traces) | Moyen : B120 avait mesuré des profils inventés par mistral-small en extraction forcée | conception, puis banc |
| P6 | **Données qui retirent la délibération** : sections santé (réforme de 2027, concours de kiné, frais d'IFSI) rendues par l'outil ; résultats en tableau court par formation | Bornes, depuis la capture : savoir hors données 18 % des rédactions et 22 % des recherches en santé ; relecture des résultats 21 % des rédactions (environ 7 % du temps total) | Faible sur la justesse (des données sourcées remplacent la mémoire) ; coût de construction des données | banc, après le 13/11 sans doute |
| P7 | **Compteur de recherches dans la sortie de l'outil** | 16 raisonnements sur 235 évoquent le budget (§7) : gain petit, non chiffrable en secondes | Faible | avec P3 |

Écarté : « none » au premier appel du tour (v2q, B173, décisions de Matteo 13649 à 13651). Une note sur la décision
« GLM sans réflexion sur les étapes simples » : la seule étape que le code connaît d'avance comme simple est la
réécriture (P2) ; un appel de recherche ne peut pas l'être, puisque le code ne sait pas d'avance s'il va chercher ou
rédiger (lot 2, section 4). Le SDK Mistral, qui parle aussi à Scaleway, envoie `none` et `high` mais jette `low` et
`medium` sans erreur (B296) : la valeur se vérifie dans le corps de la requête, pas dans le code.

## 4. Plan en lots (ordonnés gain sur risque)

| Lot | Contenu | Dates visées | Dépense |
|---|---|---|---|
| **L1** | P1 (garde de temps avant la réécriture, N à trancher, 30 s recommandé) + critère d'échéance en jetons (section 5) + mesure hors ligne des 14 brouillons sauvés | 02-04/11 | 0 USD (mini-éclaireur facultatif, ~2 USD) |
| **L2** | P2 (réécriture des chiffres sans réflexion) | 04-07/11 | éclaireur ~3 USD (plafond 4), banc ~20 USD (plafond 24) |
| **L3** | P3 + P7 (moins d'appels de recherche) : mesure hors ligne d'abord, code ensuite | 05-10/11 | éclaireur ~3 USD (plafond 4) ; banc commun avec L2 si les deux passent l'éclaireur |
| **L4** | P4 (plafond par appel, repli « none »), seulement si L1 à L3 laissent une longue traîne mesurée | 10-13/11 | banc ~20 USD (plafond 24), sur décision |
| après | P5, P6 (données et profil par le code) | après le 13/11 | à chiffrer |

- Chaque lot : contrat écrit avant le code, test de falsification de chaque garantie, PR brouillon, CI verte, rien en
  prod sans go de Matteo.
- Bancs : contre la v2s (prod), joués en alternance le même jour (règle des bancs de la v2q), et rejeu ciblé alterné
  seulement si les délais font tomber un point dur (décision de Matteo en vigueur).
- **Aucun banc payant sans go de Matteo relayé par Jarvis** : le plan ci-dessus en chiffre les plafonds, il ne les
  engage pas.

## 5. Critères de recette proposés

| Critère | Mesure | Seuil proposé |
|---|---|---|
| Temps médian et p90 | **temps normalisé** : somme, par appel, de 3 s + jetons de sortie / 150, plus filtre et outils ; le temps réel apparié est rapporté à côté | médiane et p90 au plus ceux de la v2s, et le gain visé par le lot atteint |
| Coût par question | médiane au prix publié de Scaleway, appels coupés estimés à leur durée × débit médian (B171) | au plus celui de la v2s |
| D1a, erreurs de fait | lecture prudente, comme aux recettes | au plus la v2s |
| Échéances | **simulées** sur le temps normalisé à 120 s (indépendantes du débit du jour) ; échéances réelles rapportées, décisives seulement à débit normal (110 jetons/s ou plus, avenant de la v2q) | simulées au plus la v2s |

Pourquoi le temps normalisé : la durée d'un appel suit ses jetons de sortie (R² 0,65 à 0,95), mais le débit de
Scaleway varie du simple au double d'un jour à l'autre (119 à 228 jetons/s). Compter en jetons garde ce que le code
change et retire ce que Scaleway change. C'est aussi le critère d'échéance « qui ne mesure pas le hasard » demandé pour
la reprise du vérificateur (16-20/11).

## 6. Question à trancher : la branche

**Recommandation : une branche neuve depuis `main`** (`feat/vitesse-lot3`), pour quatre raisons :
- les lots se mesurent contre la v2s de la prod ; `feat/verificateur-chiffres` porte la voie (b), la v2sb et les
  correctifs B302 et B303, qui changent déjà le `src_v2_sha` (3a82c050f7fa au 29/10) ;
- la voie (b) est en pause : la mêler aux lots de vitesse rendrait chaque banc indéchiffrable ;
- B305 est le seul morceau de la branche du vérificateur utile ici ; il se reprend seul, avec ses 3 tests et son
  levier, depuis `d172595a` ;
- un merge des lots de vitesse dans `main` ne doit pas emporter de code en pause.

Coût de la recommandation : à la reprise du vérificateur, `feat/verificateur-chiffres` devra intégrer `main` (lots de
vitesse compris). Claudette 1 touche aussi `src/v2` pour Dauphine : chaque fichier de `src/v2` édité te sera annoncé
avant.

## 7. Limites

- 165 tours sur trois jours, un seul domaine de questions (le banc vertical : informatique, santé, maths). Les tours
  du 27/10 viennent de la v2p (même prompt v8, couverture plus petite).
- Les gains sont des bornes hautes lues sur les traces : un appel retiré change les appels qui suivent, ce que seul un
  banc mesure.
- Le temps normalisé suppose un débit et une constante par appel fixes : à valider sur un banc avant d'en faire un
  point dur.
- Les « recherches vides » sont celles qui ne rendent aucun identifiant ; un outil qui rend des comptes sans
  identifiants y serait compté à tort (non vérifié outil par outil).
