# Lot 2, cadrage vitesse : faire répondre Claire plus vite

Ordre 2026-12-02-2234 (Jarvis), lot 2 du plan A, « capacité, vitesse et prix ». Claudette 1, 02-03/12/2026.
**Aucun code du moteur modifié, aucun appel payant.** Lecture du journal Railway du 01/12 (copie versionnée par le lot
de lecture du 02/12), des phrases d'attente relevées par le pont du site, du code de `main` (fbefc4a6), et des branches
et rapports des chantiers vitesse précédents.

Dossier : `docs/vitesse/lot4/`. Le lot 3 vit sur la branche non fusionnée `feat/vitesse-lot3` (`docs/vitesse/lot3/`) :
ce dossier prend le numéro suivant pour ne pas le recouvrir le jour où elle serait fusionnée.

Fichiers :
- `mesures/extraire_attente.py` : extrait les phrases d'attente des journaux du pont (sur ce PC seulement, B807) et les
  relie aux tours du journal ; sa sortie versionnée, `mesures/attente-reliees.json` (64 tours reliés, 2 questions du
  pont sans tour : `orphelins`).
- `mesures/ventilation.py` : tous les chiffres de ce document, `python3 -I ventilation.py > ventilation.txt` ;
  `mesures/ventilation.txt` : sa sortie, avec la liste de chaque appel classé, pour relecture.

