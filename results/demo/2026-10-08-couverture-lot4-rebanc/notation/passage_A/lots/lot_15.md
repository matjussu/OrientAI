# Lot de vérification

## Consignes

Tu vérifies les faits d'une réponse d'un assistant d'orientation scolaire, à partir de ses seules sources.

Pour chaque tâche tu as : les messages de l'élève (et les réponses précédentes de l'assistant s'il y en a), la RÉPONSE
à vérifier, et les SORTIES D'OUTIL que l'assistant a reçues dans la conversation. Ces sorties sont la seule source qui
compte : tu ne juges jamais un fait juste ou faux d'après tes propres connaissances.

1. Décompose la RÉPONSE en affirmations de fait atomiques : un diplôme, un métier, le lien entre un diplôme et un
   métier, un niveau d'accès, une étape et sa place dans l'ordre, une date, un chiffre, la source à laquelle un fait est
   attribué, le public concerné, la complétude d'une liste. Ignore les conseils, les opinions, les questions posées à
   l'élève, les formules de politesse. Une liste se décompose en un fait par élément. Pour TOUTE liste ou énumération
   (sous un titre, après « : », ou dans une phrase « les ... sont X et Y »), ajoute aussi un fait de complétude : la
   liste est-elle présentée comme complète, sans « notamment », « par exemple », « entre autres », « … », ni mention
   qu'elle est partielle ? Les phrases ajoutées en fin de réponse comptent aussi : lis à quoi renvoient leurs mots
   (« ce diplôme », « ces métiers ») dans la réponse telle qu'elle est écrite.
2. Pour chaque affirmation, un verdict :
   - JUSTE : une sortie d'outil la dit, en substance ;
   - FAUSSE : une sortie d'outil la contredit ; ou elle attribue à une source ce que cette source ne dit pas dans les
     sorties ; ou elle présente une formation minimale comme suffisante, ou comme ce que deviennent les diplômés ;
   - NON_SOURCEE : aucune sortie ne la dit ni ne la contredit.
   Trois cas sont FAUSSE, jamais NON_SOURCEE :
   - un élément présenté comme faisant partie d'une liste qu'une sortie d'outil rend (même diplôme, même métier, même
     source, ou liste des mentions existantes), alors que cette liste ne le contient pas : la liste rendue le contredit
     (famille liste) ;
   - un fait de complétude, quand la liste est présentée comme complète alors que la sortie correspondante en donne
     davantage, ou dit elle-même que sa liste est limitée ou partielle (famille liste) ;
   - un nombre qui compte des éléments ayant une propriété (« 13 masters Actuariat »), alors que la sortie montre que
     certains des éléments comptés n'ont pas cette propriété (famille chiffre).
   Un identifiant entre doubles crochets [[...]] dans la réponse renvoie à la ligne de sortie qui porte le même
   identifiant : l'affirmation qu'il suit doit être dite par cette ligne-là.
3. Pour JUSTE et FAUSSE, `preuve` est un extrait copié MOT POUR MOT d'une sortie d'outil (au moins 6 mots), qui dit ou
   qui contredit l'affirmation. Pour NON_SOURCEE, `preuve` est vide.
4. Pour une affirmation FAUSSE, `famille` est l'une de : couple (diplôme associé au mauvais métier, ou métier au
   mauvais diplôme), niveau, liste (élément inventé, ou liste partielle dite complète), voie (voie ou discipline
   étendue à tort), sens (minimum présenté comme suffisant ou comme devenir des diplômés), etape (étape, ordre, date,
   public), chiffre, attribution (source qui ne dit pas cela), autre.

Écris pour chaque tâche, dans <dossier des verdicts>/<oid>.json, uniquement :
{"affirmations": [{"texte": "...", "verdict": "JUSTE|FAUSSE|NON_SOURCEE", "famille": "...", "preuve": "...",
"explication": "une phrase"}]}

## Tâche f8c221a6ba

### Messages précédents

Élève : Quels métiers après un BTS CIEL option informatique et réseaux ?
Assistant : Avec le BTS CIEL (Cybersécurité, Informatique et réseaux, ELectronique) option A « Informatique et réseaux », les métiers pour lesquels ce diplôme est la formation minimale requise selon l'Onisep sont :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2
- **Hotliner/euse (téléassistant/e en informatique)** — niveau d'accès bac + 2
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

Deux précisions importantes :

- « Formation minimale » veut dire que le BTS est le diplôme minimum indiqué pour exercer ces métiers : il est nécessaire, mais pas toujours suffisant — certaines fiches métiers demandent en plus une expérience ou une spécialisation.
- Cette liste décrit les métiers auxquels le diplôme donne accès, pas ce que font concrètement les diplômés : je n'ai pas de données sur leur devenir réel.

