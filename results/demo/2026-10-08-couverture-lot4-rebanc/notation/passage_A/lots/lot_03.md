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

## Tâche 8b23af108d

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

La MPSI ne mène pas directement à un métier : c'est une classe préparatoire de 2 ans, suivie des concours des écoles, notamment des écoles d'ingénieurs. Le métier se choisit donc plutôt à la sortie de l'école, la prépa étant le chemin pour y entrer.

Ma base relie les métiers à des diplômes (licence, master, diplôme de santé), pas à la prépa elle-même : je n'ai donc pas de liste vérifiée « métiers après MPSI ». Voici ce que j'ai pu contrôler :

- **Ingénieur/e logiciel** : niveau d'accès bac + 5 [[f-ade7c058]]. Pour exercer, il faut un master ou un diplôme d'ingénieur en informatique, développement logiciel, génie logiciel [[f-3f1daba7]] — donc un diplôme d'ingénieur passé par une prépa correspond bien à cette voie. La fiche cite 11 formations minimales, dont 2 dans ma base : le master Informatique [[m-8ba8e8e2]] et le master MIAGE [[m-65055096]].

Parmi les métiers de ma base dont le nom contient « ingénieur » (liste partielle, il y en a 13 autres) : actuaire, administrateur/trice de base de données, cryptologue, data scientist, développeur/euse informatique, expert/e en sécurité informatique, ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite, ingénieur/e logiciel. Je n'ai pas vérifié leurs conditions d'accès une par une : je ne peux donc pas t'affirmer pour chacun que la MPSI y mène.

Quel domaine t'attire le plus (informatique, aéronautique, finance, énergie) ? Je pourrai alors vérifier les voies d'accès des métiers précis qui t'intéressent.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] 124 candidat(s), les 10 plus proches (à lire avec lire_fiche) :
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

## Tâche 48451e8454

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation à viser est le **diplôme d'État d'infirmier** : c'est la formation minimale requise pour exercer ce métier [[m-2158b479]], et il correspond à un niveau d'études bac + 3 [[f-b2daa1e5]].

Concrètement, ce diplôme d'État se prépare en 3 ans dans un IFSI (institut de formation aux soins infirmiers), en lien avec une université. La sélection se fait sur dossier via Parcoursup [[f-1f8534ab]]. Pour entrer en formation, il faut être titulaire du baccalauréat (ou d'une équivalence/dispense) et avoir au moins 17 ans au 31 décembre de l'année d'entrée [[legi-arrete-de-infirmier-2026-consolide-02]].

Deux autres chemins existent, mais ils ne te concernent probablement pas tout de suite :
- les titulaires du diplôme d'État d'aide-soignant ou d'auxiliaire de puériculture non bacheliers peuvent, après 3 ans d'exercice, accéder au diplôme d'État d'infirmier par une procédure spécifique (entretien et épreuves) [[f-1f8534ab]] ;
- les aides-soignants avec 3 ans d'expérience peuvent intégrer directement la 2e année, par la formation professionnelle continue et après un parcours spécifique de 3 mois [[legi-arrete-de-infirmier-2026-consolide-13]].

Il y a 344 formations de ce diplôme dans ma base [[m-2158b479]], donc tu en trouveras probablement près de chez toi. Pour te donner une liste concrète avec les chiffres (places, taux d'accès), dis-moi :

1. Dans quelle ville ou région veux-tu étudier ?
2. En quelle classe es-tu, et avec quelles spécialités (si tu es encore au lycée) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Comment devenir infirmier : formation IFSI, admission sur Parcoursup ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.
--- sortie 3 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Accès aux formations paramédicales : sélection en IFSI pour le diplôme d'État d'infirmier ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[esr-pass-las-04]] Ministère de l'Enseignement supérieur, « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, année 2026-2027, en vigueur
Les formations paramédicales
Un étudiant inscrit dans une formation conduisant à un titre ou à un diplôme d’État d'auxiliaire médical d'une durée de trois années minimum peut présenter sa candidature aux épreuves de sélection pour accéder aux formations formations de médecine, de pharmacie, d'odontologie et de maïeutique (MPOM).

Comme pour une LAS, l'étudiant poursuit une formation qui comprend :

un enseignement relatif à la formation paramédicale suivie dont au moins 10 crédits ECTS indispensables à la poursuite d'études dans les formations MPOM. Ces crédits ECTS sont totalement ou partiellement inclus dans la formation ;
un module de préparation au second groupe d'épreuves épreuves de sélection pour accéder aux formations MPOM et un module de découverte des métiers de santé.

L'étudiant ayant validé au moins 60 crédits ECTS à l'issue de sa première année de formation peut présenter sa candidature aux épreuves de sélection pour accéder aux formations MPOM. Il peut aussi décider de ne pas déposer sa candidature à l'issue de cette première année et privilégier un dépôt de dossier au cours des années de formation suivantes.

Il n'est pas nécessaire que l'étudiant ai terminé sa formation paramédicale pour être en mesure de déposer un dossier pour l'accès aux formations MPOM. Cette candidature peut être déposée aussi à tout moment de la formation pourvu que l'étudiant réponde au critère de validation de 60 puis de 120 ECTS, ainsi que des ECTS santé.

