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

## Tâche 8eecf84d3d

### Messages précédents

(aucun)

### Message de l'élève

Je veux être prof de maths au lycée, je fais quoi ?

### RÉPONSE à vérifier

Bonne nouvelle : le chemin vers le professorat de maths vient d'être réformé, et il est devenu plus court. Voici la voie officielle, étape par étape.

## Le parcours en 3 étapes

**1. Une licence (3 ans)** — le plus souvent une licence de mathématiques. Toutes les licences permettent de s'inscrire au concours, mais il est recommandé de choisir une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-89906b45]].

**2. Le CAPES externe, section mathématiques** — c'est le concours de l'Éducation nationale. Depuis la session 2026, il est accessible dès la 3e année de licence (bac+3) [[f-787e8b26]]. Il se compose de deux épreuves écrites d'admissibilité, exclusivement disciplinaires, puis de deux épreuves orales d'admission : un exposé disciplinaire avec échange avec le jury, et un entretien de motivation [[edu-reforme-formation-profs-462747-04]]. (Le concours à bac+5 continue d'exister de façon transitoire pour les sessions 2026 et 2027, mais uniquement pour les étudiants déjà en master [[f-47706479]] — pour toi qui démarres, ce sera le concours à bac+3.)

**3. Le master M2E, mention Professeur du second degré (2 ans)** — c'est la formation professionnalisante que tu intègres une fois le concours réussi. Elle est assurée par les Inspé, intégrés aux universités [[f-562af165]], et articule formation académique, pratique professionnelle et stages [[f-0a519b1b]]. Elle est **rémunérée** : environ 1 400 € nets/mois en M1 (élève fonctionnaire) et environ 1 800 € nets/mois en M2 (fonctionnaire stagiaire) [[f-a21cb292]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-e00f06e8]], et ton affectation dépend de tes vœux formulés sur la plateforme SIAL et de ton classement au concours [[f-1b16953f]].

Au total : niveau bac+5 [[f-919bdfda]], avec une mention « Professeur du second degré » et une spécialisation disciplinaire [[m-2f8b77a7]]. Si tu vises le privé sous contrat, c'est le CAFEP qui joue le même rôle que le CAPES [[f-0a519b1b]].

## Pour t'aider à choisir ta licence

Je peux te chercher les licences de maths qui offrent un parcours enseignant, avec leurs chiffres d'admission. Deux questions :

1. Tu es en terminale générale, avec quelles spécialités ?
2. Tu veux étudier dans quelle ville ou quelle région ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : professeur/e de maths ou de physique-chimie.
[[f-919bdfda]] niveau d'accès (fiche Onisep) : bac + 5.
Accès par étapes (dans l'ordre) :
[[e-6d8d8540]] une licence (15 mentions de licence de ma base y sont reliées) ; puis Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] le métier (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Concours externe du CAPES, section mathématiques :
  [[f-787e8b26]] « Depuis la session 2026, le concours externe du Capes est accessible à bac+3. »
  [[f-89906b45]] « Si toutes les licences permettent de s’inscrire aux concours, il est recommandé de suivre une licence proposant un parcours "enseignant" ou un module de préparation aux concours pour devenir professeur. »
  [[f-8bbdb23b]] « Le Capes est un concours qui peut être organisé dans les sections suivantes : arts plastiques, documentation, éducation musicale et chant choral, histoire et géographie, langue corse, langues régionales, langues vivantes étrangères, langue des signes française, langues kanak, lettres, mathématiques, numérique et sciences informatiques, philosophie, physique chimie, sciences économiques et sociales, sciences de la vie et de la Terre, »
  [[f-47706479]] « Le concours à bac+5 continue d’être organisé sur une période transitoire (sessions 2026 et 2027), afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. » (disposition transitoire, jusqu'en 2027)
  Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un lycéen ou un étudiant de licence passera le concours à bac+3.
Master M2E, mention Professeur du second degré :
  [[f-feb498ca]] « Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS, contiennent un ensemble d'enseignements couvrant à la fois l'apprentissage des disciplines et les compétences nécessaires à l'exercice du métier de professeur des écoles, de professeur du second degré ou de conseiller principal d'éducation. »
  [[f-e00f06e8]] « À leur titularisation, les lauréats ayant suivi ces deux années de formation s’engageront à servir pendant 4 ans dans la fonction publique . »
  [[f-562af165]] « Cette formation diplômante est assurée par les instituts nationaux supérieurs du professorat et de l’éducation (Inspé), intégrés aux universités. »
  [[f-1b16953f]] « L’affectation se fait en fonction des vœux d'affectation qu'ils devront formuler en mai sur la plateforme SIAL et du classement au concours. »
  [[f-a21cb292]] « En M1, en tant qu' élève fonctionnaire , leur rémunération est d’environ 1 400 € nets/mois En M2 , en tant que fonctionnaire stagiaire , leur rémunération est d’environ 1 800 € nets/mois »
[[m-2f8b77a7]] accès au métier : « Une mention "Professeur du second degré" , avec une spécialisation disciplinaire et des compétences en interdisciplinarité. »
[[f-0a519b1b]] voie d'accès (texte de la fiche Onisep) : « Avec la réforme du recrutement et de la formation initiale des professeurs, les professeurs de collège et lycée seront recrutés sur concours de l'Éducation nationale dès la L3 (3e année de licence), à partir de la session 2026. Toutes les mentions de licences disciplinaires correspondant à l'une des matières enseignées au collège ou au lycée, et celles proposant un parcours « enseignant » ou un module de préparation aux concours pour devenir professeur, permettent de passer le concours de l'enseignement du 2d degré, parmi lesquels le CAPES (certificat d'aptitude au professorat de l'enseignement du second degré) ou le CAFEP (certificat d'aptitude au professorat de l'enseignement privé) pour enseigner dans les établissements privés sous contrat. Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. En M1, en tant qu'élève fonctionnaire, la rémunération est d’environ 1400 € net/mois ; en M2, en tant que fonctionnaire stagiaire, d’environ 1800 € net/mois Niveau bac + 5 Master M2E enseignement et éducation mention professorat du 2d degré »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment devenir professeur de mathématiques au lycée : CAPES, agrégation, master MEEF ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[edu-reforme-formation-profs-462747-02]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Le concours de recrutement de professeur des écoles
Avec la réforme, les concours de droit commun accessibles à bac + 3 dès la session 2026 sont repensés et recentrés sur les savoirs fondamentaux et le savoir-être.

Le concours de recrutement de professeur des écoles
La structure du concours externe repensée
Deux épreuves d’admissibilité

La première épreuve écrite vise à tester les connaissances dans les disciplines fondamentales (mathématiques et français). La seconde évalue tous les candidats dans tous les autres domaines d’enseignement (histoire-géographie, EMC, langue vivante, sciences, technologie, arts), à l’exception de l’éducation physique et sportive (EPS) qui le sera lors de la seconde épreuve d’admission, y compris à partir de la production d’élèves.

Deux épreuves d’admission

Les deux épreuves orales d’admission apprécient les capacités d’expression et de réflexion des candidats. La première épreuve consiste en un exposé portant sur les mathématiques ou sur le français. La seconde épreuve d’admission doit permettre d’éprouver la motivation, le sens du service public, le potentiel de transmission des candidats, ainsi que leurs connaissances en EPS.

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

## Tâche a31dc74fe3

### Messages précédents

(aucun)

### Message de l'élève

Data scientist, c'est possible après une licence MIASHS ?

### RÉPONSE à vérifier

Oui, c'est même un chemin bien balisé.

**Le métier demande un bac + 5 minimum** [[f-a22d1446]], et la fiche Onisep précise qu'une première expérience, par exemple de data analyst, est souvent demandée [[f-a9312cee]].

**Les masters qui mènent au métier** : la fiche Onisep du data scientist cite 22 formations minimales, dont 5 dans ma base — parmi elles, les masters « Science des données » [[m-64505320]], « Mathématiques appliquées, statistique » [[m-8960ffbb]], « Mathématiques et applications » [[m-342b491c]], « MIASHS » [[m-7f0e00b5]] et « Mathématiques » [[m-d8cd9c60]].

**Et la licence MIASHS est justement compatible avec ces masters** : le ministère la juge compatible avec le master « Science des données » [[c-9a2f7a8d]], le master « Mathématiques appliquées, statistique » [[c-2ad9395d]], le master « Mathématiques et applications » [[c-647d90bb]] et le master « MIASHS » [[c-ac5222a1]] (liste officielle 2026). « Compatible » veut dire que la licence permet de candidater à ces masters — pas que l'admission est garantie.

Au total, la licence MIASHS fait partie des licences compatibles avec 21 mentions de master, dont « Informatique », « Science des données », « Mathématiques appliquées, statistique » ou encore « Économétrie, statistiques ».

En résumé : licence MIASHS → master en science des données, maths appliquées/statistique ou MIASHS, et tu es sur le chemin officiel vers le métier.

Si tu veux, je peux te chercher les masters « Science des données » ou MIASHS dans une zone précise — tu vises une région en particulier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : data scientist (experte en mégadonnées).
[[f-a22d1446]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 22 formations minimales, dont 5 dans ma base ; liste limitée :
- [[m-d8cd9c60]] master « Mathématiques » (16 formations de cette mention dans ma base)
- [[m-8960ffbb]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
- [[m-342b491c]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
- [[m-7f0e00b5]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » (16 formations de cette mention dans ma base)
- [[m-64505320]] master « Science des données » (7 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Mathématiques » (l'arrêté cite 11 licences compatibles, dont 6 dans ma base ; liste limitée) : [[c-4a5fad49]] « Economie, mathématiques » ; [[c-90c66937]] « Informatique, mathématiques » ; [[c-4a3709a1]] « Mathématiques » ; [[c-ff77e8e0]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-26cbb91e]] « Mathématiques, physique, chimie, informatique » ; [[c-e7bcf05d]] « Mathématiques, sciences de la vie »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
- master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » (l'arrêté cite 17 licences compatibles, dont 8 dans ma base ; liste limitée) : [[c-bdf90c2d]] « Economie » ; [[c-e60e9337]] « Economie et gestion » ; [[c-e671c9d7]] « Economie, mathématiques » ; [[c-c5a06679]] « Informatique » ; [[c-3c064ad7]] « Informatique, mathématiques » ; [[c-ef143d34]] « Mathématiques » ; [[c-ac5222a1]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-0316f974]] « Mathématiques, physique, chimie, informatique »
- master « Science des données » (l'arrêté cite 18 licences compatibles, dont 8 dans ma base ; liste limitée) : [[c-70cad8d2]] « Economie, mathématiques » ; [[c-24c7d79c]] « Informatique » ; [[c-16ef25a7]] « Informatique, mathématiques » ; [[c-2cf20ffa]] « Mathématiques » ; [[c-9a2f7a8d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-37e36978]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-114d8516]] « Mathématiques, physique, chimie, informatique » ; [[c-102fabf9]] « Mathématiques, sciences de la vie »
[[f-a9312cee]] voie d'accès (texte de la fiche Onisep) : « Les data scientist (experts en mégadonnées) sont recrutés au niveau bac + 5 au minimum. Une première expérience, par exemple de data analyst (analyste de données), est souvent demandée. La connaissance d'un secteur d'application (industrie, médical, assurance, finance, etc.) est un plus qui peut s'acquérir au cours d'un stage long. Niveau bac + 5 Master : datamining, statistiques, informatique, MIAGE, big data et fouille de données, data science, big data, données et systèmes connectés, machine learning et data mining, mathématiques et applications, mathématiques appliquées statistiques, sciences des données, mathématiques et informatiques appliquées... Master of science spécialisé data, statistiques et marketing, informatique statistique, etc. Diplôme d'ingénieur avec double compétence en mathématiques et informatique ou spécialisation big data. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[suites] Suites officielles de licence Mathématiques et informatique appliquées aux sciences humaines et sociales.
Libellé à reprendre pour chaque suite : « La licence [mention de licence] fait partie des licences que le ministère juge compatibles avec le master [mention de master] (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. »
Licence Mathématiques et informatique appliquées aux sciences humaines et sociales : 21 mentions de master compatibles.
- Informatique : 220 masters de cette mention dans ma base
- Mathématiques et applications : 95 masters de cette mention dans ma base
- Mathématiques appliquées, statistique : 25 masters de cette mention dans ma base
- Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS : 16 masters de cette mention dans ma base
- Science des données : 7 masters de cette mention dans ma base
- Approches interdisciplinaires de la recherche et de l'enseignement-AIRE : aucun master de cette mention dans ma base
- Didactique des sciences : aucun master de cette mention dans ma base
- Démographie : aucun master de cette mention dans ma base
- Enseignement et éducation (M2E), Conseiller principal d'éducation : aucun master de cette mention dans ma base
- Enseignement et éducation (M2E), Professorat des écoles : aucun master de cette mention dans ma base
- Enseignement et éducation (M2E), Professorat du second degré : aucun master de cette mention dans ma base
- Histoire et philosophie des sciences : aucun master de cette mention dans ma base
- Management des systèmes d'information : aucun master de cette mention dans ma base
- Mathématiques, données et apprentissage : aucun master de cette mention dans ma base
- Métiers de l'enseignement, de l'éducation et de la formation (MEEF), pratique et ingénierie de la formation : aucun master de cette mention dans ma base
- Sciences cognitives : aucun master de cette mention dans ma base
- Sciences du numérique et sport : aucun master de cette mention dans ma base
- Sécurité défense : aucun master de cette mention dans ma base
- Technologies de l'information : aucun master de cette mention dans ma base
- Économie appliquée : aucun master de cette mention dans ma base
- Économétrie, statistiques : aucun master de cette mention dans ma base
Source : MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master, https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf

## Tâche ac46eab3cf

### Messages précédents

(aucun)

### Message de l'élève

Combien gagne un statisticien ?

### RÉPONSE à vérifier

Je n'ai pas de chiffre officiel de salaire pour ce métier dans ma base, donc je ne peux pas te donner un montant fiable — je préfère ne pas inventer.

Ce que je peux te dire sur ce métier, c'est plutôt comment y accéder :

- le niveau d'accès indiqué par la fiche Onisep est bac + 3 [[f-17bb8d6c]] ;
- la fiche cite 12 formations minimales, dont 4 dans ma base : le master « Mathématiques appliquées, statistique » [[m-fe931367]], le master « Mathématiques et applications » [[m-803d8451]], la licence « Mathématiques » [[m-4dad1eaa]] et la licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » [[m-4d519844]] ;
- la fiche Onisep précise que les grandes écoles spécialisées (ENSAE, ENSAI, ISUP) sont « la voie royale », mais que des licences (économie et gestion, MIASHS), des licences pro, le BUT science des données ou des masters (économétrie, statistiques...) sont aussi envisageables [[f-e16bc023]].

Pour les salaires, regarde la fiche métier « Statisticien » sur le site de l'Onisep (onisep.fr), qui donne des fourchettes indicatives, ou les enquêtes de l'INSEE et de France Travail.

Si tu veux, je peux t'aider à trouver les formations qui mènent à ce métier dans ta région — dis-moi où tu habites et où tu en es (terminale, quelle spécialité ?).

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : statisticien/ne.
[[f-17bb8d6c]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 12 formations minimales, dont 4 dans ma base ; liste limitée :
- [[m-fe931367]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
- [[m-803d8451]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
- [[m-4dad1eaa]] licence « Mathématiques » (123 formations de cette mention dans ma base)
- [[m-4d519844]] licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » (36 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
[[f-e16bc023]] voie d'accès (texte de la fiche Onisep) : « Les grandes écoles spécialisées sont la voie royale pour devenir statisticien. Mais d'autres formations, courtes ou universitaires, sont également envisageables. Niveau bac + 3 Licence mention économie et gestion, mention mathématiques et informatique appliquées aux sciences humaines et sociales (MIASHS) Licence pro mention métiers du décisionnel et de la statistique BUT science des données Niveau bac + 5 Master mention économétrie, statistiques ; mention mathématiques appliquées, statistiques ; mention mathématiques et applications, mention mathématiques... Diplôme d'une des 3 écoles de statistique : Ensae (École nationale supérieure de l'administration économique), Ensai (École nationale de la statistique et de l'analyse de l'information) ou Isup (Institut de statistique de l'université Pierre et Marie Curie) »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 6225240750

### Messages précédents

(aucun)

### Message de l'élève

Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?

### RÉPONSE à vérifier

Non — et ce n'est pas parce qu'ils ne le deviennent pas : c'est que ma base ne dit pas ce que deviennent les diplômés d'une formation, métier par métier. Je peux te dire deux choses vérifiées :

**Ce que je sais du master** : le master Mathématiques et applications de l'Université Paris-Est Créteil existe bien [[mm:1501103J3WM1]]. Sur ses diplômés (InserSup, promotions 2023 et 2024), la seule donnée publiée est 17 diplômés sortis des études, suivis à 12 mois — et les taux ne sont pas diffusés par la source. Aucune répartition par métier n'est disponible.

**Ce que le master donne accès à faire** : selon l'Onisep, ce master est une formation minimale pour 14 métiers, dont deux qui portent le nom d'ingénieur : ingénieur/e financier/ère [[m-f96272e3]] et ingénieur/e traitement de l'image [[m-82b9e826]]. Parmi les autres : data scientist [[m-342b491c]], cryptologue [[m-0e5c6a41]], statisticien/ne [[m-803d8451]], économètre statisticien/ne [[m-7d92b6e1]].

Attention à la nuance : « formation minimale » veut dire que ce diplôme permet d'accéder à ces métiers, pas que les diplômés les exercent. Je n'ai aucune donnée sur la part des diplômés de Créteil qui deviennent ingénieurs, ni sur ce qu'ils font en général.

Si tu veux savoir ce que deviennent réellement ses diplômés, le mieux est de contacter directement l'université ou de regarder l'enquête d'insertion de l'établissement.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "pres_de": {"code_insee": "94028", "commune": "Créteil", "rayon_km": 15.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}, "mention_contient": "Mathématiques et applications"}
20 formation(s) trouvée(s)
- [mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil | 0,0 km : Nombre de candidatures lors de la campagne précédente : 501 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1604352FHSG6] MATHEMATIQUES ET APPLICATIONS - Mathématiques appliquées à l'économie et à la finance (MAEF) | Université Paris 1 - Panthéon Sorbonne | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 1071 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 45 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 21 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1604352FY3FB] MATHEMATIQUES ET APPLICATIONS - International Master in Mathematics Applied to Economics & Finance (IMMAEF) | Université Paris 1 - Panthéon Sorbonne | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 619 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 28 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900199SKANG] MATHEMATIQUES ET APPLICATIONS - Mathématiques appliquées (M1) | Université Paris sciences et lettres | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 1437 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 105 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 31 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900282G8KFQ] MATHEMATIQUES ET APPLICATIONS - Mathématiques et applications, parcours sciences des données pour l'ingénieur·e (SCDI) | Sorbonne Université | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 465 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 33 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900282GBIUN] MATHEMATIQUES ET APPLICATIONS - Mathématiques et applications, parcours sciences des données avancé (SCDA) | Sorbonne Université | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 296 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 7 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 22 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900282GJX54] MATHEMATIQUES ET APPLICATIONS - Mathématiques et applications, parcours calcul haute performance (HPC) | Sorbonne Université | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 181 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 5 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 17 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900282GWRZA] MATHEMATIQUES ET APPLICATIONS - Mathématiques et applications, parcours général | Sorbonne Université | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 1505 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 190 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 44 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500048C35XH] INFORMATIQUE - Double Master - Informatique / Mathématiques et applications : parcours Mathématiques et Informatique pour la Sciences des Données | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 1396 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 6 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500048CHZXD] INFORMATIQUE - Double Master - Informatique / Mathématiques et applications : parcours Cryptographie - Sécurité/ Mathématiques et Informatique à la cryptologie et à la sécurité | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 547 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 14 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 12 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052G1RM7] MATHEMATIQUES ET APPLICATIONS - Ingéniérie statistique et informatique de la finance et de l'assurance et du risque | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 53 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 1 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 8 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
- [mm:2500052G768L] MATHEMATIQUES ET APPLICATIONS - Mathématiques Fondamentales et Appliquées | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 103 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 2 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 41 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
- [mm:2500052GDG72] MATHEMATIQUES ET APPLICATIONS - Mathématiques informatique et applications à la cryptologie | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 266 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 10 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 21 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GECF4] MATHEMATIQUES ET APPLICATIONS - Mathématiques et informatique appliquées à la science des données | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 420 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 4 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 6 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GQ7S8] MATHEMATIQUES ET APPLICATIONS - Ingénierie mathématique et biostatistique | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 239 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 42 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GREG4] MATHEMATIQUES ET APPLICATIONS - Mathématiques, modélisation, apprentissage, statistiques | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 361 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 33 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GS1JN] MATHEMATIQUES ET APPLICATIONS - Logos | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 99 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 12 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 29 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GSWFJ] MATHEMATIQUES ET APPLICATIONS - Ingéniérie statistique et informatique de la finance et de l'assurance et du risque | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 564 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 30 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 28 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:2500052GXEUD] MATHEMATIQUES ET APPLICATIONS - Mathématiques Fondamentales et Appliquées | Université Paris Cité | Paris | 11,3 km : Nombre de candidatures lors de la campagne précédente : 802 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 60 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 43 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1502489RK8YJ] MATHEMATIQUES ET APPLICATIONS | École nationale des ponts et chaussées | Champs-sur-Marne | 12,6 km : Nombre de candidatures lors de la campagne précédente : 187 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 5 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 2 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-mon_master, session 2025
--- sortie 2 ---
[metiers] Métiers de master Mathématiques et applications : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Master Mathématiques et applications :
Formation minimale (Onisep) pour ces métiers :
- [[m-0e5c6a41]] cryptologue (niveau d'accès : bac + 5 ; sa fiche en cite 7)
- [[m-342b491c]] data scientist (experte en mégadonnées) (niveau d'accès : bac + 5 ; sa fiche en cite 22)
- [[m-138c904d]] gestionnaire actif/passif (niveau d'accès : bac + 5 ; sa fiche en cite 17)
- [[m-cdabf6d8]] gestionnaire de crise cyber (niveau d'accès : bac + 5 ; sa fiche en cite 10)
- [[m-f96272e3]] ingénieur/e financier/ère (niveau d'accès : bac + 5 ; sa fiche en cite 13)
- [[m-82b9e826]] ingénieur/e traitement de l'image (niveau d'accès : bac + 5 ; sa fiche en cite 17)
- [[m-47a5cf47]] médiateur/trice scientifique (niveau d'accès : bac + 3 ; sa fiche en cite 17)
- [[m-a3d3cf49]] responsable biométrie (niveau d'accès : bac + 5 ; sa fiche en cite 2)
- [[m-1dcec4f6]] responsable des produits structurés actions (niveau d'accès : bac + 5 ; sa fiche en cite 15)
- [[m-803d8451]] statisticien/ne (niveau d'accès : bac + 3 ; sa fiche en cite 12)
- [[m-a62ca7ab]] statisticien/ne en analyse sensorielle (niveau d'accès : bac + 5 ; sa fiche en cite 8)
- [[m-fe05b35e]] statisticien/ne en géomarketing (niveau d'accès : bac + 5 ; sa fiche en cite 5)
- [[m-26862647]] statisticien/ne industriel/le (niveau d'accès : bac + 5 ; sa fiche en cite 6)
- [[m-7d92b6e1]] économètre statisticien/ne (niveau d'accès : bac + 5 ; sa fiche en cite 9)
Accès par étapes (dans l'ordre) :
[[e-f9caeef4]] Doctorat en mathématiques ; puis [[m-35ff1f8c]] métier : enseignant/e-chercheur/euse.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[metiers] « ingénieur » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom contient ces mots :
- actuaire
- cryptologue
- data scientist (experte en mégadonnées)
- développeur/euse informatique
- ingénieur/e calcul
- ingénieur/e financier/ère
- ingénieur/e machine learning (apprentissage automatique)
- ingénieur/e traitement de l'image
- statisticien/ne en analyse sensorielle
- statisticien/ne industriel/le
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 4 ---
[lire_fiche] [fiche mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil (None)
- Admis : 23 admis (session 2025, S1). Définition : Nombre de candidats ayant accepté une proposition
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Nombre de candidatures lors de la campagne précédente : 501 candidatures (campagne précédente, relevé du 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche). Ne dit pas : Un nombre de candidats distincts
- Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S2) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche). Ne dit pas : Un nombre d'admis
- Coût : non disponible (coût des masters non collecté (l'étape B-1 couvre le post-bac)). Définition : Ce que coûte la formation : droits, CVEC ou frais publiés, avec la source de chaque montant. Ne dit pas : Le logement et le matériel
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Part d'admis venant de BUT : 0 % (session 2025, S1). Définition : Part d'admis venant de BUT
- Part de femmes parmi les admis : 56,5 % (session 2025, S1). Définition : Part de femmes parmi les admis
- Part d'admis venant de licence générale : 100 % (session 2025, S1). Définition : Part d'admis venant de licence générale
- Part d'admis venant de licence professionnelle : 0 % (session 2025, S1). Définition : Part d'admis venant de licence professionnelle
- Part d'admis venant du même établissement : 60,9 % (session 2025, S1). Définition : Part d'admis venant du même établissement
- Propositions d'admission : 75 propositions (session 2025, S1). Définition : Nombre total de propositions faites
- Rang du dernier appelé lors de la campagne précédente : 122 rang (campagne précédente, relevé du 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche). Ne dit pas : Un seuil de note
- Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S2). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Taux de candidats classés : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche)
- Taux de propositions d'admission parmi les classés : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche)
- Insertion (InserSup, promotion 2023,2024, MATHEMATIQUES ET APPLICATIONS, Université Paris-Est Créteil, S3) : diplômés sortis des études, suivis à 12 mois 17 diplômés. Ce chiffre concerne l'ensemble des diplômés du master MATHEMATIQUES ET APPLICATIONS de Université Paris-Est Créteil, toutes spécialités confondues ; taux non diffusé par la source
Sources : S1 MESR (SIES), jeu fr-esr-mon_master, session 2025 ; S2 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024
