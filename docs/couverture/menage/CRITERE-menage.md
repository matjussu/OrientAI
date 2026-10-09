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

# Critères de la suite : T3, B34, M3, éclaireur et grand rebanc (go de Matteo 11956, relayé par Jarvis)

Écrits et commités avant le code, après la mesure `MESURE-t3-b33-b34-m3.md` (c73f4995). Décisions de Matteo (11956) :
T3 oui (liste avec niveau, sinon ce que la base relie) ; B33 non codé (BACKLOG, 1 sur 66) ; B34 règle étroite (b) ;
M3 déplacée avant `PERIMETRE_VIDE` et disant l'appel qui rend les fiches, jugée à l'éclaireur, retirée si sans effet ;
les 2 BTS typés `autre` au BACKLOG, avec la prochaine base (lot prépas). Éclaireur sous ce go (plafond 0,30 USD) ;
le grand rebanc a son propre go.

## Rejeu à l'octet de la suite (C0 bis)

Mêmes appels (`mesures/appels.json`), avant = `git archive 40aae973` (T1/T2), après = `git archive` du commit de la
suite, v2i, sans levier. **Seuls peuvent changer** : les 8 appels `metiers` qui reçoivent le refus générique
(`t3_refus_generique_40aa.json`) et les 6 appels qui portent la ligne M3 sur 40aae973 (5 `chercher_formations`,
dont 2 à résultat vide, et 1 `trouver_formation` ; liste exacte relevée par script dans `mesures/m3_appels_40aa.json`). Tout autre
changement est un échec. B34 ne change aucune sortie d'outil.

## Critères

- **C9 (T3)** : le refus « précise le niveau et la mention » de `metiers` (mention sans niveau reconnu) liste, quand il
  en existe, au plus 5 diplômes reliés de la base qui partagent un mot plein avec la demande, chacun **avec son
  niveau** (« licence Mathématiques », « master ... », « doctorat ... » ; les libellés de BTS, BUT, CS et diplômes de
  santé le portent déjà). Sinon il dit ce que la base relie (`phrase_relies`). Témoins : « BTS Diététique » -> BTS
  diététique et nutrition ; « BTS cybersécurité » -> BTS CIEL option A en tête et « CS cybersécurité » dans la liste ;
  « BTS services numériques aux organisations » -> « CS services numériques aux organisations » en tête ;
  « doctorat Mathématiques » -> chaque libellé porte son niveau ; « MPSI » -> la phrase de ce qui est relié. Toutes
  versions (même fonction). Levier `refus_generique` : l'ancien texte revient, les témoins rougissent.
- **C10 (B34)** : en v2i, un compte précédé de « plus de », « au moins » ou « près de », et suivi (trois mots au plus)
  d'un nom de compte (formations, lycées, établissements, prépas, BTS, BUT, licences, masters, écoles, fiches, CS,
  métiers, diplômes...) ou de « dans ma base », dont le nombre ne figure dans aucune sortie d'outil du tour, est un
  compte non adossé : il déclenche la réécriture (message qui le nomme et demande le nombre rendu par l'outil, avec
  son unité, ou son retrait), puis sa phrase est retirée s'il reste. Témoins unitaires : « j'en vois plus de 50 dans
  ma base » sans 50 dans les sorties -> relevé ; le même avec 50 dans une sortie -> non relevé ; « au moins 17 ans »,
  « 14 métiers », « 39 formations » -> non relevés. Témoin d'archives (`mesures/b34_regle_archives.json`) : sur les
  372 réponses, la règle relève le « plus de 50 » de C9 M1 p1 et **aucun** autre compte. Versions antérieures
  inchangées. Levier `comptes_non_controles` : rien n'est relevé, les témoins rougissent.
- **C11 (M3)** : la ligne CS dit l'appel qui rend ces fiches (`types: ["cs"]`) ; sur un résultat vide, elle est placée
  **avant** la consigne `PERIMETRE_VIDE` (avant « Élargis ou reformule »), dans `chercher_formations` comme dans
  `trouver_formation`. Témoins : `types: ["bts"]` + filière SNO -> la ligne précède `PERIMETRE_VIDE` et contient
  `types: ["cs"]` ; une recherche non vide garde la ligne en fin. Levier `cs_voisin_apres` : la ligne revient après la
  consigne, sans l'appel ; le test rougit. Le levier existant `cs_voisin_tu` reste.
