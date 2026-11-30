# B763 : retrouver une formation par son nom de programme Parcoursup (temps 1, 30/11/2026)

Ordre 2026-11-30-0816, Claudette 2. Temps 1 : jeu, règles chiffrées, recommandation. Aucun code de Claire changé.
Branche `feat/b763-recherche-nom-parcoursup`, partie de `origin/feat/b733-programmes-homonymes` (58f71dac). Base neuve
9956b97769a3 (lecture seule). Aucun appel payant.
Lignes brutes par règle, journal de la série tracée et plugin : `~/projets/clairiere/ref/b763-mesure-2026-11-30/`.

## Le problème, mesuré

B733 a posé `etablissement_parcoursup` et `intitule_parcoursup` en base ; la recherche ne les lit pas. Sur le jeu
ci-dessous, aujourd'hui (R0) : 113 requêtes « école + programme » sur 378 retrouvent leur fiche dans les 5 premières
lignes, 23 « programme seul » sur 345 dans les 10 premières ; « emlyon Global BBA », « Global BBA » et
« EDC International track » ne rendent pas leur fiche (trois échecs de l'ordre, reproduits).

Le nom du programme vit souvent dans le nom d'établissement Parcoursup, pas dans l'intitulé : « emlyon business
school - Global BBA - Campus de Lyon », « EDC Paris Business School - Programme Grande Ecole - International track ».
Lire le seul `intitule_parcoursup` (R1i) ne retrouve aucune des trois requêtes de l'ordre.

## Les jeux (écrits avant toute règle, commit d0003255)

- **Programmes** (`mesures/jeu.py`, `jeu_programmes.json`) : les 194 groupes que B733 sépare (vérifié par le script :
  217 groupes « rien ne les distingue » hors masters dans la base servie, 194 portent au moins deux noms Parcoursup dans
  la neuve), 554 fiches. Chaque segment du nom Parcoursup qui porte un mot invisible à la recherche d'aujourd'hui donne
  deux requêtes : A, le segment seul ; B, le nom de l'école (premier segment de l'établissement Parcoursup) puis le
  segment. 822 requêtes (B : 378 « programme », 58 « banal » ; A : 345 et 38 ; plus les 3 de l'ordre). Classe
  « banal » : phrase présente dans le nom de plus de 30 fiches (« Campus de Paris », « Entièrement en distanciel »).
  Réussite : une cible dans les 5 premières lignes (B, fixes), les 10 premières (A). Tous types : licence 144 requêtes
  B, ingénieur 117, école de commerce et autres 63, BTS 15, DNA 12, art 8, DN MADE 5, IEP 5...
- **Témoin** (`mesures/jeu_temoin.py`, `jeu_temoin.json`) : 179 recherches distinctes, `trouver_formation` et
  `chercher_formations` avec `intitule_contient`. 68 des bancs de novembre (`results/multiversion/2026-11-*`), 111
  enregistrées pendant les tests (plugin qui enveloppe les deux méthodes, appels sous levier écartés). **Partiel** :
  série coupée à 55 % sur demande de Jarvis (verrou) ; 9 fichiers relevés (test_v2, b26_b30, menage, relecture_prod,
  pass_las, prepas, etape4, fiches_non_trouvees, lotC) ; non relevés : B72, ecoles_moteur, api recherche, v2t et 9
  autres. Ils passeront au temps 2 comme tests ciblés.
- Un témoin « bouge » quand ses 5 premières lignes changent (ordre compris).

Règles lancées puis arrêtées faute d'utilité une fois les variantes L3 mesurées (bancs incomplets, non rapportées) :
R1L-f20, R1L-f200, R1-f50, R1L+filtre.

## Les règles (appliquées en mémoire sur l'index, `mesures/mesurer.py` ; bilan `mesures/bilan.py`)

Mots neufs d'une fiche = mots (`normaliser`) de son nom Parcoursup absents de ses mots de recherche d'aujourd'hui
(intitulé, établissement, filière, spécialité, type, communes). Ils vont dans `mots_trouver` (lu par
`trouver_formation` seul, comme les métiers liés des écoles depuis le 18/11), sauf mention « +filtre ».

| Règle | Fiches touchées | B programme (top 5) | A programme (top 10) | 3 de l'ordre (rangs) | Témoin, top 5 bouge |
|---|---|---|---|---|---|
| R0 aujourd'hui | 0 | 113/378 | 23/345 | -, -, - | 0/179 |
| R1 tous les mots neufs | 24 106 | 372/378 | 289/345 | 1, 8, 1 | 8/179, dont 1 faux voisin |
| R1i intitulé Parcoursup seul | 777 | 275/378 | 196/345 | -, -, - | 1/179 |
| R1L sans parenthèse de lieu, sans nombres | 3 737 | 372/378 | 282/345 | 1, 8, 1 | 8/179, dont « CS SNO » |
| **R1L3** sans lieu, sans nombres, 3 lettres et plus | 3 662 | **371/378** | **278/345** | **1, 8, 1** | **7/179, aucun faux voisin** |
| R1L3-f200 idem, mot neuf sur 200 fiches au plus | 3 331 | 369/378 | 271/345 | 1, 8, 1 | 7/179 |
| R1L3-f50 idem, 50 fiches au plus | 2 354 | 327/378 | 220/345 | 1, 8, 1 | 6/179 |
| R1L-f50+filtre, aussi dans `intitule_contient` | 2 417 | 329/378 | 223/345 ; filtre 134/345 (R0 : 6) | 1, 8, 1 | 9/179 |
| R1L3+filtre | 3 662 | non fini (voir plus bas) | | | tests seuls : 1 de plus que R1L3, le compte testé |

(Ordre des rangs : « EDC International track », « Global BBA » (seuil 10), « emlyon Global BBA ».)

Ce que chaque variante apprend :
- **Lieu et nombres** (L) : la parenthèse finale de l'établissement (« (Lyon 7e Arrondissement - 69) ») et les nombres
  font 20 369 des 24 106 fiches touchées par R1 (R1 contre R1L), pour aucun point de rappel (372 et 372).
- **Trois lettres** (3) : seul faux voisin du témoin sous R1, « CS SNO » (test M4 des CS) rendait trois fiches de
  « cs2i Bourgogne », `normaliser` coupant « cs2i » en « cs 2 i ». Avant : aucune ligne. Ajouté APRÈS le témoin, déclaré.
- **Fréquence** (f50) : coûte 44 requêtes B, et ce qu'elle coupe est surtout le nom de l'école quand la base
  l'écrit autrement (efrei, isen, insa, junia, isep, unilasalle, audencia : mots neufs de plus de 50 fiches). Le mot
  fréquent est ici le mot utile ; à écarter.
- **Filtre** `intitule_contient` (+filtre) : A programme passe de 6 à 134 trouvées dans la liste, mais **change le sens
  du filtre** (« chaque mot commence un mot de l'intitulé ») et **rougit un test de compte** :
  `test_couverture_menage.py::test_c1_comptes_justes`, « licence professionnelle » 6 -> 7 (psup:49587, BPJEPS
  Équitation de l'IFCE dont le nom Parcoursup ajoute « Licence professionnelle Management des entreprises équestres » :
  juste, mais c'est un changement de règle). Coût en temps, mesure grossière : sous R1L3+filtre, les 200 premières requêtes du jeu (forme A,
  filtre compris) n'étaient pas finies après 27 min, contre moins de 8 min sous R0 (charge machine comparable, 3 à 4
  processus) ; la mesure a été arrêtée à 10h05 pour tenir l'heure. Il passe par le chemin B72, qui redemande à la base
  chaque intitulé entier des fiches enrichies.

Le témoin sous R1L3, les 7 recherches qui bougent (5 premières lignes) :
- gains, 5 : « Bachelor ESSEC », « bachelor ESSEC », « ESSEC Bachelor » (le Bachelor ACT de l'ESSEC, psup:39059, que
  la base nomme « Ecole Supérieure des Sciences Economiques et Commerciales de Cergy », remplace un BUT de Mantes) ;
  « Global BBA ESSEC Cergy » (trois Global BBA de l'ESSEC, Singapour et Rabat, remplacent trois diplômes `univ:` de
  l'ESSEC hors BBA ; les deux de Cergy restent 1 et 2) ; « EFREI Bordeaux bachelor cybersécurité » (le Bachelor
  Cybersécurité d'EFREI Paris remplace un BUT Carrières sociales de Bordeaux en 5e) ;
- neutres, 2 : « ESSEC BBA bachelor » (des Global BBA de NEOMA et SKEMA remplacent l'International BBA d'EDHEC, après
  les deux fiches ESSEC inchangées) ; « Mathématiques parcours DEFI » à Rennes (INSA - Sciences Po Rennes remplace un
  master MEEF en 5e, après les trois fiches DEFI inchangées).
- ce qui sort des 5 premières lignes : deux BUT, un master MEEF, l'International BBA d'EDHEC, trois diplômes `univ:`
  de l'ESSEC hors BBA ; aucune des fiches que la requête nomme.

Ce qui reste raté sous R1L3 en forme B, 7 sur 378 : 6 licences, 5 de Sorbonne Nouvelle et « Université Paris Lettres - Communication » (requêtes longues,
« Université Sorbonne Nouvelle Paris 3 Licence 1 LLCER Anglais renforcé (non débutants) », cible au rang 6 à 9 ou
absente) et « Isep Data et IA » (rang 6). Par type : 100 % sauf licence (138/144) et ingénieur (116/117).

Limite de l'instrument : le compte d'« intrus » du jeu n'est pas utilisable (en forme A, d'autres fiches qui portent
le même nom de programme hors des 194 groupes comptent comme intrus) ; les faux voisins se lisent sur le témoin.

## Recommandation

**R1L3 dans `mots_trouver` seul** : les mots du nom Parcoursup (établissement et intitulé), parenthèse de lieu finale
retirée, nombres retirés, 3 lettres au moins, absents des mots de la fiche ; lus par `trouver_formation` seulement.
Pas de filtre de fréquence. Un changement dans `_indexer` (calcul des mots neufs, ajout à `mots_trouver`), rien dans la
lecture de `mots_trouver`, rien dans l'ordre des listes ni dans `src/base_c/outils.py`. Rangement inchangé : une fiche
trouvée par ces mots est rangée après une correspondance littérale à score égal (B72, `par_enrichi`), comme les noms
de recherche des écoles.

**Pas le filtre `intitule_contient` dans ce lot** : il change une règle affichée et un compte testé ; à décider à part
(B764 proposé), après le train, si Claire cite des programmes au filtre (« Global BBA » au banc B722, B745).

Levier proposé : `ORIENTIA_SABOTAGE_V2=nom_parcoursup_non_lu` (les mots neufs ne sont pas ajoutés).
