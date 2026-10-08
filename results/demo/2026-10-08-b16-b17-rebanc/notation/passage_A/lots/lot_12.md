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

## Tâche 998718c30e

### Messages précédents

(aucun)

### Message de l'élève

Avec une licence informatique, est-ce que je peux devenir prof au lycée ?

### RÉPONSE à vérifier

Oui, c'est un chemin tout à fait possible, et même l'un des plus directs : avec une licence Informatique, tu peux viser le **CAPES, section numérique et sciences informatiques (NSI)**, qui permet d'enseigner cette matière au lycée.

Le parcours, dans l'ordre :

1. **La licence** (bac +3) : depuis la session 2026, le concours externe du CAPES est accessible dès bac+3 [[f-ecb3a7a3]]. Toutes les licences permettent de s'inscrire aux concours, mais il est recommandé de suivre une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]].
2. **Le concours externe du CAPES, section numérique et sciences informatiques** : c'est la voie reliée à la licence Informatique ; les autres sections du concours ne sont pas reliées à cette licence.
3. **Le master M2E, mention Professeur du second degré** : après le concours, tu suis cette formation en 2 ans (120 crédits ECTS) dans un Inspé, qui couvre à la fois la discipline et les compétences du métier de professeur [[f-e070aecd]] [[f-54f6e8f1]]. Elle est rémunérée : environ 1 400 € nets/mois en M1 comme élève fonctionnaire, environ 1 800 € nets/mois en M2 comme fonctionnaire stagiaire [[f-2e16f710]].
4. **Le métier** : le niveau d'accès au métier de professeur de collège et lycée est bac +5 [[f-21368d6c]].

Deux points à savoir :

- À la titularisation, les lauréats s'engagent à servir 4 ans dans la fonction publique [[f-0e8b5602]], et l'affectation dépend de tes vœux formulés sur la plateforme SIAL et de ton classement au concours [[f-d3d7cbcd]].
- Si tu voulais plutôt enseigner les **mathématiques**, une licence Informatique n'y prépare pas à elle seule : la section mathématiques du CAPES évalue les mathématiques.

Donc si ton objectif est d'enseigner la NSI au lycée, la licence Informatique est une bonne base. Veux-tu que je cherche des licences Informatique avec parcours « enseignant » près de chez toi ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de lycée » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- professeur/e de collège et de lycée
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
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

## Tâche db6c3cc46b

### Messages précédents

(aucun)

### Message de l'élève

Je veux enseigner l'informatique (NSI) au lycée, quel parcours d'études ?

### RÉPONSE à vérifier

Pour enseigner la NSI au lycée, le chemin est clair, et il vient d'être réformé. Le voici étape par étape :

**1. Une licence (3 ans)**

Le recrutement se fait désormais sur concours dès la 3e année de licence : depuis la session 2026, le concours externe du CAPES est accessible à bac+3 [[f-ecb3a7a3]]. Toutes les licences permettent de s'y inscrire, mais il est recommandé de suivre une licence proposant un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]]. Dans ma base, la licence Informatique est reliée au chemin du CAPES « numérique et sciences informatiques » [[e-0f355a8a]] : c'est le choix qui colle le mieux, puisque cette section évalue la discipline informatique.

**2. Le CAPES, section numérique et sciences informatiques**

C'est le concours de recrutement des professeurs du second degré, organisé entre autres dans la section « numérique et sciences informatiques » [[f-d7f9acf4]]. Il se compose de deux épreuves écrites d'admissibilité, exclusivement disciplinaires, puis de deux épreuves orales d'admission : un exposé disciplinaire suivi d'un échange avec le jury, et un entretien de motivation [[edu-reforme-formation-profs-462747-04]]. Le concours à bac+5 continue d'être organisé de façon transitoire pour les sessions 2026 et 2027, mais uniquement pour les étudiants déjà en master : en partant de la licence, tu le passeras à bac+3 [[f-3b9222c3]].

**3. Le master M2E, mention Professeur du second degré (2 ans)**

