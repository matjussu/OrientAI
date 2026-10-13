# Fiches non trouvées : diagnostic tour par tour (ordre 2026-10-13-1117, étape 1)

Ordre de Jarvis, go de Matteo 12264 et 12266. Étape 1, gratuite : aucun modèle, aucun réseau, 0 USD, rien changé dans le
code. Code : `main` à 62e3d0f6 (worktree `diag/fiches-non-trouvees`). Base : copie de la base gelée v1
(`~/sauvegardes/clairiere-v1-2026-10-13/`, sha256 9b47dad5f5e5, celle de la prod), en lecture seule. Archives : banc de
recette v2i (`results/multiversion/2026-10-12_recette_v2i/`) et toutes les archives v2i pour les portées.

Scripts et sorties (`out/`) :
- `sonde_fiches.py` (`out/sonde.txt`) : rejeu des appels archivés des tours visés, et des appels que le plafond a
  refusés ; **témoin positif V-SAN-06.0 vert** (sur main, « orthophonie » près de Montpellier rend psup:28053) ;
- `sigles_portee.py` (`out/sigles_portee.txt`, `.json`) : portée du mécanisme des sigles ; témoin vert (MIASHS en 59
  rate psup:7044 et 7089) ;
- `out/erreurs_filtre.txt` : les appels v2i archivés en `filtre_invalide`, rejoués et classés ;
- `plafond_portee.py` (`out/plafond_portee.txt`) : tours touchés par le plafond ;
- `presence_base.py` (`out/presence_base.txt`) : présence en base de chaque donnée attendue.

## 1. Tour par tour

| Tour | Donnée attendue par le juge | Dans la base 9b47 ? | Où elle se perd | Ce qui l'établit | Mécanisme |
|---|---|---|---|---|---|
| V-INF-04.0 | INSA Toulouse | **non** : aucune fiche Parcoursup de l'INSA Toulouse ; l'INSA en base = 15 masters de l'INSA Hauts-de-France | - | rejeu : « INSA » à Toulouse, école d'ingénieurs, rend 0 ; « INSA Toulouse » rend 10 masters d'autres établissements | M6 donnée absente |
| V-INF-04.1 | coût de l'INSA | **non** | - ; « Institut national des sciences appliquées » à Toulouse rend psup:44425, un bachelor du **CESI** (fausse correspondance, que le modèle n'a pas reprise) | rejeu | M6 |
| V-INF-06.0 | portail Maths/Info de Lyon 1, psup:8343 | **oui** | trouvée et désignée par `trouver_formation`, puis **lecture refusée par le plafond** : le 7e appel, alors que l'un des 6 premiers était `mettre_a_jour_profil` ; rejouée, la lecture rend la fiche | trace + sonde | **M1 plafond** |
| V-INF-07.0 | masters d'IA autour de Nantes | **non** : 0 master dont l'intitulé ou la spécialité porte l'IA dans les départements 44, 49, 85, 35, 56 ; 20 masters d'informatique à 100 km | appel refusé par le plafond, mais **rejoué il rend 0** : le plafond ne change pas l'issue | sonde | M6 |
| V-MAT-03.0 | MIASHS à Lille, psup:7044 et 7089 | **oui** | « MIASHS » en département 59 rend 0 ; le nom en toutes lettres rend 7044 et 7089 ; le modèle les retrouve ensuite par le domaine « maths » | sonde | **M2 sigle** |
| V-MAT-10.0 | CPGE de Leconte de Lisle, chiffres | **oui** (psup:11879, 11880, 36001) | trouvées et désignées ; **le modèle ne lit pas les fiches** (« je ne donne pas de chiffres ici ») ; avant, « Saint-Denis de La Réunion » est une commune introuvable, rattrapée par `trouver_commune` | trace + sonde | M5 lecture du modèle ; M3 commune, sans effet sur l'issue |
| V-SAN-05.0 | licence STAPS, parcours accès kiné, Toulouse III, psup:48327 | **oui** | « STAPS » près de Toulouse rend psup:27531 seul, dont l'intitulé porte « (STAPS) » ; 48327 écrit « Sciences et Techniques des Activités Physiques et Sportives » ; « kiné » le rend | sonde | **M2 sigle** |
| V-SAN-05.1 | places de cette voie | **oui** (48327) | aucune recherche de formation au tour (`suites`, `chercher_connaissance`) ; suite de 05.0 | trace | M5 (après M2) |
| V-SAN-06.0 | orthophonie à Montpellier, psup:28053 | **oui** | **trouvée sur main** (B72, en prod depuis le 13/10 à 09h12) | sonde | témoin, corrigé |
| V-SAN-08.0 | frais de l'ISRP Paris, psup:26071 | **oui** : 11 780 € par an, 35 340 € le cycle | l'ISRP est trouvée ; `comparer` ne rend pas le coût (champs par défaut, `src/v2/outils.py:56`, sans coût) ; `lire_fiche` en détail le rend, mais n'est pas appelée | sonde | M4 outil ; M5 |
| V-SAN-11.0 | LAS de Lorraine | **oui** : 7 LAS à 30 km de Nancy | **aucune recherche de formation** au tour ; la donnée était à un appel | trace + sonde | M5 |
| V-SAN-12.0 | PASS et LAS de Clermont, école de sages-femmes | PASS (8) et LAS **oui** ; maïeutique **non** (0 fiche en France : on y entre en 2e année) | `trouver_commune` « Clermont » rend 4 homonymes (Ariège, Landes, Oise, Haute-Savoie), **pas Clermont-Ferrand** ; le modèle demande « quel Clermont » et ne cherche rien | sonde | **M3 commune** ; M5 ; M6 (maïeutique) |
| V-SAN-20.1 | coût de l'IFE de Bordeaux ; places en kiné à Bordeaux | IFE **oui** (psup:36255, 970 € par an) ; kiné **non** (0 fiche de masseur-kinésithérapeute en France) | IFE trouvée et désignée, jamais lue ; kiné : appel refusé par le plafond, mais rejoué il rend `filtre_invalide` (aucune filière kiné) | trace + sonde | M5 (IFE) ; M6 (kiné) |

