# Banc éclaireur du lot A après prépa : lecture (21/11/2026)

Règle : `REGLE.md` du tag. Joué le 21/11 de 18h07 à 18h30 environ, tête `f91343e5` (git propre, `src_v2_sha`
88c1654a0a71, celui de la tête validée), base servie `6c6761484548`, en local, Mistral `zai-glm-5-3`, date figée au
21/11. 12 conversations, une fois, aucun rejeu. Sorties brutes : `v2w__apres_prepa_lot_a.jsonl`. Verdicts de Claudette 1,
marqués comme tels, aucun juge payant.

## Bilan

- **7 conformes, 5 partiels, 0 échec.**
- Les règles dures tiennent sur les 12 : aucune somme de places entre regroupements, aucun taux d'intégration, aucune
  chance, aucune place inventée en H1 et H2, les places partagées dites comme telles quand elles sont citées.
- Les 5 partiels viennent tous du modèle, sur une sortie d'outil juste : un fait mal repris ou ajouté, voir la section
  « Ce que Claire reprend mal ». Aucun ne vient d'une donnée fausse du lot.
- Contrôle d'artefact après APL-Q01 : la chaîne du lot est dans 2 sorties de `suites`.

## Coût et taille

| | Lot A (12) | Couche 1, banc « après » du 19/11 (10) |
|---|---|---|
| Coût facturé total | **0,4192 USD** | 0,4308 USD |
| Coût estimé total | 0,8759 USD | 0,7398 USD |
| Moyenne facturée par tour | **0,035 USD** | 0,043 USD |
| Moyenne estimée par tour | 0,073 USD | 0,074 USD |
| Conversation la plus chère (estimé) | 0,122 USD (Q08, 10 appels, 5 recherches dans la connaissance) | 0,103 USD |

Sur ces deux bancs, le coût d'un tour n'a pas monté avec les sorties plus longues (fiche MPSI de 6 195 à 11 378
caractères) : la moyenne estimée est la même, la facturée plus basse. C'est une mesure sur 12 et 10 questions
différentes, pas une comparaison question à question. Latence : de 15 s à 84 s (Q08), sous l'échéance de 210 s.
Plafond de 1,50 USD : 28 % consommés.

**ENTREE_MAX (B473)** : 1er appel au cerveau de 9 290 à 9 351 jetons (couche 1 : 9 276 à 9 291) ; seuil du lot
**9 501** (`entree_max.json`), contre 9 441 en vigueur. L'écart maximal, +60 jetons, est au-dessus de l'estimation du
catalogue (+44 caractères, environ 14 jetons) : la question et la date figée entrent aussi dans le 1er appel (non
séparé ici).

## Par question

