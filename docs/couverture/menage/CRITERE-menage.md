# Critères du lot ménage des outils, T1 et T2 (go de Matteo 11950, ordre 2026-10-09-0820)

Écrits et commités **avant** la première ligne de code. Mesure de départ du 08/10 (hors dépôt) :
`~/projets/_orientai-ref/outils-b24-b29-2026-10-08/MESURE-b24-b29.md`, sur `873b240b`. Elle est **rejouée ici sur le
code de `main`** (B26/B30 compris), parce que les deux lots touchent les mêmes fonctions : `mesures/effet_b24.py` sur
`git archive 1de423d2`, base `943d7a1d9d2d` (= prod), appels archivés relevés le 09/10 (`mesures/appels.json`, 970
`chercher_formations`, 198 `trouver_formation`, 15 `lister_valeurs`, 411 `lire_fiche`, 29 `comparer`, 90 `metiers`).

T3 (refus générique de `metiers`), B33, B34 et la ligne M3 : **mesure d'abord**, rapportée à Jarvis avant tout code ;
leurs critères s'écriront après cette mesure, dans ce fichier.

Aucune phrase insérée dans la réponse (11833) : T1 et T2 changent des sorties d'outils et des refus d'ouverture.

## Mesure de départ rejouée (09/10, `mesures/effet_b24_1de4.json`)

- 277 appels `chercher_formations` archivés portent `intitule_contient` (271 le 08/10 ; les 6 de plus viennent des bancs
  de B26/B30). 1 en erreur des deux côtés (tri inconnu).
- **22 comptes changent** quand le plafond du pré-filtre est levé, **dont 4 faux zéros** (« services numériques » 0 pour
  39, « Services numériques aux organisations » 0 pour 39 et 0 pour 7 en apprentissage, « licence professionnelle » 0
  pour 4) et 18 sous-estimés (CIEL 50 pour 458, « cyber » et « cybersécurité » 50 pour 510, « informatiques aux
  organisations » 50 pour 416, MPSI 50 pour 124, « mathématiques et informatique » 19 pour 94...). « Au moins » n'est
  dit dans **aucun** des 22 : la mention n'existe que sur la ligne « Par type », rendue avec le filtre `domaines`
  seulement.
- 3 textes changent à compte égal (0) : la contradiction « 0 formation(s) trouvée(s), liste tronquée aux 50
  premières », qui disparaît sans le plafond.
- 252 appels identiques.

## Mesure de départ de T2 (09/10, base `943d7a1d9d2d`)

- `formation.type` : 13 valeurs. Filtrables (`TypeFormation`) : 11. Hors filtre : `master` (480, servi par
  `chercher_masters`, voulu) et `autre` (140, dont 82 CS servis par le type calculé `cs` de la v2i). 11 + 2 = 13 :
  l'énumération est juste aujourd'hui, mais rien ne le vérifie.
- `lister_valeurs(champ="type")` annonce `autre (140)` et `master (480)`, que le filtre `types` refuse. 0 appel archivé
  sur ce champ : latent.
- `TYPES_PHRASE` (pipeline) porte un libellé pour les 11 types et `cs` ; un type sans libellé s'afficherait en code brut
  (`TYPES_PHRASE.get(x, x)`).
- **Trouvé à la mesure** : parmi les fiches reliées (`releve_de`) à un diplôme des types que `metier_lu` relie à des
  métiers, **2 ne sont atteignables par aucun type filtrable** : `psup_app:45640` (BTS SIO en apprentissage) et
  `psup_app:45918` (BTS CIEL option A en apprentissage) portent le type `autre` dans la base, alors qu'elles relèvent
  d'un `dn:bts:`. `types: ["bts"]` ne les rend pas. C'est un défaut de la donnée (classement à la construction de la
  base), pas du code des outils : rapporté à Jarvis, **non corrigé dans ce lot** sans décision de Matteo.

## Rejeu à l'octet (C0)

Tous les appels archivés distincts de `mesures/appels.json` rejoués sur `git archive 1de423d2` (avant) puis sur
`git archive` du commit du lot (après), même base `943d7a1d9d2d`, outils de la v2i, sans levier (`mesures/rejeu_lot.py`,
repris de B26/B30). **Seuls les 25 appels `chercher_formations` listés comme changeants dans `effet_b24_1de4.json`
(22 comptes, 3 textes) peuvent changer ; tout autre changement est un échec**, sur les six outils. La liste est écrite
dans `mesures/rejeu_lot_1de4_<commit>.json`.