[[legi-arrete-de-infirmier-2026-consolide-02]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 4
La formation conduisant au diplôme d'Etat d'infirmier est accessible aux conditions suivantes :
1° Etre titulaire du baccalauréat, ou avoir obtenu l'équivalence ou la dispense de ce grade conformément à l'article L. 612-3 du code de l'éducation ;
2° Etre âgé de dix-sept ans au moins au 31 décembre de l'année d'entrée en formation.
Elle se fait par la voie de :
1° La formation initiale, dont l'apprentissage ;
2° La formation professionnelle continue.

[[legi-arrete-de-infirmier-2026-consolide-11]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
I. - Les étudiants inscrits dans l'une des formations conduisant à l'exercice de l'une des professions d'auxiliaire médical mentionnées au livre III de la quatrième partie du code de la santé publique enregistrées au moins au niveau 6 de qualification du cadre national des certifications professionnelles, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la première ou la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
II. - Les étudiants inscrits en première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder au deuxième semestre de la première année de formation conduisant au diplôme d'Etat d'infirmier.

[[legi-arrete-de-infirmier-2026-consolide-13]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 20
Les titulaires du diplôme d'Etat d'aide-soignant répondant aux conditions cumulatives suivantes, peuvent intégrer la formation d'infirmier en deuxième année, après avis favorable de la commission d'admission mentionnée à l'article 6 :
1° Disposer d'une expérience professionnelle en cette qualité d'au moins trois ans à temps plein ou l'équivalent à temps partiel, sur la période des cinq dernières années à la date de sélection ;
2° Avoir été sélectionnés par la voie de la formation professionnelle continue ;
3° Avoir validé un parcours spécifique de formation de trois mois.
--- sortie 4 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmier"]}

## Tâche 42b2de2eef

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Très beau projet — et avec maths expertes en terminale, tu pars avec la bonne base. Voici comment ça s'organise.

**Le chemin vers la recherche en maths**

En France, la recherche en maths passe par le doctorat, et le métier qui l'exerce à l'université est celui d'enseignant-chercheur. Le niveau d'accès à ce métier est bac + 8 [[f-567e68ce]], et les étapes sont, dans l'ordre : un master, puis un doctorat en mathématiques, puis le métier lui-même [[e-3ac7925e]]. Pour s'inscrire en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]]. Ensuite, pour devenir maître de conférences, il faut le doctorat, la qualification aux fonctions de maître de conférences délivrée par une section du CNU, puis réussir le concours de recrutement d'un établissement [[m-35ff1f8c]] [[f-235cd36b]].

Concrètement : **licence de mathématiques (3 ans) → master (2 ans) → doctorat (environ 3 ans)**.

**Deux grandes voies après le bac**

1. **La licence de maths à l'université**, puis master et doctorat : la voie directe, très fréquentée par les futurs chercheurs.
2. **La classe préparatoire (CPGE, 2 ans)**, puis les concours des écoles — dont l'ENS, la voie classique vers la recherche. Après l'école, on rejoint là aussi un master puis un doctorat.

Les deux mènent au doctorat : ce qui les distingue, c'est le rythme (encadrement serré et concours en prépa, plus d'autonomie à la fac).

Pour te proposer des formations concrètes, il me manque deux choses :

- Quelle est ta deuxième spécialité en terminale ?
- Dans quelle ville ou région veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["mathématiques", "recherche"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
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

## Tâche 6836b3e64a

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Très beau projet — et avec maths expertes en terminale, tu pars avec la bonne base. Voici comment ça s'organise.

**Le chemin vers la recherche en maths**

En France, la recherche en maths passe par le doctorat, et le métier qui l'exerce à l'université est celui d'enseignant-chercheur. Le niveau d'accès à ce métier est bac + 8, et les étapes sont, dans l'ordre : un master, puis un doctorat en mathématiques, puis le métier lui-même. Pour s'inscrire en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master. Ensuite, pour devenir maître de conférences, il faut le doctorat, la qualification aux fonctions de maître de conférences délivrée par une section du CNU, puis réussir le concours de recrutement d'un établissement.

Concrètement : **licence de mathématiques (3 ans) → master (2 ans) → doctorat (environ 3 ans)**.

**Deux grandes voies après le bac**

1. **La licence de maths à l'université**, puis master et doctorat : la voie directe, très fréquentée par les futurs chercheurs.
2. **La classe préparatoire (CPGE, 2 ans)**, puis les concours des écoles — dont l'ENS, la voie classique vers la recherche. Après l'école, on rejoint là aussi un master puis un doctorat.

Les deux mènent au doctorat : ce qui les distingue, c'est le rythme (encadrement serré et concours en prépa, plus d'autonomie à la fac).

Pour te proposer des formations concrètes, il me manque deux choses :

- Quelle est ta deuxième spécialité en terminale ?
- Dans quelle ville ou région veux-tu étudier ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui. Pour faire de la recherche en maths comme métier, le doctorat est l'étape centrale : le niveau d'accès au métier d'enseignant-chercheur est bac + 8 [[f-567e68ce]], et le parcours officiel est : un master, puis un doctorat en mathématiques, puis le métier [[e-3ac7925e]].

Deux précisions importantes :

- **Pour s'inscrire en doctorat**, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]]. Donc pas de doctorat sans master avant.
- **Pour être recruté**, le doctorat ne suffit pas tout seul : pour les postes de maître de conférences, il faut être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités), puis réussir le concours de recrutement d'un établissement [[m-35ff1f8c]]. Pour devenir professeur des universités, il faut en plus une HDR (habilitation à diriger des recherches) [[f-235cd36b]].

Donc concrètement, ton parcours après le bac : **licence de maths (3 ans) → master (2 ans) → doctorat (environ 3 ans)**, soit environ 8 ans d'études.

À noter : il existe aussi des postes de chercheurs dans les organismes publics (comme le CNRS), mais je n'ai pas de données vérifiées sur leurs conditions d'accès — le chemin documenté dans ma base est celui de l'enseignant-chercheur.

Pour chercher des licences de maths ou des prépas près de chez toi, dis-moi ta ville ou ta région.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["mathématiques", "recherche"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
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
[metiers] « chargé de recherche » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['conseiller/ère en assurances', 'hotliner/euse (téléassistant/e en informatique)', "chargé/e d'études média"].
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
