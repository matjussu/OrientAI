# Diagnostic des échéances de la v2m (ordre 2026-10-14-1600)

Lecture seule des traces, aucun appel payant, rien changé au code ni à la consigne. Script rejouable :
`docs/v2/mesures/diagnostic_echeances_v2m.py` (sortie `diagnostic_echeances_v2m.json`, clés `runs.<run>` et
`runs.<run>.complements` ; détail par tour dans `par_tour`). Tous les chiffres de cette note en sortent.

Runs lus (vertical, 79 tours chacun) :

| Run | Fichier | Moment |
|---|---|---|
| v2l | `results/multiversion/2026-10-14_recette_v2m2/v2l__vertical.jsonl` (copie à l'octet) | 13/10 soir |
| v2m banc 1 | `results/multiversion/2026-10-14_recette_v2m/v2m__vertical.jsonl` (brut) | 14/10 matin |
| v2m2 | `results/multiversion/2026-10-14_recette_v2m2/v2m__vertical.jsonl` | 14/10 après-midi |

**Limite de mesure, à lire d'abord** : le modèle est appelé sans streaming (`client.chat.complete`, `src/v2/pipeline.py`
vers la ligne 401), avec un délai égal au temps qui reste avant l'échéance de 120 s. Un appel coupé ne laisse donc
aucune trace de ce qu'il faisait : on ne sait pas s'il raisonnait encore ou s'il était bloqué chez le fournisseur.

## 1. Ce qui est mesuré

| | v2l | v2m banc 1 | v2m2 |
|---|---|---|---|
| Tours à l'échéance | 2 | 6 | 6 |
| dont réponse vide / fiches brutes / brouillon | 0 / 0 / 2 | 1 / 3 / 2 | 2 / 4 / 0 |
| Latence médiane, p90 (s) | 33,8 / 88,4 | 23,5 / 105,0 | 33,4 / 108,3 |
| Tours au-dessus de 90 s | 7 | 8 | 13 |
| Plafond de 6 recherches atteint | 9 | 2 | 5 |
| Tours réécrits après le vérificateur | 24 | 11 | 13 |
| Appels à calculer (tours, refusés) | 0 | 18 (8, 4 refusés) | 9 (6, 2 refusés) |
| Débit du fournisseur : s par 1000 tokens de sortie, médiane / p90 | 4,38 / 6,54 | 3,62 / 5,31 | 4,30 / 8,87 |
| Appels lents (plus de 8 s par 1000 tokens) | 11 | 4 | 32 |
| Appels de recherche de plus de 30 s | 3 | 4 | 12 |
| Raisonnement d'un appel de recherche, p90 / p99 (caractères) | 10 113 / 26 543 | 12 805 / 59 815 | 17 653 / 74 371 |
| Fiches lues (lire_fiche) | 243 | 144 | 141 |

Les tours qui tombent à l'échéance changent d'un run à l'autre. Seuls V-INF-04.1 et V-INF-05.0 tombent dans les deux
runs v2m ; les 8 autres finissent dans l'autre run. Sur 79 tours, 6 contre 2 est un écart de queue de distribution, mesuré
sur un seul passage par version.

## 2. Les 12 échéances v2m, rangées par mécanisme

« Au débit du matin » : durée des appels terminés recalculée à 3,62 s par 1000 tokens de sortie (médiane du banc 1).

| Mécanisme | Tours | Mesure |
|---|---|---|
| **A. Un seul appel coupé après 113 à 120 s, juste après quelques secondes de recherche** | banc 1 : V-INF-04.1, V-INF-15.0, V-MAT-06.0 ; v2m2 : V-INF-05.0 | Appels terminés : 4 à 8 s, puis un appel coupé à 113,8, 115,6, 119,1 et 120,0 s. L'appel terminé le plus long des trois runs dure 99,6 s (v2l). Bloqué ou raisonnement géant : **non mesurable** (voir la limite). 0 cas en v2l. |
| **B. Raisonnement géant dans l'appel qui demande calculer** | banc 1 : V-INF-05.0 ; v2m2 : V-INF-04.1, V-INF-05.1 | Appel de recherche de 84,8 s (94 056 caractères), 87,5 s (92 725) et 64,1 s (74 371). Ce sont les trois plus gros raisonnements de recherche des trois runs, plus gros que toute écriture (médiane 8 562, réécriture 35 222). Débit normal (gain au débit du matin : 0 à 0,5 s), c'est le **volume** de raisonnement. Les trois tours portent sur un coût (« l'INSA ça coûte combien », « EPITA, Efrei ou la fac », « niveau prix sur 5 ans »). |
| **C. Fournisseur lent** | v2m2 : V-SAN-11.1 (et en partie V-INF-14.0, V-SAN-05.1) ; banc 1 : en partie V-INF-19.1, V-SAN-20.1 | V-SAN-11.1 : 103,4 s d'appels terminés, 27,5 s au débit du matin (76 s perdues ; un appel de 79,8 s pour 5 480 tokens, soit 14,6 s par 1000). Ailleurs : 9 à 19 s perdues. |
| **D. Réécriture coupée** | banc 1 : V-INF-19.1, V-SAN-20.1 | Réécriture de 44,5 et 53,6 s, puis un second appel coupé. C'est aussi la forme des 2 échéances v2l. |
| **E. Plafond de recherches** | v2m2 : V-INF-14.0 | 9 outils, dont un `suites` en filtre invalide et un refus de plafond, deux recherches de 38 et 52 s. |

## 3. Hypothèses classées, chacune avec sa mesure

1. **calculer coûte un gros raisonnement avant l'appel (mécanisme B), mesuré et reproductible.**
   - Tours avec calculer : latence médiane 107 s en v2m2 (n = 6) et 71,5 s au banc 1 (n = 8), contre 28,3 et 20,5 s sans.
   - Plus gros raisonnement d'un appel de recherche : médiane 29 188 caractères avec calculer en v2m2 (19 301 au banc
     1), 3 731 sans.
   - Lecture : le modèle semble rédiger la réponse dans son raisonnement avant de demander le calcul, puis doit écrire
     de nouveau après. C'est une interprétation des volumes, non lue dans le texte du raisonnement (non conservé).
   - Les calculs refusés (« chiffre non rendu dans cette conversation ») ajoutent un aller-retour : 4 au banc 1, 2 en
     v2m2, dont V-INF-05.1.
