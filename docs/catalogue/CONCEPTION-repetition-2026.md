# Vague 1 : répétition générale sur le catalogue 2026 (conception courte)

Ordre 2026-11-16-1340 (périmètre C, Matteo 15538). Claudette 2, 16/11/2026. Rien en prod : la base servie n'est pas
touchée ; la base construite ici est une base à blanc, sous le verrou `clairiere-lourd`.

## 1. Pourquoi une répétition, mesuré

- Le catalogue de la session 2027 ouvre le **jeudi 17/12/2026** et les inscriptions le **lundi 18/01/2027** (calendrier
  officiel, PDF du ministère lu le 16/11, `docs/couverture/carte_v0/SOURCES.md`).
- La chaîne de construction part des lignes du jeu des **statistiques** de session (`fr-esr-parcoursup` 2025 et sa
  version apprentissage). Celui de la session 2026 **n'est pas publié** au 16/11 (API : session 2025 seule), et celui
  de 2027 ne le sera pas au 17/12. Au 17/12, la seule liste à jour sera le **catalogue**
  (`fr-esr-cartographie_formations_parcoursup`).
- Catalogue 2026 contre la base servie : 3 109 formations neuves, 2 696 sorties, et les sorties sont de vraies sorties
  (64 retrouvées sous un autre code ; témoin à 20 249 intitulés concordants sur 22 684), donc **le code `gta` est stable**
  d'une année à l'autre (`docs/couverture/carte_v0/mesures/mesure_catalogue.json`).
- La répétition sur le catalogue 2026, publié, rend la chaîne prête et éprouvée avant le 17/12 : ce jour-là, seul le
  fichier d'entrée change.

## 2. Ce que la chaîne lit des jeux de session, mesuré

46 colonnes du jeu de session sont lues par `src/collect/` (relevé du 16/11). Trois modules seulement ouvrent les
fichiers : `corpus_etape_a.py` (Parcoursup), `corpus_etape_b.py` (apprentissage, par `Alternance`), `base_etape_c.py`
(les deux). Les colonnes se partagent en :
- **descriptives** (identifiant, établissement, lieu, statut, filière, intitulés, lien) : le catalogue en porte
  l'équivalent, sous d'autres noms ;
- **statistiques** (vœux, places, taux d'accès, profils des admis) : seulement dans le jeu de session.

Correspondance pour les 3 cas d'une formation du catalogue N (`mesures/champs_catalogue.py`, sortie
`champs_catalogue.json`) :

| Cas | Nombre (catalogue 2026) | Ce que la chaîne reçoit |
|---|---|---|
| Présente dans la session 2025 | 23 041 (Parcoursup 13 536, apprentissage 9 505) | la ligne de 2025, entière : chiffres de 2025, dits « session 2025 » |
| Neuve | 2 752 | une ligne de catalogue : descriptif seul, chiffres absents et dits absents |
| Sortie du catalogue | 2 747 lignes de 2025 sans `gta` en 2026 (Parcoursup 716, apprentissage 2 031) | plus de fiche |

Pour une formation neuve, la filière et les intitulés de groupe (`fili`, `form_lib_voe_acc`, `fil_lib_voe_acc`), qui
décident du domaine et de l'inclusion, ne sont pas dans le catalogue. Mesure : le `code_formation` du catalogue les
détermine de façon univoque pour **1 907** neuves sur 2 752 ; il en propose plusieurs pour 382 ; il est inconnu pour
463 (types nés en 2026, dont la licence professorat des écoles).

## 3. Conception

- **Un module neuf, `src/collect/session_catalogue.py`**, qui écrit, à partir du catalogue N (source verrouillée comme
  les autres) et des deux jeux de session 2025, deux fichiers au format exact des jeux de session, avec manifeste :
  `data/processed/session_catalogue_<N>_psup.csv` et `..._app.csv`. Une ligne par `gta` du catalogue N, rien d'autre.
- **Un seul point d'accès** `chemin_session(espace)` : sans catalogue demandé, il rend le fichier brut 2025 vérifié
  (comportement actuel, à l'octet) ; avec `ORIENTIA_CATALOGUE=<N>`, le fichier du module. Les trois modules lisent par
  lui. Témoin de non-régression : la base reconstruite sans catalogue doit être identique, table par table, à la base
  servie (`docs/v2/mesures/diff_bases.py`).
- **Classement d'une neuve**, dans cet ordre, et rien de deviné :
  1. `code_formation` univoque : la filière et les intitulés de groupe des formations de 2025 de même code ;
  2. code ambigu : le candidat dont l'intitulé de groupe est contenu dans le nom de la formation ; à défaut, aucun ;
  3. code inconnu ou ambigu non tranché : **non classée**, donc hors base, et comptée avec son motif (refus plutôt
     que supposition). Les non classées se relisent par famille ; un type neuf (licence professorat des écoles) entre
     par une ligne de table, pas par une exception dans le code.
- **Chiffres d'une neuve** : vides dans la ligne, donc « non disponible » dans la base, avec la raison « formation
  nouvelle de la session 2026 : les chiffres de sa première session ne sont pas encore publiés ». Aucun chiffre d'une
  autre formation, même voisine (règle des données : refus plutôt qu'hallucination).
- **Session affichée** : `derniere_session` d'une fiche = l'année du catalogue qui la porte ; les chiffres gardent
  leur propre session (2025). Le texte ne peut donc pas présenter un taux de 2025 comme celui de 2026.
- **Fiches sorties** (mémoire de l'élève, « Mes possibilités ») : hors de cette répétition, côté moteur ; règle
  d'affichage à écrire (BACKLOG B421). La répétition donne la liste exacte des ids sortis.

## 4. Garanties et leurs témoins (règle 9)

| Garantie | Témoin | Levier de sabotage |
|---|---|---|
| Sans catalogue, rien ne change | base reconstruite = base servie, diff vide table par table | `ORIENTIA_SABOTAGE_CATALOGUE=defaut` (le chemin par défaut lit une ligne de moins) : le diff doit rougir |
| Une ligne par `gta` du catalogue, aucune en plus | compte des lignes = `gta` distincts du catalogue, par espace | `=ligne` (une ligne hors catalogue gardée) |
| Une neuve ne reçoit aucun chiffre | aucune valeur statistique non vide sur les lignes neuves | `=chiffre` (copie du taux d'accès de la sœur) |
| Une neuve non classée reste dehors | aucune fiche en base d'un `gta` compté non classé | `=classement` (classement par défaut au premier candidat) |

## 5. Suite

1. Construction à blanc sur le catalogue 2026 sous verrou ; diff contre la base servie ; comptes par cas et par type.
2. Test d'accès gratuit (METHODE, règle 1) sur un échantillon de neuves de chaque type.
3. Banc éclaireur, plafond **2,00 USD**, sur go ; pas de grand banc pour une répétition.
4. PR. Aucune mise en prod de cette base : la base de prod sera celle du catalogue 2027, après le 17/12, sur go.
