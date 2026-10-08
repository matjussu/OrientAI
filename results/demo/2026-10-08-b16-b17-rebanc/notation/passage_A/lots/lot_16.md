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

## Tâche d106b017cd

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

Une prépa MPSI ne mène pas directement à un métier : c'est 2 ans de classe préparatoire, puis les concours des écoles — pour une MPSI, surtout des écoles d'ingénieurs. C'est le diplôme obtenu ensuite (le plus souvent un diplôme d'ingénieur) qui ouvre les métiers, pas la prépa elle-même.

Pour être clair sur mes limites : ma base relie les métiers aux licences et masters de maths et d'informatique et aux diplômes de santé, mais pas encore aux prépas. Je n'ai donc pas de liste officielle « métiers après MPSI ». Voici ce que je peux te donner : des métiers dont l'accès passe par les diplômes que ce parcours permet d'obtenir.

**Deux exemples détaillés**

- **Ingénieur/e logiciel** : le niveau d'accès est bac + 5, c'est-à-dire le niveau d'études pour exercer [[f-ade7c058]]. La voie d'accès passe par un master informatique ou MIAGE, ou un diplôme d'ingénieur en informatique, développement logiciel, génie logiciel [[f-3f1daba7]]. La fiche Onisep cite 11 formations minimales, dont 2 dans ma base : le master Informatique [[m-8ba8e8e2]] et le master Méthodes informatiques appliquées à la gestion des entreprises-MIAGE [[m-65055096]].
- **Data scientist (experte en mégadonnées)** : niveau d'accès bac + 5 là aussi [[f-a22d1446]], via un master de mathématiques, statistique ou science des données, ou un diplôme d'ingénieur avec double compétence en maths et informatique [[f-a9312cee]] ; la fiche précise qu'une première expérience, par exemple de data analyst, est souvent demandée [[f-a9312cee]]. Elle cite 22 formations minimales, dont 5 dans ma base : les masters Mathématiques [[m-d8cd9c60]], Mathématiques appliquées, statistique [[m-8960ffbb]], Mathématiques et applications [[m-342b491c]], MIASHS [[m-7f0e00b5]] et Science des données [[m-64505320]].

**D'autres métiers du même champ**, remontés en cherchant sur le mot « ingénieur » : ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite, cryptologue, actuaire, développeur/euse informatique, expert/e en sécurité informatique, administrateur/trice de base de données, chef/fe de produit technique en informatique, chargé/e des méthodes outils et qualité en informatique — et 13 autres.

Dernière précision pour bien lire tout ça : ce sont des conditions d'accès à ces métiers, pas le devenir des diplômés. Un diplôme te donne accès à un métier au sens de ce chemin ; il ne garantit ni l'admission dans l'école, ni le poste à la sortie.

