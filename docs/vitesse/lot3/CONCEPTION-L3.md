# Lot L3 du chantier vitesse : donner à Claire ce dont elle a besoin (conception, réécrite le 30/10)

Ordre 2026-10-30-0840, Claudette 2. **Réécrite à partir des besoins** (demande de Matteo 13851 : « les informations qu'on
peut donner en plus à Claire pour qu'elle ait moins à réfléchir », « des outils qui lui fournissent la réponse le plus
rapidement possible ») : `BESOINS-L3.md`. La version précédente (marches O1 à O5, tirée de l'audit des outils) est
remplacée. Décisions de Jarvis en vigueur : `outils.py` après la fusion de v2t (Dauphine, Claudette 1) ; corpus seulement
avec son accord ; la donnée d'alternance des masters est dans la zone de la base C. Décision de Jarvis 13854 : L3 est le
cœur du chantier ; les éclaireurs de L2 et de L3 et UN banc commun viennent à la fin (environ 35 USD, vers le 12/11).

## 1. Le principe

Un outil qui sert bien Claire **décide ce que le modèle n'a pas à décider** (thème, rayon, nom exact, profil) et **rend
d'emblée l'information que le besoin demande** (le bloc d'une formation nommée, les règles de santé, le coût quand on
parle de coût). Ce n'est pas une affaire de nombre d'appels : la mesure montre que retirer des appels de lecture gagne
peu et coûte plus qu'il ne rapporte (`BESOINS-L3.md`, section 3). Ce qui se gagne, c'est la délibération.

## 2. Les marches, dans l'ordre

| Marche | Ce qui change | Besoins (tours) | Gain mesuré ou borné | Quand |
|---|---|---|---|---|
| **M1. Santé d'office** | Avant le 1er appel, si les messages touchent une voie de santé, le code rend les sections de la réforme et de l'admission en IFMK, déjà en base, citables comme une lecture d'office | D (santé) | 46 s de raisonnement sur 502 s des tours de santé de la capture ; 10 tirages sur 14 au 1er appel ; solde de coût −0,10 à +0,14 USD ; déclencheur : 28 tours, tous de santé, 0 faux positif | **maintenant** : pipeline seul, ni `outils.py`, ni prompt, ni corpus |
| **M2. Paramètres décidés par l'outil** | `theme` retiré de `chercher_connaissance` ; rayon choisi par `chercher_formations` (élargi jusqu'à assez de résultats, distance rendue par ligne) ; noms résolus (filière par mots ou racine, note PASS/LAS sur `filieres`, sigles de licence pour `suites`, commune homonyme tranchée quand une seule a des formations) | C, D, B | bornes : thème 567 s, rayon 453 s, nom 283 s ; mesuré : 26 relances, 48 s, 0,62 USD ; 5 erreurs de `suites` | après v2t |
| **M3. Le bloc du besoin pour la formation résolue** | `trouver_formation` résout une formation nommée (une ligne quand la correspondance est unique) et rend pour elle le bloc : taux d'accès sur 3 ans, places, candidats, admis par type de bac avec la ligne du bac de l'élève, insertion, coût | A, B, H, I (59 tours) | borne « lire ou non » 567 s ; 14 lectures strictement évitables, 56 s ; neutre en coût : bloc réel de 1 714 caractères, 0,31 USD de surcoût contre 0,34 USD de lectures évitées (`besoins_cible.txt` §2, §5 bis, §6). Sur les 10 lignes habituelles, le solde serait négatif | après v2t |
| **M4. Coût et salaire quand la question les demande** | Les lignes de `chercher_formations` portent le coût quand la question parle de coût (la détection existe déjà, `DETAIL_DEMANDE`) ; celles de `chercher_masters` le salaire médian quand elle parle de salaire | E, F, I | E : 7 appels sans apport (93 s), 1 appel utile en médiane ; F : 43 salaires servis venus d'une lecture de fiche | après v2t |
| **M5. Ménage de la liste** | Retrait de `trouver_commune`, `comparer`, `lister_valeurs` ; types de formation définis une fois | tous (coût) | 0,73 + 0,23 USD | après v2t |
| **L3b. Profil par le code** | `mettre_a_jour_profil` sort de la liste ; le profil est extrait à côté du filtre | G, A | 340 s mesurés, borne 567 s, 1,33 USD ; risque mesuré à B120 | conception séparée |

