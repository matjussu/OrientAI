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

## Tâche 510ed01ff5

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

Une prépa MPSI, c'est 2 ans, puis les concours des écoles : le débouché direct, c'est donc un diplôme d'ingénieur (bac + 5).

Ma base ne relie pas directement la MPSI à une liste de métiers : elle relie les métiers aux diplômes. Voici ce que j'ai de vérifié sur des métiers accessibles avec un diplôme d'ingénieur :

- **Ingénieur/e logiciel** : niveau d'accès bac + 5 [[f-ade7c058]] ; pour exercer ce métier, il faut être titulaire d'un bac + 5 (master ou diplôme d'ingénieur) en informatique [[f-3f1daba7]].
- **Ingénieur/e calcul** : niveau d'accès bac + 5 [[f-59abe109]] ; pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master) [[f-223bd7a1]].

Plus largement, parmi les métiers de ma base dont le nom contient « ingénieur », il y a notamment : ingénieur/e financier/ère, ingénieur/e intégration satellite, ingénieur/e calcul, ingénieur/e logiciel, et 13 autres. Je n'ai pas encore vérifié leurs voies d'accès une par une : dis-moi lesquels t'intéressent et je regarde ce qu'il faut pour y arriver.

Tu te vois plutôt dans quel domaine après la prépa (informatique, physique, finance, aérospatial) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « ingénieur » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom contient ces mots :
- actuaire
- administrateur/trice de base de données
- chargé/e des méthodes outils et qualité en informatique
- chef/fe de produit technique en informatique
- cryptologue
- data scientist (experte en mégadonnées)
- développeur/euse informatique
- expert/e en sécurité informatique
- ingénieur/e calcul
- ingénieur/e financier/ère
- ingénieur/e intégration satellite
- ingénieur/e logiciel
(et 13 autres)
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
[metiers] Métier : ingénieur/e logiciel.
[[f-ade7c058]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 11 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-8ba8e8e2]] master « Informatique » (220 formations de cette mention dans ma base)
- [[m-65055096]] master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » (39 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Informatique » (l'arrêté cite 17 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-4d9b1d21]] « Droit, informatique » ; [[c-ea8aca45]] « Economie, mathématiques » ; [[c-39365e1d]] « Informatique » ; [[c-057bd1c2]] « Informatique, mathématiques » ; [[c-b2fe39d0]] « Informatique, sciences de la vie » ; [[c-4878fca2]] « Mathématiques » ; [[c-7ef3bb60]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-63b9b216]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-410d0619]] « Mathématiques, physique, chimie, informatique » ; [[c-ca4ef766]] « Mathématiques, sciences de la vie » ; [[c-c5bc4fb1]] « Physique »
- master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » (l'arrêté cite 9 licences compatibles, dont 4 dans ma base ; liste limitée) : [[c-676d90b4]] « Droit, informatique » ; [[c-aa9d43a8]] « Informatique » ; [[c-95e7564c]] « Informatique, mathématiques » ; [[c-50d1ad5a]] « Mathématiques, physique, chimie, informatique »
[[f-3f1daba7]] voie d'accès (texte de la fiche Onisep) : « Pour exercer ce métier, il faut être titulaire d'un diplôme d'un bac + 5 (master ou diplôme d'ingénieur) en informatique. Niveau bac + 5 Master mention MIAGE (méthodes informatiques appliquées à la gestion des entreprises), ou mention informatique Diplôme d'ingénieur en informatique, développement logiciel, génie logiciel... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 3 ---
[metiers] Métier : ingénieur/e calcul.
[[f-59abe109]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 14 formations minimales, dont 1 dans ma base ; liste limitée :
- [[m-b12bbaf9]] master « Calcul haute performance, simulation » (4 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Calcul haute performance, simulation » (l'arrêté cite 9 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-8accf46a]] « Informatique » ; [[c-8b5038d3]] « Informatique, mathématiques » ; [[c-3a7bb62d]] « Informatique, sciences de la vie » ; [[c-1bee3108]] « Mathématiques, physique, chimie, informatique » ; [[c-8d66b521]] « Physique »
[[f-223bd7a1]] voie d'accès (texte de la fiche Onisep) : « Pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master). Niveau bac + 5 Diplôme d'ingénieur avec une spécialisation en calcul et modélisation, calcul scientifique... Master mentions calcul haute performance, simulation ; génie mécanique ; informatique ; mathématiques appliquées, statistique ; mathématiques et applications ; transport, mobilités, réseaux... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche f43a87b466

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, il te faut le **diplôme d'État d'infirmier** : c'est la seule formation minimale pour exercer ce métier, qui est accessible à bac + 3 [[m-2158b479]] [[f-b2daa1e5]].

**La voie principale : l'IFSI**
- Le DE infirmier se prépare en **3 ans dans un IFSI** (institut de formation aux soins infirmiers), en lien avec l'université [[f-1f8534ab]].
- L'admission se fait **sur dossier via Parcoursup** : une commission d'admission examine les vœux et publie chaque année un rapport des critères utilisés l'année précédente [[legi-arrete-de-infirmier-2026-consolide-05]].
- Il y a 344 formations de ce diplôme dans ma base, partout en France [[m-2158b479]] — donc tu peux en trouver près de chez toi.

**Des voies d'entrée en cours de cursus existent aussi** (utile à savoir, même si ce n'est pas ton cas aujourd'hui) :
- Les étudiants en PASS ou LAS peuvent accéder à la 2e année du DE infirmier [[legi-arrete-de-infirmier-2026-consolide-11]] ;
- Ceux qui ont validé la 1re année de PASS/LAS sans poursuivre en médecine, ou une 2e ou 3e année de médecine, maïeutique, odontologie ou pharmacie, peuvent aussi entrer en 2e année [[legi-arrete-de-infirmier-2026-consolide-12]] ;
- Les titulaires du diplôme d'État d'aide-soignant ou d'auxiliaire de puériculture non bacheliers peuvent, après 3 ans d'exercice, passer une procédure spécifique d'accès (entretien et épreuves) [[f-1f8534ab]].

À noter : les nouvelles règles du diplôme s'appliquent aux étudiants entrant en formation **à compter de septembre 2026** [[legi-arrete-de-infirmier-2026-consolide-09]].

Pour te proposer des IFSI concrets avec leurs chiffres (places, taux d'accès), dis-moi :
1. Dans quelle ville ou région veux-tu étudier ?
2. Tu es en terminale, et dans quelle voie de bac ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment devenir infirmier : formation IFSI, admission, durée des études ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.

[[legi-arrete-de-infirmier-2026-consolide-11]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
I. - Les étudiants inscrits dans l'une des formations conduisant à l'exercice de l'une des professions d'auxiliaire médical mentionnées au livre III de la quatrième partie du code de la santé publique enregistrées au moins au niveau 6 de qualification du cadre national des certifications professionnelles, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la première ou la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
II. - Les étudiants inscrits en première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder au deuxième semestre de la première année de formation conduisant au diplôme d'Etat d'infirmier.

[[legi-arrete-de-infirmier-2026-consolide-12]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
III. - Les étudiants ayant validé la première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation mais qui ne poursuivent pas en deuxième année d'une formation de médecine, maïeutique, pharmacie ou odontologie peuvent accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier avec un parcours spécifique fixé par le directeur de l'institut de formation, après avis de la commission d'admission mentionnée à l'article 6, et validé par le président d'université.
IV. - Les étudiants ayant validé la deuxième ou troisième année du premier cycle des filières de médecine, maïeutique, odontologie ou pharmacie, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
V. - Les dispenses d'une ou plusieurs unités d'enseignements et d'examens et de stage de première année pour les candidats mentionnés aux I à IV entrant en deuxième année sont prises par le directeur de l'institut, après avis de la commission d'admission mentionnée à l'article 6, au regard de leur formation antérieure validée, des certifications, titres et diplômes obtenus.

[[legi-arrete-de-infirmier-2026-consolide-09]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 60
I. - Les dispositions du présent arrêté sont applicables aux étudiants entrant en formation conduisant au diplôme d'Etat d'infirmier à compter de septembre 2026.
La formation des étudiants ayant entrepris leurs études avant cette date reste régie par les dispositions prévues par l'arrêté du 31 juillet 2009 relatif au diplôme d'Etat d'infirmier.

## Tâche 152f35c773

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Superbe projet ! Faire de la recherche en maths, c'est un parcours long mais très balisé. Voici ce qu'il faut retenir.

**Le chemin classique vers la recherche en maths**

Le cursus type est : **licence de mathématiques (3 ans à l'université) → master (2 ans) → doctorat (environ 3 ans)**. Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master, avec un parcours établissant ton aptitude à la recherche [[f-9521fc17]]. Le métier d'enseignant-chercheur (maître de conférences, professeur des universités) se recrute sur concours après le doctorat, avec une qualification par le CNU [[m-35ff1f8c]] — c'est un niveau d'accès bac + 8 [[f-567e68ce]].

**Les grandes voies après le bac**

- **La licence de maths à l'université** : la voie la plus directe et la plus courante pour la recherche. Tu y entres via Parcoursup, et tu continues en master puis en doctorat.
- **Une classe préparatoire MPSI/MP** (2 ans), puis les concours des écoles : c'est la voie royale vers les ENS (Écoles normales supérieures), qui forment beaucoup de chercheurs en maths, mais aussi vers des écoles d'ingénieurs d'où l'on peut rejoindre un master de maths puis un doctorat.
- **Une école d'ingénieurs avec prépa intégrée** (5 ans) : possible aussi, mais moins direct pour de la recherche fondamentale en maths.

Avec maths expertes, tu es bien positionné pour toutes ces voies. Pour t'aider à concrétiser, deux questions :

1. Quelle est ta deuxième spécialité (physique-chimie, NSI, SES...) ?
2. Dans quelle ville ou région voudrais-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 3 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 036b7a7737

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Superbe projet ! Faire de la recherche en maths, c'est un parcours long mais très balisé. Voici ce qu'il faut retenir.

**Le chemin classique vers la recherche en maths**

Le cursus type est : **licence de mathématiques (3 ans à l'université) → master (2 ans) → doctorat (environ 3 ans)**. Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master, avec un parcours établissant ton aptitude à la recherche. Le métier d'enseignant-chercheur (maître de conférences, professeur des universités) se recrute sur concours après le doctorat, avec une qualification par le CNU — c'est un niveau d'accès bac + 8.

**Les grandes voies après le bac**

- **La licence de maths à l'université** : la voie la plus directe et la plus courante pour la recherche. Tu y entres via Parcoursup, et tu continues en master puis en doctorat.
- **Une classe préparatoire MPSI/MP** (2 ans), puis les concours des écoles : c'est la voie royale vers les ENS (Écoles normales supérieures), qui forment beaucoup de chercheurs en maths, mais aussi vers des écoles d'ingénieurs d'où l'on peut rejoindre un master de maths puis un doctorat.
- **Une école d'ingénieurs avec prépa intégrée** (5 ans) : possible aussi, mais moins direct pour de la recherche fondamentale en maths.

Avec maths expertes, tu es bien positionné pour toutes ces voies. Pour t'aider à concrétiser, deux questions :

1. Quelle est ta deuxième spécialité (physique-chimie, NSI, SES...) ?
2. Dans quelle ville ou région voudrais-tu étudier ?

Sources :
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour la recherche en mathématiques dans le monde académique, le doctorat est l'étape indispensable.

Concrètement, pour devenir enseignant-chercheur (maître de conférences ou professeur des universités), le chemin est :

1. **Un master** — d'ailleurs, pour s'inscrire en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours établissant l'aptitude à la recherche [[f-9521fc17]] ;
2. **Le doctorat en mathématiques** (niveau d'accès du métier : bac + 8) [[f-567e68ce]] ;
3. **La qualification par le CNU** puis le concours — pour accéder aux postes de maîtres de conférences, il faut être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités) [[m-35ff1f8c]]. Une fois qualifié, on se présente aux concours de recrutement organisés par les établissements [[f-235cd36b]].

Donc en tout : licence (3 ans) + master (2 ans) + doctorat (environ 3 ans), soit environ 8 ans d'études après le bac avant de pouvoir postuler comme enseignant-chercheur [[f-235cd36b]].

À noter : il existe aussi des chercheurs hors université (CNRS, INRIA, ENS...), qui passent aussi par le doctorat — c'est le sésame commun de la recherche.

Tu veux que je regarde des licences de maths ou des prépas près de chez toi ? Dis-moi ta ville et ta deuxième spécialité.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 3 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 5 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