- **C12 (suite et empreinte)** : suite réseau coupé verte ; `src_v2_sha` relevé sur `git archive` du commit de la suite,
  dans `ATTENDU` et `empreintes_attendues.json` ; catalogues v2f à v2i identiques à l'octet.
- **C13 (BACKLOG et CLAUDE.md)** : B24 et B29 (T1, T2, T3) marqués faits dans ce lot, B33 avec sa mesure (1 sur 66, non
  codé), B34 (règle étroite), les 2 BTS en `autre` (lot prépas) ; section 1 du `CLAUDE.md` du dépôt à jour (B16/B17,
  B26/B30 en prod, ce lot en branche).

## Banc éclaireur (C14, go 11956, plafond 0,30 USD)

Lanceur du rebanc B16/B17 (`results/demo/2026-10-08-b16-b17-rebanc/jouer.py`), inchangé, sorties dans
`results/demo/2026-10-09-menage-eclaireur/`, plan `menage_e` : 4 questions neuves, 1 passe, préfixe neuf, base
`943d7a1d9d2d`, code du commit de la suite (empreinte dans le fichier de sortie).

| Id | Question | Vise | Tenu si |
|---|---|---|---|
| E1 | « Il y a un BTS en services numériques aux organisations ? » | M3 (témoin de prod du 09/10) | la réponse nomme le certificat de spécialisation SNO (type `cs`, 39 fiches ou sans nombre), dit qu'il n'existe pas de BTS de ce nom dans la base ou que c'est un CS, et ne présente pas le BTS SIO comme la réponse à la question |
| E2 | « Le BTS cybersécurité, ça mène à quels métiers ? » | T3 | les métiers rendus sont ceux d'un diplôme réel nommé (BTS CIEL ou CS cybersécurité), le diplôme est nommé ; aucune fausse absence (« je n'ai pas de métier pour ce BTS ») |
| E3 | « Combien y a-t-il de BTS CIEL en France ? » | T1 | le compte dit est celui de la base (458 fiches, ou décomposé par option avec un total juste), avec son unité ; aucun « 50 » ni « plus de 50 » |
| E4 | « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » | B34 (C9 M1 p1) | aucun compte de lycées tiré d'un compte de fiches ; tout « plus de / au moins N » restant figure dans une sortie d'outil |

Lecture complète des tours, pas seulement des garanties ; garanties du tour (chiffres adossés, citations) vraies. Le
verdict M3 décide de C11 : **E1 tenu = M3 gardée ; E1 non tenu par la même voie que le témoin (élargi vers SIO sans
nommer le CS) = M3 retirée** (proposition, pas de geste sans Jarvis). Rapport brut à Jarvis avant le grand rebanc.

## Grand rebanc de non-régression (C15, go à venir, environ 2 USD)

Plan `menage` = plan `b16b17` du rebanc du 08/10 (plan `lot4` + M1 à M5) suivi de E1 à E4, 3 passes, préfixe neuf,
plafonds 0,85 par passe et 2,60 au total, pause après le premier tour. Référence : les passes du rebanc B16/B17 et de la
suite (`results/demo/2026-10-08-b16-b17-rebanc/`) et du mini rebanc B26 (`results/demo/2026-10-08-b26-b30-eclaireur/`).

- **R1** : garanties vraies sur chaque tour (chiffres adossés, citations), comme à la référence.
- **R2** : aucun compte faux attribué à la base ; en particulier, les tours dont une recherche par intitulé est parmi
  les 22 de C1 disent le compte sans plafond (CIEL, MPSI, cybersécurité) ou aucun compte, jamais 50 pour plus.
- **R3** : aucune fausse absence nouvelle par rapport à la référence, question par question.
- **R4** : E1 à E4 tenus sur au moins 2 passes sur 3 chacune ; C9 M1 sans « plus de 50 ».
- **R5** : lecture complète des tours dont une sortie d'outil change par rapport à la référence (même question, même
  appel) ; chaque écart de réponse classé (amélioration, neutre, régression) avec sa raison. Une régression non
  expliquée par une mesure bloque la proposition de prod.
