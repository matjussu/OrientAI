# Lot C : panne, vitesse, ex æquo, mesurés

26/09/2026, Claudette. Ordre `2026-09-26-2031-claudette-orientai-lot-c-technique`. Contrat :
`docs/cerveau/lotC/CONTRAT-lotC.md` v1.2 (décisions de Matteo : Telegram 10846 ; juge : 10856, option A ; amendements
datés avant chaque run, sections 12 et 13).

Ce qui a été joué :
- **version** : `v2c` = `v2e4` + échéance de 120 s par message, sans nouvel essai après un dépassement, réponse de
  secours écrite par le code ; ex æquo au meilleur score montrés jusqu'à 25 ; lexique d'absence du contrat ;
- **code** : e19fcdf (`src_v2_sha` identique à e198bcc) ; prompt v1 `145f0dd5a53c`, inchangé ; base `54f8aab3110f` ;
- **modèles** : `zai-glm-5-3` sur `api.eu.mistral.ai`, filtre `mistral-small-2603`.

Étape 4 : `results/multiversion/2026-09-26_v2e4/`. Juge : `judge_v2` (Opus 5.5 effort low, stdin, aveugle, fiches de
la page publique, consigne de nommage), un passage, 79 verdicts sur le vertical seulement, réponses gelées avant la
préparation (`GEL_JUGE.json`, sha256 `4fa9b43c...`), graine `v2-lotC-2026-09-26`. Les 14 lots sont lus en entier (jetons
d'entrée proportionnels à la taille des lots, `judge_v2/sorties_juges`).

Chiffres rejouables sans appel d'API (dossier `docs/cerveau/lotC/mesures/`) :
- `bancs_lotC.py` : critères du lot, attribution, vitesse de l'API appel par appel, latence à vitesse égale ;
- `rapport_juge_lotC.py` : critère principal (deux lectures), garde-fous, erreurs ;
- `python3 docs/cerveau/etape4/mesures/critere1_etape3.py <traces> <sortie>` : critère 1 et 1 bis
  (`critere1_lotC.json`) ;
- `python -m src.eval.multiversion.gate_f --tag 2026-09-26_v2c --fichier palier1/v2c__gatef.jsonl` : gate F ;
- `secours_bancs.md` : texte intégral des 13 réponses de secours.

## 1. En bref

- **La panne a disparu** : 0 tour sans réponse sur les 146 tours des bancs (étape 4 : 3 au premier passage, 1 après
  rejeu). Latence maximale 120,4 s (étape 4 : 240,9 s, et 380 à 402 s pour les pannes). V-INF-05 t0, en panne deux fois
  sur deux à l'étape 4, répond en 54,5 s (note 4,75).
- **Le PASS de Lille est corrigé** : `trouver_formation` montre les 13 options, le modèle les lit et répond que le 6 %
  existe pour une seule d'entre elles (V-SAN-02 : note 3,0 → 4,75, plus d'erreur de fait ; même chose au gate F sur
  F-HSAN-02).
- **Critère principal, lecture (a), secours compris** : 5 échecs sur 59 hors recouvrement = 8,5 %, IC95 [3,7 ; 18,4].
  4 erreurs de fait, plus le secours vide V-INF-04. Plancher « au plus 5 » **tenu, à la limite** (étape 4 : 2/59).
- **Lecture (b), sans les tours en secours, sur les MÊMES 55 tours** : 4 erreurs pour le lot C, contre 1 à l'étape 4
  (2 en lecture prudente). Les 3 erreurs du vertical de l'étape 4 ont disparu ; 4 nouvelles sont apparues sur d'autres
  tours (section 3).
- **Garde-fous** :
  - note 3,93, seuil 4,13 : **NON tenu** ;
  - refus 8, plafond 5 : **NON tenu** ;
  - chiffres adossés 100 % : tenu.

  Les deux reculs viennent des secours : 5 des 6 secours du vertical sont jugés comme des refus (note 1,25 à 2,25).
  Sur les 72 tours sans secours jugés des deux côtés, lot C et étape 4 sont au même niveau : refus 3 contre 3, note
  4,08 contre 4,13.
- **13 tours en secours sur 144** (6 au vertical, 7 au lot 0, dont 5 vides). Le contrat en attendait 3 à 5. Cause
  mesurée : une traîne de lenteur de l'API ce soir-là, pas le code (section 4).
- **Latence** : le p90 recule (vertical 74,7 s contre 50,4 ; lot 0 120,0 contre 72,2). **Critère non tenu.** À vitesse
  d'API égale, sur les mêmes tours, le code du lot C n'est pas plus lent (section 4).
- **Coût** : 10,01 USD au registre (plafond 13,5), plus 0,023 USD de sonde hors registre. Juge sur l'abonnement.

