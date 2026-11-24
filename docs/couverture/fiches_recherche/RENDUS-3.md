# Rendus avant et après (B589), passe 3 : option A

Option A (recommandée par Jarvis le 24/11, soumise à Matteo, 16014) : le bloc sous `chercher_connaissance` est retiré,
seule reste la part réservée de `chercher_formations`. Même code d'avant (main 0e86132e), mêmes appels que `RENDUS-2.md`,
plus `Q08-cf-sans-message` : la recherche de Q08 sans message de l'élève, **comportement connu** (réserve du relecteur,
mesurée) : sans message ni terme discriminant, la part réservée est dans l'ordre des ids. Ce que ce rendu établit : les 11
appels de `chercher_connaissance` sont IDENTIQUES à main, à l'octet (ajout de 0 caractère) ; seules les 3 recherches
tronquées reçoivent un bloc.

Produits le 24/11 par `sondes/rendus.py` : appels réels du banc du 24/11 (arguments recopiés des traces de
`results/multiversion/2026-11-24_fiches_justes*`) et appels témoins hors sujet, joués hors ligne sur la base servie
6c6761484548. « Avant » : `git archive` de main 0e86132e dans le scratchpad ; « après » : copie de `src/` de la
branche. Hors de l'arbre de travail, aucun serveur. `chercher_connaissance` est joué sans client d'embedding : le
corpus passe en repli lexical, le bloc B589 n'en dépend pas. Contrôle du script : pour chaque appel, le texte
d'après COMMENCE par le texte d'avant à l'octet (rien n'est changé, seulement ajouté) ; ci-dessous, l'ajout seul.

## V3B-Q01 : chercher_connaissance

Arguments : `{"question": "Qu'est-ce qu'un bachelor ? Est-il équivalent à une licence ?", "theme": "T5"}`

Avant : 4529 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q07 : chercher_connaissance

Arguments : `{"question": "Peut-on entrer dans une école de commerce après un BTS ?", "theme": "T3"}`

Avant : 4311 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q07 : chercher_connaissance

Arguments : `{"question": "Quels concours d'admission parallèle en école de commerce après un bac+2 comme un BTS ?", "theme": "T5"}`

Avant : 4495 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q08 : chercher_connaissance

Arguments : `{"question": "Un diplôme d'école de design peut-il être reconnu par l'État ? Quels diplômes de design sont des diplômes nationaux (DN MADE, DNA) et que valent les titres certifiés des écoles privées ?", "theme": "T5"}`

Avant : 3667 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q08 : chercher_formations

Arguments : `{"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}`

Avant : 3194 caractères. Ajout : 1133 caractères.

```
Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix (à lire avec lire_fiche) : 31
- [psup:26291] Formation des écoles supérieure d'art Bac + 5 - Diplôme de design | L'École de design Nantes Atlantique | Nantes | prix par an : environ 8 600 euros | diplôme au grade de master
- [psup:26224] Formation des écoles supérieure d'art Bac + 5 - Designer | Strate - Ecole de design | Sèvres | prix par an : environ 11 000 euros | diplôme visé par l'État sans grade
- [psup:26204] Formation des écoles supérieure d'art Bac + 3 - Design graphique | Ecole Supérieure de Design de Troyes | Troyes | prix par an : environ 7 300 euros | diplôme visé par l'État sans grade
- [psup:26205] Formation des écoles supérieure d'art Bac + 5 - Design global | Ecole Supérieure de Design de Troyes | Troyes | prix du cursus (5 ans) : entre 30 000 et 30 500 euros, selon le parcours | diplôme visé par l'État sans grade
- [psup:26163] Formation des écoles supérieure d'art Bac + 5 - Architecte d’intérieur - designer | Ecole Camondo | Paris | prix par an : environ 11 000 euros | diplôme au grade de master
... et 26 autre(s).
```

## V3B-Q08-eleve : chercher_connaissance

Arguments : `{"question": "Une école de design avec un diplôme reconnu par l'État, ça existe ?", "theme": "T5"}`

Avant : 4842 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q09 : chercher_connaissance

Arguments : `{"question": "Bachelor d'école de commerce : valeur du diplôme, reconnaissance nationale, poursuites d'études possibles", "theme": "T5"}`

Avant : 4082 caractères. Ajout : 0 caractères.

(aucun ajout)

## V3B-Q09 : chercher_connaissance

Arguments : `{"question": "Droits d'inscription à l'université pour une licence, montant annuel"}`

Avant : 4531 caractères. Ajout : 0 caractères.

(aucun ajout)

## HS-admission-master : chercher_connaissance

Arguments : `{"question": "Comment se passe l'admission en master après une licence ?", "theme": "T3"}`

Avant : 4002 caractères. Ajout : 0 caractères.

(aucun ajout)

## HS-diplomes-cursus : chercher_connaissance

