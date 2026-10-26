# Lot 1 éco-gestion : décisions ouvertes (26/10/2026)

Ordre 2026-10-26-1430. Une section par décision : la question, les options, ma recommandation, et la mesure qui la
porte. Contexte : la recette v2n du 26/10 est en échec (`results/multiversion/2026-10-26_recette_v2n/RAPPORT.md`) et,
par le choix 13512, le lot vitesse passe d'abord ; l'éco sera rebâtie dessus puis rejugée. Aucune de ces décisions ne
bloque le lot vitesse ; elles seront appliquées à la reconstruction de l'éco.

Réponse attendue : une ligne par décision, par exemple « 1 A, 2 B, 3 A, 4 A, 5 A ».

## Décisions de Matteo : 13521 (26/10, « Oui reco », relayé par Jarvis), soit 1 A, 2 A, 3 A, 4 B, 5 A

| Décision | Choix | Application (26/10) |
|---|---|---|
| 1. psup:47244 | A, accepter la section « Licence Droit » | Rien à changer : c'est déjà la sortie de la base du lot. |
| 2. Les 5 cas antérieurs du test d'accès | A, acceptés pour ce lot | BACKLOG : B130 et B135 restent ouverts avec leur piste ; B134 rangé avec le futur lot droit. |
| 3. Insertion des masters éco | A, règle validée | Ligne `paysage_mention_master`, périmètre `eco_gestion`, « Matteo (13521) » dans `data/reference/debouches/regles_relues_fil.csv`. Prend effet à la reconstruction de la base : 1 111 masters (1 829 liens, mesurés « propose » dans 2e84c02478c2) attendus « valide ». Tests : `tests/test_decisions_13521.py`. |
| 4. B137, référence de dérive | B, couverture exigée | `controle_derive` rougit tant qu'un fait est hors de la référence (`src/collect/graphe_debouches.py`) ; tests `tests/test_derive_couverture.py` (témoin rejoué sur le code d'avant : rouge) et levier `derive` exigé sur une valeur. Geste de remise au vert : `ecrire_reference_derive.py` (essai sur 2e84c02478c2 : 7 435 faits sur 9 245 hors référence avant, 0 faute après). |
| 5. B92, réserve des bancs | A, 0,42 USD chez Mistral | À poser au prochain banc (garde du lanceur, `--reserve-mistral 0.42`). |

**Référence de dérive figée le 26/10** (go de Jarvis, option (a)) depuis la base du lot 2e84c02478c2, par
`ecrire_reference_derive.py --ecrire` : 9 245 faits (1 976 avant). Aucune valeur de l'ancienne référence n'a changé ;
166 de ses clés n'existent plus dans la base, toutes des millésimes renommés à valeur égale (9 sources PASS/LAS, par
exemple « rentrée 2024 » devenu le libellé du document). Sur la base du lot, T-DERIVE est vert.

**Ce qui attend la reconstruction de la base** (sur le lot vitesse, au tour donné par Jarvis), écrit avant elle dans
`mesures/attendus_reconstruction_13521.json` : 1 829 liens attendus « valide » par 13521 (1 111 masters, aucun hors de
l'éco) ; les 3 762 faits portés par leurs noeuds InserSup existent déjà et ne doivent pas bouger ; **0 fait attendu hors
de la référence**. À la reconstruction, T-DERIVE doit donc rester vert : toute faute de couverture ou de valeur sera une
différence à expliquer avant de réécrire la référence. D'ici là, un seul contrôle est rouge sur la base du lot,
T-FIL-RELUE (les liens y sont encore « propose » alors que la référence dit « valide »), et il fait rougir en local trois
tests qui comparent la vraie base aux références : `test_socle_debouches::test_base_propre_verte`,
`test_fil_maths::test_base_propre_verte`, `test_fil_maths::test_masters_valides_gardent_t_domaine`. La CI ne les joue
pas (pas de base).

**Appliqué le 26/10 (ordre 2026-10-26-1800, base de la v2p).** Base reconstruite sur l'arbre a4a3974a (étape C, corpus
inchangé 359a3ba7) : `2389eda134b9`, canonique `1fe4c7040102`. Contre les attendus écrits avant elle : 1 829 liens sur
1 829 passés « valide » par 13521, 0 « propose » restant ; 3 762 faits portés inchangés (0 noeud sur 763) ; T-DERIVE,
T-FIL-RELUE et tous les contrôles verts, aucune faute écrite à la construction. Diff table par table contre 2e84c02478c2 :
`lien` (1 829 statuts), `valeur` (1 111 insertions désormais rendues) et `meta`, rien d'autre. Les trois tests liés à la
base qui attendaient la reconstruction sont verts ; deux tests qui figeaient l'état d'avant (1 111 masters cachés) mis à
jour sur la mesure.

