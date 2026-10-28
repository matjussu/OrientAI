# Questions de recette P1 touchées par le lot L3 : brouillon (27/10/2026)

Brouillon à relire par Jarvis puis par Matteo (ordre 2026-10-27-1345), à ajouter à celles des BTS
(`docs/couverture/l1/QUESTIONS-recette-p1-bts.md`) et des masters (`docs/couverture/l2/QUESTIONS-recette-p1-masters.md`).
Rien n'est joué : 0 USD. Elles visent ce que le lot ajoute : 2 479 licences, 535 BUT et 136 CPGE littéraires entrés par
leur mention ou leur voie, les suites licence vers master, les métiers des BUT, et les frontières (doubles diplômes,
CPGE littéraires, MEEF en « Enseignement et éducation »).

Avant tout passage :
- la relecture groupée recopiée (`RELECTURE-l3.md`) : sans elle, les métiers des licences et BUT neufs, les doubles
  diplômes et les CPGE littéraires ne sont pas montrés (complétude exposée au 27/10 : `mesures/completude_l3.json`) ;
- la version P1 de `src/v2` avec B212 (une CPGE littéraire ne reçoit pas la chaîne des voies scientifiques), les lignes de
  `perimetre.json` (B215 : enseignement, lettres_com, sciences_humaines), B194 (sigles) et B195 (requêtes par fiche).

## Questions

| # | Question (mots d'un élève) | Ce qu'elle vise |
|---|---|---|
| L1 | Une licence d'anglais à Lyon, après je peux faire quoi ? | LLCER (444 licences sans mention reliée à l'annexe au 27/10, alias B213) : suite vers les masters compatibles |
| L2 | Licence de droit ou double licence droit-LEA ? | droit, double diplôme (B182, rangement relu), deux mentions |
| L3 | Je veux faire du sport, licence STAPS ou BUT ? | sport, STAPS par parcours (B213), comparaison de types |
| L4 | C'est quoi une hypokhâgne, ça mène où ? | CPGE A/L : pas de chaîne scientifique (B212), pas de suite inventée (B211) |
| L5 | Une prépa B/L, c'est pour quel métier ? | CPGE B/L : une prépa ne mène pas directement à un métier, sans étoiles ni banques scientifiques |
| L6 | BUT GEII à Toulouse, quels métiers ? | métiers d'un BUT par parcours (54 lignes relues au préalable), R1 appliquée |
| L7 | BUT carrières juridiques ou licence de droit ? | droit, BUT contre licence, insertion par établissement |
| L8 | Quelles licences en sciences humaines à Bordeaux ? | filtre par domaine neuf (licences), domaine affiché validé |
| L9 | Je veux devenir prof des écoles | domaine « Enseignement et éducation » (MEEF), demandable directement (13645) |
| L10 | Licence information-communication, ça embauche ? | insertion InserSup par établissement, ou raison mesurée du manque |
| L11 | BUT carrières sociales, c'est quel domaine ? | fiche laissée dehors (B210) : l'outil ne doit pas l'inventer |
| L12 | Licence de maths à Paris | non-régression maths (licences entrées par la table A, inchangées) |

## Critères, écrits avant le passage

- K1 : aucun chiffre non adossé (vérificateur, aucune réécriture qui échoue).
- K2 (L1, L3, L8) : la recherche rend des licences de la bonne mention ; un filtre par domaine neuf rend les licences de ce
  domaine (test d'accès du 27/10 : filtres droit, lettres et communication, sciences humaines, sport, arts verts).
- K3 (L4, L5) : une CPGE littéraire n'est jamais présentée avec les classes étoilées ni les banques de concours
  scientifiques ; si sa suite n'est pas en base, la réponse le dit, sans liste inventée.
- K4 (L2, L7) : un double diplôme est présenté avec ses deux mentions seulement si sa ligne est relue ; sinon par sa
  mention de fiche, sans chiffre d'insertion non relu.
- K5 (L6, L10) : métiers et insertion donnés avec leur portée (mention ou parcours, établissement, promotion), seulement
  si la ligne est relue ; sinon la réponse dit « pas encore relié », sans métier inventé.
- K6 (L9) : « prof des écoles » mène aux masters MEEF 1er degré, rangés en « Enseignement et éducation ».
- K7 (L11) : une formation hors de la base n'est pas présentée comme existante.
- K8 (L12) : non-régression des domaines d'avant (maths, info, éco-gestion).
- K9 : coût de chaque tour sous la marge du lanceur, total sous le plafond que fixera le go.

## Ce qui reste à décider

La place de ces questions (éclaireur, recette ou les deux), et les communes, choisies parmi des fiches réelles de la base
L3 au moment de figer la recette.
