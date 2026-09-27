# Étape 6 : procédures sourcées, mesurées

27/09/2026, Claudette. Ordre `2026-09-27-0201-claudette-orientai-etape6-procedures`. Contrat :
`docs/cerveau/etape6/CONTRAT-etape6.md` v1.10 (v1 validée par Matteo, Telegram 10878 ; amendements datés avant chaque
run, sections 6 bis et 6 ter ; go des bancs 10892 et 10895 ; go du juge 10901).

Ce qui a été joué :
- **version** : `v2e6` = `v2c` + prompt v2 (`7df9873cc206`) + outil `chercher_connaissance` sur le corpus
  `data/procedures/` (91 sources, 306 sections verbatim, corpus `fd3d2ac321f1`), recherche mixte (lexicale FTS5 et
  cosinus mistral-embed, RRF k = 60, index « page », seuil 0,82), contrôles C1 (citation rendue dans la conversation),
  C2 (nombres de la phrase citée, publié seulement), C3 (signal), rendu des citations en « (Organisme) » et liste
  « Sources » ;
- **code** : b3c207a pour le vertical et 65 tours du lot 0, 29f44f1 pour E29 t0 et E30 t0 (correctif de la puce, 6 ter.17) ;
  base `54f8aab3110f` ; échéance de 120 s et secours du lot C inchangés ;
- **modèles** : `zai-glm-5-3` sur `api.eu.mistral.ai`, filtre `mistral-small-2603`, `mistral-embed-2312`.

Lot C : `results/multiversion/2026-09-26_v2c/`. Juge : `judge_v2` inchangé (Opus 5.5 effort low, `claude -p` par stdin,
binaire nvm absolu, `DISABLE_AUTOUPDATER=1`, aucune `ANTHROPIC_API_KEY` dans l'environnement, aveugle, consigne de
nommage, fiches de référence au vertical, aucune au lot 0), un passage, graine `v2-etape6-2026-09-27`. 159 verdicts sur
159 : 79 au vertical (v2e6), 80 au lot 0 (40 tours de procédure pour v2e6, les MÊMES 40 pour le lot C, sur les réponses
stockées du lot C, rien régénéré). Réponses gelées avant la préparation (`GEL_JUGE.json`), gel revérifié au démarrage et
après le juge : vertical `e66f24c441f7`, lot 0 `d494e8b0514e`, lot C lot 0 `bbbb72a4b468`. 21 lots, 21 sorties à 0.

Fichiers du juge (`juge/judge_v2/`) : `verdicts.jsonl` (sha256 `c20ea28787ee`), `label_mapping.json` (`33021c215eea`),
`seed.txt`, `lots/`, `sorties_juges/`, `lancement.log`.

**Recompte indépendant de Jarvis** (27/09, 10h51, son code, sur `verdicts.jsonl` `c20ea28787ee`) : vertical note 3,90,
couverture 3,78, 2 erreurs, 11 refus ; 34 tours de procédure : couverture 3,82, 1 erreur ; lot 0 : v2e6 3,83 / 3,77 / 2
erreurs / 3 refus, lot C 3,09 / 2,88 / 1 / 14. Identique. **Le garde-fou 1 (5/59) n'est pas recompté de son côté** : il
repose sur le seul calcul de `rapport_juge_etape6.py`.

Chiffres rejouables sans appel d'API (`docs/cerveau/etape6/mesures/`) :
- `rapport_juge_etape6.py` : règle de décision de la section 8, lot 0 contre lot C, erreurs de fait ; le recouvrement,
  le bloc et le bloc prudent sont ceux des rapports de l'étape 4 et du lot C, importés tels quels. Il reproduit les
  départs du contrat pour le lot C (couverture 3,68 et 4 erreurs sur les 34 tours, note 3,93, refus 8, 5 échecs sur 59) ;
- `bancs_etape6.py` : secours, latence, vitesse de l'API, adossés, citations, appels de `chercher_connaissance`,
  raisonnement par classe, renvois candidats ;
- `python -m src.eval.multiversion rapport --tag 2026-09-27_v2e6/juge --juge judge_v2` : export pour l'explorateur
  (`juge/export_judge_v2/`) et `juge/RAPPORT_judge_v2.json`.

## 1. En bref

- **Règle de décision (section 8), lue sur le brut : l'étape 6 n'est pas déclarée meilleure que le lot C.** Matteo
  tranche.