## 1. psup:47244 : la double licence Informatique / Droit de Paris Cité montre aussi les métiers de la licence de droit

**La question.** Depuis le lot, l'outil `metiers` de cette double licence ajoute une section « Licence Droit » (5 métiers
et 7 masters compatibles avec leurs métiers) à la section « Licence Informatique » qu'elle avait déjà. Le droit n'est
pas un domaine couvert. Faut-il l'accepter ?

**Ce que voit l'élève** (rejoué hors ligne le 26/10, même outil, avant sur main et la base de prod, après sur la branche
et la base du lot) : avant, seulement « Licence Informatique » ; après, la même section, plus :
- 5 métiers dont la licence de droit est la formation minimale selon l'Onisep : attaché d'administration de l'État,
  attaché territorial, directeur des services pénitentiaires, greffier, secrétaire juridique ;
- 7 masters compatibles avec la licence de droit qui ont des métiers relus : AES, Finance, Gestion des ressources
  humaines, Management, Management de l'innovation, Management et administration des entreprises, Monnaie, banque,
  finance, assurance.

| Option | Effet |
|---|---|
| **A. Accepter** | La double licence montre ses deux mentions, ce qu'elle est. Les métiers du droit viennent de la relecture que tu as faite (13393) des 7 liens de la licence de droit, et les masters sont dans la liste officielle. |
| B. Retirer la section « Licence Droit » | Cohérent avec « le droit n'est pas couvert », mais l'élève d'une double licence ne voit qu'une de ses deux mentions. |

**Ma reco : A.** Mesure : c'est le seul écart de ce genre parmi les 19 819 sorties d'outils de l'informatique, des maths
et de la santé relues avant et après le lot (T-ECO-ANCIENNES, `mesures/anciennes_classement.json`, règle
« fiches_avant_mention_13393 », 1 fiche) ; tout ce qui s'ajoute vient de liens que tu as relus.

## 2. Les 5 cas « déjà rouges avant le lot » du test d'accès

**La question.** Le test d'accès du lot (118 cas, `mesures/ACCES-lot1.md`, rejoué à l'octet le 26/10) a 5 cases rouges
qui l'étaient déjà avec le code de main sur la base de prod. Les corrige-t-on dans l'éco, plus tard, ou les accepte-t-on ?

| Cas | Ce que répond l'outil | Fiche |
|---|---|---|
| « expert-comptable » (métier) | « je n'ai pas encore relié ce métier » | B130 |
| « DSCG » après le DCG | refus : « précise le niveau et la mention » | B130 |
| « avocat » (métier) | « pas encore relié », sans dire que le droit n'est pas couvert | B134 |
| `metiers` sur « PCSI » | refus : « précise le niveau et la mention » | B135 |
| `suites` sur « PCSI » | refus : « mention de licence 'PCSI' sans suite connue » | B135 |