2. **Le fournisseur était plus lent l'après-midi (mécanisme C), mesuré.** Médiane 3,62 contre 4,30 s par 1000 tokens,
   p90 5,31 contre 8,87, et 32 appels lents contre 4. C'est cohérent avec la latence médiane de 33,4 s contre 23,5 s
   (même code à quelques textes près), et la v2m2 n'écrit pas plus que la v2l (sortie médiane par tour 6 778 tokens,
   contre 8 283) ; le partage exact entre débit et volume n'est pas mesuré tour par tour.
   Une seule échéance lui est due entièrement (V-SAN-11.1).
3. **Appels coupés opaques (mécanisme A), 4 sur 12, cause non mesurable aujourd'hui.** Il faudrait le streaming (ou au
   moins l'heure du premier token) pour départager « bloqué » et « raisonne encore ». Absent en v2l sur ce run :
   lien avec la v2m non établi.
4. **Plafond de 6 recherches : pas un moteur, mesuré.** 1 échéance v2m sur 12 l'atteint (V-INF-14.0) ; la v2m
   l'atteint moins souvent que la v2l (5 et 2 contre 9).
5. **Consigne « lis-les toutes » : écartée, mesurée.** La phrase est la même en v7.1 et en v8.1, et la v2m lit moins
   de fiches que la v2l (141 et 144 contre 243).
6. **Échéance de 120 s : elle révèle le problème, elle ne le cause pas.** Les mécanismes A et B produisent des appels de
   64 à plus de 113 s ; aucun allongement raisonnable n'en garantit la fin.

## 4. Leviers chiffrés (à mesurer avant de coder, aucun n'est codé)

| Levier | Ce qu'il viserait | Gain chiffré sur ces runs | Coût, risque |
|---|---|---|---|
| **L1. Le calcul fait par le code, sans appel au modèle** (coût sur N années rendu dans la fiche ou par `lire_fiche`, pour le diplôme et sa durée) | B | Les 3 échéances B sur 12, et la latence des tours de coût (médiane 107 s en v2m2) ramenée vers celle des tours sans calculer (28 s), si le raisonnement retombe à son niveau sans calculer (estimation, à mesurer) | Code et contrat ; une hypothèse de calcul par diplôme à écrire |
| **L2. Consigne : demander calculer dès les chiffres lus, avant de rédiger** | B | Même cible que L1, effet non garanti (un ordre dans une consigne n'est pas un comportement ancré) | Une ligne de consigne, donc un banc |
| **L3. Lire les chiffres avant calculer** (le refus « non rendu » renvoyé plus tôt, ou `calculer` qui accepte un id lu par une recherche) | B en partie | 2 à 4 allers-retours par run | Faible |
| **L4. Mesurer les appels coupés** : streaming, ou heure du premier token et tokens reçus avant la coupure | A | Aucun gain direct ; départage les 4 cas sur 12 dont la cause est inconnue | Changement du client, à tester hors prod |
| **L5. Délai par appel plus court que l'échéance, avec un essai de plus** (par exemple 60 s) | A si c'est un blocage | Jusqu'à 4 sur 12 si ce sont des blocages ; perte si c'est un raisonnement long (L4 d'abord) | Faible à coder, dangereux sans L4 |
| **L6. Échéance portée à 150 s** | D, une partie de C | Non chiffrable (appel coupé opaque) ; aucun cas A ou B ne finirait de façon sûre | 30 s de plus devant l'élève |
| **L7. Plafond, consigne de lecture** | aucun | Rien de mesuré | À ne pas toucher pour ce problème |

Ordre proposé : **L4 (mesurer) et L1 ou L2 (calculer)** d'abord. Pour les échéances, un banc éclaireur limité aux tours
de coût et aux 12 tours de ce tableau, rejoués deux fois, coûterait peu. Il dirait si l'effet tient avant le grand banc.
Le fournisseur (C) ne se corrige pas de notre côté ; il se lit en publiant le débit à côté de chaque banc.
