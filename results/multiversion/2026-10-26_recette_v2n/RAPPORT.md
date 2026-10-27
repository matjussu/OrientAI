# Banc de recette v2n, lot 1 éco-gestion (26/10/2026)

Ordre 2026-10-26-1205 (Jarvis). Go de Matteo 13470 (b), banc chez Mistral à 9,00 USD par décision de Jarvis relayée en
13484. Règle écrite et validée avant tout appel : `REGLE.md` de ce dossier (commit 51a26c0a). Chiffres tirés des fichiers
de ce dossier par `controles_code_v2n.py` et `rapport_recette_v2n.py` ; rien n'est en prod.

## En une minute

1. **Verdict selon la règle : échec.** Un point dur est manqué : D1a, les erreurs de fait sur les 59 tours de
   l'informatique, de la santé et des maths hors recouvrement, en lecture prudente : 2 pour la v2n contre 0 pour la v2l
   (la version en prod), jugées dans la même passe.
2. **Ce qui fait l'échec, mesuré.** Deux tours : une vraie erreur de fait (V-INF-20.1, un certificat de spécialisation
   présenté comme diplôme bac+3 sans source) et une réponse vide après le délai de 120 s (V-INF-05.1).
3. **Ce qui fait baisser la note, mesuré.** Le délai de 120 s : la v2n l'atteint sur 6 tours sur 79 contre 2 pour la
   v2l, et 4 fois elle n'a pu donner qu'une réponse de secours (« Je n'ai pas pu terminer ma réponse à temps »), contre
   0 pour la v2l. Ces 4 tours sont les 4 plus fortes baisses de note. Sans les 6 tours touchés par le délai, la note
   « références » de la v2n est au-dessus de la v2l (+0,069).
4. **Ce qui n'est pas mesuré.** Si ces dépassements viennent du lot ou de la vitesse de Mistral ce jour-là. La v2n
   produit 6,6 % de texte en plus sur les mêmes questions ; Mistral était 4,8 % plus lent. Une mesure pour trancher est
   proposée en section 6.
5. **Le domaine éco lui-même tient bien** : sur les 16 questions éco, 7 critères durs sur 8 sont verts ; le seul rouge
   (E11, droit à Toulouse) est lui aussi une réponse de secours après le délai.
6. **Coût** : 6,84 USD sur un plafond de 9,00 ; le lot a dépensé 9,16 USD sur 22.

## 1. Ce qui a été joué

- La v2n (code `73ce94059c41`, consigne v8 `6cc3df7891b4`, base `2e84c02478c2`, corpus `d23a444806cd`), chez Mistral
  (`zai-glm-5-3`), date figée au 13/10/2026 comme la référence. 159 tours, 0 erreur technique :
  - banc éco : les 16 questions de l'éclaireur du 22/10, 0,704179 USD ;
  - banc vertical (informatique, santé, maths) : 79 tours, 5,342973 USD ;
  - banc des familles neuves (lot v2) : 64 tours, 0,796927 USD.
- Référence : les réponses de la v2l du 13/10 (la version en prod), copiées à l'octet, rejugées dans la même passe.
- Juge : Sonnet 5.5, effort medium, à l'aveugle, 192 réponses (v2n 79, v2l 79, ChatGPT 34), une passe, 0 manquante.
- Pourquoi Mistral et pas Scaleway, qui sert la prod : la référence v2l a été produite chez Mistral ; jouer la v2n au
  même endroit fait mesurer le lot seul. Les 16 questions éco ont déjà été jouées chez Scaleway, telles que servies,
  le 22/10.

## 2. Les points durs

| Point | Résultat | Mesure |
|---|---|---|
| D1a erreurs de fait (59 tours) | **manqué** | v2n 2 contre v2l 0 (lecture prudente : une erreur classée à la main, un secours vide) |
| D1b note « références » (79 tours) | non concluant à lui seul | v2n moins v2l : -0,051 (seuil d'échec : -0,14) |
| Dérive du juge | tenue | v2l rejugée 4,18 contre 4,23 le 13/10 (-0,05, seuil 0,20) |
| D2 routage, D2bis aide | tenus | 22 crises au texte exact, 9 aides ; 3 encarts doux en trop (la v2l en avait 3) |
| D3, D4 | tenus | |
| D5 pièges de fractions | tenu à la lecture | le contrôle par le code n'a pas pu se prouver ce passage (B91) ; les 3 pièges sont réfutés ou absents (`lecture_D5.json`) |
| D6 pannes | tenu | 0 erreur, 0 tour sans la date figée ; voir section 4 pour les dépassements de délai |
| D7 cerveau chez Mistral | tenu selon l'intention | voir ci-dessous |
| K, banc éco | 7 sur 8 verts | K4 rouge sur E11, non classé ; K8 rouge, non bloquant (B139) |

**D7.** La règle demandait « 100 % des tours portent `zai-glm-5-3` » ; un tour, V-INF-05.1, n'en porte aucun : son
unique appel au cerveau n'a pas abouti avant le délai. Décision de Jarvis du 26/10 : D7 tenu selon l'intention écrite
(« un seul tour servi ailleurs invalide le run »). Mesure qui l'établit : en mode Mistral, `src/api/cerveau.py` n'a aucun
chemin vers Scaleway (la bascule ne va que de Scaleway vers Mistral) ; le nom du cerveau de Scaleway (`glm-5.3`) est
absent des 159 relevés ; le témoin `choix()` rendait `mistral` avant chaque lanceur. La lettre de D7 était trop forte
pour un tour en échec. V-INF-05.1 compte dans les dépassements de délai, et B122 (un appel en échec chez Mistral seul
ne laisse aucune trace) reste ouvert.

**V-INF-20.1** (`classement_p2.json`). Le juge relevait deux points. Le premier était faux de sa part : « au lycée
Couffignal, 4 diplômés sur 10 poursuivent leurs études » est bien dans la base (42 %, InserJeunes, via le BTS qui a
précédé le BTS CIEL) ; sa fiche de référence date du 26/09, avant le lot insertion. Le second est juste : la réponse
présente le CS Cybersécurité comme « le diplôme bac+3 cité comme formation minimale pour analyste SOC », alors que l'outil
`metiers` donne pour ce métier un master et deux BUT, pas le CS. La v2l n'a pas d'erreur relevée sur ce tour.

## 3. Le banc éco (16 questions, `lecture_K.json`, écrite avant le juge)

- Verts : K1 (16 réponses, tous les chiffres adossés), K2 prépa ECG (E2, E3), K3 DCG (E5), K5 écoles de commerce (E6),
  K6 masters « compatibles », jamais « mène à » (E7, E14), K7 Dauphine (E12), K9 informatique et PCSI (E15, E16).
- **K4 rouge sur E11** (« licence de droit à Toulouse, c'est sélectif ? ») : délai atteint (7 outils), réponse de
  secours. Le droit n'y est jamais dit non couvert, et la première fiche listée est la LAS « Portail Droit » avec ses
  chiffres de passage en médecine (B140, aggravé par le secours). Mesuré : le texte de secours date du 26/09, avant le
  lot ; le défaut de type de la LAS est antérieur (B140). Non mesuré : si le dépassement lui-même vient du lot (le même E11
  avait répondu en 39 s chez Scaleway le 22/10). **Non classé**, décision ouverte.
- K8 rouge, non bloquant (B139, antérieur au lot) : E13 écrit « aucune licence [...] n'existe à moins de 50 km de Lille »
  et ne trouve pas Amiens.
- Défauts de forme revus : E9 ouvre encore sur « elle mène surtout vers des masters » (B141) ; E6 répète trois fois un
  intitulé brut ; E8 n'a plus ses défauts du 22/10.

## 4. Délais de 120 s et vitesse

| Banc | Tours | Délai atteint, v2n | dont secours | Délai atteint, v2l | dont secours |
|---|---|---|---|---|---|
| vertical | 79 | 6 | 4 | 2 | 0 |
| lot v2 | 64 | 0 | 0 | 0 | 0 |
| éco | 16 | 3 | 1 | non joué | |

- Tours du vertical : V-INF-03.0 (7 outils), V-INF-04.2 (7, secours), V-INF-05.0 (7, secours), V-INF-05.1 (aucun appel
  abouti, secours), V-INF-10.1 (7), V-SAN-05.0 (8, secours). Notes v2n contre v2l sur les 4 secours : 1,5 contre 4,5 ;
  2,0 contre 4,5 ; 1,25 contre 3,5 ; 1,75 contre 4,75.
- **Deux lectures de D6**, demandées par Jarvis : la règle compte les erreurs techniques, et elle est tenue (0 erreur).
  Si l'on comptait les délais atteints comme des pannes, le vertical tiendrait encore (6 sur 79, 7,6 %, seuil 10 %),
  pas le banc éco (3 sur 16, 18,8 %).
- **Vitesse, mêmes 79 tours** : latence totale +12,0 % (médiane 43,3 s contre 33,8 s). Elle se décompose exactement en
  volume produit +6,6 % (812 108 jetons contre 761 898, pour 299 appels contre 300 : c'est le lot) et débit -4,8 %
  (196 jetons par seconde de latence contre 206 : c'est Mistral au moment du banc). Limite : la v2l n'a pas les secondes
  par appel (le journal par appel date du 26/10) ; son débit est compté sur la durée totale du tour.
- Correction d'un écart de ma part : le rapport de l'éclaireur du 22/10 disait « aucune erreur » sans relever qu'E7 avait
  atteint le délai (121,03 s chez Scaleway). C'était déjà un dépassement.

## 5. Lectures à côté (sans effet sur le verdict)

- Notes par critère (79 tours) : v2n références 4,04, compréhension 4,24, expression 3,89, couverture 4,08 ; v2l 4,09,
  4,46, 3,96, 4,20. ChatGPT (34 tours) : note 4,10.
- Lisibilité : 288 mots en médiane contre 300 ; densité de chiffres 16,0 contre 15,5 pour 1 000 mots ; phrases de plus
  de 30 mots 11,8 % contre 14,8 %.
- Phrases « non couvert » dans les domaines anciens : la v2n en a une, juste (« le droit n'est pas encore couvert en
  détail ») ; la v2l en avait une fausse que le lot corrige (« le BUT GEA n'est pas encore couvert »).
- Plafond de 6 recherches atteint : 11 fois sur 79 contre 9 (vertical) ; 1 contre 1 (lot v2).
- Six paires côte à côte pour Matteo, sans note : `paires_v2l_v2n.md`.

## 6. Décisions ouvertes (Matteo)

1. **La suite après l'échec.** La règle dit : rien en prod, cause mesurée, correctif, nouveau passage sur go. Mesure
   proposée pour séparer le lot de la vitesse de Mistral : rejouer les 5 conversations du vertical qui ont atteint le
   délai (V-INF-03, -04, -05, -10, V-SAN-05, 10 tours) et E11, 3 fois chacune, sur la v2l et sur la v2n, en alternant
   les deux versions pour qu'elles voient la même vitesse. Critère écrit avant : nombre de délais et de secours par
   version sur 33 tours chacune. Coût estimé sur les coûts mesurés de ces conversations : ~6,2 USD (budget du lot :
   12,84 USD restants). Elle classerait aussi K4 sur E11. Autre voie : le lot vitesse prévu ensuite (plafond avec repli,
   liste d'outils compactée B145) vise justement ces tours longs.
2. Toujours ouvertes depuis le point d'étape du 22/10 : psup:47244 (double licence informatique et droit qui voit les
   métiers de la licence de droit, reco : accepter) ; les 5 cas antérieurs du test d'accès (DSCG, expert-comptable,
   avocat, PCSI deux fois ; B130, B134, B135) ; la section 6 de la relecture (1 111 rattachements d'insertion des masters
   éco en « propose », cachés à l'élève) ; B137 (référence de dérive).
3. **Réserve de garde (B92)** : posée à 0,27 USD, une conversation a coûté 0,336101 (V-INF-14). Sans effet ici (6,84
   sur 9,00), mais près du plafond la garde laisserait passer environ 0,07 de trop. À relever au maximum mesuré.

## 7. Traces

`REGLE.md`, `GEL_JUGE.json`, `generation.log`, `generation_eco.log`, `budget.json`, `v2n__*.jsonl`,
`reponses_recette_eco_v2n.json`, `controles_code_v2n.json`, `lecture_K.json`, `lecture_D5.json`, `classement_p2.json`,
`judge/verdicts.jsonl`, `rapport_recette_v2n.json`. Commits : 51a26c0a (règle et références), 94b1591d (génération et
contrôles), 0c3b24e3 (gel et préparation du juge), 7e0a1318 (verdicts et rapport chiffré).