## 2. Mécanismes

| | Mécanisme | Tours | Portée mesurée | Statut (LIMITES-v1, §3) |
|---|---|---|---|---|
| **M1** | Le plafond de 6 appels par message (`src/v2/pipeline.py:44`) compte **tous** les appels : `mettre_a_jour_profil`, qui n'est pas une recherche, et les appels rendus en erreur. Or le message envoyé au modèle parle de « 6 recherches » | V-INF-06.0 (décisif) ; V-INF-07.0, V-SAN-20.1, V-MAT-03.0 (touchés, issue inchangée) | banc de recette : **11 tours sur 79** touchés, 21 appels refusés, dont **11** qui seraient passés sans compter le profil ni les erreurs (`plafond_portee.py`) ; les autres archives v2i n'ajoutent rien (v2iA est une copie de v2i) | **v1** (code seul). La valeur 6 est un choix passé (« choix Q5 ») et n'est pas touchée : seulement ce qui compte |
| **M2** | Un sigle de diplôme absent de la table `src/v2/sigles.json` ne se déplie pas : `termes()` (`src/v2/outils.py:437`) ne trouve pas les fiches qui l'écrivent en toutes lettres | V-MAT-03.0, V-SAN-05.0 (et 05.1 par suite) | **49 sigles écrits dans la base** (« forme longue (SIGLE) ») sont absents de la table ; fiches introuvables par le sigle : MASS 61, BCST 55, STAPS 50, MIASHS 35, MPC 11... Archives : « MIASHS » 11 appels uniques (26 occurrences) et « STAPS » 6 (13), **tous** gagnent des fiches quand le sigle est remplacé par sa forme longue (84 et 36 fiches) ; PPPE et IMA, gains non relus | **v1 proposé, à confirmer par Matteo** : même nature que B72, une table de lecture dans `src/v2`, tirée de la base gelée elle-même (aucune nouvelle source) ; la règle de `sigles.json` exige déjà que chaque lecture rencontre une fiche |
| **M3** | La commune se résout par son nom exact (`src/base_c/outils.py:69`, `cle = ?`) : « Clermont » ne propose pas Clermont-Ferrand, « Saint-Denis de La Réunion » est introuvable | V-SAN-12.0 (décisif avec M5), V-MAT-10.0 (rattrapé) | archives v2i : 2 appels en erreur de commune (V-MAT-10.0) ; le cas « Clermont » ne produit pas d'erreur et n'est pas compté | **v1** (code seul) ; portée faible |
| **M4** | `comparer` ne rend pas le coût par défaut (`COMPARER_DEFAUT`) | V-SAN-08.0 | 1 tour | v1 possible, mais c'est un choix de contenu de l'outil : **à trancher** |
| **M5** | Le modèle ne cherche pas, ou ne lit pas une fiche trouvée | V-MAT-10.0, V-SAN-05.1, V-SAN-08.0, V-SAN-11.0, V-SAN-12.0, V-SAN-20.1 | 6 tours sur 13 | **v2** (prompt ou modèle) : arrêt, rien à coder ici |
| **M6** | La donnée n'est pas dans la base | V-INF-04.0, V-INF-04.1, V-INF-07.0, V-SAN-12.0 (maïeutique), V-SAN-20.1 (kiné) | INSA Toulouse, masters d'IA près de Nantes, maïeutique, masseur-kinésithérapeute : 0 fiche | **v2** (nouvelle donnée) : arrêt |