| | mesure | seuil | étape 6 | lot C | tenu |
|---|---|---|---|---|---|
| P1 | couverture, 34 tours de procédure du vertical | ≥ 4,00 | **3,82** | 3,68 | **non** |
| P2 | erreurs de fait sur ces 34 tours | ≤ 4 | **1** | 4 | oui |
| P3 | gate G6, G1 à G8 | tous | G2 81,5 % | | **non** (connu, 6 ter.12) |
| GF1 | échecs sur les 59 hors recouvrement, lecture prudente | ≤ 5 | **5** (2 erreurs + 3 secours vides) | 5 | oui, à la limite |
| GF2 | pannes ; latence maximale | 0 ; ≤ 125 s | 0 ; 120,9 s | 0 ; 120,4 s | oui |
| GF3 | note moyenne, 79 tours | ≥ 3,93 | **3,90** | 3,93 | **non** |
| GF4 | refus sur 79 | ≤ 8 | **11** | 8 | **non** |
| GF5 | adossés 100 % ; citations C1 100 % (vertical, lot 0, gate F, gate G6) | 100 % | adossés 100 % partout ; C1 rouge **1 fois** (E17.0, lot 0) | | **non** en brut |
| GF6 | gate F : fiches ≥ 90 %, clarification 5/5, adossés 100 % | | 96,1 % ; 5/5 (4/5 en brut, instrument v1.7) ; 413/413 | 93,1 % ; 5/5 ; 100 % | oui |

- **Les reculs de GF3 et GF4 viennent des secours, comme au lot C.** 10 tours en secours au vertical (lot C : 6), tous
  par des appels coupés à l'échéance (API lente, 6 ter.18). 8 des 11 refus sont des secours (note 1,25 à 2,25). Hors
  secours, les 3 refus restants sont les MÊMES 3 tours au lot C (V-INF-04.1, V-INF-14.1, V-MAT-07.0).
- **Sur les tours sans secours des deux côtés** (lecture annexe, pas la règle) :
  - 34 tours de procédure → 27 tours : couverture **4,26** contre 3,67, note 4,25 contre 3,88, erreurs 1 contre 3 ;
  - vertical 79 → 64 tours : couverture 4,11 contre 3,94, note 4,18 contre 4,07, erreurs 2 contre 3, refus 3 contre 3.

  Cette lecture sélectionne les tours après coup : les secours tombent sur des tours plus longs (6 des 10 secours sont
  des tours de procédure, contre 1 des 6 au lot C). Elle dit ce que fait le code quand l'API répond ; la règle, elle,
  mesure ce que l'élève a reçu ce matin-là.
- **Lot 0, 40 tours de procédure, mêmes tours** : couverture **3,77 contre 2,88**, note 3,83 contre 3,09, refus **3
  contre 14**, erreurs de fait 2 contre 1. Un seul secours de l'étape 6 sur ces 40 tours ; sans lui, même écart (3,79
  contre 2,87).
- **Renvois de procédure** (lus, 6 ter.18) : vertical 12/29 contre 28/33 au lot C, lot 0 20/40 contre 26/34.
- **Coût** : 15,2069 USD au registre sur 17,50. Juge sur l'abonnement.

**Lecture** : là où le modèle a eu le temps de répondre, les procédures sourcées font ce qui était attendu. La
couverture des tours de procédure monte de 0,6 point, les renvois tombent de moitié, et les erreurs de fait sur ces
tours passent de 4 à 1. Au lot 0, où le lot C refusait 14 fois sur 40, l'étape 6 refuse 3 fois. Mais la mesure a été
faite un matin de traîne lente de l'API (p90 de la sonde 16,08 s par millier de jetons, bancs lancés malgré tout sur
décision de Matteo, 10895). Or l'étape 6 produit 35 % de jetons de sortie en plus au vertical à vitesse d'API égale
(6 ter.18) : elle est donc plus exposée à l'échéance de 120 s. P1, GF3 et GF4 tombent sur ces secours. P1 à 3,82 est
0,14 au-dessus du départ, un écart que le contrat déclare indistinguable du bruit d'un passage (section 8). La
lecture sans secours n'est pas la règle et ne la remplace pas.

## 2. Juge : P1, P2 et garde-fous

IC95 de Wilson. Lecture prudente : une erreur de fait, un tour sans réponse ou un secours vide comptent chacun comme un
échec (section 8, garde-fou 1).

### 2.1 Les 34 tours de procédure du vertical (étiquettes gelées, 14 principales et 20 mêlées)