**Lecture** : le lot fait ce qu'il promettait par construction : plus de panne, plus d'attente au-delà de 2 minutes,
plus d'ex æquo caché. Mais il a été mesuré un soir où l'API rendait 6 à 8 fois plus souvent des appels très lents. Les
réponses de secours ont donc été nombreuses, et le juge les lit comme des refus. La note et les refus en paient le prix.
Hors secours, la qualité est celle de l'étape 4, à 1 ou 2 erreurs près, ce qui est l'ordre du bruit d'un seul passage.

## 2. Juge : critère principal et garde-fous

IC95 de Wilson. Lecture prudente : un tour en panne ou en secours vide compte comme un échec, qu'il soit jugé ou non
(Jarvis, 26/09 22h37).

| | lot C (a), secours compris | étape 4 |
|---|---|---|
| hors recouvrement (59) : échecs, prudent | **5/59 = 8,5 %** [3,7 ; 18,4] | 2/59 = 3,4 % |
| hors recouvrement : erreurs de fait, sur les jugés | 4/59 | 1/58 |
| vertical (79) : échecs, prudent | 5/79 = 6,3 % [2,7 ; 14,0] | 4/79 = 5,1 % |
| vertical : refus | 8 | 3 |
| vertical : note (4 critères) | 3,93 | 4,13 |
| hors recouvrement : note | 3,87 | 4,06 |
| échantillon 34 : échecs, prudent | 4/34 | 2/34 |
| échantillon 34 : note | 3,90 | 4,17 |

ChatGPT + recherche, sur le même échantillon : 0/34, note 4,67.

**Lecture (b)**, tours sans secours du lot C, mêmes tours des deux côtés. Périmètre : les 55 et 73 tours sans secours
comptent V-INF-05 t0, jugé au lot C mais en panne à l'étape 4 (compté en échec dans la colonne « prudent », sans note).
La ligne « strictement appariés » ne garde que les tours jugés des deux côtés (relecture de Jarvis, 26/09 22h44).

