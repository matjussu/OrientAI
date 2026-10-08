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

## Tâche ee81996087

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

La MPSI, c'est une classe préparatoire (CPGE) : 2 ans après le bac, puis les concours des écoles, en particulier les écoles d'ingénieurs. Elle ne mène donc pas directement à un métier : c'est l'école que tu intègres ensuite qui débouche sur les métiers.

Une limite honnête d'abord : ma base ne relie pas encore les prépas elles-mêmes à des métiers (elle relie les licences et masters de maths et d'informatique, et les diplômes de santé). Je ne peux donc pas te donner la liste des métiers faits par les anciens de MPSI.

Voilà ce que je peux quand même te montrer :

**Un métier détaillé : ingénieur/e calcul.** Son niveau d'accès est bac + 5 [[f-59abe109]], et sa fiche indique : « Pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master) » [[f-223bd7a1]] — le diplôme d'ingénieur, obtenu en école après la prépa, est l'une de ces voies. Parmi ses formations minimales (14 citées par l'Onisep, dont 1 dans ma base) : le master « Calcul haute performance, simulation » [[m-b12bbaf9]].

**Parmi les métiers de ma base reliés au mot « ingénieur »**, il y a actuaire, cryptologue, data scientist (experte en mégadonnées), développeur/euse informatique, expert/e en sécurité informatique, ingénieur/e financier/ère, ingénieur/e intégration satellite, ingénieur/e logiciel, administrateur/trice de base de données, chargé/e des méthodes outils et qualité en informatique, chef/fe de produit technique en informatique — et 13 autres. Je n'ai pas lu chaque fiche : dis-moi lequel t'intéresse et je te détaille comment y accéder.

Si l'enseignement t'attire, ma base couvre aussi le métier de professeur/e de collège et de lycée.

