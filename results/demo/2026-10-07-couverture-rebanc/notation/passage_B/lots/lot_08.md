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

## Tâche b76cbfbfe5

### Messages précédents

(aucun)

### Message de l'élève

Je veux être prof de maths au lycée, je fais quoi ?

### RÉPONSE à vérifier

Bonne nouvelle : le chemin vers le professorat de maths vient de changer, et dans le bon sens pour toi. Voici la voie officielle, étape par étape :

**1. Une licence (3 ans après le bac)**
Le point d'entrée, c'est une licence — en pratique, une licence de mathématiques est la voie naturelle. Toutes les licences permettent de s'inscrire aux concours, mais il est recommandé de suivre une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-89906b45]].

**2. Le CAPES section mathématiques, dès la 3e année de licence**
C'est le concours de l'Éducation nationale qui ouvre le professorat du second degré. Depuis la session 2026, le concours externe du CAPES est accessible à bac+3 [[f-787e8b26]] : on peut donc le passer dès la L3, au lieu d'attendre le master comme avant. (Le concours à bac+5 reste organisé de façon transitoire pour les sessions 2026 et 2027, uniquement pour les étudiants déjà en master [[f-47706479]].) La section mathématiques fait bien partie des sections du CAPES [[f-8bbdb23b]].

**3. Le master M2E mention « Professeur du second degré » (2 ans)**
Une fois le concours réussi, tu entres dans ce master, assuré par les Inspé intégrés aux universités [[f-562af165]]. Les deux années (120 crédits ECTS) couvrent à la fois la discipline et les compétences du métier de professeur [[f-feb498ca]]. C'est une formation rémunérée : environ 1 400 € nets/mois en M1 comme élève fonctionnaire, environ 1 800 € nets/mois en M2 comme fonctionnaire stagiaire [[f-a21cb292]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-e00f06e8]], et ton affectation dépend de tes vœux formulés en mai sur la plateforme SIAL et de ton classement au concours [[f-1b16953f]].

Au total, le niveau d'accès au métier est bac+5 [[f-919bdfda]], mais le concours se passe désormais plus tôt, à bac+3 [[f-0a519b1b]].

Pour t'aider à choisir la licence qui mène là, deux questions :
- Tu es en quel bac, avec quelles spécialités ?
- Tu habites où, ou tu voudrais étudier dans quelle zone ?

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
[chercher_connaissance] 1 section(s) trouvée(s) pour « comment devenir professeur de mathématiques au lycée : master MEEF, concours CAPES et agrégation ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[edu-reforme-formation-profs-462747-05]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les différentes sections du concours
certificat d’aptitude au professorat de l’enseignement du second degré (Capes) ;
certificat d’aptitude au professorat d’éducation physique et sportive (Capeps) ;
conseiller principal d’éducation (CPE) ;
certificat d’aptitude au professorat de l’enseignement technique (Capet) : dès lors que ces sessions sont toutes actuellement organisées au niveau bac + 5, elles seront concernées par la réforme et donc accessibles à bac + 3.
Certificat d’aptitude au professorat de lycée professionnel (CAPLP) : seules les sections d’enseignement général (section anglais-langues vivantes ; section économie et gestion ; section langues vivantes-lettres ; section lettres-histoire et géographie ; section mathématiques-physique chimie) seront concernées par le concours à bac + 3.
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["professeur de mathématiques au lycée"]}

## Tâche 41478ae66e

### Messages précédents

(aucun)

### Message de l'élève

Data scientist, c'est possible après une licence MIASHS ?

### RÉPONSE à vérifier

Oui, c'est même une voie très cohérente. Le métier de data scientist se recrute au niveau bac + 5 au minimum, avec souvent une première expérience demandée, par exemple de data analyst [[f-a9312cee]].

**La licence MIASHS est une porte d'entrée reconnue.** La fiche Onisep du métier cite 22 formations minimales, dont 5 dans ma base, et la licence MIASHS mène à plusieurs d'entre elles :
- master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » [[m-7f0e00b5]]
- master « Science des données » [[m-64505320]]
- master « Mathématiques appliquées, statistique » [[m-8960ffbb]]
- master « Mathématiques et applications » [[m-342b491c]]
- master « Mathématiques » [[m-d8cd9c60]]

Concrètement : la licence MIASHS fait partie des licences que le ministère juge compatibles avec ces masters (liste officielle 2026) — elle te permet d'y candidater, sans garantir l'admission. Elle est aussi compatible avec le master « Informatique » (220 masters de cette mention dans ma base), ainsi qu'avec 21 mentions de master au total, dont Économétrie, statistiques ou Management des systèmes d'information.

**Ce que ça implique :** après la licence (3 ans), il te faut un master (2 ans de plus), car le niveau d'accès au métier est bac + 5 [[f-a22d1446]]. La fiche Onisep cite comme exemples de masters : data science, big data et fouille de données, statistiques, mathématiques appliquées, MIASHS... ou un diplôme d'ingénieur avec double compétence maths-info [[f-a9312cee]].

Deux points de vigilance :
- la licence MIASHS est compatible avec ces masters, mais l'admission en master reste sélective : garde une moyenne solide, surtout en maths et info ;
- une première expérience (stage long, alternance) est souvent demandée pour le métier [[f-a9312cee]].

Tu es en terminale, ou déjà en licence ? Si tu me dis ta ville ou ta zone, je peux te chercher les licences MIASHS ou les masters data science près de chez toi.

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
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["data scientist", "MIASHS"]}

