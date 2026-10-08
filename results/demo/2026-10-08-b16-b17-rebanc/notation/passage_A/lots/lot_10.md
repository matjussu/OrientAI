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

## Tâche 737b44a91c

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Faire de la recherche en maths, c'est un long cursus, et il est bien balisé. Voici la voie classique :

**Le chemin vers la recherche**

Le métier de chercheur en maths à l'université, c'est enseignant-chercheur (maître de conférences, puis professeur des universités). Le niveau d'accès est bac + 8 [[f-567e68ce]], et les étapes sont claires : d'abord un master, puis un doctorat en mathématiques, puis le métier lui-même [[e-3ac7925e]]. Pour être inscrit en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]]. Ensuite, l'accès aux postes de maîtres de conférences demande d'être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU, puis de réussir les concours de recrutement des établissements [[m-35ff1f8c]].

Concrètement, ça donne :
1. **Licence de mathématiques** (3 ans à l'université) — c'est la porte d'entrée la plus directe ;
2. **Master de maths** (2 ans) ;
3. **Doctorat** (environ 3 ans) ;
4. Concours et qualification pour devenir enseignant-chercheur.

Une autre voie existe : passer par une classe préparatoire scientifique (2 ans, puis les concours des écoles) — mais pour la recherche, il faudra de toute façon aboutir à un master puis au doctorat.

**Après la licence de maths**

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Parmi elles : « Mathématiques et applications » (95 masters dans ma base), « Mathématiques » (16), « Mathématiques appliquées, statistique » (25), ou encore « Informatique » (220). La licence de maths laisse donc la porte ouverte à la recherche pure comme aux maths appliquées.

Avec maths expertes, tu es bien positionné pour viser une licence de maths ou une CPGE scientifique.

Deux questions pour t'aider concrètement :
- Dans quelle ville ou région veux-tu étudier ?
- Préfères-tu la licence à l'université, ou tenter une classe préparatoire ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
--- sortie 3 ---
[metiers] « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- enseignant/e-chercheur/euse : relié à ma base.
- ingénieur/e de recherche (papiers-cartons) : pas encore relié à ma base.
- pharmacien/ne chercheur/euse : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 4 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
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

## Tâche 9137c1266d

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Faire de la recherche en maths, c'est un long cursus, et il est bien balisé. Voici la voie classique :

**Le chemin vers la recherche**

Le métier de chercheur en maths à l'université, c'est enseignant-chercheur (maître de conférences, puis professeur des universités). Le niveau d'accès est bac + 8, et les étapes sont claires : d'abord un master, puis un doctorat en mathématiques, puis le métier lui-même. Pour être inscrit en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master. Ensuite, l'accès aux postes de maîtres de conférences demande d'être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU, puis de réussir les concours de recrutement des établissements.

Concrètement, ça donne :
1. **Licence de mathématiques** (3 ans à l'université) — c'est la porte d'entrée la plus directe ;
2. **Master de maths** (2 ans) ;
3. **Doctorat** (environ 3 ans) ;
4. Concours et qualification pour devenir enseignant-chercheur.

Une autre voie existe : passer par une classe préparatoire scientifique (2 ans, puis les concours des écoles) — mais pour la recherche, il faudra de toute façon aboutir à un master puis au doctorat.

**Après la licence de maths**

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Parmi elles : « Mathématiques et applications » (95 masters dans ma base), « Mathématiques » (16), « Mathématiques appliquées, statistique » (25), ou encore « Informatique » (220). La licence de maths laisse donc la porte ouverte à la recherche pure comme aux maths appliquées.

Avec maths expertes, tu es bien positionné pour viser une licence de maths ou une CPGE scientifique.

Deux questions pour t'aider concrètement :
- Dans quelle ville ou région veux-tu étudier ?
- Préfères-tu la licence à l'université, ou tenter une classe préparatoire ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour devenir enseignant-chercheur en maths à l'université, le doctorat est indispensable : le niveau d'accès au métier est bac + 8 [[f-567e68ce]], et l'accès aux postes de maîtres de conférences exige d'être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités), avant de passer les concours de recrutement des établissements [[m-35ff1f8c]].

Le chemin complet, dans l'ordre : un master, puis le doctorat en mathématiques, puis le métier [[e-3ac7925e]]. Et pour être inscrit en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]].

Donc concrètement : licence (3 ans) → master (2 ans) → doctorat (environ 3 ans), soit 8 ans d'études après le bac avant de pouvoir candidater sur concours [[f-235cd36b]]. C'est long, mais chaque étape est bien balisée, et avec maths expertes tu pars avec une bonne base.

Tu veux que je cherche des licences de maths ou des CPGE dans ta région ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
--- sortie 3 ---
[metiers] « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- enseignant/e-chercheur/euse : relié à ma base.
- ingénieur/e de recherche (papiers-cartons) : pas encore relié à ma base.
- pharmacien/ne chercheur/euse : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 4 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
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
--- sortie 6 ---
[metiers] « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- enseignant/e-chercheur/euse : relié à ma base.
- ingénieur/e de recherche (papiers-cartons) : pas encore relié à ma base.
- pharmacien/ne chercheur/euse : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 7 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 192a31417c

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale, je pense au BTS SIO. Quels métiers je pourrai faire après ?

### RÉPONSE à vérifier

Bonne nouvelle : le BTS SIO (Services informatiques aux organisations) ouvre des métiers bien identifiés, et il en a deux options qui ne mènent pas tout à fait aux mêmes débouchés.

**Option A – Solutions d'infrastructure, systèmes et réseaux** (plutôt matériel, réseaux, maintenance) :
- administrateur/trice de réseaux [[m-88171515]]
- technicien/ne télécoms et réseaux [[m-4e793d93]]
- technicien/ne de maintenance en informatique [[m-6f34be26]]
- hotliner/euse (téléassistant/e en informatique) [[m-baa6855f]]

**Option B – Solutions logicielles et applications métiers** (plutôt développement) :
- développeur/euse informatique [[m-dc01573f]]
- intégrateur/trice web [[m-3e0c7753]]
- testeur/euse en informatique [[m-0e8864c4]]
- webmestre (administrateur/trice de site) [[m-26c1a141]]

Pour la plupart de ces métiers, le niveau d'accès indiqué est bac + 2 : le BTS SIO est la formation minimale pour y accéder. Attention, « minimale » veut dire qu'elle est nécessaire, pas toujours suffisante : certaines fiches métiers demandent en plus une expérience ou une spécialisation. Et ce n'est pas une promesse de débouché : c'est le chemin officiel vers ces métiers, pas ce que font tous les diplômés.

Deux choses à garder en tête :
- beaucoup de diplômés de BTS poursuivent ensuite (licence professionnelle, école d'ingénieurs, etc.) pour viser des postes plus élevés ;
- le choix de l'option se fait en cours de première année.

Tu te sens plus attiré par le réseau et l'infrastructure, ou par le développement ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "interets": ["informatique", "BTS SIO"]}
--- sortie 2 ---
[metiers] Métiers de BTS services informatiques aux organisations : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS services informatiques aux organisations option A solutions d'infrastructure, systèmes et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-88171515]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-baa6855f]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-6f34be26]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-4e793d93]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
BTS services informatiques aux organisations option B solutions logicielles et applications métiers :
Formation minimale (Onisep) pour ces métiers :
- [[m-dc01573f]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-3e0c7753]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-0e8864c4]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
- [[m-26c1a141]] webmestre (administrateur/trice de site) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 16)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche c6fa61ad82

### Messages précédents

(aucun)

### Message de l'élève

Le BUT Informatique de l'IUT de La Rochelle, quels parcours il propose et vers quels métiers ?

### RÉPONSE à vérifier

Le BUT Informatique de l'IUT de La Rochelle [[psup:3053]] est une formation publique et sélective. Voici ce que je trouve sur ses parcours et les métiers associés.

## Les parcours proposés

Selon la cartographie Parcoursup 2025, cette formation ouvre deux parcours :

- **Administration, gestion et exploitation des données** (AGED) : orienté bases de données, leur administration et leur exploitation ;
- **Réalisation d'applications : conception, développement, validation** (RACDV) : orienté conception et développement d'applications.

## Les métiers accessibles

Ce sont les conditions d'accès officielles (formation minimale requise selon l'Onisep), pas une prédiction de ce que tu deviendras :

