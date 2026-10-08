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

Bonne nouvelle : le chemin vers le professorat de maths au lycée vient d'être simplifié. Voici les étapes, dans l'ordre :

**1. Une licence (3 ans après le bac)**
Toutes les licences permettent de s'inscrire au concours, mais il est recommandé de choisir une licence avec un parcours « enseignant » ou un module de préparation aux concours [[f-89906b45]]. Pour enseigner les maths, une licence de mathématiques est la voie naturelle.

**2. Le CAPES externe, section mathématiques**
Depuis la session 2026, le concours externe du CAPES est accessible dès la bac+3, donc en fin de licence [[f-787e8b26]]. Il se compose de deux épreuves écrites d'admissibilité (disciplinaires) puis de deux épreuves orales d'admission (exposé disciplinaire et entretien de motivation) [[edu-reforme-formation-profs-462747-04]].

**3. Le master M2E, mention Professeur du second degré (2 ans)**
Une fois le concours réussi, tu entres dans ce master professionnalisant, dispensé dans les Inspé (instituts nationaux supérieurs du professorat et de l'éducation, intégrés aux universités) [[f-562af165]]. Il est rémunéré : environ 1 400 € nets/mois en M1 comme élève fonctionnaire, environ 1 800 € nets/mois en M2 comme fonctionnaire stagiaire [[f-a21cb292]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-e00f06e8]], et ton affectation dépend de tes vœux formulés sur la plateforme SIAL et de ton classement au concours [[f-1b16953f]].

Au total, le niveau d'accès au métier est bac+5 [[f-919bdfda]] : licence + CAPES + master M2E.

Pour t'aider à choisir la licence qui convient, dis-moi : où en es-tu dans tes études (terminale, quelle voie et quelles spécialités ?) ? Et dans quelle zone veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : professeur/e de maths ou de physique-chimie.
[[f-919bdfda]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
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
[chercher_connaissance] 3 section(s) trouvée(s) pour « Comment devenir professeur de mathématiques au lycée : master MEEF, CAPES, agrégation ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[edu-reforme-formation-profs-462747-01]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, ANNONCÉ, pas encore en vigueur
Une licence universitaire pour devenir professeur des écoles
Dès la rentrée 2026, les bacheliers pourront suivre une nouvelle licence professorat des écoles (LPE). Cette formation spécifique au métier préparera dans de meilleures conditions au nouveau concours de recrutement de professeur des écoles (CRPE), désormais positionné en fin de licence.

La LPE est une formation pluridisciplinaire et universitaire de haut niveau, qui aborde la réalité du métier de professeur des écoles dans toute sa richesse et sa diversité. Elle a pour objectif d’engager le développement d’une approche professionnelle du métier de professeur des écoles.

La licence LPE a pour principaux objectifs :

la consolidation des connaissances fondamentales pour enseigner les mathématiques, le français et l’ensemble des champs disciplinaires de l’école (EPS, sciences, histoire-géographie, langues vivantes, etc.), afin de répondre à l’exigence de polyvalence ;
une première acquisition des connaissances pédagogiques spécifiques aux différents cycles d’enseignement de l’école primaire, depuis la maternelle jusqu’au CM2 ;
la connaissance, la compréhension et la mise en pratique des principes et des valeurs de la République, ainsi que du fonctionnement du système éducatif, afin d’agir de manière responsable dans le cadre d’une mission d’enseignement ;
la découverte progressive du métier de professeur des écoles, grâce à 10 semaines minimum de stages d’observation et de pratiques accompagnées dans les écoles.

[[edu-reforme-formation-profs-462747-05]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les différentes sections du concours
certificat d’aptitude au professorat de l’enseignement du second degré (Capes) ;
certificat d’aptitude au professorat d’éducation physique et sportive (Capeps) ;
conseiller principal d’éducation (CPE) ;
certificat d’aptitude au professorat de l’enseignement technique (Capet) : dès lors que ces sessions sont toutes actuellement organisées au niveau bac + 5, elles seront concernées par la réforme et donc accessibles à bac + 3.
Certificat d’aptitude au professorat de lycée professionnel (CAPLP) : seules les sections d’enseignement général (section anglais-langues vivantes ; section économie et gestion ; section langues vivantes-lettres ; section lettres-histoire et géographie ; section mathématiques-physique chimie) seront concernées par le concours à bac + 3.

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
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["mathématiques", "enseignement"]}

## Tâche a31dc74fe3

### Messages précédents

(aucun)

### Message de l'élève

Data scientist, c'est possible après une licence MIASHS ?

### RÉPONSE à vérifier

Oui, c'est un chemin possible, et même un des chemins prévus pour ce métier.

**Le niveau requis.** Le data scientist (experte en mégadonnées) est un métier de niveau bac + 5 [[f-a22d1446]]. La fiche Onisep précise qu'une première expérience, par exemple de data analyst, est souvent demandée, et cite parmi les masters d'accès : data science, big data, sciences des données, mathématiques appliquées statistiques, mathématiques et informatiques appliquées… [[f-a9312cee]]

**La licence MIASHS comme tremplin.** La licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » fait partie des licences que le ministère juge compatibles avec les masters qui sont des formations minimales pour ce métier :
- master « Science des données » [[c-9a2f7a8d]] — 7 formations de cette mention dans ma base [[m-64505320]]
- master « Mathématiques appliquées, statistique » [[c-2ad9395d]] — 25 formations [[m-8960ffbb]]
- master « Mathématiques et applications » [[c-647d90bb]] — 95 formations [[m-342b491c]]
- master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » [[c-ac5222a1]] — 16 formations [[m-7f0e00b5]]
- master « Mathématiques » [[c-ef143d34]] — 16 formations [[m-d8cd9c60]]

Au total, la licence MIASHS est jugée compatible avec 21 mentions de master (liste officielle 2026), dont aussi « Informatique » (220 masters dans ma base) — utile, car le métier demande le double profil maths + informatique.

**Deux nuances à garder en tête :**
- « Compatible » veut dire que la licence te permet de candidater à ces masters, pas que l'admission est garantie ;
- « Formation minimale » veut dire que le master est nécessaire pour viser ce métier, pas qu'il suffit : la fiche Onisep demande souvent en plus une première expérience [[f-a9312cee]].

Si tu me dis dans quelle ville ou région tu veux étudier, je peux te sortir la liste des masters « Science des données » ou « MIASHS » accessibles après cette licence.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : data scientist (experte en mégadonnées).
[[f-a22d1446]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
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
- master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » (l'arrêté cite 17 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-a5d4cbad]] « Droit, informatique » ; [[c-bdf90c2d]] « Economie » ; [[c-e60e9337]] « Economie et gestion » ; [[c-e671c9d7]] « Economie, mathématiques » ; [[c-c5a06679]] « Informatique » ; [[c-3c064ad7]] « Informatique, mathématiques » ; [[c-ef143d34]] « Mathématiques » ; [[c-ac5222a1]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-0316f974]] « Mathématiques, physique, chimie, informatique »
- master « Science des données » (l'arrêté cite 18 licences compatibles, dont 10 dans ma base ; liste limitée) : [[c-2f881d1f]] « Droit, informatique » ; [[c-70cad8d2]] « Economie, mathématiques » ; [[c-24c7d79c]] « Informatique » ; [[c-16ef25a7]] « Informatique, mathématiques » ; [[c-c2c09c40]] « Informatique, sciences de la vie » ; [[c-2cf20ffa]] « Mathématiques » ; [[c-9a2f7a8d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-37e36978]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-114d8516]] « Mathématiques, physique, chimie, informatique » ; [[c-102fabf9]] « Mathématiques, sciences de la vie »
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

Je n'ai pas de chiffre officiel de salaire pour ce métier dans ma base — je préfère te le dire plutôt que d'inventer un montant. Pour une fourchette fiable, le mieux est la fiche Onisep du métier ou les enquêtes d'insertion de l'Insee.

Ce que je peux te dire de vérifié sur le métier :

- **Niveau d'accès** : bac + 3 au minimum pour exercer [[f-17bb8d6c]].
- **Formations minimales** citées par l'Onisep : parmi elles, des licences (Mathématiques, MIASHS), des BUT science des données, et des masters comme « Mathématiques appliquées, statistique » ou « Mathématiques et applications » [[m-fe931367]] [[m-803d8451]].
- **Voie d'accès** : la fiche Onisep présente les grandes écoles spécialisées (ENSAE, ENSAI, ISUP) comme « la voie royale », mais les licences et masters universitaires en maths, éco ou statistiques mènent aussi au métier [[f-e16bc023]].

En pratique, beaucoup de postes de statisticien se prennent plutôt à bac + 5 (master ou école), même si le niveau d'accès officiel est bac + 3.

Tu envisages cette voie ? Si tu me dis ta voie de bac et tes spécialités, je peux te chercher les formations qui y mènent près de chez toi.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : statisticien/ne.
[[f-17bb8d6c]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 12 formations minimales, dont 6 dans ma base ; liste limitée :
- [[m-fe931367]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
- [[m-803d8451]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
- [[m-4dad1eaa]] licence « Mathématiques » (123 formations de cette mention dans ma base)
- [[m-4d519844]] licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » (36 formations de cette mention dans ma base)
- [[m-1d7d76cb]] « BUT science des données parcours exploration et modélisation statistique » (14 formations de ce diplôme dans ma base)
- [[m-f0df4514]] « BUT science des données parcours visualisation, conception d'outils décisionnels » (14 formations de ce diplôme dans ma base)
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

Ma base ne dit pas ce que deviennent les diplômés d'une formation : je n'ai donc pas de chiffre sur la part des diplômés du master Mathématiques et applications de Créteil [[mm:1501103J3WM1]] qui deviennent ingénieurs.

Ce que je peux te dire, ce sont les métiers auxquels ce master donne accès, au sens des conditions d'accès de l'Onisep : le master Mathématiques et applications est la formation minimale pour 14 métiers, dont deux métiers d'ingénieur — ingénieur/e financier/ère [[m-f96272e3]] et ingénieur/e traitement de l'image [[m-82b9e826]]. Parmi les autres : data scientist [[m-342b491c]], cryptologue [[m-0e5c6a41]], statisticien/ne [[m-803d8451]], gestionnaire actif/passif [[m-138c904d]] ou économètre statisticien/ne [[m-7d92b6e1]]. Il ouvre aussi la voie du doctorat en mathématiques, puis celle d'enseignant-e-chercheur-euse [[e-f9caeef4]] [[m-35ff1f8c]].

Attention à deux nuances :
- « formation minimale » veut dire que ce master permet d'accéder à ces métiers, pas que tous les diplômés les exercent ;
- le métier « ingénieur » en général ne figure pas dans cette liste : les métiers d'ingénieur reliés à ce master sont ceux cités ci-dessus.

Si tu veux savoir ce que font concrètement les diplômés de cette formation, le mieux est de regarder l'enquête d'insertion de l'université Paris-Est Créteil ou de contacter directement l'équipe du master.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "departements": ["94"], "mention_contient": "Mathématiques et applications"}
1 formation(s) trouvée(s)
- [mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil : Nombre de candidatures lors de la campagne précédente : 501 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI
--- sortie 2 ---
[metiers] Métiers de master Mathématiques et applications : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Master Mathématiques et applications :
Formation minimale (Onisep) pour ces métiers :
- [[m-0e5c6a41]] cryptologue (niveau d'accès au métier : bac + 5 ; sa fiche en cite 7)
- [[m-342b491c]] data scientist (experte en mégadonnées) (niveau d'accès au métier : bac + 5 ; sa fiche en cite 22)
- [[m-138c904d]] gestionnaire actif/passif (niveau d'accès au métier : bac + 5 ; sa fiche en cite 17)
- [[m-cdabf6d8]] gestionnaire de crise cyber (niveau d'accès au métier : bac + 5 ; sa fiche en cite 10)
- [[m-f96272e3]] ingénieur/e financier/ère (niveau d'accès au métier : bac + 5 ; sa fiche en cite 13)
- [[m-82b9e826]] ingénieur/e traitement de l'image (niveau d'accès au métier : bac + 5 ; sa fiche en cite 17)
- [[m-47a5cf47]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
- [[m-a3d3cf49]] responsable biométrie (niveau d'accès au métier : bac + 5 ; sa fiche en cite 2)
- [[m-1dcec4f6]] responsable des produits structurés actions (niveau d'accès au métier : bac + 5 ; sa fiche en cite 15)
- [[m-803d8451]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
- [[m-a62ca7ab]] statisticien/ne en analyse sensorielle (niveau d'accès au métier : bac + 5 ; sa fiche en cite 8)
- [[m-fe05b35e]] statisticien/ne en géomarketing (niveau d'accès au métier : bac + 5 ; sa fiche en cite 5)
- [[m-26862647]] statisticien/ne industriel/le (niveau d'accès au métier : bac + 5 ; sa fiche en cite 6)
- [[m-7d92b6e1]] économètre statisticien/ne (niveau d'accès au métier : bac + 5 ; sa fiche en cite 9)
Accès par étapes (dans l'ordre) :
[[e-f9caeef4]] Doctorat en mathématiques ; puis [[m-35ff1f8c]] métier : enseignant/e-chercheur/euse.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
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