| Option | Effet |
|---|---|
| **A. Accepter les 5 pour ce lot, chacun reste au BACKLOG avec sa piste** | Pas de travail ajouté à l'éco. Le modèle s'en sort déjà sur ces questions : à la recette, E5 (DCG) dit ne pas avoir la poursuite et renvoie à l'Onisep, E16 (PCSI) répond juste sans dire « non couvert » (K3 et K9 verts). |
| B. Corriger B134 seulement (dire « le droit n'est pas couvert » aussi quand on cherche un métier du droit) | Petit changement d'outil, mais il touche `src/v2`, donc l'empreinte du cerveau, et demande un nouveau test. |
| C. Corriger les trois (B130 DSCG, B134, B135 voies de prépa) | Un vrai lot : il faut collecter les poursuites d'études Onisep (DSCG) et les voies PCSI, PTSI, BCPST..., avec un contrat. |

**Ma reco : A**, et B134 rangé avec le lot qui reprendra le droit. Mesure : les 5 étaient déjà rouges avec le code de main sur la base
de prod (test d'accès du 22/10, rejoué identique le 26/10) et les deux questions réelles de la recette qui les
touchent sont vertes.

## 3. L'insertion des masters éco (section 6 de la relecture) : 1 111 rattachements « à relire »

**La question.** Chaque master éco est rattaché à la ligne InserSup (taux d'emploi des diplômés) de la même mention dans
le même établissement, par la même règle que les masters de maths (11360) et d'informatique (11784). Tant que tu n'as pas
validé, ces 1 111 rattachements restent « propose » et l'élève ne voit aucun taux d'emploi pour un master éco
(relevé du 22/10 : 0 rendu). Valides-tu la règle pour l'éco ?

**L'échantillon** (43 rattachements, un par mention, tirés avec la graine 20261022 ; liste complète en section 6 de
`RELECTURE-lot1.md` et dans `relecture/6_insertion_masters_eco.csv`). Quelques lignes :

| Master | Établissement | Diplômés | En emploi à 12 mois |
|---|---|---|---|
| Comptabilité-contrôle-audit | Lyon 3 | 47 | 63,83 % |
| Finance | Paris Nanterre | 46 | 69,57 % |
| Gestion des ressources humaines | Aix-Marseille | 80 | 78,75 % |
| Management stratégique | Clermont Auvergne | 36 | 86,11 % |
| Économie du développement | Grenoble Alpes | 26 | 46,15 % |
| Économie de la santé | Paris Cité | 15 | non diffusé |

Sur les 43 : chaque ligne InserSup porte le même établissement et la même mention que le master (colonne
« établissement différent » vide sur les 43) ; 4 taux sont « non diffusés » par InserSup (trop peu de diplômés) ; les
autres vont de 44 % à 86,11 %, médiane 63,83 %. Le chiffre vaut pour toute la mention dans l'établissement, pas pour un
parcours.

| Option | Effet |
|---|---|
| **A. Valider la règle (« ok »)** | Les 1 111 rattachements passent en « valide », l'élève voit le taux d'emploi des masters éco, comme pour l'info et les maths. |
| B. Signaler des lignes fausses dans l'échantillon | Je les corrige, et je retire la règle là où elle se trompe. |
| C. Laisser « à relire » | Rien n'est affiché ; la question « ça mène où, en vrai ? » reste sans chiffre pour l'éco. |

**Ma reco : A**, si l'échantillon te paraît juste. Mesure : la même règle a été validée deux fois (11360, 11784), et les
43 lignes tirées ont toutes le bon établissement et la bonne mention.

## 4. B137 : la référence qui protège les taux d'emploi contre une dérive entre deux constructions

**La question.** Le contrôle T-DERIVE compare les taux d'emploi d'une base reconstruite à une liste de référence figée au
04/10 : il couvre 312 des 2 392 taux publiés (mesure du 22/10). Tout ce qui a été ajouté depuis (lot insertion, lot éco)
n'est pas protégé. Comment la tenir à jour ?

| Option | Effet |
|---|---|
| **A. Réécrire la référence à chaque lot qui ajoute des faits** (geste nommé `--ecrire-reference-derive`, dans la procédure du lot) | Simple ; la référence suit la base. Le risque : figer une erreur si le lot en introduit une, mais elle est alors relue dans le diff de la base. |
| B. Exiger que T-DERIVE couvre tous les taux publiés, sinon rouge | Protection complète ; le contrôle rougit dès qu'un lot ajoute des taux sans mettre la référence à jour. Un peu plus de travail à chaque lot. |

**Ma reco : B**, avec A comme geste pour la remettre au vert. Mesure : à 312 sur 2 392 (13 %), le contrôle ne voit pas
87 % des taux ; et son levier de sabotage ne rougissait plus avant d'être repointé le 22/10, ce qui montre qu'une
référence partielle cache ses propres trous.

## 5. B92 : la réserve de budget par conversation dans les bancs

**La question.** Avant chaque conversation, la garde des bancs vérifie que la dépense plus une « réserve » reste sous le
plafond. La réserve était à 0,27 USD ; une conversation de la recette a coûté 0,336101 USD (V-INF-14). Quelle règle ?

| Option | Effet |
|---|---|
| **A. Réserve = la conversation la plus chère jamais mesurée chez le même fournisseur, plus 25 %** | Aujourd'hui chez Mistral : 0,336101 x 1,25 = 0,42 USD. La garde s'arrête un peu plus tôt, mais ne dépasse plus le plafond. |
| B. Réserve = le maximum mesuré, sans marge | 0,34 USD ; la prochaine conversation plus chère dépassera de nouveau. |
| C. Ne rien changer | Un dépassement possible d'environ 0,07 USD près du plafond. |

**Ma reco : A.** Mesure : 0,336101 (V-INF-14, `2026-10-26_recette_v2n/budget.json`), contre 0,268068 au banc v2l
(V-INF-04 ; V-INF-14 y coûtait 0,255513) : la conversation la plus chère change d'un banc à l'autre. Chez Scaleway, V-INF-14
vaudrait 0,663 (recalcul du 26/10 sur ses jetons de la v2l) : une réserve se fixe par fournisseur.

## 6. Pour mémoire, déjà décidé

- La suite après l'échec de la recette : lot vitesse d'abord (13512).
- K4 sur E11 (diagnostic du 26/10, `mesures/diagnostic_recette/DIAGNOSTIC.md`) : la protection ajoutée par le lot était
  bien dans les sorties d'outils, mais la réponse de secours (code du 26/09, inchangé) ne la relaie pas ; le délai
  lui-même reste non classé (rejeu d'environ 0,5 USD, inclus dans la mesure de B146).
- V-INF-20.1 : erreur du modèle seul (mêmes sorties d'outils à l'octet avec et sans le lot), non attribuable à une
  modification identifiée du lot.