Une fois le concours réussi, tu entres dans ce master, dispensé par les Inspé intégrés aux universités [[f-54f6e8f1]]. Ses deux années (120 crédits ECTS) couvrent à la fois la discipline et les compétences du métier de professeur [[f-e070aecd]]. C'est une formation rémunérée : environ 1 400 € nets par mois en M1, comme élève fonctionnaire, puis environ 1 800 € nets par mois en M2, comme fonctionnaire stagiaire [[f-2e16f710]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-0e8b5602]], et ta première affectation dépend de tes vœux formulés en mai sur la plateforme SIAL et de ton classement au concours [[f-d3d7cbcd]].

Au total : 3 ans de licence + 2 ans de master, soit le niveau bac+5 qui est le niveau d'accès au métier de professeur de collège et lycée [[f-21368d6c]]. (Si le privé sous contrat t'intéresse, il existe aussi le CAFEP, l'équivalent du concours pour le privé [[f-e2f58d7b]].)

Deux questions pour aller plus loin :
- Tu en es où dans ta scolarité (par exemple : première, terminale, licence) ?
- Dans quelle ville ou région voudrais-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de lycée » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- professeur/e de collège et de lycée
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
[chercher_connaissance] 2 section(s) trouvée(s) pour « Comment devenir professeur de NSI au lycée : concours CAPES NSI, master MEEF ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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
[mettre_a_jour_profil] Profil enregistré : {"interets": ["enseigner l'informatique (NSI) au lycée", "informatique"]}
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

## Tâche 60fe243e25

### Messages précédents

(aucun)

### Message de l'élève

Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?

### RÉPONSE à vérifier

Sur ce diplôme précis, je n'ai pas d'information vérifiée — voici exactement ce que j'ai pu vérifier et ce que je n'ai pas pu vérifier :

- **Côté métiers** : mon outil ne sait chercher que par mention de licence, de master, de BTS ou par diplôme de santé. Pour le certificat de spécialisation cybersécurité, il refuse la recherche : je n'ai donc aucun résultat, ni dans un sens ni dans l'autre. Je ne peux pas te dire à quels métiers il mène, et je ne peux pas non plus affirmer qu'il n'en mène aucun.
- **Côté formations** : j'ai cherché dans Parcoursup les intitulés contenant « certificat de spécialisation cybersécurité » ; la recherche m'a affiché 0 formation, mais son résultat était tronqué, donc je n'ai pas tout vu et je ne peux pas conclure qu'il n'y en a pas dans ma base. À côté, parmi les formations professionnelles dont l'intitulé contient « cybersécurité », j'en trouve deux, et aucune n'est un certificat de spécialisation : « Administrateur systèmes, réseaux et cybersécurité » (bac +3, en apprentissage) à Nevers [[psup_app:49645]] et à Lorient [[psup_app:49646]].

Ce que je peux te montrer de vérifié, ce sont les métiers reliés à la cybersécurité dans ma base : analyste SOC, architecte en cybersécurité, expert/e en sécurité informatique, gestionnaire de crise cyber.