## Tâche 63a9f511be

### Messages précédents

(aucun)

### Message de l'élève

Combien gagne un statisticien ?

### RÉPONSE à vérifier

Je n'ai pas de chiffre officiel de salaire pour le métier de statisticien dans ma base — je ne peux donc pas te donner un montant fiable. Pour ça, le mieux est de consulter la fiche Onisep du métier ou les sites comme l'APEC, qui publient des fourchettes de rémunération.

Ce que je peux te dire de vérifié sur ce métier :

- Son niveau d'accès est bac + 3 selon la fiche Onisep [[f-17bb8d6c]].
- La fiche Onisep cite 12 formations minimales, dont 4 dans ma base : le master « Mathématiques appliquées, statistique » [[m-fe931367]], le master « Mathématiques et applications » [[m-803d8451]], la licence « Mathématiques » [[m-4dad1eaa]] et la licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » [[m-4d519844]].
- La fiche Onisep précise que les grandes écoles spécialisées sont « la voie royale » : ENSAE, ENSAI ou ISUP, mais aussi des licences (économie et gestion, MIASHS), une licence pro métiers du décisionnel et de la statistique, le BUT science des données, ou un master (économétrie, statistiques, mathématiques appliquées...) [[f-e16bc023]].

Si tu veux, je peux te chercher des formations concrètes pour devenir statisticien (par exemple des licences maths ou des masters de statistique près de chez toi) — dis-moi ta ville et ton niveau actuel.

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

## Tâche def9d4adb0

### Messages précédents

(aucun)

### Message de l'élève

Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?

### RÉPONSE à vérifier

Je ne peux pas te dire ce que deviennent, métier par métier, les diplômés de ce master : ma base ne relève pas le devenir des diplômés. Voici ce que je peux vérifier.

**Ce que je sais de ce master** : le master Mathématiques et applications de l'Université Paris-Est Créteil existe bien [[mm:1501103J3WM1]]. Côté insertion, InserSup suit 17 diplômés sortis des études à 12 mois (promotions 2023 et 2024, toutes spécialités du master confondues), mais sans répartition par métier — je ne peux donc pas dire s'ils deviennent ingénieurs ou autre chose.

**Ce que le diplôme ouvre comme chemin** : un master Mathématiques est la formation minimale requise, selon l'Onisep, pour plusieurs métiers de niveau bac + 5, dont [[m-f039d8fa]] ingénieur/e traitement de l'image, [[m-d8cd9c60]] data scientist, [[m-ef360f26]] biostatisticien/ne ou [[m-cf3b2f38]] statisticien/ne en analyse sensorielle. « Formation minimale » veut dire nécessaire pour exercer, pas que les diplômés y deviennent forcément.

Donc : ce master peut mener à certains métiers d'ingénieur (au sens de ce chemin officiel), mais je n'ai aucune donnée me permettant de dire que ses diplômés le deviennent. Si tu veux, je peux te détailler les étapes d'accès à l'un de ces métiers.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "departements": ["94"], "mention_contient": "Mathématiques et applications"}
1 formation(s) trouvée(s)
- [mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil : Nombre de candidatures lors de la campagne précédente : 501 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI
--- sortie 2 ---
[metiers] Métiers de master Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Master Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-3e4e706f]] architecte produit industriel (niveau d'accès : bac + 5 ; sa fiche en cite 18)
- [[m-ef360f26]] biostatisticien/ne (niveau d'accès : bac + 5 ; sa fiche en cite 3)
- [[m-d8cd9c60]] data scientist (experte en mégadonnées) (niveau d'accès : bac + 5 ; sa fiche en cite 22)
- [[m-f039d8fa]] ingénieur/e traitement de l'image (niveau d'accès : bac + 5 ; sa fiche en cite 17)
- [[m-f4ee11f7]] médiateur/trice scientifique (niveau d'accès : bac + 3 ; sa fiche en cite 17)
- [[m-c12f7e66]] responsable biométrie (niveau d'accès : bac + 5 ; sa fiche en cite 2)
- [[m-cf3b2f38]] statisticien/ne en analyse sensorielle (niveau d'accès : bac + 5 ; sa fiche en cite 8)
Accès par étapes (dans l'ordre) :
[[e-13bef67c]] Doctorat en mathématiques ; puis [[m-35ff1f8c]] métier : enseignant/e-chercheur/euse.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[lire_fiche] [fiche mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil (None)
- Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)). Définition : Chiffre affiché sur la fiche publique MonMaster (API publique de la fiche). Ne dit pas : Un nombre d'admis
- Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S1). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserSup, promotion 2023,2024, MATHEMATIQUES ET APPLICATIONS, Université Paris-Est Créteil, S2) : diplômés sortis des études, suivis à 12 mois 17 diplômés. Ce chiffre concerne l'ensemble des diplômés du master MATHEMATIQUES ET APPLICATIONS de Université Paris-Est Créteil, toutes spécialités confondues ; taux non diffusé par la source
- 13 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Admis, Existe en alternance, Nombre de candidatures lors de la campagne précédente, Fiche publique de la session en cours, Part d'admis venant de BUT, Part de femmes parmi les admis, Part d'admis venant de licence générale, Part d'admis venant de licence professionnelle, Part d'admis venant du même établissement, Propositions d'admission, Rang du dernier appelé lors de la campagne précédente, Taux de candidats classés, et 1 autres
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024