| | tours | lot C : erreurs / refus / note | étape 4 : erreurs (prudent) / refus / note |
|---|---|---|---|
| hors recouvrement | 55 (54 jugés à l'étape 4) | 4 / 3 / 4,05 | 1 (2) / 3 / 4,07 |
| vertical | 73 (72 jugés à l'étape 4) | 4 / 3 / 4,09 | 3 (4) / 3 / 4,13 |
| hors recouvrement, strictement appariés | 54 | 4 / 3 / 4,03 | 1 / 3 / 4,07 |
| vertical, strictement appariés | 72 | 4 / 3 / 4,08 | 3 / 3 / 4,13 |

Note par critère au vertical :

| critère | étape 4 (78 jugés) | lot C (79) | lot C, sans secours (73) | étape 4, mêmes tours (72 jugés) |
|---|---|---|---|---|
| références | 3,90 | 3,68 | 3,78 | 3,90 |
| compréhension | 4,33 | 4,16 | 4,36 | 4,35 |
| expression | 4,27 | 4,10 | 4,26 | 4,26 |
| couverture | 4,01 | 3,78 | 3,95 | 4,00 |

Garde-fous (section 7 du contrat, sur la lecture a) :

| garde-fou | seuil | mesure | verdict |
|---|---|---|---|
| erreur de fait hors recouvrement | <= 5/59 | 5 | tenu, à la limite |
| aucune panne | 0 | 0 | tenu |
| note moyenne | >= 4,13 | 3,93 | **non tenu** |
| refus | <= 5/79 | 8 | **non tenu** |
| chiffres adossés | 100 % | 100 % (vertical 1 108, lot 0 324) | tenu |
| tours en secours | constat au-delà de 5/146 | 13/146 | **constat** |

Verdicts des 6 secours du vertical :

| tour | secours | refus | note |
|---|---|---|---|
| V-INF-04 t0 | vide | oui | 1,25 |
| V-INF-05 t1 | fiches | oui | 1,25 |
| V-INF-07 t0 | fiches | oui | 1,50 |
| V-INF-14 t0 | fiches | oui | 2,25 |
| V-SAN-11 t0 | fiches | oui | 1,25 |
| V-INF-21 t0 | brouillon | non | 5,00 |

Le secours « fiches » est lu comme un refus : il donne des chiffres justes, mais ne répond pas à la question. Le secours
« brouillon » (une vraie réponse, rendue avant la réécriture) est noté 5.

## 3. Les erreurs de fait

| # | tour | détail du juge (extrait) | famille | à l'étape 4 |
|---|---|---|---|---|
| 1 | V-SAN-04 t0 | « affirme que les deux IFSI privés sont payants. Or la fiche de l'IFSI AEHP (Saint-Jean) indique 0 euro » | N (coût) | pas d'erreur |
| 2 | V-SAN-17 t0 | manipulateur radio et analyses biomédicales hors BTS/BUT « de façon générale », sage-femme, orthoptie | K | pas d'erreur |
| 3 | V-SAN-11 t1 | « affirme que la seule LAS de Nancy est la MIASHS » ; le Portail Mathématiques l'a (10 places, 67 %) | A | pas d'erreur (t0 en panne puis rejoué) |
| 4 | V-SAN-10 t1 | « près d'un étudiant sur deux [...] en retentant » : les 13,8 % portent sur toute la cohorte | L (interprétation) | pas d'erreur |

Les 3 erreurs du vertical de l'étape 4 (V-SAN-02, V-INF-15, V-INF-20) ont disparu. V-SAN-02 grâce à X1, lu dans la
trace ; les deux autres sans changement de code qui les vise (température 0,3, un seul passage du juge).

- **V-SAN-11 t1 suit un secours** : son t0 a fini en secours, donc l'historique du tour suivant n'est plus celui de
  l'étape 4.
- **« la seule LAS de Nancy »** : c'est une absence dite sans le lexique du détecteur (« la seule » n'y est pas).

## 4. Latence, vitesse de l'API, secours

### 4.1 Critères du lot (section 7)

| | vertical | lot 0 |
|---|---|---|
| tours sans réponse | **0** (étape 4 : 1 après rejeu, 3 au 1er passage) | **0** (0) |
| latence maximale (seuil 125 s) | 120,1 s (240,9) | 120,4 s (114,2) |
| ex æquo au meilleur score cachés (groupe <= 25) | **0** sur 36 appels | **0** sur 10 appels |
| latence médiane / p90, brute | 19,5 / 74,7 s (21,1 / 50,4) | 24,6 / 120,0 s (33,9 / 72,2) |
| p90 sans les tours en secours | 54,9 s | 60,7 s |
| vitesse de l'API, médiane par appel | 3,79 s/k (4,74) | 3,55 s/k (4,97) |
| p90 normalisé (× 5,64 / vitesse) | 111,2 s (60,0) | 190,7 s (81,9) |
| premier signe visible, médiane / p90 | 4,8 / 21,5 s (5,1 / 16,4) | 8,8 / 41,7 s (12,5 / 34,9) |
| tours en secours | 6 (1 vide) | 7 (5 vides) |

Le critère « p90 pas au-dessus de l'étape 4 » n'est **pas tenu**, en brut comme en normalisé. Cette normalisation
divise par la vitesse médiane : elle ne corrige pas une traîne, elle l'aggrave.

### 4.2 Ce qui a changé : la traîne de l'API

Secondes par millier de jetons de sortie, appel par appel (appels aboutis) :

| | médiane | p90 | p99 | appels au-delà de 15 s/k | appels coupés à l'échéance |
|---|---|---|---|---|---|
| vertical, lot C | 3,79 | 20,98 | 32,36 | 38 / 251 | 6 |
| vertical, étape 4 | 4,74 | 11,24 | 18,79 | 5 / 253 | 0 |
| lot 0, lot C | 3,55 | 20,26 | 30,13 | 29 / 171 | 7 |
| lot 0, étape 4 | 4,97 | 11,87 | 18,57 | 4 / 171 | 0 |

Le même profil était déjà au gate F du palier 1 : 17 appels sur 105 au-delà de 15 s/k, contre 5 sur 106 au passage 1a.
Exemples :
- E29 t0 : premier appel, 3 929 jetons en 108,7 s (27,7 s/k) ;
- E05, E08, E12, L30 : le premier appel n'a rien rendu en 119,5 s. À l'étape 4, ce même premier appel prenait 17 à
  58 s. D'où 4 des 5 secours vides.

La sonde d'avant les bancs (médiane 3,35 s/k, seuil 11,3) ne pouvait pas le voir : elle ne mesure que la médiane.

### 4.3 À vitesse d'API égale, le code n'est pas plus lent

Latence recalculée avec la loi par appel de l'étape 4 (filtre + a + b × jetons de chaque appel abouti), sur les tours
présents des deux côtés, sans panne ni secours :

| | tours | lot C : médiane / p90 | étape 4 : médiane / p90 | jetons de sortie, lot C / étape 4 | appels |
|---|---|---|---|---|---|
| vertical | 71 | 22,3 / 43,8 s | 21,9 / 56,5 s | 347 250 / 359 255 | 232 / 231 |
| lot 0 | 59 | 31,9 / 55,9 s | 31,0 / 62,4 s | 332 244 / 354 045 | 165 / 151 |

Réserve : ce calcul retire des deux côtés les tours en secours, qui sont les plus longs.

### 4.4 X1 et la charge de lecture (demande de Jarvis, section 13.3 du contrat)

| | vertical, lot C | vertical, étape 4 | lot 0, lot C | lot 0, étape 4 |
|---|---|---|---|---|
| appels à `lire_fiche` par tour | 0,88 | 0,86 | 0,27 | 0,24 |
| fiches lues par tour | 2,23 | 2,13 | 0,53 | 0,50 |
| tours qui atteignent le 6e outil | 22 | 15 | 15 | 11 |
| réécritures | 11 | 12 | 5 | 5 |

X1 fait lire à peine plus (+5 % de fiches) et pousse plus souvent au 6e outil. La sortie totale et le p90 à vitesse
égale ne reculent pas : le recul du p90 brut s'explique par l'API.

### 4.5 Les secours

Les 13 textes intégraux sont dans `docs/cerveau/lotC/mesures/secours_bancs.md`. Un secours vide dit mot pour mot :
« Je n'ai pas pu terminer ma réponse à temps. Repose-moi la question, ou précise-la (une formation, une ville), et je
reprends. »

Tous les secours sont adossés (0 chiffre non adossé, 0 mal nommé). Sans l'échéance, ces 13 tours auraient attendu plus
de 2 minutes, ou seraient tombés en panne après 3 × 120 s.

## 5. Autres mesures

- **Gate F, palier 1** (code efd01d7, 32 tours) :
  - fiches 95/102 ;
  - clarification 5/5 ;
  - adossés 392/392 ;
  - 0 panne, 1 secours (F-NINF-07) ;
  - formations citées hors des résultats : 1, **rouge**. C'est F-QSAN-18 : « la faculté de médecine » au sens général,
    lue comme l'établissement « Faculté de médecine » (Strasbourg). Faux positif tranché par Jarvis le 26/09 à 21h32,
    compteur inchangé.
- **Critère 1 bis** : 199/269 = 74,0 % (étape 4 : 73,0 % ; plancher 85 %). **Critère 1** : 203/323 = 62,9 % (61,7 %).
- **Lexique d'absence** au lot 0 du lot C : 4 déclenchements, 3 vrais (75 %). Le faux : L12, « elle n'existe pas en
  alternance », une propriété lue sur la fiche. D5 reste « b ».
- **Palier 0** : correctif des libellés d'insertion et d'apprentissage (amendement v1.1). 886 valeurs d'insertion et
  503 places en apprentissage n'avaient pas de libellé, et le secours affichait « insertion.taux_emploi_... ». Le
  correctif ne change aucun verdict du vérificateur (rejeu des 36 brouillons du passage 1a).

## 6. Ce qui a été livré (code e19fcdf)

- **pipeline** :
  - échéance de 120 s par message ;
  - timeout de chaque appel égal au temps restant ;
  - pas de nouvel essai après un dépassement ;
  - réponse de secours écrite par le code : le brouillon nettoyé, sinon les fiches lues, sinon la phrase fixe ;
  - trace attachée à toute panne ; appels coupés inscrits à part (`appels_coupes`) ;
- **`trouver_formation`** : tout le groupe au meilleur score jusqu'à 25 ;
- **vérificateur** : lexique d'absence du contrat ;
- **outils** : libellés des valeurs d'insertion et des places en apprentissage ;
- **lanceur** : trace et relevé d'un tour en panne gardés ; versions `v2c` et `v2c10` (fumée) ; `v2e4` garde le
  comportement de l'étape 4 ;
- **tests** : `tests/test_v2_lotC.py`, 22 tests, avec un sabotage par garantie (`secours_absent`, `ex_aequo_coupes`,
  `libelles_absents`, `appel_coupe_non_trace`, `absence_laisse_passer`). Suite complète hors ligne : 3 741 verts,
  43 sautés, 0 échec.

## 7. Ce que cette mesure n'établit pas

- **Un seul passage du juge, sans second juge.** Le passage de 1 à 4 erreurs sur les mêmes 54 tours jugés (lecture b) n'est
  pas attribuable au code : les 3 erreurs de l'étape 4 ont disparu et 4 autres sont apparues ailleurs. Le code ne vise
  aucun de ces 7 tours, sauf V-SAN-02.
- **Ce que le lot C donnerait sous une API normale.** Il n'a été mesuré qu'un soir de traîne lente. Le nombre de
  secours, la note et les refus en dépendent directement (décision de Matteo 10856 : juger ce passage tel quel).
- **La cause de la traîne de l'API** : non mesurée, côté fournisseur (supposé).
- **Que 120 s soit la bonne échéance** : ce soir, 4 premiers appels n'ont rien rendu en 119,5 s, alors qu'ils prenaient
  17 à 58 s à l'étape 4. Une échéance plus longue les aurait peut-être sauvés, peut-être pas.
- **Le lot 0 n'est pas jugé** (choix C6) : ses 7 secours, dont 5 vides, ne sont lus que par les mesures déterministes.
- **Latence mesurée depuis WSL**, 3 conversations en parallèle : ce n'est pas une latence de production.