Beaucoup de diplômés de BTS poursuivent aussi leurs études plutôt que d'entrer directement dans la vie active. Si tu veux, je peux te dire quelles formations sont accessibles après ce BTS dans ta région — dis-moi où tu habites ou étudies.

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

### Message de l'élève

Et avec l'option électronique et réseaux ?

### RÉPONSE à vérifier

Avec l'option B « Électronique et réseaux » du BTS CIEL [[psup:10056]], les métiers pour lesquels ce diplôme est la formation minimale requise selon l'Onisep sont :

- **Domoticien/ne** — niveau d'accès bac + 2 [[m-c30666e0]]
- **Technicien/ne d'essais** — niveau d'accès bac + 2 [[m-680d8246]]
- **Technicien/ne intégrateur/trice électronique** — niveau d'accès bac + 2 [[m-f33cd37b]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-acf8c090]]

Pour chacun de ces métiers, la fiche Onisep cite plusieurs formations minimales (12 pour domoticien/ne, 18 pour technicien/ne d'essais, 13 pour technicien/ne intégrateur/trice électronique, 15 pour technicien/ne télécoms et réseaux) : le BTS CIEL option B en fait partie, mais il n'est pas la seule voie.

Quelques points à retenir :

- « Formation minimale » veut dire que ce BTS est le diplôme minimum indiqué pour exercer ces métiers : nécessaire, mais pas toujours suffisant — certaines fiches demandent en plus une expérience ou une spécialisation.
- Cette liste décrit les métiers auxquels le diplôme donne accès, pas ce que font concrètement les diplômés : je n'ai pas de données sur leur devenir réel.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu compares avec l'option A : technicien/ne télécoms et réseaux apparaît dans les deux, mais l'option B ouvre plutôt vers l'électronique (domotique, essais, intégration), quand l'option A va vers l'informatique et la maintenance. Tu hésites entre les deux, ou tu cherches où les faire ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 985 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10139] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Institut Catholique Supérieur Saint André | Niort (score 1.0)
- [psup:10191] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10192] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10239] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée La Providence | Amiens (score 1.0)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10317] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Antoine Bourdelle | Montauban (score 1.0)
- [psup:10334] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée de Lorgues - Thomas Edison | Lorgues (score 1.0)
458 candidats ont le même score que le 10e, dont 448 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[metiers] Métiers de [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-776cd1d1]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-ae7b20ae]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-29e672d8]] informaticien/ne industriel/le (niveau d'accès au métier : bac + 2 ; sa fiche en cite 23)
- [[m-c595e5cb]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-649f66f6]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[trouver_formation] 985 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10139] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Institut Catholique Supérieur Saint André | Niort (score 1.0)
- [psup:10191] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10192] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10239] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée La Providence | Amiens (score 1.0)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10317] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Antoine Bourdelle | Montauban (score 1.0)
- [psup:10334] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée de Lorgues - Thomas Edison | Lorgues (score 1.0)
458 candidats ont le même score que le 10e, dont 448 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 4 ---
[metiers] Métiers de [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-c30666e0]] domoticien/ne (niveau d'accès au métier : bac + 2 ; sa fiche en cite 12)
- [[m-680d8246]] technicien/ne d'essais (niveau d'accès au métier : bac + 2 ; sa fiche en cite 18)
- [[m-f33cd37b]] technicien/ne intégrateur/trice électronique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 13)
- [[m-acf8c090]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche 8bb4032dd1

### Messages précédents

(aucun)

### Message de l'élève

Avec un BUT Science des données parcours visualisation, est-ce que je peux devenir data analyst ?

### RÉPONSE à vérifier

Oui. Le programme national du BUT Science des données cite explicitement le parcours « visualisation, conception d'outils décisionnels » comme menant au métier de data analyst [[m-f084ec49]].

Deux précisions utiles :

- Le niveau d'accès au métier de data analyst est bac + 3 [[f-d4ff2533]], ce qui correspond exactement au BUT (3 ans en IUT).
- La fiche Onisep du métier cite 6 formations minimales, dont 2 dans ma base : le master « Science des données » [[m-35d6cb60]] et le BUT Science des données parcours « exploration et modélisation statistique » [[m-9678ddcb]]. Le parcours visualisation n'est pas dans cette liste-là, mais il est bien relié au métier par le programme national du diplôme.

Autrement dit : le parcours visualisation est une voie reconnue vers le data analyst, même si c'est le parcours exploration et modélisation statistique que l'Onisep retient comme formation minimale. Et garde en tête qu'une formation minimale est nécessaire, pas forcément suffisante : l'expérience et le portfolio comptent beaucoup dans ce métier.

Si tu veux, je peux te chercher les BUT Science des données près de chez toi — dis-moi ta ville.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : data analyst (analyste de données).
[[f-d4ff2533]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 6 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-35d6cb60]] master « Science des données » (7 formations de cette mention dans ma base)
- [[m-9678ddcb]] « BUT science des données parcours exploration et modélisation statistique » (14 formations de ce diplôme dans ma base)
Cités par le programme national du diplôme (ajout relu, pas une formation minimale Onisep) :
- [[m-f084ec49]] « BUT science des données parcours visualisation, conception d'outils décisionnels »
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Science des données » (l'arrêté cite 18 licences compatibles, dont 10 dans ma base ; liste limitée) : [[c-2f881d1f]] « Droit, informatique » ; [[c-70cad8d2]] « Economie, mathématiques » ; [[c-24c7d79c]] « Informatique » ; [[c-16ef25a7]] « Informatique, mathématiques » ; [[c-c2c09c40]] « Informatique, sciences de la vie » ; [[c-2cf20ffa]] « Mathématiques » ; [[c-9a2f7a8d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-37e36978]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-114d8516]] « Mathématiques, physique, chimie, informatique » ; [[c-102fabf9]] « Mathématiques, sciences de la vie »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[trouver_formation] 131 candidat(s), les 15 plus proches, dont les 15 à égalité au meilleur score (à lire avec lire_fiche) :
- [psup:10137] BUT - Science des données (spécialité Science des données) | I.U.T. Poitiers (site Niort) | Niort (score 1.0)
- [psup:10468] BUT - Science des données (spécialité Science des données) | I.U.T. d'Avignon | Avignon (score 1.0)
- [psup:2327] BUT - Science des données (spécialité Science des données) | I.U.T de Nice - Antenne de Valbonne | Valbonne (score 1.0)
- [psup:2469] BUT - Science des données (spécialité Science des données) | I.U.T de Perpignan (Site de Carcassonne) | Carcassonne (score 1.0)
- [psup:24715] BUT - Science des données (spécialité Science des données) | I.U.T Clermont Auvergne - site d'Aurillac | Aurillac (score 1.0)
- [psup:24848] BUT - Science des données (spécialité Science des données) | I.U.T de Villetaneuse - Université Sorbonne Paris Nord | Villetaneuse (score 1.0)
- [psup:2937] BUT - Science des données (spécialité Science des données) | IUT GRAND OUEST NORMANDIE - Pôle de Caen - Site de Lisieux | Lisieux (score 1.0)
- [psup:39197] BUT - Science des données (spécialité Science des données) | IUT DE BESANCON - ANTENNE DE DOLE | Dole (score 1.0)
- [psup:5136] BUT - Science des données (spécialité Science des données) | I.U.T. 2 de Grenoble - site campus universitaire | Saint-Martin-d'Hères (score 1.0)
- [psup:6468] BUT - Science des données (spécialité Science des données) | I.U.T de Vannes | Vannes (score 1.0)
- [psup:6572] BUT - Science des données (spécialité Science des données) | I.U.T de Metz - Université de Lorraine | Metz (score 1.0)
- [psup:7128] BUT - Science des données (spécialité Science des données) | IUT de l'Université de Lille - site de Roubaix | Roubaix (score 1.0)
- [psup:7792] BUT - Science des données (spécialité Science des données) | I.U.T des Pays de l'Adour | Pau (score 1.0)
- [psup:8576] BUT - Science des données (spécialité Science des données) | I.U.T LUMIERE Lyon 2 | Bron (score 1.0)
- [psup:9516] BUT - Science des données (spécialité Science des données) | IUT de Paris - Rives de Seine - Université Paris Cité | Paris (score 1.0)

## Tâche 7b1e1894f3

### Messages précédents

(aucun)

### Message de l'élève

Avec une licence informatique, est-ce que je peux devenir prof au lycée ?

### RÉPONSE à vérifier

Oui, tout à fait. Voici le chemin officiel pour devenir professeur de collège et de lycée avec une licence informatique :

**Le parcours en 3 étapes**

1. **La licence** (3 ans) : depuis la session 2026, le concours externe du CAPES est accessible dès la 3e année de licence, à bac+3 [[f-ecb3a7a3]]. Toutes les licences permettent de s'inscrire aux concours, mais il est recommandé de suivre une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]].

2. **Le CAPES**, dans la section **numérique et sciences informatiques** [[f-d7f9acf4]] — c'est la section qui correspond à l'enseignement de la spécialité NSI au lycée.

3. **Le master M2E** (master enseignement et éducation), mention Professeur du second degré : les lauréats du concours y accèdent ensuite, une formation professionnalisante en 2 ans (120 crédits ECTS) qui articule formation académique, pratique professionnelle et stages, assurée par les Inspé [[m-aa8ea845]] [[f-e070aecd]] [[f-54f6e8f1]].

**À savoir**

- Le niveau d'accès au métier est bac+5 [[f-21368d6c]] : la licence seule ne suffit pas, il faut le concours puis le master M2E.
- La formation est **rémunérée** : environ 1 400 € nets/mois en M1 (élève fonctionnaire) et environ 1 800 € nets/mois en M2 (fonctionnaire stagiaire) [[f-2e16f710]]. En contrepartie, les lauréats s'engagent à servir 4 ans dans la fonction publique à leur titularisation [[f-0e8b5602]].
- Le concours à bac+5 continue d'être organisé de façon transitoire pour les sessions 2026 et 2027, uniquement pour les étudiants déjà en master [[f-3b9222c3]] — si tu passes par la licence, tu passeras le concours à bac+3.
- L'affectation se fait selon tes vœux formulés en mai sur la plateforme SIAL et ton classement au concours [[f-d3d7cbcd]].

Si tu veux, je peux te chercher des licences informatique qui proposent un parcours « enseignant » près de chez toi — dis-moi dans quelle zone tu es.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de lycée » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- professeur/e de collège et de lycée
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
[metiers] « professeur certifié » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse'].
--- sortie 3 ---
[metiers] Métier : professeur/e de collège et de lycée.
[[f-21368d6c]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-6cebeed7]] une licence (6 mentions de licence de ma base y sont reliées) ; puis Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] le métier (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Concours externe du CAPES, section numérique et sciences informatiques :
  [[f-ecb3a7a3]] « Depuis la session 2026, le concours externe du Capes est accessible à bac+3. »
  [[f-d018a662]] « Si toutes les licences permettent de s’inscrire aux concours, il est recommandé de suivre une licence proposant un parcours "enseignant" ou un module de préparation aux concours pour devenir professeur. »
  [[f-d7f9acf4]] « Le Capes est un concours qui peut être organisé dans les sections suivantes : arts plastiques, documentation, éducation musicale et chant choral, histoire et géographie, langue corse, langues régionales, langues vivantes étrangères, langue des signes française, langues kanak, lettres, mathématiques, numérique et sciences informatiques, philosophie, physique chimie, sciences économiques et sociales, sciences de la vie et de la Terre, »
  [[f-3b9222c3]] « Le concours à bac+5 continue d’être organisé sur une période transitoire (sessions 2026 et 2027), afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. » (disposition transitoire, jusqu'en 2027)
  Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un lycéen ou un étudiant de licence passera le concours à bac+3.
Master M2E, mention Professeur du second degré :
  [[f-e070aecd]] « Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS, contiennent un ensemble d'enseignements couvrant à la fois l'apprentissage des disciplines et les compétences nécessaires à l'exercice du métier de professeur des écoles, de professeur du second degré ou de conseiller principal d'éducation. »
  [[f-0e8b5602]] « À leur titularisation, les lauréats ayant suivi ces deux années de formation s’engageront à servir pendant 4 ans dans la fonction publique . »
  [[f-54f6e8f1]] « Cette formation diplômante est assurée par les instituts nationaux supérieurs du professorat et de l’éducation (Inspé), intégrés aux universités. »
  [[f-d3d7cbcd]] « L’affectation se fait en fonction des vœux d'affectation qu'ils devront formuler en mai sur la plateforme SIAL et du classement au concours. »
  [[f-2e16f710]] « En M1, en tant qu' élève fonctionnaire , leur rémunération est d’environ 1 400 € nets/mois En M2 , en tant que fonctionnaire stagiaire , leur rémunération est d’environ 1 800 € nets/mois »
[[m-aa8ea845]] accès au métier : « Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. »
[[f-e2f58d7b]] voie d'accès (texte de la fiche Onisep) : « Avec la réforme du recrutement et de la formation initiale des professeurs, les professeurs de collège et lycée seront recrutés sur concours de l'Éducation nationale dès la L3 (3e année de licence), à partir de la session 2026. Toutes les mentions de licences disciplinaires correspondant à l'une des matières enseignées au collège ou au lycée, et celles proposant un parcours « enseignant » ou un module de préparation aux concours pour devenir professeur, permettent de passer le concours de l'enseignement du 2d degré, parmi lesquels le CAPES (certificat d'aptitude au professorat de l'enseignement du second degré), le CAPET (certificat d'aptitude au professorat de l'enseignement technique), le CAPLP (certificat d'aptitude au professorat de lycée professionnel), le CAPEPS (certificat d'aptitude au professorat d'éducation physique et sportive), ou encore le CAFEP (certificat d'aptitude au professorat de l'enseignement privé) pour enseigner dans les établissements privés sous contrat. Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. En M1, en tant qu'élève fonctionnaire, la rémunération est d’environ 1400 € net/mois ; en M2, en tant que fonctionnaire stagiaire, d’environ 1800 € net/mois. Niveau bac + 5 Master M2E (enseignement et éducation) mention professorat du 2d degré »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche a5379f963f

### Messages précédents

(aucun)

### Message de l'élève

Je veux enseigner l'informatique (NSI) au lycée, quel parcours d'études ?

### RÉPONSE à vérifier

Bonne nouvelle : le chemin vers NSI au lycée est très clair, et il vient d'être raccourci par la réforme du recrutement des professeurs. Voici le parcours, étape par étape.

**1. Une licence (3 ans), idéalement en informatique**

La première étape est une licence [[e-6cebeed7]]. Toutes les licences permettent de s'inscrire aux concours, mais il est recommandé de choisir une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]]. La licence Informatique est bien reliée, dans ma base, à la voie qui mène au professorat : elle donne accès au concours externe du CAPES, section numérique et sciences informatiques [[e-0f355a8a]].

**2. Le CAPES, section numérique et sciences informatiques (fin de licence)**

C'est le concours qui correspond à la discipline NSI : la section « numérique et sciences informatiques » fait partie des sections du CAPES [[f-d7f9acf4]], et c'est elle qui évalue cette discipline [[e-0f355a8a]]. Depuis la session 2026, le concours externe du CAPES est accessible à bac+3 [[f-ecb3a7a3]]. Le concours externe comporte deux épreuves écrites d'admissibilité, exclusivement disciplinaires, puis deux épreuves orales d'admission : un exposé disciplinaire suivi d'un échange avec le jury, et un entretien de motivation [[edu-reforme-formation-profs-462747-04]]. (Une voie bac+5 continue d'être organisée pour les sessions 2026 et 2027, mais elle ne concerne que les étudiants déjà en master [[f-3b9222c3]] — pour toi qui pars du lycée, ce sera le concours à bac+3.)

**3. Le master M2E, mention Professeur du second degré (2 ans, rémunéré)**

Une fois le concours réussi, tu accèdes au Master M2E (master enseignement et éducation) mention Professeur du second degré, une formation professionnalisante rémunérée en 2 ans qui articule formation académique, pratique professionnelle et stages [[m-aa8ea845]]. Ces deux années représentent 120 crédits ECTS et couvrent à la fois la discipline et les compétences du métier [[f-e070aecd]]. La formation est assurée par les Inspé, intégrés aux universités [[f-54f6e8f1]]. Pendant la formation, tu es rémunéré : environ 1 400 € nets par mois en M1 comme élève fonctionnaire, et environ 1 800 € nets par mois en M2 comme fonctionnaire stagiaire [[f-2e16f710]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-0e8b5602]], et ton premier poste dépend de tes vœux formulés en mai sur la plateforme SIAL et de ton classement au concours [[f-d3d7cbcd]].

**Au total : 5 ans après le bac** (licence + master M2E), ce qui correspond au niveau d'accès au métier de professeur de collège et de lycée, bac+5 [[f-21368d6c]]. Si tu vises le privé sous contrat, il existe aussi le CAFEP, sur le même principe [[f-e2f58d7b]].

Pour t'aider à choisir ta licence, deux questions : quelles spécialités suis-tu au lycée ? Et dans quelle ville ou région voudrais-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de NSI au lycée » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de collège et de lycée', 'enseignant/e-chercheur/euse', 'professeur/e de maths ou de physique-chimie'].
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment devenir professeur de NSI au lycée : quel diplôme et quel concours (CAPES NSI, agrégation informatique) ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[edu-reforme-formation-profs-462747-05]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les différentes sections du concours
certificat d’aptitude au professorat de l’enseignement du second degré (Capes) ;
certificat d’aptitude au professorat d’éducation physique et sportive (Capeps) ;
conseiller principal d’éducation (CPE) ;
certificat d’aptitude au professorat de l’enseignement technique (Capet) : dès lors que ces sessions sont toutes actuellement organisées au niveau bac + 5, elles seront concernées par la réforme et donc accessibles à bac + 3.
Certificat d’aptitude au professorat de lycée professionnel (CAPLP) : seules les sections d’enseignement général (section anglais-langues vivantes ; section économie et gestion ; section langues vivantes-lettres ; section lettres-histoire et géographie ; section mathématiques-physique chimie) seront concernées par le concours à bac + 3.