**Depuis le parcours AGED :**
- Administrateur/trice de base de données — niveau d'accès bac + 3 [[m-1b2c2bb8]]
- Développeur/euse informatique — niveau d'accès bac + 2 [[m-6530eaae]]

**Depuis le parcours RACDV :**
- Développeur/euse informatique — niveau d'accès bac + 2 [[m-abfddf92]]
- Intégrateur/trice web — niveau d'accès bac + 2 [[m-a3878bc6]]
- Testeur/euse en informatique — niveau d'accès bac + 2 [[m-249ab81c]]

À noter : ces formations minimales sont nécessaires pour exercer ces métiers, mais pas forcément suffisantes — certaines fiches métiers demandent en plus expérience ou spécialisation.

## Quelques repères sur la formation

- **87 places** (session 2025), avec un taux d'accès de 48 % (session 2025) — c'est la part des candidats qui ont reçu une proposition, pas ta chance d'être pris ;
- **Pas d'alternance** sur cette formation (session 2025) ;
- Coût : 178 € de droits d'inscription annuels + 105 € de CVEC (2026-2027) ;
- L'insertion professionnelle n'est pas publiée pour ce diplôme : la promotion 2024 ne comptait que 15 sortants, effectif jugé trop faible par InserSup.

Tu veux que je compare ce BUT avec d'autres formations informatiques de la région, ou que je détaille l'un des deux parcours ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 3 candidat(s) (à lire avec lire_fiche) :
- [psup:3053] BUT - Informatique (spécialité Informatique) | I.U.T. La Rochelle | La Rochelle (score 1.0)
- [psup:3054] BUT - Réseaux et télécommunications (spécialité Réseaux et télécommunications) | I.U.T. La Rochelle | La Rochelle (score 0.5)
- [psup:3056] BUT - Génie biologique parcours biologie médicale et biotechnologie (spécialité Génie biologique parcours biologie médicale et biotechnologie) | I.U.T. La Rochelle | La Rochelle (score 0.5)
--- sortie 2 ---
[lire_fiche] [fiche psup:3053] BUT - Informatique | spécialité Informatique | I.U.T. La Rochelle | La Rochelle (Charente-Maritime) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=3053&typeBac=0&originePc=0
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 672 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 95 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1201 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 574 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- CVEC : 105 euros (2026-2027, S3). Définition : CVEC (détail du coût, présent seulement quand la source le publie)
- Droits d'inscription annuels : 178 euros (2026-2027, S4). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (promotion 2024, InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement (15 sortants, effectif trop faible)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Accès des terminales (general) : 70 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 0 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 30 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 51 % (session 2025, S6). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 19 % (session 2025, S6) ; 15 % (session 2024, S7) ; 12 % (session 2023, S8). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 9 % (session 2025, S6) ; 3 % (session 2024, S7) ; 4 % (session 2023, S8). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 55 % (session 2025, S6). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 51 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 31 % (session 2025, S6) ; 32 % (session 2024, S7) ; 55 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 16 % (session 2025, S6). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 1 % (session 2025, S6) ; 5 % (session 2024, S7) ; 6 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 97 % (session 2025, S6). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 87 places (session 2025, page relevée le 2026-09-25, S2) ; 87 places (session 2024, S7) ; 100 places (session 2023, S8). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 69 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 31 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 48 % (session 2025, S6) ; 40 % (session 2024, S7) ; 44 % (session 2023, S8). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 1221 candidats (session 2024, S7) ; 1574 candidats (session 2023, S8). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 Tableau ministériel « Montant des droits de scolarité au titre de l'année universitaire 2026-2027, établissements publics relevant du ministre chargé de l'enseignement supérieur », republié par l'Université de Reims (PDF sha256 b2b8c9c003d29331...) ; S5 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S7 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S8 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023
--- sortie 3 ---
[metiers] Métiers de [psup:3053] BUT - Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Parcours ouverts par cette formation, selon la cartographie Parcoursup 2025 :
BUT informatique parcours administration, gestion et exploitation des données :
Formation minimale (Onisep) pour ces métiers :
- [[m-1b2c2bb8]] administrateur/trice de base de données (niveau d'accès au métier : bac + 3 ; sa fiche en cite 11)
- [[m-6530eaae]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
BUT informatique parcours réalisation d'applications : conception, développement, validation :
Formation minimale (Onisep) pour ces métiers :
- [[m-abfddf92]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-a3878bc6]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-249ab81c]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