Et si tu cherches où faire ta MPSI : j'ai 50 prépas MPSI dans ma base, je peux te les trier par ville ou par taux d'accès. Tu veux que je détaille un métier, ou que je cherche des prépas ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["cpge"], "intitule_contient": "MPSI", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
50 formation(s) trouvée(s), liste tronquée aux 5 premières
- [psup:10021] CPGE - MPSI | Lycée Jeanne D'Albret | Saint-Germain-en-Laye : Places : 48 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 25 % (session 2025, S2)
- [psup:10025] CPGE - MPSI | Lycée Saint Exupéry | Mantes-la-Jolie : Places : 36 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 45 % (session 2025, S2)
- [psup:10043] CPGE - MPSI | Lycée Hoche | Versailles : Places : 48 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 10 % (session 2025, S2)
- [psup:10072] CPGE - MPSI | Lycée Sainte Geneviève | Versailles : Places : 140 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 9 % (session 2025, S2)
- [psup:10150] CPGE - MPSI | Lycée Louis Thuillier | Amiens : Places : 48 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 38 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 2 ---
[metiers] « ingénieur » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- actuaire (par un autre nom de sa fiche Onisep)
- administrateur/trice de base de données (par un autre nom de sa fiche Onisep)
- chargé/e des méthodes outils et qualité en informatique (par un autre nom de sa fiche Onisep)
- chef/fe de produit technique en informatique (par un autre nom de sa fiche Onisep)
- cryptologue (par un autre nom de sa fiche Onisep)
- data scientist (experte en mégadonnées) (par un autre nom de sa fiche Onisep)
- développeur/euse informatique (par un autre nom de sa fiche Onisep)
- expert/e en sécurité informatique (par un autre nom de sa fiche Onisep)
- ingénieur/e calcul
- ingénieur/e financier/ère
- ingénieur/e intégration satellite
- ingénieur/e logiciel
(et 13 autres)
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 3 ---
[metiers] Métier : ingénieur/e calcul.
[[f-59abe109]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 14 formations minimales, dont 1 dans ma base ; liste limitée :
- [[m-b12bbaf9]] master « Calcul haute performance, simulation » (4 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Calcul haute performance, simulation » (l'arrêté cite 9 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-8accf46a]] « Informatique » ; [[c-8b5038d3]] « Informatique, mathématiques » ; [[c-3a7bb62d]] « Informatique, sciences de la vie » ; [[c-1bee3108]] « Mathématiques, physique, chimie, informatique » ; [[c-8d66b521]] « Physique »
[[f-223bd7a1]] voie d'accès (texte de la fiche Onisep) : « Pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master). Niveau bac + 5 Diplôme d'ingénieur avec une spécialisation en calcul et modélisation, calcul scientifique... Master mentions calcul haute performance, simulation ; génie mécanique ; informatique ; mathématiques appliquées, statistique ; mathématiques et applications ; transport, mobilités, réseaux... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[metiers] [psup:10021] CPGE - MPSI : je n'ai pas encore relié cette formation à des métiers (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé).
--- sortie 5 ---
[metiers] « enseignant » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- professeur/e de collège et de lycée : relié à ma base.
- professeur/e des écoles : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.

## Tâche e08003767c

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Je n'ai pas pu terminer ma réponse à temps. Repose-moi la question, ou précise-la (une formation, une ville), et je reprends.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Comment devenir infirmier, admission en IFSI via Parcoursup ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.

## Tâche 5181c77719

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Bonne nouvelle : le chemin vers la recherche en maths est clair, et avec maths expertes tu es sur la bonne voie. Voici comment ça s'articule.

**Le métier et son niveau d'accès**

Dans ma base, le métier relié à la recherche en maths est **enseignant-chercheur** (maître de conférences ou professeur des universités) : le niveau d'accès est bac + 8 [[f-567e68ce]]. Le chemin passe par un master, puis un doctorat en mathématiques, puis le métier [[e-3ac7925e]]. Pour être inscrit en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master, avec un parcours établissant l'aptitude à la recherche [[f-9521fc17]]. Ensuite, l'accès aux postes de maître de conférences demande d'être titulaire d'un doctorat et qualifié par une section du CNU, avant de se présenter aux concours de recrutement des établissements [[m-35ff1f8c]] [[f-235cd36b]].

Concrètement, ça se dessine ainsi :
1. **Licence de mathématiques** (3 ans à l'université) — la voie la plus directe ;
2. **Master** (2 ans) — par exemple un master de maths ;
3. **Doctorat** (environ 3 ans) — c'est là que la recherche commence vraiment.

**Les portes d'entrée après le bac**

- La **licence de maths à l'université** est la voie royale et la plus courante ;
- Une **CPGE scientifique** (2 ans, puis les concours des écoles) est aussi une porte d'entrée : elle mène notamment vers des écoles (ENS, écoles d'ingénieurs) d'où l'on peut rejoindre un master puis un doctorat.

Et la licence Maths n'enferme pas : selon la liste officielle 2026, le ministère juge qu'elle est compatible avec 25 mentions de master, dont « Mathématiques et applications » (95 masters dans ma base), « Mathématiques appliquées, statistique » (25), « Mathématiques » (16), ou encore « Informatique » (220) si tu veux garder une porte ouverte vers le numérique.

Pour te proposer des licences ou des CPGE concrètes (avec leurs chiffres d'accès), il me manque deux choses :

1. Quelle est ta deuxième spécialité en terminale ?
2. Dans quelle ville ou région veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 3 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[suites] Suites officielles de licence Mathématiques.
Libellé à reprendre pour chaque suite : « La licence [mention de licence] fait partie des licences que le ministère juge compatibles avec le master [mention de master] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. »
Licence Mathématiques : 25 mentions de master compatibles.
- Informatique : 220 masters de cette mention dans ma base
- Mathématiques et applications : 95 masters de cette mention dans ma base
- Mathématiques appliquées, statistique : 25 masters de cette mention dans ma base
- Mathématiques : 16 masters de cette mention dans ma base
- Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS : 16 masters de cette mention dans ma base
- Actuariat : 9 masters de cette mention dans ma base
- Science des données : 7 masters de cette mention dans ma base
- Cybersécurité : 4 masters de cette mention dans ma base
- Approches interdisciplinaires de la recherche et de l'enseignement-AIRE : aucun master de cette mention dans ma base
- Didactique des sciences : aucun master de cette mention dans ma base
- Enseignement et éducation Conseiller principal d'éducation : aucun master de cette mention dans ma base
- Enseignement et éducation Professorat du second degré : aucun master de cette mention dans ma base
- Histoire et philosophie des sciences : aucun master de cette mention dans ma base
- Informatique et ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Informatique fondamentale et appliquée : aucun master de cette mention dans ma base
- Ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Mathématique physique : aucun master de cette mention dans ma base
- Mathématiques, données et apprentissage : aucun master de cette mention dans ma base
- Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation : aucun master de cette mention dans ma base
- Science de la durabilité : aucun master de cette mention dans ma base
- Sciences cognitives : aucun master de cette mention dans ma base
- Sciences du numérique et sport : aucun master de cette mention dans ma base
- Statistique et économie du risque : aucun master de cette mention dans ma base
- Systèmes de calculs embarqués : aucun master de cette mention dans ma base
- Sécurité défense : aucun master de cette mention dans ma base
Source : MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master, https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf

## Tâche 7abc95e09c

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Bonne nouvelle : le chemin vers la recherche en maths est clair, et avec maths expertes tu es sur la bonne voie. Voici comment ça s'articule.

**Le métier et son niveau d'accès**

Dans ma base, le métier relié à la recherche en maths est **enseignant-chercheur** (maître de conférences ou professeur des universités) : le niveau d'accès est bac + 8. Le chemin passe par un master, puis un doctorat en mathématiques, puis le métier. Pour être inscrit en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master, avec un parcours établissant l'aptitude à la recherche. Ensuite, l'accès aux postes de maître de conférences demande d'être titulaire d'un doctorat et qualifié par une section du CNU, avant de se présenter aux concours de recrutement des établissements.

Concrètement, ça se dessine ainsi :
1. **Licence de mathématiques** (3 ans à l'université) — la voie la plus directe ;
2. **Master** (2 ans) — par exemple un master de maths ;
3. **Doctorat** (environ 3 ans) — c'est là que la recherche commence vraiment.

**Les portes d'entrée après le bac**

- La **licence de maths à l'université** est la voie royale et la plus courante ;
- Une **CPGE scientifique** (2 ans, puis les concours des écoles) est aussi une porte d'entrée : elle mène notamment vers des écoles (ENS, écoles d'ingénieurs) d'où l'on peut rejoindre un master puis un doctorat.

Et la licence Maths n'enferme pas : selon la liste officielle 2026, le ministère juge qu'elle est compatible avec 25 mentions de master, dont « Mathématiques et applications » (95 masters dans ma base), « Mathématiques appliquées, statistique » (25), « Mathématiques » (16), ou encore « Informatique » (220) si tu veux garder une porte ouverte vers le numérique.

Pour te proposer des licences ou des CPGE concrètes (avec leurs chiffres d'accès), il me manque deux choses :

1. Quelle est ta deuxième spécialité en terminale ?
2. Dans quelle ville ou région veux-tu étudier ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour la recherche en maths à l'université, le doctorat est indispensable.

**Ce que dit la fiche officielle du métier d'enseignant-chercheur :**

- Le niveau d'accès est **bac + 8** : environ 8 ans d'études pour obtenir le doctorat avant d'être recruté sur concours [[f-567e68ce]] ;
- Pour être inscrit en doctorat, il faut être titulaire d'un **master** (ou d'un diplôme conférant le grade de master), à l'issue d'un parcours établissant l'aptitude à la recherche [[f-9521fc17]] ;
- Pour accéder aux postes de **maître de conférences**, il faut être titulaire d'un doctorat **et** être qualifié par une section du CNU, avant de se présenter aux concours de recrutement des établissements [[m-35ff1f8c]] ;
- Pour devenir **professeur des universités**, il faut en plus une HDR (habilitation à diriger des recherches) [[f-235cd36b]].

**Concrètement, ton parcours ressemblerait à :**

1. Licence de maths (3 ans) ;
2. Master de maths (2 ans) ;
3. Doctorat (environ 3 ans) — c'est là que tu fais vraiment de la recherche, sous la direction d'un directeur de thèse.

Donc : licence → master → doctorat, et le doctorat est le diplôme qui te donne accès au métier de chercheur/enseignant-chercheur en maths.

Une précision honnête : ma base décrit en détail la voie universitaire (enseignant-chercheur). Pour la recherche hors université (par exemple chargé de recherche au CNRS), je n'ai pas d'information vérifiée dans ma base — mais dans les faits, le chemin passe aussi par un doctorat.

Pour avancer concrètement : dans quelle ville ou région voudrais-tu faire ta licence ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 3 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[suites] Suites officielles de licence Mathématiques.
Libellé à reprendre pour chaque suite : « La licence [mention de licence] fait partie des licences que le ministère juge compatibles avec le master [mention de master] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. »
Licence Mathématiques : 25 mentions de master compatibles.
- Informatique : 220 masters de cette mention dans ma base
- Mathématiques et applications : 95 masters de cette mention dans ma base
- Mathématiques appliquées, statistique : 25 masters de cette mention dans ma base
- Mathématiques : 16 masters de cette mention dans ma base
- Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS : 16 masters de cette mention dans ma base
- Actuariat : 9 masters de cette mention dans ma base
- Science des données : 7 masters de cette mention dans ma base
- Cybersécurité : 4 masters de cette mention dans ma base
- Approches interdisciplinaires de la recherche et de l'enseignement-AIRE : aucun master de cette mention dans ma base
- Didactique des sciences : aucun master de cette mention dans ma base
- Enseignement et éducation Conseiller principal d'éducation : aucun master de cette mention dans ma base
- Enseignement et éducation Professorat du second degré : aucun master de cette mention dans ma base
- Histoire et philosophie des sciences : aucun master de cette mention dans ma base
- Informatique et ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Informatique fondamentale et appliquée : aucun master de cette mention dans ma base
- Ingénierie des systèmes complexes : aucun master de cette mention dans ma base
- Mathématique physique : aucun master de cette mention dans ma base
- Mathématiques, données et apprentissage : aucun master de cette mention dans ma base
- Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation : aucun master de cette mention dans ma base
- Science de la durabilité : aucun master de cette mention dans ma base
- Sciences cognitives : aucun master de cette mention dans ma base
- Sciences du numérique et sport : aucun master de cette mention dans ma base
- Statistique et économie du risque : aucun master de cette mention dans ma base
- Systèmes de calculs embarqués : aucun master de cette mention dans ma base
- Sécurité défense : aucun master de cette mention dans ma base
Source : MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master, https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf
--- sortie 5 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 6 ---
[metiers] « chargé de recherche » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['conseiller/ère en assurances', 'hotliner/euse (téléassistant/e en informatique)', "chargé/e d'études média"].
