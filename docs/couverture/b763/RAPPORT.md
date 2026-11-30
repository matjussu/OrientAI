# B763 : trouver une formation par son nom de programme Parcoursup (rapport, 30/11/2026)

Ordre 2026-11-30-0816, Claudette 2. Temps 1 : `CONCEPTION.md` (jeu, règles chiffrées), rendu le 30/11 vers 10h ; order-unblock de
Jarvis à 10h07 (R1L3 dans `mots_trouver` seul, sans fréquence, sans `intitule_contient`). Branche
`feat/b763-recherche-nom-parcoursup`, partie de `origin/feat/b733-programmes-homonymes` (58f71dac), poussée, sans PR.
Rien en prod. Aucun appel payant.

## Ce qui change

- `src/v2/outils.py`, seul fichier de code :
  - `mots_nom_parcoursup(etablissement, intitule, mots)` (nouvelle fonction, à côté de `normaliser`) : les mots du nom
    Parcoursup, parenthèse de lieu finale de l'établissement retirée (`_LIEU_PARCOURSUP`), sans nombres, de 3 lettres
    au moins, absents des mots de la fiche ;
  - `Outils._indexer` : ces mots s'ajoutent à `mots_trouver`, rien d'autre (ni `mots`, ni `mots_enrichis`, ni
    `enrichi_norm`, donc ni le filtre `intitule_contient` ni l'affichage) ;
  - `SABOTAGES` : le levier `nom_parcoursup_non_lu` (une ligne au bout du tuple, après `homonyme_sans_parcoursup`).
- La lecture de `mots_trouver` (`trouver_formation`) ne change pas ; son seul lecteur est là (`git grep`, 30/11).
  Une fiche trouvée par ces mots est rangée, à score égal, après une correspondance littérale (B72, `par_enrichi`).
- Rien dans l'ordre des listes, rien dans `src/base_c/outils.py`, base inchangée.

**Fichiers hachés** : `src/v2/outils.py` est dans `src/v2`, donc `src_v2_sha` change : 673597207c53 (tête B733,
`ATTENDU_V2W`) devient 43ee7a71dd73 sur cette branche seule (`sha_src_v2()`, 30/11). Base, prompt, corpus : inchangés.
C6 non fait (Claudette 1 le refait sur le train). Conflit à prévoir avec B722 sur `src/v2/outils.py` : le tuple
`SABOTAGES` (si B722 y ajoute `ordre_par_id`) ; mes autres lignes sont dans `_indexer` et dans une fonction neuve.

## Tests

`tests/test_b763_nom_parcoursup.py`, 8 tests :
- règle sans base : mots du nom sans lieu, nombres ni mots courts ; « cs2i » ne donne pas « cs » ; fiche sans nom ;
- base neuve, outils ouverts comme la prod v2w : « emlyon Global BBA » (une fiche emlyon dans les 5 premières lignes),
  « EDC International track » (psup:31981 dans les 5 premières) ; « CS SNO » ne rend aucune fiche cs2i ; les mots du
  nom ne sont ni dans le filtre ni dans l'enrichissement (« global », « bba » de psup:26203 ; « Global BBA » au filtre
  ne rend pas emlyon) ; levier.

Falsification (règle 9) :
- avant le code, 6 rouges sur 8 (les deux verts : la garde « CS SNO » et le levier, qui décrivent la recherche d'avant) ;
- levier `nom_parcoursup_non_lu` : les deux requêtes de l'ordre ne sont plus trouvées (test du levier, vert) ;
- garde cs2i : témoin positif sur une copie jetable hors de l'arbre (`git archive` + le code de travail, seuil de
  longueur ramené à 1) : les deux tests cs2i rougissent, les six autres restent verts.

