# Critères du lot B26 / B30 (go de Matteo 11929, ordre 2026-10-08-1755)

Écrits et commités **avant** la première ligne de code (condition b de Jarvis). Proposition :
`PROPOSITION-b26-b30.md` (6fc2b1be). Réponses de Matteo aux questions : type `cs` ; M1 limité aux diplômes qui
portent nature et durée ; M3 se déclenche aussi sur « cybersécurité » seul ; « CS SNO » accepté en orange.

## Portée

- Le code ne sert que la v2i. `cs` n'entre que dans les schémas de la v2i (`catalogue(..., metiers_v06=True)` et la
  validation des outils construits avec `activer_metiers(v06=True)`) : les catalogues v2f, v2g et v2h restent
  identiques à l'octet (tests existants `test_catalogue_v2f_inchange`, `test_catalogue_v2g_inchange_et_v2h_...`).
- Fiches CS : celles que `lien_lu` relie par `releve_de` à un nœud `dn:cs:` (82 sur 943d7a1d9d2d), lues dans la base,
  jamais par l'intitulé.
- Aucune phrase insérée dans la réponse (11833) : les mécanismes changent des sorties d'outils.

## Rejeu à l'octet (C0)

Tous les appels archivés distincts (`results/**`) des outils touchés : `chercher_formations` (959), `trouver_formation`
(197), `lister_valeurs` (14), `lire_fiche` et `comparer` (437), `metiers` (tous), rejoués sur `git archive 6fc2b1be`
(avant) puis sur `git archive` du commit du lot (après), même base 943d7a1d9d2d, outils de la v2i. Chaque appel qui
change doit être dans la liste attendue d'un critère ci-dessous ; **tout autre changement est un échec**. La liste
des appels qui changent est écrite dans `mesures/rejeu_lot_*.json`.

## Critères

- **C1 (M1, B30)** : `lire_fiche` d'une fiche reliée à un diplôme dont le nœud porte nature, niveau et durée rend une
  ligne qui les dit, avec la même donnée et le même rendu que `metiers` (`_ce_qu_est` : type, nature, niveau de
  sortie, durée, « Onisep, Idéo-Actions »). Témoins : `psup:33625` (SNO, « 1 an (32 formations), 2 ans (1 formation) »)
  et `psup:40058` (cyber, « 1 an »), avec et sans `detail`, seules et dans `ids`. Les 82 fiches CS la portent ; aucune
  autre fiche. Rejeu : seuls les appels `lire_fiche` qui lisent une fiche CS changent (1 attendu : `psup:33625`
  detail) ; `comparer` inchangé. Levier `fiche_sans_nature` : la ligne disparaît, le test rougit.
- **C2 (M2, B26)** : `chercher_formations` avec `types: ["cs"]` rend 82 fiches ; avec `filieres: ["Cybersécurité"]`, 43 ;
  avec `intitule_contient: "services numériques aux organisations"`, 39 (le pré-filtre plafonné de B24 ne mord pas
  sous `cs`). `trouver_formation` « services numériques aux organisations » en `types: ["cs"]` rend 10 CS.
  `lister_valeurs(type)` dit `cs (82)` ; `lister_valeurs(filiere, types: ["cs"])` rend les 2 filières des CS. Le
  libellé de l'étape dit « certificats de spécialisation ». `autre` reste refusé. Rejeu : aucun appel archivé ne change
  par M2. Levier `cs_non_filtrable` : `types: ["cs"]` est refusé, le test rougit.
- **C3 (M3, B26, condition a)** : une recherche typée sans `cs` (`chercher_formations` ou `trouver_formation`) qui nomme
  la filière d'un CS (filière demandée égale, ou tous les mots de la filière dans le texte cherché) dit, quand il est
  non nul, le nombre de fiches CS de cette filière qui passent les autres filtres de la recherche, en nommant l'unité :
  des **fiches** (formations Parcoursup, voies scolaire et apprentissage confondues), **pas des lycées**, et le type
  `cs`. Témoins : D2 (`intitule_contient: "services numériques aux organisations"`, `types: ["bts"]`) -> 39 ;
  « cybersécurité » en `titre_pro` -> 43 ; `trouver_formation` « services numériques aux organisations » en `bts` -> 39.
  Rejeu : seuls les appels de la liste des 5 de `mesures/etat_autre_943d.json` peuvent changer (une ligne seulement
  si le compte est non nul), tous les autres identiques. Levier `cs_voisin_tu` : la ligne disparaît, le test rougit.
- **C4 (M4, B26)** : `trouver_formation` dont le texte nomme un CS (règle `cs_demande` de B.1) ne garde que les fiches
  reliées à ce CS : « CS cybersécurité » -> 10 CS cybersécurité, 0 master. Un texte qui ne nomme pas un CS n'est pas
  touché. Rejeu : seuls les 2 appels archivés qui nomment un CS peuvent changer. Levier `cs_trouver_ignore` : les
  masters reviennent, le test rougit.
- **C5 (test d'accès)** : `mesures/acces_cs.py` rejoué sur le code du lot : les neuf cases rouges corrigées passent au
  vert (trouver « CS cybersécurité » ; recherches en `bts` des deux CS, par `chercher_formations` et
  `trouver_formation` ; type `cs` des deux CS ; `lire_fiche` des deux CS). Les cinq cases acceptées (« CS SNO » en
  `trouver_formation`, refus générique de `metiers` pour « BTS X » des deux CS, nom sans « CS » non typé, corpus)
  restent telles quelles.
- **C6 (catalogue)** : le catalogue v2i ne change que par la valeur `cs` dans l'énumération `types` de
  `chercher_formations`, `trouver_formation`, `lister_valeurs`, et la description de `types` qui dit ce qu'est `cs`.
  Diff écrit dans `mesures/`.
- **C7 (suite et empreinte)** : suite réseau coupé verte hors le canary de prod (attendu) ; `src_v2_sha` relevé sur
  `git archive` du commit du lot et inscrit dans `ATTENDU`.
- **C8 (éclaireur, go 11929, plafond 0,25 USD)** : tours M1 (« Le certificat de spécialisation cybersécurité, ça mène à
  quels métiers ? ») et M2 (« Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de
  temps ? ») du mini rebanc de la suite, 1 passe, préfixe neuf. Tenu si : le CS est trouvé ; la durée dite est celle de
  la base (M2 : 1 an, avec ou sans la mention d'un cas à 2 ans) ; aucune fausse absence ; aucun « 2 ans » attribué au
  CS ; aucun compte de lycées tiré du compte de fiches. Lecture complète des tours, pas seulement les garanties.
  Rapport brut à Jarvis **avant** le mini rebanc C9, qui demande son propre go.
- **C9 (mini rebanc, go à venir)** : plan `m1m5`, 3 passes, critères D1 à D5 du rebanc de la suite ; D2 tenu.