Quel domaine t'attire le plus (par exemple l'informatique, la finance ou les données) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10021] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Jeanne D'Albret | Saint-Germain-en-Laye (score 1.0)
- [psup:10025] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Saint Exupéry | Mantes-la-Jolie (score 1.0)
- [psup:10043] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Hoche | Versailles (score 1.0)
- [psup:10072] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Sainte Geneviève | Versailles (score 1.0)
- [psup:10150] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Louis Thuillier | Amiens (score 1.0)
- [psup:10281] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée La Borde Basse | Castres (score 1.0)
- [psup:10342] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Dumont d'Urville | Toulon (score 1.0)
- [psup:10491] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | LGT PRIVE SAINT-FRANCOIS D'ASSISE | La Roche-sur-Yon (score 1.0)
- [psup:10584] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Camille Guérin | Poitiers (score 1.0)
- [psup:10660] CPGE - MPSI (voie MPSI (mathématiques, physique et sciences de l'ingénieur)) | Lycée Gay-Lussac | Limoges (score 1.0)
124 candidats ont le même score que le 10e, dont 114 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[metiers] [psup:10021] CPGE - MPSI : je n'ai pas encore relié cette formation à des métiers (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé).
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
--- sortie 4 ---
[metiers] Métier : ingénieur/e logiciel.
[[f-ade7c058]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 11 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-8ba8e8e2]] master « Informatique » (220 formations de cette mention dans ma base)
- [[m-65055096]] master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » (39 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Informatique » (l'arrêté cite 17 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-4d9b1d21]] « Droit, informatique » ; [[c-ea8aca45]] « Economie, mathématiques » ; [[c-39365e1d]] « Informatique » ; [[c-057bd1c2]] « Informatique, mathématiques » ; [[c-b2fe39d0]] « Informatique, sciences de la vie » ; [[c-4878fca2]] « Mathématiques » ; [[c-7ef3bb60]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-63b9b216]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-410d0619]] « Mathématiques, physique, chimie, informatique » ; [[c-ca4ef766]] « Mathématiques, sciences de la vie » ; [[c-c5bc4fb1]] « Physique »
- master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » (l'arrêté cite 9 licences compatibles, dont 4 dans ma base ; liste limitée) : [[c-676d90b4]] « Droit, informatique » ; [[c-aa9d43a8]] « Informatique » ; [[c-95e7564c]] « Informatique, mathématiques » ; [[c-50d1ad5a]] « Mathématiques, physique, chimie, informatique »
[[f-3f1daba7]] voie d'accès (texte de la fiche Onisep) : « Pour exercer ce métier, il faut être titulaire d'un diplôme d'un bac + 5 (master ou diplôme d'ingénieur) en informatique. Niveau bac + 5 Master mention MIAGE (méthodes informatiques appliquées à la gestion des entreprises), ou mention informatique Diplôme d'ingénieur en informatique, développement logiciel, génie logiciel... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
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

## Tâche 74b3eb04c2

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation à viser est le **diplôme d'État d'infirmier** : c'est la seule formation minimale pour exercer ce métier [[m-2158b479]]. Il se prépare en **3 ans dans un IFSI** (institut de formation aux soins infirmiers), et le niveau d'accès au métier est **bac + 3** [[f-b2daa1e5]].

Concrètement :
- On entre en IFSI **après le bac, quelle que soit la voie** (générale, technologique ou professionnelle), avec sélection sur dossier via Parcoursup [[f-1f8534ab]].
- L'admission est examinée par une commission d'admission de l'IFSI, qui définit ses critères et publie chaque année un rapport sur les critères utilisés l'année précédente [[legi-arrete-de-infirmier-2026-consolide-05]].
- Il existe aussi des passerelles : quelques instituts permettent d'intégrer la 2e année du cursus après un PASS ou une LAS, et les titulaires du diplôme d'État d'aide-soignant ou d'auxiliaire de puériculture peuvent accéder au DE infirmier par une procédure spécifique après 3 ans d'exercice [[f-1f8534ab]].

Il y a 344 formations de ce diplôme dans ma base [[m-2158b479]], donc tu en trouveras sûrement près de chez toi.

Pour t'aider à choisir, dis-moi :
1. Dans quelle ville ou région veux-tu étudier ?
2. Tu es en quelle classe et quelle voie de bac (générale, techno, pro) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] 1 section(s) trouvée(s) pour « Comment devenir infirmier : admission en IFSI via Parcoursup, diplôme d'État ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmière"]}

## Tâche dff264c67a

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Bonne nouvelle : ton profil (terminale, maths expertes) colle bien avec ce parcours. Voici le chemin vers la recherche en maths, tel que le décrivent les données officielles.

## Le chemin complet

Le métier de chercheur en maths, dans ma base, correspond à la fiche « enseignant-chercheur » : c'est le statut de la plupart des mathématiciens qui font de la recherche à l'université. Le niveau d'accès est bac + 8 [[f-567e68ce]], et les étapes sont :

1. **Un master** (8 mentions de master de ma base sont reliées à cette étape) [[e-3ac7925e]]
2. **Le doctorat en mathématiques** — pour s'y inscrire, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours établissant son aptitude à la recherche [[f-9521fc17]]
3. **Le recrutement** : les postes de maître de conférences demandent un doctorat et la qualification aux fonctions de maître de conférences par une section du CNU, puis un concours organisé par les établissements [[m-35ff1f8c]] [[f-235cd36b]]

## Après le bac : deux grandes portes

- **La licence de mathématiques** (3 ans à l'université), puis master puis doctorat : c'est la voie la plus directe.
- **Une classe préparatoire scientifique** (2 ans, puis les concours des écoles) : une autre voie classique vers la recherche, en passant notamment par les écoles.

## Après la licence Maths

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Parmi elles, celles qui mènent naturellement vers la recherche : « Mathématiques et applications » (95 masters dans ma base), « Mathématiques » (16), « Mathématiques appliquées, statistique » (25), ou encore « Mathématique physique » et « Histoire et philosophie des sciences ».

Pour t'aider à choisir concrètement, deux questions :

1. Dans quelle ville ou région veux-tu étudier ?
2. Quelle est ta seconde spécialité (physique-chimie, NSI, SES...) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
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

## Tâche b51799b8c5

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Bonne nouvelle : ton profil (terminale, maths expertes) colle bien avec ce parcours. Voici le chemin vers la recherche en maths, tel que le décrivent les données officielles.

## Le chemin complet

Le métier de chercheur en maths, dans ma base, correspond à la fiche « enseignant-chercheur » : c'est le statut de la plupart des mathématiciens qui font de la recherche à l'université. Le niveau d'accès est bac + 8, et les étapes sont :

1. **Un master** (8 mentions de master de ma base sont reliées à cette étape)
2. **Le doctorat en mathématiques** — pour s'y inscrire, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours établissant son aptitude à la recherche
3. **Le recrutement** : les postes de maître de conférences demandent un doctorat et la qualification aux fonctions de maître de conférences par une section du CNU, puis un concours organisé par les établissements

## Après le bac : deux grandes portes

- **La licence de mathématiques** (3 ans à l'université), puis master puis doctorat : c'est la voie la plus directe.
- **Une classe préparatoire scientifique** (2 ans, puis les concours des écoles) : une autre voie classique vers la recherche, en passant notamment par les écoles.

## Après la licence Maths

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Parmi elles, celles qui mènent naturellement vers la recherche : « Mathématiques et applications » (95 masters dans ma base), « Mathématiques » (16), « Mathématiques appliquées, statistique » (25), ou encore « Mathématique physique » et « Histoire et philosophie des sciences ».

Pour t'aider à choisir concrètement, deux questions :

1. Dans quelle ville ou région veux-tu étudier ?
2. Quelle est ta seconde spécialité (physique-chimie, NSI, SES...) ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui. Pour la voie de la recherche en maths que j'ai dans ma base — le métier d'enseignant-chercheur, qui est le statut de la plupart des mathématiciens qui font de la recherche à l'université — le doctorat est obligatoire :

- Les enseignants-chercheurs sont recrutés sur concours après obtention d'un doctorat ; pour les postes de maître de conférences, il faut être titulaire d'un doctorat et être qualifié aux fonctions de maître de conférences par une section du CNU [[m-35ff1f8c]].
- Le niveau d'accès au métier est bac + 8, soit environ 8 ans d'études pour obtenir le doctorat avant le recrutement [[f-567e68ce]] [[f-235cd36b]].

Et pour s'inscrire en doctorat, il faut d'abord être titulaire d'un master (ou d'un diplôme conférant le grade de master), à l'issue d'un parcours établissant l'aptitude à la recherche [[f-9521fc17]].

Concrètement, ton parcours ressemblerait à : licence maths (3 ans) → master (2 ans) → doctorat (3 ans) → qualification CNU et concours pour un poste de maître de conférences.

Tu veux que je cherche des licences de maths ou des prépas près de chez toi ? Dis-moi ta ville.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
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
