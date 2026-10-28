# B285 : secours sans perte (conception soumise à Jarvis avant le code, 28/10)

Plan de Jarvis du 28/10, point 1. Règle dure : **une phrase juste n'est jamais retirée parce qu'une réécriture a manqué
l'échéance**. Mesures et prototype hors du code servi, 0 USD, aucune base chargée :
- `docs/chiffres/mesures/prototype_b285.py`, `.md` et `.json` ;
- `docs/chiffres/mesures/falsification_auto_designation.py` (résultat dans `falsification_paires/auto_designation.json`).

## 1. Ce que le code fera d'un relevé, une fois la réécriture faite ou coupée

| Relevé | Aujourd'hui | Avec B285 | Pourquoi |
|---|---|---|---|
| Valeur hors proposition, la proposition ne désignant aucune formation (puce sous un intertitre, partie après un « ; ») ou désignant la sienne parmi d'autres | phrase retirée | **gardée** : le code écrit le nom court de sa formation, une fois par proposition | la paire est juste par construction : la valeur et le nom sortent du même identifiant |
| Valeur hors proposition, la proposition désignant une AUTRE formation et pas la sienne | retirée | retirée | paire suspecte : le texte parle d'une autre formation |
| Lieu concurrent | retirée | retirée | même raison |
| Jeton invalide (libellé inconnu, « Texte publié par la source ») | retirée | **gardée** : le jeton devient « (à lire sur sa fiche officielle) », jamais un nombre | aucune valeur n'est inventée |
| Chiffre libre | retirée | retirée | aucune paire prouvée (voir section 3) |

**Réécriture** : une valeur hors proposition ne déclenche plus de réécriture, puisque le code sait l'écrire juste. À
l'éclaireur, 4 tours sur 9 réécrits l'étaient pour cette seule raison. Chiffre libre, jeton invalide et lieu concurrent
la déclenchent toujours.

## 2. Forme visible (à valider : elle change ce que l'élève lit)

Rendu par le prototype, sur les brouillons enregistrés :
- V-INF-10.0 : « - BUT Informatique, IUT de Bordeaux à Gradignan (public) : 96 places pour environ 2 700 candidats ;
  une proposition a été faite à 24 % des candidats (I.U.T de Bordeaux - Site de Gradignan). » Aujourd'hui, toute la
  puce est retirée.
- V-INF-11.0 : la ligne d'Aix revient, « … le recrutement penche vers les dossiers à mention (IUT Aix-Marseille - Site
  d'Aix-En-Provence) ».
- V-INF-05.1 : « Frais publiés pour le cycle bac+3 : (à lire sur sa fiche officielle) ».

Nom court : 26 caractères en médiane, 42 au 90e centile (66 valeurs de l'éclaireur). Placement :
- en fin de proposition quand une seule formation est en jeu ;
- après la dernière valeur de chacune quand il y en a plusieurs ;
- **hors des parenthèses du modèle** : le prototype écrivait « (10 places, taux d'accès 34 % (Aix-Marseille …)) ». Le
  code placera le nom après la parenthèse fermante.

## 3. Ce qui est écarté, mesuré

**Auto-désignation d'un chiffre libre**, c'est-à-dire le réécrire comme la valeur de la formation que sa proposition
désigne s'il en égale une. Test de falsification sur 19 966 paires fausses fabriquées (marqueur remplacé par celui d'une
autre formation de la même réponse) : **7,4 % acceptées** à tort, 5,4 % même en exigeant la même notion. Proportion
non nulle : écartée. Un chiffre libre reste retiré.

## 4. Effet mesuré (prototype, 17 tours de l'éclaireur qui ont un brouillon)

| | Phrases retirées |
|---|---|
| Code actuel (correctif d'année compris) | 18 |
| Avec B285 | **3** |

- Valeurs sauvées : 20 ; valeurs suspectes encore retirées : 0 ; jetons invalides écrits « à lire sur sa fiche » : 3.
- Les 3 qui restent sont des chiffres libres : « un diplômé sur deux » (vrai oubli), « pas neuf sur dix » (fraction de
  l'élève, B283), « 8 vœux » (lecture fautive, B282). B282 et B283 en sauveraient 2.

## 5. Preuve à livrer avec le code

- Levier `nom_secours_autre_formation` : le code écrit le nom d'une autre formation de la conversation. Le test qui
  exige le nom de la formation de la valeur doit rougir.
- Témoin : la valeur d'Aix dans une phrase qui désigne Saint-Charles reste retirée, avec et sans échéance.
- Témoin du secours : un tour coupé pendant la réécriture ne retire aucune phrase dont la valeur est prouvée par son
  identifiant (pipeline avec doublures).
- Rejeu des 24 tours : 0 phrase juste retirée hors chiffres libres, et paires toujours à 0 fausse.

## 6. Les deux autres points du plan

- **B286, ligne du v9 à valider** (elle limite les noms ajoutés par le code ; avec B285, un oubli ne coûte plus de
  phrase) : « - Dans une liste, sous un intertitre ou après un point-virgule, chaque partie qui porte un chiffre reprend
  l'identifiant de sa formation ; sinon le code écrit le nom de la formation à côté du chiffre. »
- **B284, « Accès des terminales »** : le libellé vient du référentiel `data/reference/champs_etape_c.csv` (colonne
  `libelle`), copié dans la table `champ` de la base et affiché par `outils.py`. Le corriger à la source, c'est changer
  le référentiel et reconstruire la base : c'est la zone de Claudette 1, à arbitrer.
  - Libellé proposé, qui dit ce qu'il mesure : « Part des terminales générales parmi les candidats pouvant recevoir une
    proposition » (et techno, pro).
  - Le jeton se résout sur le libellé affiché : le modèle recopiera le nouveau, rien à changer de mon côté.

## 7. Codé (28/10, 59eb6a45), et ce qui a changé par rapport à la conception

- Repère d'un jeton invalide : « (chiffre à vérifier sur sa fiche officielle) » (texte de Jarvis), au lieu de « (à lire
  sur sa fiche officielle) ». Un identifiant jamais rendu reste retiré : désigner une formation que l'outil n'a pas
  rendue n'est pas une valeur manquante.
- Contrôle d'année étendu : une année écrite qui contredit celle de la valeur rend la paire suspecte, que la formation
  soit désignée ou non (avant, le cas non désigné sautait ce contrôle).
- Un jeton invalide n'est pas nommé : le repère suffit, il n'y a pas de paire à prouver.
- Jeton de citation (réserve de Jarvis, forme validée le 28/10) : `[[id#Texte publié par la source]]`, rendu par le texte
  du bloc `[fiche id]` recopié à l'octet, « (selon l'Onisep, EPITA Paris, 2024) » ; coupe au-delà de 300 caractères
  marquée « […] ». Levier `citation_autre_fiche` rouge.
- Preuve livrée : levier `nom_secours_autre_formation` (5 tests rouges) ; témoin Saint-Charles retiré avec et sans
  échéance (dépassement httpx réel dans le pipeline à doublures) ; secours sans aucune phrase retirée ; rejeu des 24
  tours (`mesures/rejeu_b285.py`) : 16 phrases retirées avant, 3 après (chiffres libres), 17 paires contrôlées par un
  calcul indépendant, 0 fausse.