Arguments : `{"question": "Quelle est la différence entre un BTS et un BUT ?", "theme": "T5"}`

Avant : 4251 caractères. Ajout : 0 caractères.

(aucun ajout)

## HS-cesure-sans-theme : chercher_connaissance

Arguments : `{"question": "Peut-on faire une année de césure en licence ?"}`

Avant : 3769 caractères. Ajout : 0 caractères.

(aucun ajout)

## HS-monmaster-sans-theme : chercher_connaissance

Arguments : `{"question": "Qui peut candidater sur MonMaster, quels diplômes sont acceptés"}`

Avant : 3906 caractères. Ajout : 0 caractères.

(aucun ajout)

## HS-pass-las-T3 : chercher_connaissance

Arguments : `{"question": "Quelles sont les règles d'accès en PASS et en LAS ?", "theme": "T3"}`

Avant : 5097 caractères. Ajout : 0 caractères.

(aucun ajout)

## Q07-cf : chercher_formations

Arguments : `{"domaines": ["eco_gestion"], "limite": 10, "statut": "prive"}`

Avant : 5228 caractères. Ajout : 1692 caractères.

```
Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix (à lire avec lire_fiche) : 188
- [psup:47830] Formation des écoles de commerce et de management Bac + 3 - Bachelor in Business Development | Ecole supérieure de commerce privée EKLYA School of Business Lyon - Ecully | Écully | prix par an : environ 7 100 euros | diplôme visé par l'État sans grade
- [psup:47831] Formation des écoles de commerce et de management Bac + 3 - Bachelor in Business Development | Ecole supérieure de commerce privée EKLYA School of Business Saint-Etienne | Saint-Étienne | prix par an : environ 7 100 euros | diplôme visé par l'État sans grade
- [psup:12043] Formation des écoles de commerce et de management Bac + 3 | EGC de Chalon-sur-Saône | Chalon-sur-Saône | prix par an : environ 5 900 euros | diplôme visé par l'État sans grade
- [psup:12047] Formation des écoles de commerce et de management Bac + 3 | EGC Guyane | Remire-Montjoly | prix de la 1re année : 5 500 euros | diplôme visé par l'État sans grade
- [psup:12048] Formation des écoles de commerce et de management Bac + 3 | SUD MANAGEMENT | Agen | prix par an : environ 4 900 euros | diplôme visé par l'État sans grade
... et 183 autre(s).
Même diplôme, plusieurs fiches de cette liste : [psup:47830] entrée après le bac, 3 ans, lieu de la formation : Ecole supérieure de commerce privée EKLYA School of Business Lyon - Ecully ; [psup:47831] entrée après le bac, 3 ans, lieu de la formation : Ecole supérieure de commerce privée EKLYA School of Business Saint-Etienne. Ce sont des entrées ou des lieux d'un même diplôme, pas des diplômes différents ; le prix publié peut différer d'une entrée ou d'un lieu à l'autre.
```

## Q08-cf-sans-message : chercher_formations

Arguments : `{"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}`

Avant : 3194 caractères. Ajout : 1568 caractères.

```
Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix (à lire avec lire_fiche) : 31
- [psup:26163] Formation des écoles supérieure d'art Bac + 5 - Architecte d’intérieur - designer | Ecole Camondo | Paris | prix par an : environ 11 000 euros | diplôme au grade de master
- [psup:26165] Formation des écoles supérieure d'art Bac + 5 - Architecte d’intérieur - designer | Ecole Camondo Méditerranée - Toulon | Toulon | prix du cursus (5 ans) : entre 53 800 et 62 700 euros, selon le parcours | diplôme au grade de master
- [psup:26202] Formation des écoles supérieure d'art Bac + 3 - Dessinateur praticien | ECOLE EMILE COHL | Lyon | prix par an : environ 10 000 euros | diplôme visé par l'État sans grade
- [psup:26204] Formation des écoles supérieure d'art Bac + 3 - Design graphique | Ecole Supérieure de Design de Troyes | Troyes | prix par an : environ 7 300 euros | diplôme visé par l'État sans grade
- [psup:26205] Formation des écoles supérieure d'art Bac + 5 - Design global | Ecole Supérieure de Design de Troyes | Troyes | prix du cursus (5 ans) : entre 30 000 et 30 500 euros, selon le parcours | diplôme visé par l'État sans grade
... et 26 autre(s).
Même diplôme, plusieurs fiches de cette liste : [psup:26163] entrée après le bac, 5 ans, lieu de la formation : Ecole Camondo ; [psup:26165] entrée après le bac, 5 ans, lieu de la formation : Ecole Camondo Méditerranée - Toulon. Ce sont des entrées ou des lieux d'un même diplôme, pas des diplômes différents ; le prix publié peut différer d'une entrée ou d'un lieu à l'autre.
```