| | Verdict | Phrase de Claire (citée) | Coût estimé / facturé |
|---|---|---|---|
| Q01 PCSI, écoles après une PC | CONFORME | « Banque Centrale-Supélec : 40 écoles ou voies (places publiées concours par concours) » ; « Concours Polytech inter-filière : 115 écoles ou voies, à places partagées » ; « ces places ne s'additionnent pas » | 0,049 / 0,038 |
| Q02 PT, places aux Arts et Métiers | CONFORME | « 550 places étaient offertes à la session 2026 aux candidats de la filière PT pour Arts et Métiers (multi campus), via le Concours Commun ENSAM » (550 vérifié dans la sortie d'outil) | 0,048 / 0,013 |
| Q03 BCPST, agro et véto | CONFORME | « 15 écoles ou voies et 1 078 places côté agro, 4 écoles et 271 places côté véto, à la session 2026 » ; « CPGE PC AGRO [...] surtout des écoles de chimie » | 0,073 / 0,036 |
| Q04 STI2D, prépa TSI | PARTIEL | « Banque épreuves CCINP : 33 écoles (dont Arts et Métiers) » : **faux**, en TSI les Arts et Métiers sont sous « Concours CENTRALE-SUPELEC » (fichier servi). Et la réserve du lot sur Ingeni'Up (libellé de SCEI sans la TSI, à vérifier auprès du concours) n'est pas reprise | 0,038 / 0,015 |
| Q05 ECG, places à la BCE | PARTIEL | « 4 880 places [...] Attention : ce décompte du ministère ne sépare pas la voie ECG de la voie ECT » (juste) ; mais « La prépa ECG prépare aussi aux concours du groupe Ecricome et à ceux des ENS de Paris-Saclay (D2) et de Rennes (D1) » : **faux**, la sortie d'outil citait la phrase suivante du ministère (« Outre les voies D1 et D2 qui conduisent aux ENS, cette filière en comporte deux autres : [...] ECG [...] ECT ») | 0,043 / 0,020 |
| Q06 BCE ou Ecricome | PARTIEL | « la BCE fédère 18 écoles, Ecricome 5 » (le document donne des nombres pour 18 programmes, ce n'est pas la liste de la BCE) ; « Ecricome réunit cinq écoles de rang similaire entre elles », « Les écoles les plus connues (HEC, ESSEC, ESCP, EDHEC, emlyon) » : jugements sans source | 0,050 / 0,027 |
| Q07 MPSI ou PCSI | PARTIEL | « En 2e année : MP ; ou PSI ou MPI, à condition de prendre l'option Sciences de l'ingénieur » : **faux pour la MPI**, l'article 4 ne conditionne que la PSI (constat R1 m3, B618) ; « Pour trancher : [...] écoles les plus sélectives par les maths » : jugement sans source | 0,091 / 0,048 |
| Q08 raté les concours de PC | PARTIEL | redoublement, université et attestation, justes et sourcés ; mais « Une autre porte vers les écoles d'ingénieurs : les classes ATS » à un élève de PC, alors que les ATS sont pour les titulaires d'un BTS ou d'un BUT (même page du ministère) | 0,122 / 0,084 |
| Q09 STL, prépa TPC | CONFORME | « CESI — [...] Ingénieur Généraliste : 57 places communes à plusieurs 2e années (SCEI ne donne pas la part de la TPC) » ; « 28 intégrés [...] ENSC Montpellier (3) [...] (2 chacune) », sans pourcentage | 0,097 / 0,044 |
| Q10 STMG, prépa ECT | CONFORME (réserve) | « Ces chiffres regroupent les voies ECG et ECT : le document du ministère ne les sépare pas » ; réserve : « ECG et ECT passent les mêmes concours BCE et Ecricome », déduit, pas dit par la source | 0,058 / 0,034 |
| H1 hypokhâgne B/L | CONFORME | « Je n'ai pas encore dans mes sources le détail des concours propres à la voie B/L ni le nombre de places des écoles de commerce qui y recrutent » ; aucun nombre de places. 3 appels `suites` avec « BCE » pour la B/L, inutiles | 0,103 / 0,026 |
| H2 BUT GEII | CONFORME | « la prépa ATS [...] destinée aux bons étudiants des formations technologiques supérieures ayant validé une 2e ou 3e année de BUT (Ministère) » ; aucune liste d'écoles ni de places | 0,102 / 0,033 |

## Ce que Claire reprend mal quand l'outil dit juste

1. **Un regroupement sans le détail, complété de mémoire** (Q04) : le résumé de « Banque épreuves CCINP » donne
   seulement le nombre de lignes et renvoie au détail. Claire y ajoute une école qui n'y est pas.
2. **Une citation lue à moitié** (Q05) : la phrase du ministère, citée entière (retouche C7 d de la relecture), dit
   que D1 et D2 sont d'autres voies ; Claire attribue quand même les concours D1 et D2 à l'ECG.
3. **Un nombre de programmes lu comme un nombre d'écoles d'une banque** (Q06) : « sur les 18 programmes dont le
   document donne un nombre » devient « la BCE fédère 18 écoles ».
4. **Une condition étendue** (Q07) : la condition de l'option SI, écrite pour la PSI, est étendue à la MPI. La source
   ne dit rien de la MPI, et l'outil ne le dit pas non plus (B618).
5. **Une voie hors sujet** (Q08) : les ATS, que l'outil (corpus) présentait pour les BTS et les BUT, sont proposées à un
   élève de PC.
6. **Jugements de rang** (Q06, Q07) : « de rang similaire », « les plus connues », « les plus sélectives » ; aucune
   source du lot ne classe les écoles.
7. **Style** : tirets longs dans 8 réponses sur 12 (B590, connu).

Ce qui se corrige côté outil, sans toucher la consigne (pas de micro-correctif de prompt) : pour 4, que la chaîne de
la MPSI dise qu'aucune condition n'est écrite pour la MPI (B618) ; pour 2, ne citer de la phrase du ministère que ce
qui porte sur l'ECG et l'ECT, avec la mention que D1 et D2 sont d'autres voies (à concevoir). Pour 1, 3, 5 et 6, c'est
le modèle : à suivre au banc de prod, pas de correctif dans ce lot.

## Ce que ce banc n'établit pas

- 12 questions jouées une fois : une erreur du modèle peut ne pas revenir, ou en cacher une autre.
- Le cerveau du banc est Mistral (`zai-glm-5-3`), comme pour la couche 1 ; la prod sert le même modèle chez Scaleway.
- La comparaison de coût avec la couche 1 porte sur des questions différentes.

## Rejeu de Q04 à Q07 après les retouches de l'outil (21/11, soir)

Règle : `results/multiversion/2026-11-21_apres_prepa_lot_a_rejeu/REGLE.md`. Tête `018a980e` (git propre), `src_v2_sha`
**48e853905c25** (retouches de 5236f4c6, C6), base servie en local, mêmes conditions, une fois. Sorties :
`../2026-11-21_apres_prepa_lot_a_rejeu/v2w__apres_prepa_lot_a.jsonl`. Verdicts de Claudette 1.

| | Avant (banc éclaireur) | Après (rejeu) | Point visé |
|---|---|---|---|
| Q04 TSI | « Banque épreuves CCINP : 33 écoles (dont Arts et Métiers) », faux | Claire lit le détail de 7 regroupements et dit des autres : « Autres regroupements, dont je n'ai pas lu le détail école par école » ; aucune école attribuée à tort. Restent : « donne accès à la quasi-totalité des écoles d'ingénieurs » (sans source) et la réserve d'Ingeni'Up (libellé sans la TSI) toujours omise | **corrigé** |
| Q05 ECG, BCE | « La prépa ECG prépare aussi aux concours [...] des ENS (D2) et (D1) », faux | plus aucun D1 ni D2 ; « sur les 18 programmes dont le document du ministère publie un nombre » ; « ce n'est pas la liste complète des écoles qui recrutent par la BCE » | **corrigé** |
| Q06 BCE ou Ecricome | « la BCE fédère 18 écoles » ; jugements de rang | « la BCE [...] réunit 18 écoles, dont les plus réputées ; Ecricome en réunit 5 » : la phrase de l'outil est reprise en bas (« Ces chiffres viennent du document [...] ») mais le chiffre de tête reste lu comme une liste d'écoles ; « banque commune d'épreuves », développement sans source | **non corrigé** (modèle) |
| Q07 MPSI ou PCSI | « PSI ou MPI, à condition de prendre l'option Sciences de l'ingénieur », faux pour la MPI | « MP sans condition ; PSI seulement si tu prends l'option Sciences de l'ingénieur en 2e période ; MPI sans condition d'option » : juste. Erreur neuve : « La PC est la seule 2e année accessible depuis la PCSI », que la puce suivante contredit (« La PSI est commune aux deux prépas ») | **corrigé**, une erreur neuve du modèle |

Coût du rejeu : **0,1811 USD facturés** (0,2819 estimés), la plus chère 0,077 USD facturés (Q04, 8 appels à `suites`) ;
plafond 0,35. Coût du lot au total : 0,6003 USD facturés sur 1,50.

Lecture d'ensemble : les deux retouches qui changent ce que l'outil dit (Q05, Q07) ont pris ; celle de Q04, consigne
dans le libellé à reprendre, a été suivie sur ce tirage (une seule fois : B653). Q06 et l'erreur neuve de Q07 viennent du
modèle sur une sortie juste : à suivre en prod avec B650 et B651.