Tests ciblés (avenant de Jarvis : pas de suite complète ; elle passe une fois sur le train). Liste et raison :
- les 22 fichiers qui appellent `trouver_formation`, seul lecteur de `mots_trouver` (`git grep`), dont ceux que la
  série tracée du temps 1 n'avait pas relevés : `test_b72_enrichissement.py` (B72, `par_enrichi`), `test_ecoles_moteur.py`,
  `tests/api/test_recherche_route.py`, `tests/universites/test_v2t_outils.py` ; et `test_acces_couverture`,
  `test_forme_pipeline`, `test_couverture_b26_b30`, `test_lecture_office_v2j`, `test_v2`, `test_pass_las`,
  `test_couverture_menage` (filtre par intitulé), `test_absence_lecture_v2l`, `test_fiches_non_trouvees`,
  `test_relecture_prod_moteur`, `test_v2_etape4`, `test_prepas`, `test_v2_lotC`, `test_metiers_v05`, `test_v2s_p2`,
  `test_verificateur_observation`, `test_b23_correctif1`, `tests/relecture/test_bancs_relecture.py` ;
- `test_b589_fiches_recherche.py` et `test_fiches_justes.py` (B589, recherche des fiches d'école) ;
- `test_b733_noms_parcoursup.py` (le lot dont la branche part) et `test_b763_nom_parcoursup.py`.

Résultat sur 06b9111d, sous le verrou, 10h22 à 11h03 : 725 réussis, 32 sautés, 1 échec, 11 erreurs.
- Les 11 erreurs : `tests/api/test_recherche_route.py`, au démarrage, « ce n'est pas le cerveau mesuré : src_v2_sha =
  43ee7a71dd73 au lieu de 673597207c53 » (C6 non fait, comme convenu). Rejoués sur une copie jetable hors de l'arbre où
  seule l'empreinte attendue de `ATTENDU_V2W` est remplacée par 43ee7a71dd73 : 33 réussis.
- L'échec : `test_v2_etape4.py::test_ex_aequo_caches_signales_et_options_montrees`, « INSA Toulouse », 1 031 ex aequo
  cachés au lieu de 1 030. La fiche en plus, seule à gagner « insa » ou « toulouse » (comparaison avec et sans le
  levier) : psup:39075, premier cycle INSA Martinique-Caraïbe, que la base range sous « Lycée Victor Schoelcher »
  (Fort-de-France) ; seul son nom Parcoursup dit « INSA ». Juste : compte réaligné à 1 031, mesure citée dans le test
  (1 030 sous le levier, le test rougit donc avec lui). Rejoué : vert.

## Les deux points demandés par Jarvis

- **Q18 de Claudette 1** (« Le bachelor de l'ESSEC donne-t-il le grade de licence... ») : confirmé pour le filtre.
  Les appels `chercher_formations` de Q18 dans les bancs de novembre (« bachelor », limite 30 ; « ESSEC » ; « BBA »)
  rendent un texte identique à l'octet avant (levier) et après (`mesures/q18.py`, `q18.jsonl`). Le seul appel qui
  bouge est celui du 30/11, `trouver_formation` « ESSEC Bachelor » : les fiches ESSEC passent des rangs 1 et 2 aux
  rangs 1, 2 et 3 (le Bachelor ACT, psup:39059, entre à la place d'un BUT de Mantes). Je n'ai pas trouvé de « rang
  222 » : le seul 222 des mesures de B722 est la médiane des places sous R1 pour Q18
  (`docs/couverture/b722/mesures/3_degradations.txt`, `med=222`). B745 : sur la base neuve, la sortie de ces mêmes
  appels porte « Global BBA » (ligne marquée de B733 et `lire_fiche`) ; c'est B733, pas B763.
- **Vitesse de `trouver_formation`** sur 200 requêtes (100 du jeu, 100 du témoin ; les deux outils dans le même
  processus, appels alternés ; `mesures/vitesse.py`, `vitesse.json`) : total 29,1 s avant, 30,5 s après ; médiane
  99,6 ms puis 105,8 ms ; p90 264,7 puis 279,6 ms. Construction de l'index (`_indexer` seul, 3 passes alternées) :
  3,0 à 3,5 s avant, 3,2 à 4,8 s après. Machine partagée (d'autres agents y tournaient) : ordre de grandeur, quelques
  pour cent.

## Backlog

B763 marqué fait ; B764 ouvert (le filtre `intitule_contient` et le nom Parcoursup, à décider après le train). La ligne
B745 vit sur la branche de B722 (Claudette 1) : je ne l'ai pas dupliquée ici, son état est dans la ligne B763 et
ci-dessus.
