# Faisabilité v2m « clarté » (ordre 2026-10-14-0930, Claudette, 14/10/2026)

Lecture seule : aucun appel payant, rien en prod, ni le prompt ni le code ne sont modifiés. Back lu à `22443da5`
(main), front lu à `fb1ca08` (main de `OrientAI_Platform`, version servie), sans checkout : `git show fb1ca08:<chemin>`.
Corpus : réponses archivées du banc v2l (`results/multiversion/2026-10-13_recette_v2l/`, 79 tours du vertical), avec la
copie v2i et ChatGPT du même dossier pour comparer.

Mesures rejouables, sans modèle :
- `docs/v2/mesures/clarte_v2m.py` produit `clarte_v2m.json`. Il porte 15 témoins (un détecteur à zéro doit savoir voir
  ce qu'il cherche) et rend le détail tour par tour.
- `docs/v2/mesures/latence_v2l.py` produit `latence_v2l.txt`.

Pour le front : les références `fichier:ligne` viennent d'une lecture à `fb1ca08` faite par un sous-agent. J'en ai
vérifié trois à la main :
- `Message.tsx:239-240` (remark-gfm branché) ;
- `schemas.ts:153-157` (schéma `done`) ;
- `crisis.ts:12-17`.

Les autres sont relevées, pas relues par moi.

Synthèse, un point par ligne (le détail suit) :

| Point | Faisable | Coût | Risque principal |
|---|---|---|---|
| 1. Totaux et proportions par le code | oui | moyen (code + prompt + rejeu) | une hypothèse cachée dans un total (tarif d'une année répété) |
| 2. Tableaux | oui, déjà rendus par le front | faible (prompt + CSS) | tableau du modèle : chiffres lus par le vérificateur, mais débordement mobile |
| 3. Citations en numéros et pastilles | oui | moyen (back + front ensemble) | doublon actuel texte/pied ; contrat de trame à étendre |
| 4. Fiches désignées en cartes | déjà en prod | nul | 21 réponses sur 79 sans bloc |
| 5. Banc qui mesure la clarté | oui | moyen (nouvelle rubrique, bruit à mesurer) | rubrique neuve sans mesure de bruit ; marge 0,14 caduque |
| 6. Latence | partiellement | faible à fort selon le levier | le modèle raisonne 7 fois plus qu'il n'écrit ; seul levier fort = hors lot |

## 1. Totaux et proportions calculés par le code (D1)

**Le verrou est double : la consigne interdit le calcul, et le vérificateur retire un calcul du modèle.**

- **Consigne** : `docs/cerveau/v2/prompt_conseiller_v7_1.txt:22` dit « Tu ne calcules pas de nouveaux chiffres à partir
  d'eux ».
- **Vérificateur** : un nombre ne passe que s'il est porté par une valeur rendue par un outil, à tolérance près.
  `_porteurs`, `src/v2/verificateur.py:231-236`, avec la tolérance de `src/eval/battery/numbers.py:45` : 0,5 € et 0,51
  point.
- **Mesure sur V-INF-05.1, le 1er brouillon** (trace `verifications[0].non_adosses`) :
  - le modèle a bien écrit « soit environ 850 € pour les 3 ans », ainsi que des écarts de 25 000 € et 30 000 € ;
  - les trois montants sont relevés non adossés, puis la réécriture les retire ;
  - la réponse finale ne donne aucun total : c'est le défaut D1 de la revue.
- **Chiffres non adossés des 1ers brouillons v2l** : 18 en euros, 15 effectifs, 5 fractions (`latence_v2l.txt`,
  partie 2). Tous ne sont pas des calculs : la part de calculs n'est pas comptée.

**Où produire un chiffre calculé.** Toute valeur rendue par un outil entre dans `etat.valeurs`
(`src/v2/pipeline.py:142`) avec une unité, un identifiant, une clé et un libellé (`_valeurs_structurees`,
`src/v2/outils.py:1810`). Un chiffre calculé qui suit ce chemin est adossé comme les autres, sans changer le
vérificateur. Deux options :

- **(a) Un outil `calculer`** : le modèle demande une somme, un produit ou un ratio sur des valeurs DÉJÀ rendues
  (identifiant + clé), avec un nombre d'années explicite.
  - Le code vérifie que chaque opérande est dans `etat.valeurs`, calcule, puis rend la valeur avec un libellé qui dit
    l'opération (« total sur 3 ans : droits d'inscription et CVEC 2026-2027, tarif d'une année répété »).
  - Avantage : générique, et le modèle choisit ce qui répond à la question.
  - Coût : un outil de plus au catalogue, donc à tester comme les autres (test d'accès, banc éclaireur, méthode
    08/10).
- **(b) Des dérivations fixes dans `lire_fiche` et `comparer`** : une table fermée de paires de notions, par exemple
  coût annuel × durée, ou poursuivants / (poursuivants + sortants). Chaque ligne de la table est relue comme une règle.
  - Avantage : rien à décider par le modèle.
  - Limite mesurée : la durée n'est pas dans la base hors des 82 fiches de CS (`src/v2/outils.py:1377-1380`, B30).
    Le « 3 ans » d'une licence serait une constante écrite, à sourcer.

**Exemple V-INF-05.1** (trace du tour, sortie de `lire_fiche`) :
- valeurs rendues : `psup:23855` droits d'inscription annuels 178 €, CVEC 105 €, coût total du cycle EPITA
  (`psup:48341`) 30 260 €, coût total du cycle Efrei (`psup:30824`) 26 500 € ;
- 3 × (178 + 105) = 849 € est calculable par (a) ou par (b) ;
- les droits de master ne sont pas une valeur structurée : ils sont dans une section de `chercher_connaissance`, sans
  valeur dans `etat.valeurs`. Le total sur 5 ans n'est donc pas calculable sans une donnée de plus ;
- les montants par année de l'EPITA (10 400 €, 9 900 €) que le modèle a écrits ne sont pas des valeurs de la base non
  plus (relevés non adossés au même brouillon).

**Compatibilité avec le contrôle des libellés.**
- `mal_nommes` rejette un montant dont le libellé dit « du cycle » si la phrase dit « par an », et l'inverse
  (`verificateur.py:437-441`).
- Les mentions de période reconnues sont fermées : `_PAR_AN` et `_CYCLE`, `verificateur.py:303-304`. « au total » y
  est, « sur 3 ans » n'y est pas.
- Un total calculé doit donc porter un libellé et une phrase compatibles avec ces listes, ou les listes s'étendre. À
  rejouer sur les archives avant le code (méthode B93).

**Proportions.**
- Effectifs adossés dans les réponses finales v2l : 97, dans 39 réponses sur 79. Le plus fréquent est
  `candidats_ont_postule` (66). Comptage : `verification_finale.adosses` des 79 traces.
- Une proportion calculée par le code (« 72 % ont poursuivi ») passerait par le même chemin, en unité `pct`.
- Le vérificateur sait déjà adosser une fraction dite à l'oral (« 7 sur 10 ») à un pourcentage (`_fraction_adossee`,
  `verificateur.py:214-223`).

**Ce qui change, au total :**
- la consigne (ligne 22 à réécrire en « cite les totaux et proportions rendus par l'outil, n'en calcule aucun
  toi-même ») ;
- un outil ou une table de dérivations ;
- les tests et leviers de falsification (règle 9) : un total faux doit rougir.

**Risque :** un total qui cache une hypothèse, comme le tarif d'une année répété sur trois ans. Le libellé doit la
dire. Sans cela, on retrouve le défaut relevé chez ChatGPT : des totaux estimés présentés comme sûrs.

## 2. Tableaux (D2)

**Mesure, script `clarte_v2m.py` :**
- v2l : 0 tableau sur 79 réponses ;
- v2i : 10 sur 79 ;
- ChatGPT : 3 sur 34.

Le détecteur est celui du back (`designation.tableaux`, `src/v2/designation.py:150-165`). Ses deux témoins sont verts,
donc le zéro est un vrai zéro.

**Ce que fait le front :**
- **Rendu** : react-markdown 10.1.0 avec remark-gfm 4.0.1, branché dans le rendu d'une réponse
  (`Message.tsx:239-240`, vérifié). Un `| a | b |` sort en `<table>`. C'est mesuré par un rendu SSR des deux versions
  du lockfile, avec un témoin sans le plugin qui ne rend pas de table.
- **Débordement** : aucun conteneur `overflow-x` autour d'une table markdown. Seul le tableau des blocs en a un
  (`FormationsBlocs.tsx:220-226`). Sur téléphone, un tableau large déborde : c'est déduit du CSS, non vérifié en rendu.
- **Masquage R7** : un tableau du modèle qui porte un marqueur `[[psup:...]]` est masqué et remplacé par le bloc du code
  (`Message.tsx:289-316`, `forme/decouper.ts:14-45`). Le back envoie ces rangs dans `tableaux_remplaces`, rempli par
  `tableaux_designes` (`src/v2/designation.py:168-171`, `src/v2/pipeline.py:905`, `src/api/forme.py:160`).
- **`tableaux_designes` à 0 sur 79** : c'est l'effet du zéro tableau, pas un défaut du champ.

**Vérificateur :**
- les chiffres d'un tableau sont lus, y compris les nombres nus de cellule, avec l'unité de l'en-tête
  (`table_numbers`, `src/eval/battery/numbers.py:92`) ;
- une ligne de tableau fautive est retirée ligne à ligne (`_ligne_tableau_fautive`, `verificateur.py:674`) ;
- en revanche, `_periode_du_montant` ne sépare pas les montants d'une ligne de tableau (`verificateur.py:395`) : toute
  la ligne compte, à surveiller pour des colonnes « par an » et « total ».

**`ComparisonTable` :**
- seul `structured/StructuredAnswer.tsx:13` l'importe, rendu seulement si une trame `type:"structured"` arrive
  (`home-chat.tsx:212-224`) ;
- 0 trame `structured` dans les 72 tours réels v2f et dans les vecteurs SSE v2 des fixtures de `fb1ca08`. C'est du code
  mort pour le v2.
- Ses props (`options`, `criteria[{label, values, sources}]`, `narrative-schemas.ts:50-62`) ne correspondent à aucune
  trame actuelle.

**Le tableau du code existe déjà.** La trame `formations` choisit `tableau` à partir de 6 formations d'une plateforme
(`src/api/forme.py:117-122`, `SEUIL_TABLEAU = 6`) : tableau triable, groupé à partir de 20.

Calcul sur les désignations des 79 traces v2l, sans relire la base (donc borne haute) : 18 blocs en tableau, 30 en
liste (3 chiffres au plus par formation, `LISTE_MAX_CHIFFRES`), 11 fiches seules, 21 réponses sans bloc.

Une comparaison de 2 à 5 formations est donc une liste aujourd'hui. Abaisser le seuil, ou donner la forme `tableau`
quand la question compare, est un changement du back seul.

**Questions de comparaison.**
- Mon motif lexical (`COMPARAISON` dans le script) en trouve 13 sur 79. La revue en compte environ 32 : le motif est
  trop étroit.
- Les tags du banc ne servent pas (« comparaison » sur 4 tours).
- Pour un contrôle de banc, il faut une étiquette posée à la main sur les 79 tours, comme un champ du banc. Gratuit,
  mais c'est une décision de lecture (charte).

**Faisable, coût faible :**
- une consigne de tableau ;
- un conteneur défilant pour `table` dans `MarkdownTexte` (`Message.tsx:241`, sur le modèle de
  `FormationsBlocs.tsx:220`).

Choix à faire : tableau écrit par le modèle (vérifié ligne à ligne) ou bloc du code avec seuil abaissé (aucun chiffre
du modèle, mais seulement des notions de fiche, pas de critères libres comme « suite d'études »).

## 3. Citations (D6)

**Où naît « (Service-public.fr) ».**
- `rendre_citations` (`src/v2/verificateur.py:844-891`, décision E6-4 = a, Matteo 10878) remplace chaque `[[id]]` de
  section par le nom de l'organisme entre parenthèses (une fois par phrase).
- Il ajoute un bloc « Sources : » en fin de texte, une ligne par page : `ligne_source_procedure`,
  `verificateur.py:836-841`.
- Le front reçoit donc le texte déjà rendu.

**Mesure** (`clarte_v2m.py`, organismes extraits de `data/procedures/sources.json`) :

| | citations entre parenthèses | bloc Sources |
|---|---|---|
| v2l | 40 réponses sur 79 | 57 |
| v2i | 32 | 51 |
| ChatGPT | 0 | 0 |

**D'où vient « (Clairière) ».**
- Deux sources du corpus de procédures ont l'organisme « Clairière » : `clairiere-fonctionnement` et
  `clairiere-reperes`, sans URL (`data/procedures/sources.json` ; sections dans `docs/v2/corpus/ajouts_v2.py:39-45`).
- `rendre_citations` les traite comme les autres, donc « (Clairière) » dans le texte, et `ligne_source_procedure`
  les liste sans lien.
- 5 réponses sur 79, toutes avec `clairiere-reperes` dans `sources_procedures` : V-INF-09.0, V-INF-09.1, V-INF-17.0,
  V-SAN-19.1, V-SAN-20.0.
- Correctif local : ne pas citer une source d'organisme Clairière (le fait reste, la parenthèse part). Coût faible,
  back seul.

**Ce que le front fait des sources aujourd'hui :**
- il lit la trame `sources` (`schemas.ts:135-138`) et l'affiche en pied « Textes officiels : » ou « Fiches
  consultées : » (`forme/TextesOfficiels.tsx:24-78`) ;
- il ne lit ni `done.citations` ni `done.sources`. Le schéma `done` ne garde que `latency_ms` et `verification`
  (`schemas.ts:153-157`, vérifié) : zod retire les autres clés sans erreur ;
- le texte n'est pas parsé : le bloc « Sources : » et les parenthèses s'affichent tels quels, et une page de procédure
  peut donc apparaître deux fois (texte et pied).

**Ce qu'il faudrait pour des numéros et des pastilles :**
- **back** : `rendre_citations` rend un marqueur neutre par source, par exemple `[1]`, au lieu de « (Organisme) ». Il
  ne colle plus le bloc « Sources : » au texte et envoie la liste numérotée dans une trame, par exemple `sources` ou un
  champ `done` ;
- **front** : un rendu du marqueur en exposant cliquable dans `MarkdownTexte`, les pastilles sous la réponse, la liste
  repliée ;
- les deux se livrent ensemble : un front ancien recevant `[1]` l'afficherait en clair, et un back ancien garde les
  parenthèses.
- Le vérificateur n'est pas touché : il lit le texte avec ses marqueurs `[[...]]`, avant le rendu.
- **Coût moyen**, avec un contrat de trame (version de trame, comme la v1.2 du panneau).

## 4. Fiches désignées : cartes à l'élève

**C'est déjà en prod.**
- Le back retire les marqueurs `[[psup:...]]` du texte (`des.retirer`, `src/v2/pipeline.py:910`) et construit la
  trame `formations` depuis `designees` (`src/api/forme.py:125-160`, envoyée par `src/api/v2.py:508-511`, avant le
  texte).
- Le front ne lit jamais `designees` ni `[[...]]`. Il affiche la trame `formations` (`FormationsBlocs`,
  `Message.tsx:153-154`) :
  - une carte (1 formation), une liste ou un tableau triable ;
  - chaque formation avec son nom, son établissement et sa commune, ses chiffres sourcés (lien de source quand il
    existe) et « Enregistrer » ;
  - le nom ouvre le panneau de fiche (`GET /api/v2/fiches`).
- La promesse de la consigne (`prompt_conseiller_v7_1.txt:68`, « l'élève verra sa fiche officielle ») est donc tenue
  quand le modèle désigne : 58 réponses v2l sur 79 ont au moins une désignation, médiane 2.
- Les 21 autres n'ont aucun bloc (questions de procédure ou panoramas, à vérifier tour par tour).

**Limite :** en liste, 3 chiffres au plus par formation (`LISTE_MAX_CHIFFRES`, `forme.py:32`). « Inutile de recopier
tous ses chiffres » suppose que l'élève ouvre la fiche pour le reste.

## 5. Banc : ce que note le juge et ce qui est calculable

**Grille actuelle :**
- `RUBRIC`, `src/eval/battery/judge.py:35-64`, reprise mot pour mot par `juge_d.py`, `juge_e.py` et
  `multiversion/juge.py` ;
- quatre notes de 1 à 5, sans pondération entre elles :
  - **références** (`judge.py:40-44`) : « 5 = les bonnes références, précises, avec chiffres utiles », « 3 =
    correctes mais génériques ou incomplètes », plafond à 2 sans référence concrète ;
  - **couverture** (`judge.py:49`) : « 5 = répond pleinement ».
- La règle de banc ne rend dure que « références » (D1b, `REGLE.md:47` du banc v2l, marge 0,14). Compréhension,
  expression et couverture sont lues à côté (`REGLE.md:66`).

**Mesure du même juge sur la même passe** (`judge/verdicts.jsonl`, moyennes) :

| | références | expression | couverture |
|---|---|---|---|
| v2l | 4,11 | 4,09 | 4,20 |
| v2i | 3,90 | 3,94 | 3,92 |
| ChatGPT | 3,82 | 4,03 | 4,26 |

La note « expression » ne sépare pas v2l de ChatGPT (4,09 contre 4,03), alors que la revue de clarté les sépare
nettement. Elle ne voit pas les défauts D1 à D9. 17 commentaires sur 79 du juge parlent de longueur pour v2l (motif
`long|dense|charg|lourd`).

**Ce qu'implique « répond à la question posée » :**
- une rubrique neuve, en constante séparée (par exemple `RUBRIC_V2M`), car `RUBRIC` sert aux autres juges et à
  `tests/test_juge_d.py` ;
- v2i (ou la référence choisie) rejugée sous la nouvelle rubrique dans la même passe ;
- la marge de 0,14 (mesurée sur Opus low avec l'ancienne rubrique, `docs/v2/mesures/bruit_juge_references.txt`) ne vaut
  plus : il faut mesurer le bruit de la nouvelle rubrique (double passe sur les mêmes réponses) avant de figer un seuil ;
- le juge tourne sur abonnement, mais un juge et un rejugement demandent un go (CLAUDE.md, section 6).

**Contrôles calculables par le code**, valeurs sur les 79 réponses v2l (contre v2i, puis ChatGPT 34) :

| Contrôle | v2l | v2i | ChatGPT | Note |
|---|---|---|---|---|
| mots, médiane (corps, sans le bloc Sources) | 300 | 383 | 321 | |
| 1re phrase, mots, médiane | 31 | 16 | 22,5 | la v7.1 a allongé la 1re phrase |
| 1re phrase de plus de 25 mots | 59 | 18 | 16 | |
| gras dans la 1re phrase | 2 | 7 | 33 | |
| chiffres contrôlés par réponse, médiane | 12 | 10 | 6,5 | extracteur du vérificateur |
| réponses avec une phrase de 3 chiffres ou plus | 51 | 48 | 18 | |
| réponses avec un sigle non expliqué | 76 | 79 | 34 | liste brute, voir le JSON (BUT 29, IUT 21, L1 18, BTS 16, PASS 15) |
| « mes sources », « sa fiche », « ma base »... | 45 (73 fois) | 46 (93) | 0 | revue : 35 avec « mes sources » seul |
| tiret long | 60 | 74 | 23 | |
| tableau | 0 | 10 | 3 | |
| tableau sur question de comparaison | 0 sur 13 | 3 sur 13 | 1 sur 8 | motif trop étroit, voir 2 |
| consigne de choix | 5 | 14 | 25 | revue : 16 ; motif plus étroit que la lecture |
| définition du taux d'accès répétée | 36 | 49 | 2 | revue : 33 |
| citation entre parenthèses | 40 | 32 | 0 | revue : 39 |
| « Clairière » cité | 5 | 0 | 0 | |
| bloc Sources | 57 | 51 | 0 | |

Corrélations de rang, sur les 79 tours v2l :
- longueur et étapes de recherche : 0,57 (revue : 0,6) ;
- longueur et longueur de la question : 0,50 (revue : 0,4).

Les définitions de mot ne sont pas les mêmes.

**Robustesse des contrôles :**
- **Robustes** (structure, sans interprétation) : longueur, 1re phrase, gras, chiffres par phrase, méta, tirets,
  tableau, citations, Clairière, bloc Sources. Ils peuvent être durs.
- **Approximatifs** (listes fermées, à relire) : sigles non expliqués, consignes de choix, définition répétée.
  - Ils se lisent à côté, ou deviennent durs après relecture des cas trouvés.
  - Pour les sigles, il faut une liste de sigles admis sans explication : décision de charte, car BUT et BTS sont-ils
    du jargon pour un lycéen ?
- **Comparaison** : il faut une étiquette par tour dans le banc, pas un motif.

## 6. Latence

**Répartition du temps** (`latence_v2l.txt`, 79 tours v2l ; entre parenthèses, la copie v2i) :
- total, médiane : 33,8 s (27,7 s) ; p90 : 86,5 s (76,7 s) ;
- part du temps « cerveau et vérification » :
  - appels au modèle qui demandent des outils : 33 % (42 %) ;
  - **1re écriture de la réponse : 54 % (47 %)** ;
  - réécritures : 10 % (9 %) ;
  - exécution des outils : 1 % ;
  - vérificateur et orchestration (résidu) : 2 % ;
- filtre d'entrée : 0,6 s en médiane.

**Ce qui pilote la durée :**
- la 1re écriture dure en proportion de son raisonnement (Spearman 0,96) plus que de son texte (0,66) ;
- le modèle raisonne 7 fois plus qu'il n'écrit (médiane 13 870 caractères de raisonnement pour 1 881 de texte) ;
- sur le tour entier : total et raisonnement total 0,91, total et mots de la réponse 0,67 ;
- par quartile de longueur de réponse : 18,8 s, 30,0 s, 39,5 s, 73,9 s.

C'est une corrélation : une question difficile allonge à la fois la recherche, le raisonnement et la réponse.

**Réécritures :**
- 30 tours sur 79 en ont au moins une (18 sur 78 en v2i), pour 353 s au total ;
- déclencheur principal : chiffres non adossés (21 tours). Les totaux calculés par le modèle en font partie (V-INF-05.1,
  point 1).

**Leviers :**
- **Réduire les réécritures** (environ 10 % du temps) :
  - totaux par le code (point 1) ;
  - faux relevés connus (B88, B89).
  - Coût faible à moyen.
- **Consigne « brève sur ce qui ne répond pas »** : effet attendu par la corrélation longueur/latence. C'est supposé,
  à mesurer au banc v2m, pas établi.
- **`reasoning_effort`** : déjà essayé.
  - « none » est refusé par l'API pour `zai-glm-5-3` ; « low » est accepté, mais le raisonnement AUGMENTE (× 1,24) et
    la latence normalisée ne baisse pas. Il n'a pas été retenu (Matteo 10821, `docs/cerveau/etape4/CONTRAT-etape4.md`,
    section 15.5).
  - La prod n'envoie pas ce paramètre (`src/api/v2.py:313`).
- **Envoi progressif du texte** :
  - aujourd'hui, le texte part en une seule trame `token`, après vérification (`src/api/v2.py:512`). L'élève voit les
    étapes pendant l'attente (trames `etape`), puis la réponse d'un bloc ;
  - streamer le texte avant la vérification casserait la garantie « rien d'affiché qui n'est pas vérifié ». Ce n'est
    pas proposé ici.
- **Autre modèle ou fournisseur** : seul levier fort, hors du lot. C'est un banc de modèles à lui seul
  (`docs/cerveau/lotC/CONTRAT-lotC.md`, section 3.3).