[[sp-f199-01]] Service-public.fr, « Quelle est la nomenclature des diplômes par niveau ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Quelle est la nomenclature des diplômes par niveau ?
La nomenclature des diplômes par niveau permet d'indiquer le type de formation nécessaire pour occuper un poste dans le monde professionnel.

Elle est utilisée, en particulier, pour les concours de l'administration.

Tableau - Formation et niveau de diplôme correspondant

Titre du diplôme

Niveau de diplôme

CAP, BEP

3 (anciennement V)

Baccalauréat, BP

4 (anciennement IV)

DEUG, BTS, DUT, DEUST

5 (anciennement III)

Licence, licence professionnelle, BUT

6 (anciennement II)

Maîtrise

6 (anciennement II)

Master, diplôme d'études approfondies, diplôme d'études supérieures spécialisées, diplôme d'ingénieur

7 (anciennement I)

Doctorat, habilitation à diriger des recherches

8 (anciennement I)

[[edu-reforme-formation-profs-462747-04]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les concours du certificat d’aptitude au professorat de l’enseignement du second degré et de conseiller principal d’éducation
La structure du concours externe au professorat
Deux épreuves d’admissibilité

Les épreuves écrites d’admissibilité, exclusivement disciplinaires, ont pour objectif d’évaluer les connaissances du candidat et sa capacité d’analyse à partir de documents.

Deux épreuves d’admission

Les deux épreuves orales d’admission consistent en un exposé disciplinaire suivi d’un échange avec le jury et un entretien de motivation. Elles permettent d’évaluer les qualités d’expression et de clarté du candidat, ainsi que sa capacité d’interaction avec le jury, mais aussi son sens du service public.

La structure du concours de recrutement de conseiller principal d’éducation
Deux épreuves d’admissibilité

Les épreuves écrites d’admissibilité ont pour objectif d’évaluer les connaissances du candidat sur la politique éducative et sa capacité d’analyse à partir de documents.

Deux épreuves d’admission

Les épreuves orales d’admission visent à apprécier la capacité de réflexion du candidat à partir d’une mise en situation en lien avec la vie éducative et sa motivation à rejoindre le service public

[[sp-f15984-01]] Service-public.fr, « Quels titres et diplômes sont reconnus comme étant à finalité professionnelle ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Qu'est-ce qu'un titre ou diplôme à finalité professionnelle ?
Les titres et les diplômes reconnus officiellement comme étant à finalité professionnelle sont délivrés au nom de l'État.

Ils prouvent que vous maîtrisez les compétences, aptitudes et connaissances permettant l'exercice d'activités professionnelles qualifiées.

Ils sont créés après avis des instances consultatives (commission des titres d'ingénieurs, par exemple) dans lesquelles siègent les organisations représentatives d'employeurs et de salariés.

Il s'agit notamment des diplômes suivants :

Bac professionnel ou technologique
Certificat d'aptitude professionnelle (CAP)
Brevet professionnel (BP)
Brevet de technicien supérieur (BTS)
Licence professionnelle
Diplôme d'ingénieur.
--- sortie 3 ---
[metiers] Métier : professeur/e de collège et de lycée.
[[f-21368d6c]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-6cebeed7]] une licence (6 mentions de licence de ma base y sont reliées) ; puis Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] le métier (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Concours externe du CAPES, section numérique et sciences informatiques :
  [[f-ecb3a7a3]] « Depuis la session 2026, le concours externe du Capes est accessible à bac+3. »
  [[f-d018a662]] « Si toutes les licences permettent de s’inscrire aux concours, il est recommandé de suivre une licence proposant un parcours "enseignant" ou un module de préparation aux concours pour devenir professeur. »
  [[f-d7f9acf4]] « Le Capes est un concours qui peut être organisé dans les sections suivantes : arts plastiques, documentation, éducation musicale et chant choral, histoire et géographie, langue corse, langues régionales, langues vivantes étrangères, langue des signes française, langues kanak, lettres, mathématiques, numérique et sciences informatiques, philosophie, physique chimie, sciences économiques et sociales, sciences de la vie et de la Terre, »
  [[f-3b9222c3]] « Le concours à bac+5 continue d’être organisé sur une période transitoire (sessions 2026 et 2027), afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. » (disposition transitoire, jusqu'en 2027)
  Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un lycéen ou un étudiant de licence passera le concours à bac+3.
Master M2E, mention Professeur du second degré :
  [[f-e070aecd]] « Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS, contiennent un ensemble d'enseignements couvrant à la fois l'apprentissage des disciplines et les compétences nécessaires à l'exercice du métier de professeur des écoles, de professeur du second degré ou de conseiller principal d'éducation. »
  [[f-0e8b5602]] « À leur titularisation, les lauréats ayant suivi ces deux années de formation s’engageront à servir pendant 4 ans dans la fonction publique . »
  [[f-54f6e8f1]] « Cette formation diplômante est assurée par les instituts nationaux supérieurs du professorat et de l’éducation (Inspé), intégrés aux universités. »
  [[f-d3d7cbcd]] « L’affectation se fait en fonction des vœux d'affectation qu'ils devront formuler en mai sur la plateforme SIAL et du classement au concours. »
  [[f-2e16f710]] « En M1, en tant qu' élève fonctionnaire , leur rémunération est d’environ 1 400 € nets/mois En M2 , en tant que fonctionnaire stagiaire , leur rémunération est d’environ 1 800 € nets/mois »
[[m-aa8ea845]] accès au métier : « Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. »
[[f-e2f58d7b]] voie d'accès (texte de la fiche Onisep) : « Avec la réforme du recrutement et de la formation initiale des professeurs, les professeurs de collège et lycée seront recrutés sur concours de l'Éducation nationale dès la L3 (3e année de licence), à partir de la session 2026. Toutes les mentions de licences disciplinaires correspondant à l'une des matières enseignées au collège ou au lycée, et celles proposant un parcours « enseignant » ou un module de préparation aux concours pour devenir professeur, permettent de passer le concours de l'enseignement du 2d degré, parmi lesquels le CAPES (certificat d'aptitude au professorat de l'enseignement du second degré), le CAPET (certificat d'aptitude au professorat de l'enseignement technique), le CAPLP (certificat d'aptitude au professorat de lycée professionnel), le CAPEPS (certificat d'aptitude au professorat d'éducation physique et sportive), ou encore le CAFEP (certificat d'aptitude au professorat de l'enseignement privé) pour enseigner dans les établissements privés sous contrat. Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. En M1, en tant qu'élève fonctionnaire, la rémunération est d’environ 1400 € net/mois ; en M2, en tant que fonctionnaire stagiaire, d’environ 1800 € net/mois. Niveau bac + 5 Master M2E (enseignement et éducation) mention professorat du 2d degré »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Réforme formation initiale des professeurs : concours à bac+3, master M2E, quelles conditions pour enseigner au lycée ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[edu-reforme-formation-profs-462747-02]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Le concours de recrutement de professeur des écoles
Avec la réforme, les concours de droit commun accessibles à bac + 3 dès la session 2026 sont repensés et recentrés sur les savoirs fondamentaux et le savoir-être.

Le concours de recrutement de professeur des écoles
La structure du concours externe repensée
Deux épreuves d’admissibilité

La première épreuve écrite vise à tester les connaissances dans les disciplines fondamentales (mathématiques et français). La seconde évalue tous les candidats dans tous les autres domaines d’enseignement (histoire-géographie, EMC, langue vivante, sciences, technologie, arts), à l’exception de l’éducation physique et sportive (EPS) qui le sera lors de la seconde épreuve d’admission, y compris à partir de la production d’élèves.

Deux épreuves d’admission

Les deux épreuves orales d’admission apprécient les capacités d’expression et de réflexion des candidats. La première épreuve consiste en un exposé portant sur les mathématiques ou sur le français. La seconde épreuve d’admission doit permettre d’éprouver la motivation, le sens du service public, le potentiel de transmission des candidats, ainsi que leurs connaissances en EPS.

[[edu-concours-2026-505268-01]] Ministère de l'Éducation nationale, « Concours enseignants de la session 2026 : premiers effets de la réforme de la formation initiale des enseignants | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Concours enseignants de la session 2026 : premiers effets de la réforme de la formation initiale des enseignants
Ces résultats valident le choix d'ouvrir le recrutement dès bac+3 tout en maintenant une voie bac+5 pour les étudiants déjà engagés en master. La double session a permis d'enclencher la réforme et d'élargir le vivier de candidats. Le métier d'enseignant connaît ainsi un premier regain d’attractivité.

[[edu-reforme-formation-profs-462747-05]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les différentes sections du concours
certificat d’aptitude au professorat de l’enseignement du second degré (Capes) ;
certificat d’aptitude au professorat d’éducation physique et sportive (Capeps) ;
conseiller principal d’éducation (CPE) ;
certificat d’aptitude au professorat de l’enseignement technique (Capet) : dès lors que ces sessions sont toutes actuellement organisées au niveau bac + 5, elles seront concernées par la réforme et donc accessibles à bac + 3.
Certificat d’aptitude au professorat de lycée professionnel (CAPLP) : seules les sections d’enseignement général (section anglais-langues vivantes ; section économie et gestion ; section langues vivantes-lettres ; section lettres-histoire et géographie ; section mathématiques-physique chimie) seront concernées par le concours à bac + 3.

[[edu-reforme-formation-profs-462747-01]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, ANNONCÉ, pas encore en vigueur
Une licence universitaire pour devenir professeur des écoles
Dès la rentrée 2026, les bacheliers pourront suivre une nouvelle licence professorat des écoles (LPE). Cette formation spécifique au métier préparera dans de meilleures conditions au nouveau concours de recrutement de professeur des écoles (CRPE), désormais positionné en fin de licence.

La LPE est une formation pluridisciplinaire et universitaire de haut niveau, qui aborde la réalité du métier de professeur des écoles dans toute sa richesse et sa diversité. Elle a pour objectif d’engager le développement d’une approche professionnelle du métier de professeur des écoles.

La licence LPE a pour principaux objectifs :

la consolidation des connaissances fondamentales pour enseigner les mathématiques, le français et l’ensemble des champs disciplinaires de l’école (EPS, sciences, histoire-géographie, langues vivantes, etc.), afin de répondre à l’exigence de polyvalence ;
une première acquisition des connaissances pédagogiques spécifiques aux différents cycles d’enseignement de l’école primaire, depuis la maternelle jusqu’au CM2 ;
la connaissance, la compréhension et la mise en pratique des principes et des valeurs de la République, ainsi que du fonctionnement du système éducatif, afin d’agir de manière responsable dans le cadre d’une mission d’enseignement ;
la découverte progressive du métier de professeur des écoles, grâce à 10 semaines minimum de stages d’observation et de pratiques accompagnées dans les écoles.
--- sortie 5 ---
[metiers] Métiers de licence Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Informatique :
Formation minimale (Onisep) pour ces métiers :
- [[m-0bde4363]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-54bd80d4]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 41 dans ma base ; les 10 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 41 sont dans l'outil suites :
- [[c-aa1944f8]] master « Audiovisuel, médias interactifs numériques, jeux » : [[m-83bb7e8b]] animateur/trice 2D et 3D ; [[m-f6c81e55]] chef/fe de projet multimédia ; [[m-f06c16ac]] concepteur/trice de jeux vidéo ; [[m-4182e8c1]] concepteur/trice de niveaux de jeu Web ; [[m-4c03b19f]] concepteur/trice multimédia ; [[m-771bd84d]] designer/euse sonore
- [[c-8accf46a]] master « Calcul haute performance, simulation » : [[m-b12bbaf9]] ingénieur/e calcul
- [[c-46818085]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-39365e1d]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
- [[c-7eb167c5]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-c5a06679]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-aa9d43a8]] master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » : [[m-2950ba64]] administrateur/trice de base de données ; [[m-91c8eefb]] administrateur/trice de logiciels de laboratoire ; [[m-0d020af8]] administrateur/trice de réseaux ; [[m-203f15d9]] architecte des systèmes d'information ; [[m-1ea29b5e]] chargé/e des méthodes outils et qualité en informatique ; [[m-d066e5ae]] chef/fe de projet informatique ; [[m-cc1ca51b]] consultant/e en informatique décisionnelle ; [[m-407cd75c]] consultant/e informatique ; [[m-474c4cb3]] gestionnaire de contrats informatiques ; [[m-65055096]] ingénieur/e logiciel ; [[m-f9816a95]] ingénieur/e technico-commercial/e en informatique ; [[m-d93705ae]] spécialiste de l'accessibilité numérique
- [[c-c10401f0]] master « Réseaux et télécommunication » : [[m-c2ba3ddc]] administrateur/trice de réseaux ; [[m-527f727d]] architecte des systèmes d'information ; [[m-d5ec4540]] architecte produit industriel ; [[m-e7bc9a22]] architecte réseaux ; [[m-59fa6b0b]] architecte web ; [[m-86301e41]] gestionnaire de parc informatique ; [[m-d24aebc4]] ingénieur/e intégration satellite ; [[m-7d00689f]] ingénieur/e support ; [[m-5327709b]] ingénieur/e système ; [[m-e3c2ebcb]] ingénieur/e systèmes embarqués ; [[m-421e226c]] ingénieur/e technico-commercial/e ; [[m-1ede24c9]] ingénieur/e télécoms et réseaux ; [[m-6283f5e2]] responsable du soutien logistique intégré ; [[m-d78ad946]] spécialiste de l'accessibilité numérique
- [[c-24c7d79c]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
- [[c-7f463262]] master « Traitement du signal et des images » : [[m-e79e90a8]] ingénieur/e traitement de l'image
Accès par étapes (dans l'ordre) :
[[e-0f355a8a]] Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] métier : professeur/e de collège et de lycée (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Le concours demande une licence (bac+3) ; la section numérique et sciences informatiques évalue cette discipline.
Accès par étapes (dans l'ordre) :
[[e-de2ce0c7]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques. Une licence Informatique n'y prépare pas à elle seule.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