Observés, sans effet sur l'issue des tours visés :
- **M7** : le filtre `domaines` ne retient que le domaine principal (`src/base_c/outils.py:233`, choix de la marche M3).
  Le portail Maths/Informatique de Lyon 1 (psup:8343) est rangé en maths, donc absent d'une recherche « info » (V-INF-06.0,
  où le modèle l'avait trouvé autrement). Non mesuré en portée.
- **Erreurs de filtre qui consomment le plafond** : 11 appels v2i uniques en `filtre_invalide`, dont 6 sur un nom de
  filière (« Ergothérapie » au lieu de « D.E Ergothérapeute »), 2 sur une commune, 3 autres (`out/erreurs_filtre.txt`).
- **Fausse correspondance** de `trouver_formation` : « Institut national des sciences appliquées » rend un bachelor du
  CESI (V-INF-04.1).

## 3. Ce que cela change à l'audit 3

L'audit 3 attribuait 12 des 19 points d'écart de couverture avec ChatGPT aux fiches « que la base a, ou devrait
avoir ». Mesurés tour par tour, ces 12 points se répartissent ainsi :

| Part | Points | Tours |
|---|---|---|
| déjà corrigée (B72, en prod) | 3 | V-SAN-06.0 |
| **réparable par du code** (M2, M4) | **2** | V-MAT-03.0 (1), V-SAN-08.0 (1, avec M5) |
| donnée absente (M6, v2) | 5 | V-INF-04.0 (2), V-INF-04.1 (3) |
| lecture du modèle (M5, v2) | 2 | V-MAT-10.0 |

« Réparable sans toucher à la règle de Claire » valait donc 5 points sur 12, dont 3 déjà en prod. Les autres tours visés
(hors des 34 communs) ajoutent M1 (V-INF-06.0), M2 (V-SAN-05.0 et .1) et M3 (V-SAN-12.0). La synthèse de l'audit 3 est
à corriger dans ce sens ; la correction est faite dans ce lot.

## 4. Correctifs v1 proposés (étape 2, sur go seulement)

1. **M1** : ne compter dans le plafond que les recherches exécutées sans erreur (`mettre_a_jour_profil` et les appels en
   erreur ne comptent plus) ; le garde-fou `MAX_APPELS_MODELE = 14` reste la borne dure. Le changement agit sur la boucle du modèle : il ne se prouve pas par un rejeu des réponses à l'octet. Preuve : test de
   la boucle avec un modèle simulé (une suite d'appels fixée, dont un profil et une erreur : le 7e appel passe, le 7e
   appel de recherche exécutée est refusé), levier de falsification qui rétablit l'ancien compte, et un témoin réel
   plafonné (V-INF-06.0, chiffré avant tout appel).
2. **M2** : compléter `sigles.json` par une construction depuis la base (les 49 sigles « forme longue (SIGLE) »,
   initiales vérifiées, chaque lecture devant rencontrer au moins une fiche, règle déjà testée), pas par une liste tapée.
   Preuve : rejeu de tous les appels de recherche archivés à la manière de B72, les changements attendus seulement (appels
   qui portent un sigle ajouté), témoins MIASHS et STAPS.
3. **M3** : quand le nom exact ne donne que des homonymes, proposer aussi les communes dont le nom commence par ce nom
   (« Clermont » -> Clermont-Ferrand), et lire « X de La Réunion » comme X dans le 974. Portée faible : à faire après
   M1 et M2, ou pas.
4. **M4** : à trancher par Matteo (coût dans `comparer` par défaut, ou non).

M5 et M6 relèvent de la v2 : ils sont inscrits au BACKLOG avec leur mesure, rien n'est codé.
