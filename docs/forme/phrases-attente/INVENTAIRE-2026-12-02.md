# Phrases d'attente : ce que le moteur peut faire afficher pendant un tour

Ordre 2026-12-02-0911 (Jarvis, lot 1 « les écrans », partie moteur). Lecture seule : aucun code changé, aucune prod,
aucune dépense, aucune question posée à Claire. Écrit le 02/12/2026 par Claudette 1.

Code lu : `main` du moteur `ff3f0451` (= prod v2x, `src_v2_sha` 1df4e873b122, déploiement Railway e152fad3), `main` du
site `87107fd` (= prod). Journaux : `~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie/<prénom>/journal.jsonl`,
9 séances. Comptes produits par `compter_gabarits.py` (dans ce dossier), sortie brute dans `compte-2026-12-01.txt`.

## 1. Le chemin d'une phrase

1. Le modèle demande un outil. Le pipeline lit les arguments **bruts** (`json.loads`, `src/v2/pipeline.py:583`) et
   construit la phrase **avant** la validation Pydantic de l'outil (`phrase_etape`, `pipeline.py:587`). Les `enum` et
   `maxLength` du schéma ne protègent donc pas la phrase : une valeur hors liste ou trop longue s'y affiche telle quelle,
   sauf là où `_court` coupe à 60 caractères (`pipeline.py:256`).
2. Trame `etape` (texte de début) envoyée avant l'exécution, puis trame `etape_fin` (texte de fin,
   `phrase_resultat`, `pipeline.py:356`) après (`pipeline.py:589-617`, mise en forme SSE `src/api/v2.py:664`).
3. Le site les affiche **telles quelles** (section 6).

Une seule règle transverse : si la phrase est identique à la précédente du tour, le premier verbe prend « encore »
(« je cherche encore … », `pipeline.py:266-272`). Vu 25 fois sur les 9 séances.

Il n'existe **aucune phrase pendant un appel au modèle**. Or ce sont les appels au modèle qui font les longs silences :
la dernière étape reste à l'écran pendant tout ce temps (cas « Je note ce que tu m'as dit », section 3, phrase 9).

## 2. Inventaire