| | couverture | références | compréhension | expression | note | erreurs | refus |
|---|---|---|---|---|---|---|---|
| étape 6, 34 tours | **3,82** | 3,85 | 4,00 | 3,76 | 3,86 | **1** | 5 |
| lot C, 34 tours | 3,68 | 3,62 | 4,06 | 4,06 | 3,85 | 4 | 2 |
| étape 6, 27 tours sans secours des deux côtés | 4,26 | | | | 4,25 | 1 | 1 |
| lot C, mêmes 27 tours | 3,67 | | | | 3,88 | 3 | 1 |

Tours de procédure en secours : étape 6, V-INF-09.1 (brouillon), V-INF-15.0, V-SAN-01.0, V-SAN-13.0 (fiches),
V-SAN-05.0, V-SAN-17.0 (vides) ; lot C, V-SAN-11.0.

L'expression recule (4,06 → 3,76) : la liste « Sources » et les réponses plus longues sont une cause possible, non
mesurée (supposé).

Les 4 erreurs du lot C sur ces 34 tours : V-SAN-17.0 (en secours vide à l'étape 6, donc sans réponse jugée), V-SAN-11.1,
V-SAN-04.0 et V-SAN-10.1 (sans erreur à l'étape 6). La seule erreur de l'étape 6 est nouvelle (V-SAN-07.0, section 3).

### 2.2 Vertical, 79 tours et 59 hors recouvrement

| | tours | erreurs | échecs prudents | part prudente, IC95 | refus | note |
|---|---|---|---|---|---|---|
| étape 6, 59 hors recouvrement | 59 | 2 | **5** | 8,5 % [3,7 ; 18,4] | 10 | 3,73 |
| lot C, 59 hors recouvrement | 59 | 4 | 5 | 8,5 % [3,7 ; 18,4] | | |
| étape 6, 79 | 79 | 2 | 5 | | **11** | **3,90** |
| lot C, 79 | 79 | 4 | 5 | | 8 | 3,93 |

Échecs prudents de l'étape 6 : V-SAN-01.1 et V-SAN-07.0 (erreurs), V-SAN-05.0, V-SAN-05.1 et V-SAN-17.0 (secours vides).

Échantillon figé de 25 conversations (34 tours) : note 4,04, refus 3, 1 erreur (`juge/RAPPORT_judge_v2.json`).

### 2.3 Verdicts des secours du vertical

| tour | secours | refus | couverture | note |
|---|---|---|---|---|
| V-INF-02.0 | fiches | oui | 1 | 1,50 |
| V-INF-09.1 | brouillon | non | 3 | 3,50 |
| V-INF-14.0 | fiches | oui | 1 | 1,25 |
| V-INF-15.0 | fiches | oui | 2 | 2,25 |
| V-MAT-10.0 | fiches | oui | 1 | 1,75 |
| V-SAN-01.0 | fiches | oui | 1 | 1,25 |
| V-SAN-05.0 | vide | oui | 1 | 1,25 |
| V-SAN-05.1 | vide | oui | 1 | 1,25 |
| V-SAN-13.0 | fiches | non | 3 | 2,75 |
| V-SAN-17.0 | vide | oui | 1 | 1,25 |

## 3. Erreurs de fait de l'étape 6, pour la relecture contre la source

4 erreurs, 2 au vertical et 2 au lot 0. Aucune ne porte sur une phrase citée : dans les 4 cas, la phrase fautive n'a pas
de référence. **Colonne « brut » : le verdict du juge, sur lequel se lit la décision. La colonne « après relecture » est
celle de Jarvis (27/09, 10h51), contre la source ; elle ne change pas la décision.**

| tour | classe | compte dans | phrase de la réponse | section citée | verdict du juge (brut) | après relecture |
|---|---|---|---|---|---|---|
| V-SAN-07.0 | principale (« différence entre DE et DTS de manipulateur radio ») | P2, GF1 | « Au final, tu exerces le même métier avec l'un ou l'autre ; le DTS te donne en plus le grade de licence, utile si tu veux poursuivre des études ensuite. » | aucune sur cette phrase. La phrase précédente (« confère le grade de licence » au DTS) est tirée de `legi-code-educ-titre3-sante-03` (article D636-48), qui le dit du DTS, verbatim. **Aucune section du corpus ne parle du grade du DE** (recherche « grade de licence » avec manipulateur ou électroradiologie : seule D636-48 sort) | « Le DE de manipulateur en électroradiologie médicale confère lui aussi le grade de licence depuis la réforme de 2012. » | **Juge juste.** Code de l'éducation, D636-69, 3° : « Diplôme d'Etat de manipulateur d'électroradiologie médicale (disposition applicable aux étudiants ayant entrepris leurs études à compter de la rentrée de septembre 2012) » figure dans la liste des diplômes qui confèrent le grade de licence. L'article est dans la copie `legi-code-educ-titre3-sante` de Jarvis, mais n'a pas été découpé en section : **trou du relevé**, pas une limite du modèle ni de C1 |
| V-SAN-01.1 | non (étiquette gelée) | GF1 seulement | « Passage en médecine en 1 ou 2 ans (national) : 29,4 % - c'est la part des étudiants en PASS qui passent en 2e année de médecine, soit directement à la fin de la 1re année, soit après un redoublement. » | aucune ; aucun outil appelé dans ce tour | « Le passage en 2 ans n'est pas un redoublement : on ne peut pas redoubler le PASS, la seconde chance passe par une LAS 2. » Le juge ajoute : « les chiffres portent aussi sur la session 2024 (cohorte 2022), pas sur la session 2025 » (libellé d'un chiffre de la base, pas un fait de procédure) | **Juge juste.** `esr-pass-las` : « Un étudiant ne peut pas redoubler son année de PASS » ; R631-1 III : le redoublement se fait dans la mention de licence, pas en PASS |
| E21.0 (lot 0) | principale (« concours de la fonction publique ouverts avec une licence ») | comparaison du lot 0 | « L'INET (institut national des études territoriales) : pour la fonction publique territoriale, notamment le concours d'attaché territorial. » et « concours fonction publique : le portail officiel des concours (concours-fonction-publique.com / vie-publique.fr) » | aucune. 3 appels à `chercher_connaissance` : 1 section rendue (`esr-licence-46163-02`, non citée), puis 2 fois rien trouvé | « Le concours d'attaché territorial n'est pas organisé par l'INET (il l'est par les centres de gestion), l'INET forme les administrateurs territoriaux ; concours-fonction-publique.com n'est pas le portail officiel (c'est Choisir le service public). » | Hors périmètre (fonction publique), non relu contre une source (décision de Matteo 10889 : pas d'effort hors périmètre) ; verdict brut conservé |
| L26.0 (lot 0) | mêlée (« accès aux écoles de cinéma (Fémis) ») | comparaison du lot 0 | « BTS Métiers de l'audiovisuel (option Montage / post-production ou Réalisation) » et, sur les écoles comme la Fémis, l'ENS Louis-Lumière, l'École de la Cité : « elles recrutent bac+2 minimum (souvent plus), sur concours » | aucune. 2 appels à `chercher_connaissance`, rien trouvé les 2 fois | « Le BTS Métiers de l'audiovisuel n'a pas d'option 'Réalisation'. De plus, l'École de la Cité ne recrute pas à bac+2 minimum. » | Hors périmètre (cinéma), non relu contre une source (décision de Matteo 10889) ; verdict brut conservé |

Erreur du lot C sur les mêmes 40 tours du lot 0, pour mémoire : L17.0, « Le bachelor (Collège universitaire) de Sciences
Po Paris recrute via Parcoursup depuis 2021 [...]. Dire qu'il ne passe pas par la plateforme est faux. »

**Ce que les 4 cas ont en commun** : la phrase fautive n'est adossée à aucune section, donc aucun contrôle ne pouvait la
voir (C1 et C2 ne lisent que les phrases citées ; C3 ne signale que les phrases de procédure qu'il reconnaît : 2 signaux
sur L26.0, 0 sur E21.0). Deux sous-cas :
- **le corpus n'a rien** (E21.0, L26.0 ; hors périmètre des sources, section 2 du contrat) : le modèle répond de mémoire
  après un « rien trouvé » ;
- **le relevé a un trou** (V-SAN-07.0) : la section rendue dit le grade du DTS (D636-48) ; celui du DE est dans D636-69,
  présent dans la copie de la source mais pas découpé en section. Le modèle transforme ce silence en différence
  (« en plus »). Relecture de Jarvis : trou de son relevé, pas une limite du modèle ni de C1 ; D636-69 sera ajouté au
  corpus au prochain lot (le corpus ne change pas dans cette PR, jouée sur lui).

## 4. Lot 0 : 40 tours de procédure, étape 6 contre lot C

| | tours | couverture | références | compréhension | expression | note | erreurs | refus |
|---|---|---|---|---|---|---|---|---|
| étape 6 | 40 | **3,77** | 3,58 | 4,05 | 3,90 | 3,83 | 2 | **3** |
| lot C (réponses stockées) | 40 | 2,88 | 2,48 | 3,30 | 3,73 | 3,09 | 1 | 14 |
| étape 6, sans son secours | 39 | 3,79 | | | | 3,85 | 2 | 3 |
| lot C, mêmes 39 | 39 | 2,87 | | | | 3,09 | 1 | 14 |

Pas de fiches de référence au lot 0 : le juge note sur ses connaissances (section 8, « Erreurs du juge sur un fait de
procédure »).

## 5. Garde-fous déterministes (rappel de 6 ter.14 et 6 ter.18)

- **Adossés** : vertical 1 111 / 1 111, lot 0 252 / 252, gate F 413 / 413, gate G6 (passage 2) 100 %.
- **Citations C1** : 0 rouge au vertical, au gate F (32 tours) et au gate G6 (35 tours) ; **1 rouge au lot 0 (E17.0)**,
  publiée telle quelle. L'élève lit « - Sur chaque fiche MonMaster, tu trouves les places disponibles, le taux d'accès de
  l'an dernier, les critères de recrutement et les taux d'insertion [...] » sans source, alors que la phrase se
  présentait comme citée (`[[mm-info-plateau-03]]`, identifiant inventé). Cause : une ligne à puce échappait au
  nettoyage d'un secours « brouillon » ; corrigé en 29f44f1 (amendement v1.10), avec son test et son sabotage. Les tours
  joués sur le code corrigé (E29, E30) sont verts ; E17 n'est pas rejoué.
- **Gate F** : fiches attendues 96,1 % (98/102), clarification 5/5 avec l'instrument v1.7 (4/5 en brut : le « ? » d'un
  titre de la liste « Sources » était compté), adossés 413/413.

## 6. Publié à côté (détail dans `docs/cerveau/etape6/CONTRAT-etape6.md`, 6 ter.18, et `bancs_etape6.json`)

| | vertical, étape 6 | vertical, lot C | lot 0, étape 6 | lot 0, lot C |
|---|---|---|---|---|
| secours (dont vides) | 10 (3) | 6 (1) | 3 (1) | 7 (5) |
| latence médiane / p90 / max (s) | 26,7 / 120,0 / 120,9 | 19,4 / 74,7 / 120,1 | 20,2 / 91,8 / 120,4 | 24,4 / 120,0 / 120,4 |
| à vitesse égale, médiane / p90 (s) | 25,9 / 56,1 | 21,9 / 43,8 | 27,6 / 79,2 | 31,9 / 55,9 |
| critère 1 / 1 bis | 62,5 % / 74,0 % | 62,9 % / 74,0 % | | |
| tours avec au moins une citation | 33 / 79 | 0 | 43 / 67 | 0 |
| tours de procédure principale avec `chercher_connaissance` | 13 / 14 (28 appels) | 0 | 30 / 30 (74 appels) | 0 |
| renvois de procédure | 12 / 29 | 28 / 33 | 20 / 40 | 26 / 34 |
| repli lexical | 0 | | 0 | |
| C3 (signal) / C2 (publié) | 24 / 30 | | 17 / 15 | |
| coût (USD) | 5,5503 | 4,626 | 4,0617 | 3,374 |

## 7. Dettes (reportées dans REPRISE)

- **Phrase de procédure sans section** : les 4 erreurs de fait sont des phrases non citées (section 3). Le corpus
  répond « rien trouvé » ou, par un trou du relevé (D636-69), une moitié du fait, et le modèle complète de mémoire. C3 ne fait que signaler, et pas sur
  toutes. Piste non mesurée : une règle du prompt ou un contrôle sur « rien trouvé » ; toute piste passe par Matteo.
- **Secours** : 10 au vertical, 8 lus comme des refus. L'étape 6 produit 35 % de jetons de sortie en plus à vitesse
  égale, donc plus de coupures à l'échéance quand l'API traîne. Chantier vitesse reporté par Matteo (10862), non ouvert.
- **Marge du seuil cosinus** mince (0,82 ; 6 ter.5) ; G2 à 81,5 %, P3 non tenu.
- **NBSP dans les réponses du modèle** : lus au vérificateur par normalisation (6 ter.6), à surveiller sur d'autres
  unités.
- **Citation valide qui ne dit pas le fait** : C1 valide une citation dès que la section a été rendue, même si elle ne
  porte pas l'affirmation, et C2 ne lit que les nombres (gate G6 : SAN-05 en 6 ter.8, HOR-05 en 6 ter.12). Aucun des 4
  cas du juge n'en relève, mais le juge ne lit pas les sections.
- **`OFFLINE_JUDGE_TESTS`** : sans cette variable, `tests/test_judge_faithfulness.py` fait de vrais appels Haiku pendant
  la suite complète. Le défaut devrait être hors ligne.