Données, dans la zone de la base C ou du corpus (conception seulement d'ici la fusion de v2t et l'accord de Jarvis) :
- **B306** alternance des masters : « Existe en alternance : non », champ propre à Parcoursup, rendu « sans objet » hors
  Parcoursup ;
- **B307** frais d'IFSI : section tirée d'une source officielle, relue (ADR-026) ; corpus changé, réindexation sur
  accord.

Retiré du plan par la mesure : lecture d'office des premiers résultats, bloc sur les k premiers résultats de toute
recherche (soldes négatifs) ; fusion de `chercher_masters` (aucun besoin mesuré ne la demande).

## 3. M1 en détail (la seule marche qui peut partir maintenant)

- **Où** : `src/v2/pipeline.py`, dans `_cerveau`, avant la boucle : si le déclencheur prend, appel de
  `chercher_connaissance` par le code avec une question fixe (« réforme des études de santé, accès en 2e année,
  admission en institut de masso-kinésithérapie »), sections ajoutées à `etat.sections` (citables) et rendues dans un
  message joint, comme `MESSAGE_LECTURE_OFFICE`. Trace : `sante_d_office` (identifiants des sections).
- **Déclencheur** : l'expression mesurée dans `declencheur_sante.py` (045dd42b), sur la question et les messages
  précédents de l'élève. Les questions d'IFSI restent hors du déclencheur (B310, à mesurer à part).
- **Réglage par version** : comme L2 (`None` jusqu'à la v2s), allumé dans la v2u.
- **Tests et leviers** : déclencheur sur des messages de chaque domaine (santé oui, informatique et maths non) ;
  sections jointes et citables ; aucune section jointe hors santé ; levier `sante_d_office_absente` qui rend
  l'ancien comportement.
- **Ce qui n'est pas établi** : que le modèle cesse de reconstruire la réforme de mémoire quand les sections sont là.
  C'est le critère de l'éclaireur de L3 (jetons de raisonnement du 1er appel sur les tours de santé touchés).
- **À annoncer à Jarvis avant d'éditer** : `src/v2/pipeline.py` (déjà dans ma zone pour L2).

## 4. Mesures hors ligne avant chaque marche de `outils.py` (0 USD)

- M2, thème : FAIT en lexical (`rejeu_theme.txt`, 15131987) : sections rendues identiques avec et sans thème dans les
  149 appels ; les listes complètes diffèrent dans 57, toujours au-delà du 26e rang. Le mode mixte de la prod n'est pas
  rejoué : il demande les embeddings des 149 questions (payant, de l'ordre de 0,001 USD, sur go).
- M2, noms : rejeu des arguments des 30 erreurs et 25 recherches vides contre l'outil corrigé (tour de Jarvis : lit la
  base) ; aucune résolution sur une correspondance qui n'est pas unique.
- M2, rayon : sur les recherches à `pres_de` des traces, nombre de résultats au rayon choisi par le modèle contre au rayon
  choisi par l'outil.
- M3 : FAIT, taille du bloc relevée sur 418 fiches lues des traces (1 714 caractères par fiche en médiane, p90 5 791 ;
  `besoins_cible.txt` §6, d4f1295d).

## 5. Éclaireur de L3 (avec celui de L2, vers le 12/11, sur go)

12 conversations tirées par script parmi les types A, C, D et E ; A = la version de prod du moment, B = v2u avec L3 ;
échéance longue. Critères : jetons de raisonnement des appels de recherche de B au plus 80 % de ceux de A ; sur les tours
de santé touchés, jetons du 1er appel de B sous ceux de A ; appels sans apport de B au plus ceux de A ; erreurs d'outils et
relances de B au plus A ; coût médian par tour de B au plus A ; lecture de 3 réponses choisies avant. Environ 3,5 USD,
plafond 5. Puis le banc commun de la v2u (B305 + L2 + L3), critères de `CONCEPTION-L2.md`, section 6.