## Critères

- **C1 (T1, B24)** : le pré-filtre de `_chercher_par_intitule` n'a plus de plafond ; la limite de la liste rendue au
  modèle (1 à 50, schéma inchangé) ne change pas. Les 22 comptes de la mesure deviennent ceux de la colonne « sans
  plafond » (témoins dans le test : CIEL en `bts` 458, « Services numériques aux organisations » 39, « licence
  professionnelle » 4, MPSI en `cpge` 124) ; les 3 contradictions « 0 trouvée(s), liste tronquée » disparaissent. Le
  compte rendu est vérifié contre un compte indépendant : toutes les fiches qui passent les autres filtres et dont
  l'intitulé passe la garde de T1, comptées sans le pré-filtre. Levier `prefiltre_plafonne` (le plafond revient) : les
  témoins rougissent.
- **C2 (T1, « au moins »)** : après C1, aucun chemin de `chercher_formations` ne rend un compte minimal (le seul
  producteur était le plafond du pré-filtre). Le champ `compte_minimal` et sa mention « (au moins) » sont **retirés**
  plutôt que laissés sans producteur (règle 10 : pas de comportement orphelin). Si une mesure en montre un autre
  producteur, la mention est déplacée sur la ligne du compte, pas retirée.
- **C3 (T2, liste de la base)** : `bc.TYPES` n'est plus une liste tapée : les types admis par la couche base sont lus
  dans la base à l'ouverture (`formation.type` distincts) plus les types calculés (`TYPES_CALCULES`). Test : une base
  où un type est ajouté l'admet sans changer le code ; un type absent de la base est refusé. Aucune sortie archivée ne
  change (les types passent la validation des schémas avant d'atteindre la base).
- **C4 (T2, ouverture refusée)** : `Outils` refuse de s'ouvrir, avec un message qui nomme le type, si un type de la base
  n'est ni filtrable (énumération du schéma de la version) ni exclu nommément (`master` : `chercher_masters` ; `autre` :
  fiches sans type, les CS en sont tirés par `cs`), ou si un type filtrable n'a pas de libellé dans `TYPES_PHRASE`.
  Témoins : copie jetable de la base avec une fiche passée à un type neuf -> refus ; `TYPES_PHRASE` privé d'un type ->
  refus ; base de prod -> ouverture. Levier `types_figes` (vérification sautée) : les deux refus disparaissent, les
  tests rougissent. L'énumération du schéma **reste déclarée** dans le code : le catalogue envoyé au modèle est
  identique à l'octet pour v2f, v2g, v2h et v2i (diff vide écrit dans `mesures/`), et c'est l'ouverture qui garantit
  qu'il suit la base.
- **C5 (T2, `lister_valeurs`)** : `lister_valeurs(champ="type")` ne rend que les valeurs admises par le filtre `types`
  de la version : `autre` et `master` n'y sont plus ; `cs (82)` reste en v2i. Toutes versions (le défaut était commun) ;
  0 appel archivé concerné. Levier `types_figes` : `autre` et `master` reviennent, le test rougit.
- **C6 (T2, type relié)** : un test parcourt les fiches reliées (`releve_de`) aux diplômes des types que `metier_lu`
  relie à des métiers, et exige que chacune soit atteignable par un type filtrable de la v2i (type stocké filtrable,
  type calculé, ou master par `chercher_masters`). Il rougit aujourd'hui sur les 2 BTS en `autre` ci-dessus : ils
  figurent dans une liste d'exceptions **nommée, datée et rapportée**, en attente de la décision de Matteo, et le test
  rougit aussi si une exception de la liste devient atteignable (la liste ne peut que se vider). Témoin positif : le
  même parcours avec `TYPES_CALCULES` vidé par le test fait sortir les 82 CS en rouge.
- **C7 (suite et empreinte)** : suite réseau coupé verte hors le canary de prod (attendu) ; `src_v2_sha` relevé sur
  `git archive` du commit du lot et inscrit dans `ATTENDU`.
- **C8 (bancs, sur go)** : critères du banc éclaireur et du grand rebanc écrits et commités ici avant leur go, après le
  point T3/B33/B34/M3.