Pour l'analyste SOC, par exemple : la fiche Onisep indique un niveau d'accès au métier de bac + 3 (niveau d'études pour exercer, pas pour entrer en formation) [[f-275ee60d]], et cite 16 formations minimales, dont 3 dans ma base : le master « Cybersécurité » [[m-d9f6e3dd]], le « BUT informatique parcours déploiement d'applications communicantes et sécurisées » [[m-9db4fcce]] et le « BUT réseaux et télécommunications parcours cybersécurité » [[m-6ccf3b4b]]. « Formation minimale » veut dire nécessaire pour exercer, pas forcément suffisante. Le certificat de spécialisation n'est pas parmi ces 3-là ; les 13 autres ne sont pas dans ma base, donc je ne peux pas te dire s'il y figure.

Pour le certificat de spécialisation lui-même (ce qu'il apporte, comment y entrer, ce qu'il ouvre), le plus fiable est la fiche Onisep du diplôme ou le site de l'établissement qui le propose. Et si tu me dis ta ville et ton bac, je peux chercher les formations cybersécurité accessibles autour de toi.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "certificat de spécialisation cybersécurité", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s), liste tronquée aux 20 premières
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 2 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["titre_pro"], "intitule_contient": "cybersécurité", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
2 formation(s) trouvée(s)
- [psup_app:49645] Formation professionnelle - Administrateur systèmes,réseaux et cybersécurité (Bac +3) - en apprentissage | ECOLE SUPERIEURE D'INFORMATIQUE | Nevers : Places : 15 places (session 2025, S1)
- [psup_app:49646] Formation professionnelle - Administrateur systèmes,réseaux et cybersécurité (Bac +3) - en apprentissage | FACULTE DES METIERS - Campus de Lorient - CCI 56 | Lorient : Places : 20 places (session 2025, S1)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025
--- sortie 3 ---
[metiers] Métier : analyste SOC.
[[f-275ee60d]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 16 formations minimales, dont 3 dans ma base ; liste limitée :
- [[m-d9f6e3dd]] master « Cybersécurité » (4 formations de cette mention dans ma base)
- [[m-9db4fcce]] « BUT informatique parcours déploiement d'applications communicantes et sécurisées » (19 formations de ce diplôme dans ma base)
- [[m-6ccf3b4b]] « BUT réseaux et télécommunications parcours cybersécurité » (34 formations de ce diplôme dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Cybersécurité » (l'arrêté cite 4 licences compatibles, dont 3 dans ma base ; liste limitée) : [[c-46818085]] « Informatique » ; [[c-0c919859]] « Informatique, mathématiques » ; [[c-840652d6]] « Mathématiques »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[metiers] « cybersécurité » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- analyste SOC (par un autre nom de sa fiche Onisep)
- architecte en cybersécurité
- expert/e en sécurité informatique (par un autre nom de sa fiche Onisep)
- gestionnaire de crise cyber (par un autre nom de sa fiche Onisep)
Rappelle metiers avec le nom exact du métier voulu.

## Tâche b482cc547b

### Messages précédents

(aucun)

### Message de l'élève

Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ?

### RÉPONSE à vérifier

Oui, si tu parles du « Services informatiques aux organisations », c'est bien un BTS — le **BTS SIO**. Il dure **2 ans**, et se fait le plus souvent en lycée (public ou privé), souvent avec un choix d'options en 2e année (par exemple cybersécurité ou développement d'applications).

Petite précision : je ne trouve pas de formation appelée « CS services numériques aux organisations » dans ma base — le nom officiel est « BTS Services informatiques aux organisations ». Si tu as vu « CS » quelque part, c'est peut-être une autre appellation ou un certificat de spécialisation, mais le BTS SIO est celui qui correspond à ce que tu décris.

Pour info, ma base contient 50 formations de ce BTS (session 2025), réparties dans toute la France.

Tu veux que je cherche les BTS SIO près de chez toi ? Dis-moi ta ville et je te montre ceux qui existent autour.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "intitule_contient": "services numériques aux organisations", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s), liste tronquée aux 5 premières
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 2 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["bts"], "intitule_contient": "informatiques aux organisations", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
50 formation(s) trouvée(s), liste tronquée aux 5 premières
- [psup:10118] BTS - Services - Services informatiques aux organisations | Lycée Saint Joseph | Bressuire : Places : 18 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 95 % (session 2025, S2)
- [psup:10135] BTS - Services - Services informatiques aux organisations | Lycée de la Venise Verte | Niort : Places : 24 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 76 % (session 2025, S2)
- [psup:10167] BTS - Services - Services informatiques aux organisations | Lycée des Métiers Édouard Gand | Amiens : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 50 % (session 2025, S2)
- [psup:10231] BTS - Services - Services informatiques aux organisations | Lycée Saint Remi | Amiens : Places : 35 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 85 % (session 2025, S2)
- [psup:10388] BTS - Services - Services informatiques aux organisations | Lycée Bonaparte | Toulon : Places : 33 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 33 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025