Vocabulaire : un **tour** est une question de l'élève ; un **appel** est un aller-retour avec le modèle (GLM 5.3 chez
Mistral) ; un appel de **recherche** finit en demandant des outils, un appel de **rédaction** finit par le texte. Un tour
**propre** n'a eu ni panne chez Mistral, ni bascule, ni coupure (57 tours sur 83) : seuls ceux-là servent aux rejeux,
les autres mêlent l'architecture et la panne, traitée par l'ordre 2103 (`docs/fiabilite/lot2-secours/CONCEPTION.md`).
Un tour **long** dure 143 s ou plus (le T de l'option C de #381).

## 0. Résumé pour Matteo

Ce qui rend Claire lente, c'est le modèle qui réfléchit avant chaque recherche et avant d'écrire : 86 % du temps d'une
question ordinaire. Le reste du moteur (recherches dans la base, vérification) pèse 3 %. On ne peut pas demander à
GLM chez Mistral de moins réfléchir : il refuse « pas de réflexion », et « peu » réfléchit autant que le défaut (mesuré
le 26/10).

Les options, avec le temps gagné sur les questions du 01/12 sans panne (question ordinaire médiane : 41 s ; questions
longues : 154 s) :

- **A. Lancer toutes les recherches ensemble, puis écrire** : 0 à 4 s en médiane. La plupart des recherches faites en
  second dépendent de la première (lire les fiches qu'elle a trouvées, chercher plus large quand elle ne trouve rien).
  Déjà essayée le 02/11 : plus lente que la prod (73 s contre 61 s).
- **B. Un seul aller-retour** : jusqu'à 18 s en médiane sur le papier, mais il faut alors que le code devine les
  recherches, ce qu'il ne sait faire qu'une fois sur quatre (mesuré le 27/10). La version qui marchait (18 s) écrivait
  de mémoire, et tu l'as écartée le 02/11 (14049).
- **C. Écrire tôt** (le texte s'affiche pendant qu'il s'écrit) : 3 s en médiane, 6 s pour les plus longues. Rien à
  craindre sur la vérité, mais peu de gain : le modèle réfléchit d'abord, et n'écrit le texte qu'à la fin.
- **D. Un chercheur rapide** : un petit modèle qui ne réfléchit pas choisit les recherches, GLM garde la rédaction, avec
  le droit de chercher encore s'il lui manque quelque chose. **16 s en médiane (41 à 29 s), 70 s sur les questions
  longues (154 à 85 s)**, et 43 % de coût en moins. Ce n'est qu'une estimation : on ne sait pas encore si le petit
  modèle choisit d'aussi bonnes recherches.

**Ma recommandation : D**, mesurée par étapes. On vérifie d'abord, pour environ 15 centimes, si le petit modèle choisit les mêmes
recherches que GLM. Ensuite seulement, on code D, avec un interrupteur, et on le passe à un banc d'éclaireur
(1 à 2 USD) avant toute prod. **C** vient ensuite, en chantier à part, parce qu'il touche aussi le site.

## 1. Déjà fait ailleurs ?

Lu en entier par deux lectures déléguées (branches `feat/archi-un-coup` et `feat/vitesse-lot3`, lots 1 et 2 sur
`main`, rapports de `~/projets/clairiere/ref/`). Les chiffres porteurs ci-dessous ont été relus à leur source.

| Piste | Mesuré | Verdict | Référence |
|---|---|---|---|
| Liste d'outils compactée | -14 % de coût, 0 s | en prod depuis la v2p (26/10) | `ref/vitesse-cout-2026-10-26/RAPPORT.md` ; `docs/vitesse/lot1/RAPPORT-lot-vitesse.md` |
| Grouper les recherches par la consigne | déjà demandé par la consigne v7.1, suivi dans 13 appels sur 23 | « rien de plus à gagner par la consigne » | `ref/vitesse-cout-2026-10-26/RAPPORT.md` |
| Plafond de réflexion avec repli | 16 réponses hors délai contre 2 chez Mistral | rejeté (v2o) | `docs/vitesse/lot1/RAPPORT-lot-vitesse.md` ; `PLAFOND_ACTIF = False`, `src/v2/pipeline.py` |
| Réflexion `low`, `none`, préfixe chez Mistral | `none` refusé (400), `low` réfléchit autant que le défaut (3 000 jetons sur 3 000) | aucun réglage ne marche chez Mistral | `docs/vitesse/lot1/sondes/repli_mistral.json`, `prefixe_mistral.json` |
| Sans réflexion au 1er appel (v2q, Scaleway) | -11,34 s hors échéances, -6,42 s au 1er appel ; mais 20 tours où le 1er appel répond sans chercher (0 en prod), `</think>` servi 3 fois ; références -0,152 (-0,02 à débit normal) | rejeté (13649 à 13651 : « fin des réglages du modèle pour la vitesse ») | `results/multiversion/2026-10-27_banc_v2q/RAPPORT.md` ; BACKLOG l. 662 |
| Moins d'appels par une règle du code | borne haute 17 % ; le 1er appel n'est devinable par une règle que 28 % du temps | non construit | `docs/vitesse/lot2/RAPPORT-analyse-vitesse-2.md`, `mesures/recherches_evidentes.txt` |
| Outils qui décident à la place du modèle (lot 3, M1 à M5) | réflexion à 85 % de la prod (seuil 80 %), +32 % au 1er appel en santé | éclaireur rouge, branche non fusionnée (14119, 03/11 : « la recherche de vitesse a basculé sur le choix du modèle ») | `feat/vitesse-lot3`, `results/multiversion/2026-10-30_eclaireur_l3/RAPPORT.md` ; `qg/content/decisions.json` |
| « Un coup » avec réflexion (A1 : plan, recherches, rédaction) | 73,0 s contre 60,8 s pour la prod v2t (12 questions) | plus lent, écarté | `feat/archi-un-coup`, `results/un_coup/2026-11-02_eclaireur_a/temps.txt` |
| « Un coup » sans réflexion (A2) | 18,0 s contre 60,8 s ; faits de mémoire sous une citation | écarté à la lecture (14049 : généralités et erreurs) | même fichier ; `docs/un_coup/rapport/LECTURE-36-reponses.md` |
| Combo plan GLM, rédaction Flash | 45,4 s contre 63,0 s ; l'appel de décision pèse 197 s sur 462 | non retenu (14107 à 14115) | `feat/archi-un-coup`, `docs/un_coup/combo/RAPPORT.md` |
| Changer de modèle (Flash, Large 4) | Flash 16,4 s mais moins bon ; Large 4 sans écart de temps sur les mêmes 14 questions (53,4 contre 53,7 s) et moins bon que GLM (125 paires) | GLM gardé (QG, 05/11 et 07/11) | `ref/analyse-large4-2026-11-05/RAPPORT.md` |
| Texte envoyé au fil de l'eau | premier mot avancé de 4 s en médiane, sur 166 tours de Large 4 (estimé sur traces, jamais construit) | reporté « après le choix du modèle » | `ref/analyse-large4-2026-11-05/RAPPORT.md` |
| Recherches exécutées en parallèle par le code | jamais mesuré | | |

**Pourquoi les brouillons sont restés des brouillons.** `feat/vitesse-lot3` : décision 14119 du 03/11, le banc commun
(environ 12 USD) abandonné quand la piste a basculé sur le choix du modèle. `feat/archi-un-coup` (PR #306, brouillon,
711 commits de retard) : aucune décision ne la ferme ; A2 écarté sur la qualité (14049), le combo par le coût de son
appel de décision, Large 4 par la qualité. Elle reste citée comme « moins d'allers-retours » dans le plan du 02/12.

**Ce que l'historique apprend à ce cadrage :**
1. Tout ce qui retire de la réflexion à la **rédaction** a fait écrire de mémoire (A2, Flash). La rédaction doit
   garder sa réflexion.
2. Retirer la réflexion d'un appel de **recherche** a fait gagner du temps sans faute de fait (v2q : D1a, 7 contre 7).
   Le défaut était autre : le même modèle, sans réflexion, répondait sans chercher et laissait passer son raisonnement.
   C'est un défaut de **rôle**, pas de vitesse. L'option D le retire par construction (section 3.4).
3. Grouper par la consigne est épuisé. Il reste les mécanismes : qui choisit les recherches, et quand le texte part.

## 2. Où part le temps, appel par appel (journal du 01/12)

Source : `mesures/ventilation.txt`, sections 1 à 3 bis. Le temps de réflexion d'un appel est estimé : premier octet +
jetons de réflexion divisés par le débit de l'appel (le journal ne date pas la fin de la réflexion). La latence médiane
« sans incident » de 56 s du rapport du 02/12 portait sur les 61 tours sans bascule, coupés et appels perdus compris ;
les 52 tours propres ordinaires d'ici ont une médiane de 41 s.

### 2.1 Questions ordinaires (52 tours propres, moins de 143 s)

| | |
|---|---|
| Latence | médiane **41,2 s**, p90 99,2 s |
| Appels au cerveau par tour | médiane 3 (2 recherches et 1 rédaction), p90 4 |
| Outils par appel de recherche | 1,95 en moyenne : le modèle groupe déjà |
| Part du temps : appels de recherche | **42,5 %**, dont réflexion **40,0 %** |
| Part du temps : rédaction | **53,2 %**, dont réflexion **46,0 %** et texte **7,2 %** |
| Part du temps : filtre | 1,2 % |
| Part du temps : outils, vérificateur, réseau | **3,0 %** |
| Un appel de recherche | médiane 8,8 s, p90 23,3 s ; 89 % de sa sortie est de la réflexion |
| Une rédaction | médiane 24,0 s, p90 57,3 s ; 81 % de réflexion ; texte : 611 jetons, **3,2 s** en médiane |

**86 % du temps d'une question ordinaire est de la réflexion du modèle.** Les outils et le vérificateur pèsent 3 % :
les exécuter en parallèle ferait gagner moins d'une seconde (reste médian 1,03 s par tour, rapport du 02/12, section 2).

### 2.2 Questions longues sans panne (5 tours propres, 143 s ou plus)

Médiane 153,9 s. Même répartition : recherches 44,8 % (réflexion 43,7 %), rédaction 53,3 % (réflexion 49,1 %, texte
4,1 %). Ce qui change, c'est la **quantité** de réflexion : un appel de recherche dure 19,3 s en médiane (96 % de
réflexion), une rédaction 76,3 s (11 601 jetons, dont 94 % de réflexion).

### 2.3 Les 6 questions larges : toutes passées par une panne, mais leurs recherches pèsent déjà lourd

Aucune n'est propre (section 3 bis de `ventilation.txt`). Avant la panne, leurs appels de recherche ont réfléchi :

| Tour | Durée de ses appels de recherche aboutis | Jetons de réflexion | Suite |
|---|---|---|---|
| n=12 | 41 s | 5 849 | muet chez Mistral, Scaleway coupé à 210 s |
| n=14 | 28 s | 4 589 | lent chez Mistral, Scaleway coupé |
| n=20 | 77 s (Scaleway) | 5 812 | répondu à 198 s |
| n=59 | 66 s | 4 573 | lent, Scaleway répond à 191 s |
| n=62 | aucun | 0 | un seul appel de rédaction qui écrit 210 s sans finir |
| n=64 | **119 s** | **19 780** | rédaction coupée à 210 s |

Sur 5 des 6, le temps de réflexion des recherches (28 à 119 s) aurait laissé à la rédaction le temps de finir. n=62
est un emballement de rédaction : aucune architecture de recherche n'y change rien, c'est l'option C de #381.

### 2.4 Les recherches en série : lesquelles auraient pu partir avec la première ?

49 appels de recherche de rang 2 ou plus, dans les 44 tours propres qui ont leurs phrases d'attente. Classement par les
mots des phrases (règle écrite dans `classer_appels`, relisible appel par appel dans `ventilation.txt`, section 3) :

| Genre | Appels | Durée médiane | Exemple |
|---|---|---|---|
| **suite** d'un résultat (lire les fiches trouvées, « de cette formation », relancer après un résultat vide) | **24** | 8,7 s | « Je lis 5 fiches » après « 7 formations trouvées » |
| **nouvelle** recherche, indépendante | 9 | 12,6 s | « Je cherche dans les procédures officielles : l'admission » |
| **mixte** | 7 | 11,7 s | « Je lis 3 fiches » et « Je cherche les formations LAS STAPS » |
| **muet** (aucune phrase rattachée) | 9 | 6,3 s | profil répété, erreur, ou phrase manquée par le pont |

**La plupart des recherches en série dépendent de la précédente.** Le classement est mécanique et SUPPOSÉ quant à la
dépendance réelle ; il n'a pas de second lecteur.

## 3. Les architectures, rejouées sur le papier

Méthode (`ventilation.py`, section 4) : chaque rejeu retire ou raccourcit des appels **mesurés** du 01/12 et garde les
autres tels quels. Il suppose que la réponse ne change pas, et que les appels gardés durent ce qu'ils ont duré : ce sont
des bornes, pas des prédictions.

| Architecture | Ordinaires (52) : médiane | gain médian / p90 | Longs (5) : médiane | gain médian |
|---|---|---|---|---|
| Aujourd'hui | 41,2 s | | 153,9 s | |
| A haut : toutes les recherches de rang 2+ parties avec la 1re | 33,8 s | 3,5 / 38,1 s | 105,0 s | 48,9 s |
| A réaliste : seules les « nouvelles » et « mixtes » | 37,6 s | 0,0 / 11,0 s | 145,3 s | 0,0 s |
| A' : le code lit les fiches avec le résultat (appels « Je lis » retirés) | 41,2 s | 0,0 / 4,9 s | 145,6 s | 0,0 s |
| B : un seul aller-retour (aucun appel de recherche) | 25,8 s | 18,3 / 51,6 s | 80,3 s | 73,6 s |
| C : texte au fil de l'eau (premier mot ; fin inchangée) | 38,7 s | 3,2 / 6,1 s | 147,8 s | 5,6 s |
| **D : recherches choisies sans réflexion, rédaction inchangée** | **29,0 s** | **16,0 / 46,3 s** | **85,1 s** | **70,0 s** |

### 3.1 A. Lancer les recherches ensemble, puis rédiger

- **Principe.** Le premier appel demande toutes les recherches ; le code les exécute (au besoin en parallèle) ; un appel
  rédige.
- **Gain sur le papier.** Borne haute 3,5 s en médiane (38 s au p90). Réaliste, quand on ne regroupe que les
  recherches indépendantes : 0 s en médiane, 11 s au p90. Le parallélisme des outils eux-mêmes : moins de 1 s.
- **Déjà mesuré.** A1 de `feat/archi-un-coup` est cette architecture : 73,0 s contre 60,8 s pour la prod. Le plan,
  obligé de tout prévoir, réfléchit plus longtemps (supposé : l'écart n'est pas décomposé dans `temps.txt`).
- **Coût.** Les recherches de rang 2+ pèsent 21 % du coût du cerveau : au mieux -21 %.
- **Vérité.** Rédaction inchangée ; mais des recherches lancées à l'aveugle, sans voir le premier résultat (une
  recherche vide qu'on ne relance pas, des fiches qu'on ne lit pas).
- **Ampleur.** Moyenne : un mode « plan » dans `_boucle`, exécution groupée, un message de fin de recherche.
- **Avis.** Pas assez de gain pour son risque : la dépendance entre recherches est mesurée (24 suites sur 49).

### 3.2 B. Un seul aller-retour

- **Principe.** Le code choisit les recherches à partir de la question, puis un seul appel rédige.
- **Gain sur le papier.** 18,3 s en médiane, 73,6 s sur les longs : la borne de toutes les options.
- **Ce qui l'empêche.** Il faut que le code devine les recherches : une règle ne devine le premier appel que 28 % du
  temps (`docs/vitesse/lot2/mesures/recherches_evidentes.txt`). Pour deviner mieux, il faut un modèle : c'est D.
  La version de la branche qui y arrivait (A2, 18,0 s) avait coupé la réflexion de la rédaction et a été écartée à la
  lecture (14049). Avec la réflexion, chez Mistral, elle redevient A1 (73,0 s).
- **Coût.** -49 % sur le papier (toutes les recherches retirées).
- **Vérité.** Fort risque : rédaction sur des recherches devinées, sans moyen d'en demander d'autres.
- **Ampleur.** Forte : un sélecteur de recherches dans le code, maintenu à chaque nouvel outil.
- **Avis.** Écarté : le gain n'existe que si les recherches sont bien devinées, et rien ne les devine bien.

### 3.3 C. Écrire tôt, puis compléter

- **Principe.** Le texte de la rédaction part vers l'élève pendant qu'il s'écrit, au lieu d'un bloc à la fin.
- **État actuel, lu dans le code.** Le moteur envoie la réponse en une seule trame `token` après tout le tour
  (`src/api/v2.py`, l. 1067) ; le site cumule les trames mais n'affiche la réponse qu'à la trame `done`
  (`site/src/contexts/tours-context.tsx`, l. 225 à 245). Les deux dépôts sont à toucher.
- **Gain sur le papier.** **3,2 s** en médiane, 6,1 s au p90, 5,6 s sur les longs : la durée d'écriture du texte, qui
  arrive après la réflexion. Accord avec l'estimation du 05/11 sur 166 tours de Large 4 (4 s). La fin ne change pas.
- **Coût.** Aucun.
- **Vérité.** Compatible avec le vérificateur **en observation** (la prod sert le premier brouillon tel quel,
  `_observer`, `src/v2/pipeline.py`). Incompatible avec le mode **actif**, qui réécrit ou retire des phrases après
  coup. La garde de rendu (B174 : jamais `</think>` ni un bloc « Sources » du modèle, `src/api/garde_rendu.py`) doit
  devenir progressive : c'est le point à tester.
- **Ampleur.** Moyenne, sur deux dépôts : flux du texte dans `_boucle` et la route, garde de rendu par morceaux, affichage
  progressif côté site, avec les blocs de formations et les citations.
- **Avis.** Sûr mais petit. Une autre version « écrire tôt » (une première réponse sans recherche, complétée ensuite)
  écrirait de mémoire avant d'avoir lu : c'est le défaut de A2, je ne la propose pas.

### 3.4 D. Un chercheur rapide, GLM garde la rédaction

- **Principe.**
  - Un modèle **sans réflexion** tient le rôle de chercheur : il voit la consigne, la conversation et les résultats, et
    ne peut que demander des outils (`tool_choice` imposé).
  - Comme il doit toujours appeler un outil, il dit qu'il a fini par un outil de plus, `fini`, que le code
    intercepte sans rien exécuter (remarque de Jarvis du 03/12). Le nom et la forme exacte se fixent dans la règle de la
    sonde, avant de la jouer.
  - Quand il appelle `fini`, ou au plafond de recherches, GLM rédige **avec sa réflexion**, et **garde le droit de
    chercher**. S'il lui manque quelque chose, il le cherche lui-même, comme aujourd'hui : le pire cas retombe sur la
    boucle d'aujourd'hui, plus quelques secondes.
  - Le texte du chercheur n'est jamais servi.
- **Candidat.** `mistral-small-2603`, déjà appelé à chaque tour par le filtre. Mesuré le 01/12 sur 82 tours : 30 jetons
  de sortie en médiane, filtre en 0,63 s (max 1,07 s), donc **aucune réflexion dans le réglage du filtre** (JSON,
  température 0, sans outils, `src/rag/scope_classifier.py`). Avec des outils : supposé, à vérifier.
- **Gain sur le papier.**
  - Hypothèse : chaque appel de recherche ne garde que son temps hors réflexion, plus 1 s.
  - Ordinaires : 41,2 à 29,0 s en médiane, gain 16,0 s, 46,3 s au p90.
  - Longs : 153,9 à 85,1 s.
  - Questions larges : 28 à 119 s rendus à la rédaction sur 5 des 6 (section 2.3).
- **Pourquoi pas le défaut de la v2q.**
  - Dans la v2q, le **même** modèle, sans réflexion, pouvait répondre directement : 20 tours sans recherche, et son
    raisonnement servi en clair 3 fois.
  - Ici, le chercheur ne peut pas répondre, et son texte ne sort jamais : ces deux défauts tombent par construction.
  - Reste ce que la v2q a aussi mesuré : la note « références » (-0,152, -0,02 à débit normal), c'est-à-dire des
    recherches moins bonnes. C'est LE risque de D, et la première chose à mesurer.
- **Coût.** Recherches au prix de `mistral-small-2603`, même entrée sans cache, sortie sans réflexion : **-42,8 %** sur
  le cerveau des tours propres (3,74 à 2,14 USD ; `ventilation.txt`, section 5). Supposé : un nombre de recherches
  inchangé.
- **Vérité.**
  - La rédaction est celle d'aujourd'hui : même modèle, même réflexion, mêmes contrôles du vérificateur.
  - Le risque porte sur le choix des recherches : trop peu (rédaction plus pauvre, ou GLM qui recherche lui-même et
    perd le gain), ou mal visées (moins de références).
  - Il se mesure sur les outils appelés, avant de lire une seule réponse.
- **Ampleur.**
  - `src/v2/pipeline.py` : un second client dans `_boucle`, choisi selon que le tour a déjà rédigé ou non, environ 60 à
    90 lignes ; un interrupteur `ORIENTIA_CHERCHEUR` (éteint par défaut), commenté de sa mesure.
  - `src/api/cerveau.py` : couvrir le chercheur par la règle de secours (aujourd'hui, un modèle autre que celui du cerveau
    part chez Mistral sans bascule ni contrôle de flux : `docs/fiabilite/lot2-secours/CONCEPTION.md`, section 3).
  - Journal : rôle de chaque appel.
  - Tests : faux client, environ 8 cas.
  - `src_v2_sha` change : c'est une mise en prod.
- **Avis.** La seule option qui vise le gros poste (40 % du temps : la réflexion des recherches) sans toucher à la
  rédaction.

## 4. Établi, supposé, et la mesure la moins chère pour chaque supposition

**Établi** (référence) :
- 86 % du temps d'une question ordinaire est de la réflexion ; outils et vérificateur 3 % (`ventilation.txt`, section 1).
- Le modèle groupe déjà ses outils, 1,95 par appel de recherche (idem).
- La plupart des recherches en série suivent un résultat : 24 sur 49, contre 9 indépendantes (idem, section 3 ; le genre
  de chaque appel est supposé, le compte est établi pour ce classement).
- Chez Mistral, aucun réglage ne réduit la réflexion de GLM (`docs/vitesse/lot1/sondes/repli_mistral.json`).
- `mistral-small-2603` ne réfléchit pas dans le réglage du filtre (82 tours du 01/12).
- La réponse part d'un bloc ; le site ne l'affiche qu'à la fin (code lu, section 3.3).
- A1 plus lent que la prod (73,0 contre 60,8 s) ; A2 rapide mais écarté sur la qualité (14049).

**Supposé**, et la mesure la moins chère pour le lever :

| Supposition | Mesure | Coût |
|---|---|---|
| S1. Le petit modèle, avec la consigne et les outils, choisit des recherches proches de celles de GLM | Sonde hors du moteur : les questions du 01/12 dont l'historique se reconstitue (au moins le premier tour de chaque séance ; le texte des tours suivants est dans les relevés du pont, reconstitution non essayée), un appel au chercheur chacune, outils choisis comparés aux phrases d'attente du tour réel | **au plus 0,15 USD** (64 appels de 15 000 jetons d'entrée au tarif de 0,15 USD par million ; sortie négligeable) |
| S2. Il ne réfléchit pas, et répond vite, même avec 20 outils décrits | La même sonde relève `reasoning_tokens` et la durée de chaque appel | compris dans S1 |
| S3. GLM ne relance pas ses propres recherches en rédaction (sinon le gain fond) | Banc éclaireur de D, 12 à 15 questions du 01/12 sur le code de D : appels par rôle, temps, outils, lecture des réponses | **1 à 2 USD** (0,05 à 0,10 USD par tour en cerveau Mistral, rapport du 02/12) |
| S4. La note « références » ne baisse pas | Le même éclaireur, lu à la main contre la prod, sur la liste des fiches citées (pas de juge payant) | compris dans S3 |
| S5. L'appel de rédaction dure ce qu'il a duré (entrée inchangée) | Le même éclaireur | compris dans S3 |
| S6. La garde de rendu se fait par morceaux sans laisser passer `</think>` | Test hors ligne sur les traces de la v2q (3 cas réels de `</think>` servi) | 0 USD |
| S7. Pour A : le plan réfléchit plus longtemps quand il doit tout prévoir | Non demandé : A n'est pas recommandé | |

Aucune de ces mesures n'est lancée : elles sont à demander.

## 5. Interactions

**Avec la relance de Mistral (décision 1, 16379, codée après ce chantier).**
- La relance se compte par appel. Avec D, un tour ordinaire n'a plus qu'un appel long chez GLM (la rédaction) : moins
  d'appels exposés à un Mistral muet ou lent. Le 01/12, 22 appels sur 231 l'ont été.
- Le chercheur est un autre modèle, qui doit avoir sa propre règle : relance, ou secours.
- Ordre conseillé : coder la relance sur la rédaction et la recherche de GLM d'abord, comme décidé. Le chercheur hérite
  ensuite de la même règle, sans un second chantier de plomberie.

**Avec l'option C de #381 (rédiger à temps, non tranchée).**
- D attaque la même cause que C, du côté du temps : la rédaction démarre plus tôt.
- Sur le papier, les questions longues propres passent de 154 à 85 s, sous le T de 143 s.
- C reste utile pour ce que D ne touche pas : l'emballement de la rédaction (n=62) et les pannes du fournisseur.
- Si D tient ses promesses, C n'agit que sur le dernier filet : c'est la bonne place pour lui. Matteo peut donc
  attendre D pour trancher C, comme il l'a dit.

**Avec les phrases d'attente du lot 1.**
- Elles sont émises par outil et pendant l'appel qui suit un outil (principe 3, Matteo 16277, `src/v2/pipeline.py`).
- Avec D, les recherches s'enchaînent en quelques secondes. Les phrases défilent plus vite, et l'attente se concentre
  sur une phrase, celle de la rédaction.
- La mise en scène du site (`rythme`, pas pressé) n'a pas été pensée pour ce cas. À relire avec le site, sans urgence.
- Avec C, le texte remplacerait les phrases plus tôt, mais de 3 s seulement.

## 6. Recommandation et plan

**Étape 1 jouée le 02/12 : échec de S1, D arrêtée** (22 % des recherches de GLM retrouvées, seuil d'échec 50 % ; `sonde-chercheur/RAPPORT.md`, B830). La suite est C. Ce qui suit est la recommandation d'avant la sonde.

**Recommandation ferme : D, puis C.** A et B sont écartés sur mesure, A par l'historique et par la dépendance des
recherches, B parce que personne ne sait deviner les recherches sans modèle.

| Étape | Ce qui se fait | Ce qui se vérifie | Coût |
|---|---|---|---|
| 1 | Sonde S1 + S2, script hors du moteur, sur les questions du 01/12 | Part des tours où le chercheur demande les mêmes outils que GLM (seuil écrit dans la règle de la sonde AVANT de lire un seul résultat : par exemple 80 % des recherches « nouvelles » retrouvées), part des tours où le chercheur appelle `fini` trop tôt, réflexion nulle, durée par appel | au plus 0,15 USD, sur go |
| 2 | Si l'étape 1 tient : code de D derrière `ORIENTIA_CHERCHEUR` (éteint), journal par rôle, règle de secours pour le chercheur | Tests hors ligne ; témoin de sabotage `chercheur_qui_redige` (le texte du chercheur ne doit jamais sortir) ; interrupteur éteint = `main` à l'identique | 0 |
| 3 | Banc éclaireur, 12 à 15 questions du 01/12, interrupteur allumé, contre la prod | Temps médian et p90, appels par rôle, recherches relancées par GLM (S3), fiches citées (S4), lecture des réponses par Matteo | 1 à 2 USD, sur go |
| 4 | Prod avec l'interrupteur, retour arrière sans code (variable éteinte) | Témoins de prod ; journal des tours réels sur une semaine | |
| 5 | Ensuite, chantier à part : C (moteur et site), puis trancher l'option C de #381 sur les tours longs restants | Premier mot mesuré sur le site (pas sur le moteur seul) | |

Ce qui arrêterait D :
- à l'étape 1, un chercheur qui manque les recherches que GLM faisait ;
- à l'étape 3, un GLM qui relance assez de recherches pour effacer le gain, ou moins de fiches citées.

Dans les deux cas, le retour est sans dépense : C reste.

## 7. Backlog

Ouverts dans `docs/couverture/BACKLOG.md`, numéros confirmés par Jarvis le 03/12 :
- B827 : la réflexion des appels de recherche pèse 40 % du temps et n'est réductible par aucun réglage chez Mistral ;
- B828 : la réponse part d'un bloc et le site ne l'affiche qu'à la fin ;
- B829 : le chercheur (option D) n'aurait aucune règle de secours sur `main`.
