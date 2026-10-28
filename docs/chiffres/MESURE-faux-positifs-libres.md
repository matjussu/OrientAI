# Faux positifs du contrôle « aucun chiffre libre » (v9) sur les réponses d'octobre

28/10/2026, Claudette 2, ordre 2026-10-28-0840. Risque soulevé par Matteo (13723) : le contrôle supprimerait une phrase
juste dont le chiffre ne vient pas d'une fiche (compte, répartition). Hors ligne, 0 USD.

Rejouer :
- `.venv/bin/python docs/chiffres/mesures/faux_positifs_libres.py` ;
- `.venv/bin/python docs/chiffres/mesures/coincidences_libres.py` ;
- `python docs/chiffres/mesures/classer_suspects.py`.

Sorties dans `docs/chiffres/mesures/faux_positifs_libres/`.

## Ce qui a été mesuré

Le contrôle de la v9 (`chiffres.libres`) a été passé sur les phrases servies d'octobre :
- versions v2l, v2n, v2o, v2p et v2r ; la v2q, jamais servie, est exclue ;
- 701 tours uniques, 8 461 phrases ;
- texte lu : le dernier brouillon, en ne gardant que les lignes présentes dans la réponse servie.

Ces réponses ont déjà passé le vérificateur d'aujourd'hui : il n'y reste aucun chiffre non adossé. Le contrôle de la v9
y relève donc seulement les chiffres écrits à la main et portés par une valeur de formation. Pour chacun, la question
est : un jeton pourrait-il l'écrire ?

## Résultat

| Classe | Chiffres | Phrases | Désignable par un jeton |
|---|---|---|---|
| Chiffre de fiche, paire lisible (marqueur porteur dans la phrase) | 2 401 | 1 025 (+124 mixtes) | oui, attendu |
| Chiffre de fiche, formation désignée plus tôt dans la réponse ou un tour précédent, ou nommée en clair | 2 435 | 1 122 | oui (relu : 60 tirés au sort, et les 101 suspects sans désignation ni lieu dans la réponse) |
| Montant du barème national (droits d'inscription, CVEC) dit en général | 242 avant correction | 119 avant correction | **non : faux positif, corrigé** (voir plus bas) |
| Fourchette sur des formations lues (« de 2 370 à 2 900 € » sur 16 à 17 universités) | 4 | 2 | oui (`plage`), mais lourd |
| Fourchette sur un ensemble trouvé, non lu en entier (« de 3 à 40 places » sur 245 BTS, « de 4 % à 16 % » sur 22) | 2 | 2 | non avant B241 (valeur d'ensemble chez Claudette 1) ; « 245 » : généralisation non vérifiée, la relever est juste |
| Définition (« la moitié des diplômés gagne plus » : le « 1 sur 2 » tombe sur un taux de 50 %) | 1 | 1 | non : faux positif résiduel |
| Compte ou répartition rendu par un outil | 0 | 0 | aucun outil n'en rend aujourd'hui hors fiche (les seuls % hors fiche sont les chiffres nationaux SIES, déjà libres) ; un compte sans unité (« j'en ai trouvé 22 », « 124 MPSI ») n'est pas lu par le contrôle |
| Nombre légitime (année, durée, rang, ECTS, note) | 0 | 0 | jamais lu par le contrôle (EDL, section 6) |
| Calcul du modèle tombant sur une valeur (« 1 sur 2 avec bien ou mieux » = 39 + 11) | rares, vus à la relecture | | interdit (v8, « tu ne calcules pas ») ; désignable par la valeur calculée « bien ou mieux » |

Total après correction : 2 401 + 2 435 + 4 + 2 + 1 = 4 843 chiffres relevés, dans 2 276 phrases sur 8 461.

Après correction, **phrases justes relevées à tort : 3 à 5 sur 8 461 phrases servies (0,04 à 0,06 %)**.
- Le noyau est d'au plus 3 phrases : la définition et les 2 fourchettes sur un ensemble non lu (l'une, « 245 BTS », est
  plutôt une généralisation qu'il est juste d'arrêter).
- Les 2 fourchettes MIAGE ne s'ajoutent qu'en comptant comme faux positif ce que le jeton `plage` sait écrire, mais
  lourdement.
- Avant la correction, s'y ajoutaient 119 phrases (1,4 %).

## La correction

Le seul faux positif massif était le barème national : « 178 € de droits + 105 € de CVEC » dit en général. Ces montants
sont portés dans la base par chaque fiche publique, mais ils viennent de deux sources nationales. Relevé sur les traces
d'octobre :
- `tableau_droits_2026_2027` : 823 fois ;
- `service_public_f36520` : 87 fois pour les droits, 801 pour la CVEC.

`chiffres._de_formation` ne compte plus une valeur de ces sources comme un chiffre « de formation » : le montant reste
libre, comme un chiffre national. Le test `test_bareme_national_des_droits_et_cvec_reste_libre` le garde, et un frais de
scolarité d'école reste relevé. Le v9 le dit (ligne « Un chiffre national... »), et dit aussi qu'un compte de recherche
s'écrit comme l'outil le donne et qu'un calcul se remplace par la valeur calculée par Clairière.

## Ce qui reste à l'éclaireur

Le contrôle s'applique au brouillon de la v9, que le modèle écrit avec des jetons : ce qui précède mesure le contrôle,
pas le comportement du modèle. À l'éclaireur, mesure à part pour Matteo :
- les phrases justes réécrites ou retirées à tort, relues une à une ;
- le compte des réécritures dues à la règle de même identifiant (B258).

Les deux fourchettes sur un ensemble attendent la valeur d'ensemble de B241 (format à venir de Claudette 1, par
Jarvis).