Colonne « origine » : **C** constante du code ; **T** table fermée du code, indexée par une valeur du modèle (avec, si
la clé manque, un repli) ; **B** valeur de la base ; **M** texte libre produit par le modèle (argument d'outil), souvent
recopié des mots de l'élève ; **N** compte calculé par le code. Les lignes avec un **M** peuvent afficher n'importe quoi.

Colonne « vu » : occurrences / nombre de séances (sur 9) dans les journaux du 01/12.

### 2.1 Début d'étape (`_phrase`, `pipeline.py:275-321`)

| id | texte exact (avant majuscule du site) | déclencheur | variables et origine | vu |
|---|---|---|---|---|
| E1 | `je cherche les formations {types} {filieres} {intitule_contient}[ en {domaines}]{lieu}` | `chercher_formations` (:284) | types : T (`TYPES_PHRASE`, `outils.py:410`, 24 clés, repli = code brut du modèle) ; filieres : **M** non coupé ; intitule_contient : **M** non coupé ; domaines : T (`DOMAINES_PHRASE`, `pipeline.py:251`, 12 clés **pour 17 codes du schéma**, repli = code brut) ; lieu : voir ligne L | 44 / 8 |
| E2 | `je cherche les masters {mention_contient} [en {domaines}]{lieu}` | `chercher_masters` (:292) | mention_contient : **M** non coupé ; domaines : T ; lieu : L | 9 / 4 |
| L | ` près de {commune} ({rayon_km} km)` ou ` à {communes}` ou ` dans le département {departements}` | partie de E1 et E2 (:276-282) | commune, communes, departements : **M** non coupés ; rayon_km : **M** (nombre) | dans E1, E2 |
| E3a | `je cherche les suites officielles de la licence {mention}` | `suites` avec `mention` (:295) | mention : **M** coupé à 60. Le schéma accepte aussi une prépa (« MPSI ») ou « PASS », « LAS » | 15 / 5 |
| E3b | `je cherche les suites officielles de cette licence` | `suites` sans `mention` (id d'une fiche ou `concours` seul) (:297) | aucune (C) | 2 / 2 |
| E4a | `je cherche le chemin vers le métier {metier}` | `metiers` avec `metier` (:300) | metier : **M** coupé à 60 | 9 / 4 |
| E4b | `je cherche les métiers du {mention}` | `metiers` avec `mention` (:301) | mention : **M** coupé à 60 ; le schéma la veut « niveau et mention » (« master Actuariat ») | 2 / 1 |
| E4c | `je cherche les métiers de cette formation` | `metiers` avec `id` seul (:302) | aucune (C) | 3 / 3 |
| E5 | `je retrouve « {texte} »` | `trouver_formation` (:304) | texte : **M** coupé à 60 | 22 / 7 |
| E6a | `je lis {n} fiches` | `lire_fiche` avec `ids` (:307) | n : N = longueur de la liste donnée par le modèle ; **pas d'accord** (`1 fiches`) | 35 / 8 |
| E6b | `je lis la fiche {intitule}, {etablissement}` | `lire_fiche` avec un `id` connu (:309) | intitule, etablissement : **B** (index de l'outil), libellés bruts Parcoursup | 13 / 6 |
| E6c | `je lis une fiche` | `lire_fiche` avec un `id` inconnu (:309) | aucune (C) | 0 |
| E7 | `je compare {n} formations` | `comparer` (:311) | n : N (liste du modèle) ; pas d'accord, `0` possible | 2 / 2 |
| E8 | `je cherche la commune {nom}` | `trouver_commune` (:313) | nom : **M** coupé à 60 | 0 |
| E9 | `je regarde {champ}` | `lister_valeurs` (:315) | champ : T (`CHAMPS_PHRASE`, 6 clés, repli C « les valeurs possibles ») | 0 |
| E10 | `je note ce que tu m'as dit` | `mettre_a_jour_profil` (:317), y compris en mode mémoire | aucune (C) | 16 / 9 |
| E11a | `je cherche dans les procédures officielles : {theme}` | `chercher_connaissance` avec un thème T1 à T9 (:319) | theme : T (`THEMES_PHRASE`, `pipeline.py:245`, **T1 à T9, pas T0**) | 69 / 9 |
| E11b | `je cherche dans les procédures officielles : « {question} »` | `chercher_connaissance` sans thème, **ou avec T0**, ou thème hors table (:319) | question : **M** coupé à 60 | 1 / 1 |
| E12 | `j'utilise {nom}` | tout outil sans branche (:321) : `ma_liste` (dans le catalogue mémoire), ou un nom d'outil inventé par le modèle | nom : **M** (nom d'outil, interne ou inventé) | 1 / 1 |
| R | `je {verbe} encore …` | phrase égale à la précédente du tour (:270) | C | 25 |

Les 12 outils du catalogue de prod (mesuré par `catalogue(...)` avec toutes les options de la v2x, le 02/12) :
`chercher_formations`, `chercher_masters`, `trouver_formation`, `lire_fiche`, `comparer`, `trouver_commune`,
`lister_valeurs`, `mettre_a_jour_profil`, `chercher_connaissance`, `suites`, `metiers`, `ma_liste`. Seul `ma_liste`
n'a pas de phrase.

### 2.2 Fin d'étape (`phrase_resultat`, `pipeline.py:356-391`)

Le compte `n` vient de `trouve()` (`pipeline.py:324`), c'est-à-dire du résultat de l'outil (N ou B). Aucune variable M.

| id | texte exact | déclencheur | vu |
|---|---|---|---|
| F0 | `recherche refusée, je la reformule` | **tout** outil en erreur (:359) : paramètres invalides, JSON illisible, outil inconnu (`outils.py:1566`, `:1578`) | 3 / 2 |
| F1 | `aucune formation ne passe ces filtres` | `chercher_formations` **ou `chercher_masters`** à 0 (:363) | 5 / 4 |
| F2 | `{n} formation(s) trouvée(s)` | idem, n > 0 (:363) ; aussi pour les masters | 34 / 8 |
| F3 | `aucune formation ne correspond` | `trouver_formation` à 0 (:365) | 1 / 1 |
| F4 | `{n} formation(s) proche(s)` | `trouver_formation`, n > 0 (:365) | 18 / 7 |
| F5 | `{n} fiche(s) lue(s)` | `lire_fiche`, `comparer` (:367) | 30 / 8 |
| F6 | `aucune page officielle ne couvre la question` | `chercher_connaissance` à 0, sans fiche de concours (:375) | 8 / 7 |
| F7 | `{k} fiche(s) de concours trouvée(s)` | idem, avec fiches de concours (:375) | 0 |
| F8 | `{n} extrait(s) trouvé(s) dans les pages officielles[, et {k} fiche(s) de concours]` | `chercher_connaissance`, n > 0 (:376) | 37 / 8 |
| F9 | `suite déclarée par l'établissement` | `suites` à 0 sur une chaîne prépa servie (:379) | 0 |
| F10 | `{n} poursuite(s) citée(s) par l'Onisep` | `suites` d'un BTS, BUT… (:381) | 0 |
| F11 | `aucune suite connue dans mes sources` | `suites` à 0 (:382) | 1 / 1 |
| F12 | `{n} mention(s) de master` | `suites` n > 0, **y compris prépa et PASS/LAS** (:382) | 12 / 6 |
| F13 | `nom de métier à préciser` | `metiers` à 0 avec candidats (:387) | 1 / 1 |
| F14 | `voie d'accès au métier trouvée` | `metiers` à 0 sur une chaîne santé servie (:389) | 0 |
| F15 | `aucun métier relié dans mes sources` | `metiers` à 0 (:390) | 0 |
| F16 | `{n} métier(s) trouvé(s)` | `metiers`, n > 0 (:390) | 3 / 2 |
| (vide) | rien | `mettre_a_jour_profil`, `trouver_commune`, `lister_valeurs`, `ma_liste`, compte inconnu (:361, :391) | - |

### 2.3 Lignes du site, pour mémoire (hors moteur)

| id | texte | source | vu |
|---|---|---|---|
| S1 | `Claire lit votre question` | `page-conversation.tsx:38`, avant la 1re étape | 17 / 9 |
| S2 | `Claire travaille encore. Cela peut prendre une minute.` | `attente-tour.ts:25`, 20 s sans trame | 50 / 9 |
| S3 | `Cette question lui demande plus de temps, parfois jusqu'à 4 minutes. Gardez cette page ouverte.` | `attente-tour.ts:26`, 60 s | 22 / 8 |
| S4 | `Claire termine votre question précédente` | `attente-tour.ts:30`, reprise après arrêt | 0 |

### 2.4 Hors attente, même matière

- Après la réponse, le panneau « CHERCHÉ SANS RÉSULTAT » du site affiche un autre gabarit du moteur,
  `libelle_recherche` (`src/api/clairiere.py:106`), et en repli le texte de l'étape même
  (`site/src/lib/clairiere/reponse.ts:190`). Il construit lui aussi sa phrase à partir des arguments du modèle
  (`intitule_contient`, `mention_contient`, communes). Une réécriture des étapes devra dire si elle le couvre.
- `/v2/sonde` émet `sonde de {duree} s` (`src/api/server.py:694`), derrière un bearer : un élève ne la voit jamais.

## 3. Les neuf phrases relevées le 01/12

1. **« J'utilise ma_liste »** (Théo, tour de 19:31:58, à 14,9 s). E12. `ma_liste` est entré au catalogue avec la
   mémoire (v2w, `outils.py`, `catalogue(..., ma_liste=True)`), mais `_phrase` n'a pas reçu de branche. Le repli
   `j'utilise {nom}` affiche donc le **nom interne de l'outil**. Le même repli afficherait un nom d'outil inventé par
   le modèle.
2. **« recherche refusée, je la reformule »** (Sarah, Yanis ; 3 fois). F0, constante unique pour toute erreur d'outil.
   Elle dit à l'élève qu'une chose a été « refusée », alors qu'il s'agit d'un argument mal formé par le modèle, que le
   modèle corrige au tour suivant (Sarah à 46,1 s : « BUT Techniques de Commercialisation » refusé, puis la même
   recherche en minuscules à 46,7 s). C'est un message de débogage montré tel quel.
3. **« aucune formation ne passe ces filtres »** (5 fois, 4 séances). F1. Vocabulaire de requête (« filtres ») ; le
   même texte sert aussi aux masters. Il annonce un échec pendant que Claire en est encore à chercher, et la
   recherche suivante trouve souvent (Théo 19:29:39 : F1 à 18,3 s, puis « 4 formations trouvées » à 22,5 s).
4. **« nom de métier à préciser »** (Sarah, 37,8 s, après « responsable marketing digital »). F13 : `metiers` à 0
   avec des candidats proches. La phrase s'adresse au modèle (« précise le nom »), pas à l'élève, qui croit qu'on
   lui demande quelque chose.
5. **« le handicap, l'apprentissage et la mobilité »** (13 fois, 6 séances). E11a avec T9 : l'intitulé du thème T9
   (`THEMES_PHRASE`, `pipeline.py:247`) regroupe trois sujets. Il s'affiche en entier dès que le modèle choisit T9,
   par exemple pour une question d'apprentissage seule (Yanis). Pour un élève, « handicap » sort de nulle part.
6. **« licence MPSI », « licence PASS »** (11 fois en tout, avec « licence MP », « licence PSI »). E3a : « de la
   licence » est écrit en dur (`pipeline.py:296`), alors que le schéma de `suites` accepte depuis le lot prépas et le
   lot PASS/LAS « voie de prépa, ex. « MPSI », ou « PASS », « LAS » » (description de `mention`, lue dans le catalogue
   le 02/12). L'outil a grandi sans que la phrase suive. La fin d'étape suit le même défaut : **F12 dit
   « 3 mentions de master » pour une prépa**, alors que ce 3 compte des 2es années (`prepas.py:705`,
   `nb = len(fils)`). Pour un PASS, « 1 mention de master », où le 1 est une constante (`sante.py:498`). Hugo,
   21:10:59 : « Je cherche les suites officielles de la licence MPSI » puis « 3 mentions de master ». Même famille :
   E4b « Je cherche les métiers du licence Économie » (Sarah, 2 fois), « du » étant écrit en dur devant une mention
   qui porte son niveau.
7. **« Que retiens-tu des conversations précédentes avec un élève… »** (Hugo, tour de 21:24:02, à 74,2 s). E11b :
   sans thème, ou avec le thème T0 (absent de `THEMES_PHRASE`), la phrase affiche l'argument `question` écrit par le
   modèle, coupé à 60 caractères. Ici le modèle a formulé une question à la troisième personne pour interroger la
   fiche « Comment je fonctionne » ; elle apparaît comme une consigne interne. Le journal d'écran ne permet pas de
   dire si le thème était T0 ou absent ; les deux cas mènent à cette ligne.
8. **« Je lis 1 fiches »** (Léa, Théo). E6a : `f"je lis {len(a['ids'])} fiches"` sans accord (`pipeline.py:307`).
   Même défaut latent pour `je compare {n} formations` (E7, `0` ou `1` possibles).
9. **« Je note ce que tu m'as dit » seul après 150 s** (Yanis, tour de 20:33:57 : étapes jusqu'à 37,5 s, S2 à 56,5,
   S3 à 97,8, puis E10 à 146,6 s et « Je note encore ce que tu m'as dit » à 199 s ; flux fini à 214 s). E10 a trois
   causes qui s'additionnent :
   - l'écriture du profil est une **opération interne**, comptée « gratuite » par le pipeline (`pipeline.py:600-603`),
     mais présentée comme une étape ;
   - elle n'a **pas de fin d'étape** (`phrase_resultat` rend vide, `pipeline.py:361`), donc rien ne dit qu'elle est
     finie ;
   - elle arrive souvent **juste avant un long appel au modèle** qui n'a, lui, aucune phrase (section 1). La ligne
     reste donc à l'écran pendant tout l'appel.

   Résultat : l'élève voit Claire « noter » pendant une minute. Même schéma chez Inès (20:11:51 : E10 à 20,8 s, puis
   S2 à 41,4 s).

## 4. Défauts trouvés en passant, pas encore vus à l'écran

- **5 domaines sans libellé** : `coiffure_esthetique`, `enseignement`, `securite`, `tourisme_hotellerie`,
  `transport_logistique` sont dans l'enum du schéma (17 codes), pas dans `DOMAINES_PHRASE` (12). Le repli affiche le
  code : « je cherche les formations en transport_logistique ». Mesuré le 02/12 en comparant l'enum du catalogue à la
  table.
- **Variables M sans borne** : `filieres`, `intitule_contient`, `mention_contient`, `communes`, `departements`,
  `pres_de.commune` ne passent pas par `_court`, et la phrase est construite avant la validation (section 1). Un
  argument de plusieurs centaines de caractères s'affiche en entier.
- **Libellés bruts de la base** dans E6b : « Licence - Portail portail Mathématiques / Informatique », « BTS - Services -
  Gestion de la PME - en apprentissage », « INFORMATIQUE - Informatique (alternance) » (vus le 01/12).
- **Pluriels de type collés** : « Je cherche les formations licences, BUT Informatique », « les formations prépas (CPGE)
  MPSI », « les formations écoles d'ingénieurs Mines Paris » : `TYPES_PHRASE` donne des pluriels pensés pour être
  seuls, puis le code y colle filière et intitulé.
- **« encore »** se lit comme « encore N de plus » : « Je lis encore 5 fiches » (6 fois) relit en fait 5 autres
  fiches. C'est la règle R, appliquée sans regarder le sens.
- **F1 et F2 pour les masters** : « aucune formation ne passe ces filtres » et « N formations trouvées » servent aussi
  pour `chercher_masters`.

## 5. Comptes mesurés sur les 9 séances

Commande : `python3 -I docs/forme/phrases-attente/compter_gabarits.py ~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie`
(02/12). Sortie : `compte-2026-12-01.txt`.

- **66 tours** (gestes `question` des 9 journaux). L'ordre parle de 69 questions : l'écart n'est pas élucidé ici,
  ce compte est celui des journaux.
- **176 phrases distinctes du moteur, 396 occurrences** (étapes et fins).
- Gabarits les plus vus : E11a (69, dont 13 sur T9), E1 (44), F8 (37), E6a (35), F2 (34), F5 (30), E5 (22).
- **Jamais vus** : E6c, E8, E9, F7, F9, F10, F14, F15 (et S4 côté site). Ce n'est pas une preuve qu'ils sont justes,
  seulement qu'aucun tour ne les a déclenchés.
- 66 lignes hors gabarit, toutes du même tour (Yanis, 20:44:44). La zone d'annonce y contenait la réponse de secours
  entière (« Je n'ai pas pu terminer ma réponse à temps », la liste de BTS…). C'est un artefact de l'instrument, pas
  une étape. Ce résidu sert aussi de témoin : le classeur sait laisser une ligne hors gabarit.

Ce que l'instrument ne mesure pas, établi en lisant `pont.mjs` (`worktrees/site-pont-seance/scripts/pont-seance/pont.mjs:314-340`) :
il relève les zones `[role=status], [aria-live]` toutes les 500 ms et dédoublonne par texte dans un tour. Une étape
restée moins de 500 ms à l'écran peut manquer, et une phrase répétée dans le même tour compte une fois. Les comptes
sont donc des minima. Le journal Railway du 01/12 ne trace pas les étapes (0 ligne « etape » sur 1 666) : il n'y a pas
de compte exhaustif côté moteur.

## 6. Ce que le site fait des étapes

Lu sur `site` `87107fd`.

- `tours-context.tsx:220-222` : trame `etape` ajoutée à la file avec son `texte`, trame `etape_fin` posée comme `fin`
  de l'étape `n`. **Aucun filtre, aucune réécriture, aucune liste de refus.**
- `rythme-etapes.ts` et `RYTHME.pasEtape` = 1 500 ms (`site/src/lib/clairiere/mouvement.ts:37`) : chaque étape reste au moins 1,5 s à
  l'écran, et la file se vide au pas pressé quand la réponse arrive. Les étapes sont rythmées, jamais retirées.
- `VueConversation.tsx:70` et `:80` : affichage par `majuscule(e.texte)` (`reponse.ts:210`, première lettre en
  capitale, rien d'autre) ; la fin s'affiche en `<small>` sous l'étape faite.
- **Aucune troncature** : `.etape` est en `display:flex`, `line-height:1.4` (`clairiere.css:127`), sans `overflow`,
  `ellipsis` ni `line-clamp` sur `.etape` ou `.etapes` (grep des CSS du site, 02/12). Un texte long passe à la ligne.
- Le texte des étapes revient aussi dans le panneau « CHERCHÉ SANS RÉSULTAT », en repli (section 2.4).

Conséquence : tout ce que le moteur met dans `texte` arrive à l'écran de l'élève, mot pour mot. La correction se fait
côté moteur, ou alors le site devient un second filtre, ce que le lot n'a pas à décider ici.

## 7. Avis sur le mécanisme de correction (non codé)

1. Oui à une **table fermée de phrases par outil et par cas** (début, fin, erreur), relue par Matteo sur une page.
   Toute branche absente lève une erreur en test, ce qui couvre `ma_liste` et le prochain outil ajouté. Le repli
   `j'utilise {nom}` disparaît au profit d'une phrase neutre constante.
2. Les variables n'entrent que par une **liste fermée** : comptes (N), libellés de table (T) et libellés de base
   normalisés (B). Aucun texte libre du modèle (M) dans une phrase. Les 12 champs M listés plus haut deviennent soit
   absents, soit remplacés par un libellé de table (le type, le domaine), soit par le nom normalisé d'une fiche déjà
   rendue.
3. Le cas vient du **résultat de l'outil** (chaîne prépa, PASS, Onisep, master), pas du nom de l'argument. C'est ce
   qui corrige « licence MPSI » et « 3 mentions de master » d'un seul geste.
4. Trois décisions de fond pour Matteo, avant le texte : montrer ou non les opérations internes (profil, `ma_liste`,
   erreurs d'outil) ; dire ou non les recherches vides pendant l'attente ; et donner une phrase au **temps du modèle**
   (aujourd'hui sans aucune trame).
5. Garde : un test qui énumère outils et cas contre la table, et un témoin falsifiable (un outil ajouté sans phrase
   doit rougir).
