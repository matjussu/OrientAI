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

D'abord, une précision qui change la réponse : la MPSI n'est pas un diplôme, c'est une classe préparatoire. Elle ne mène pas directement à un métier, mais aux concours des grandes écoles — et c'est l'école que tu intégreras ensuite qui ouvrira les métiers.

**Ce à quoi la prépa scientifique prépare**

La filière scientifique des CPGE prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires [[esr-cpge-46496-22]]. Ces concours s'organisent en 8 grandes banques d'épreuves : X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto, G2E — soit plus d'une vingtaine de concours au total [[esr-cpge-46496-22]].

Côté déroulé : la MPSI est la première année. Elle conduit en seconde année en MP (maths et physique), ou en PSI ou MPI si tu suis l'option sciences de l'ingénieur proposée en deuxième période [[legi-cpge-organisation-1995-01]] [[legi-cpge-organisation-1995-03]].

**Les métiers ensuite**

Le débouché principal, c'est le métier d'ingénieur, dans le domaine de l'école que tu choisis. Ma base décrit les conditions d'accès à certains de ces métiers. Deux exemples :

- **ingénieur/e logiciel** : accessible à bac + 5, avec un master en informatique ou MIAGE, ou un diplôme d'ingénieur en informatique ou génie logiciel [[f-3f1daba7]] ;
- **cryptologue** : accessible à bac + 5, avec un diplôme d'ingénieur spécialisé en cryptographie et sécurité des systèmes informatiques, ou un master en informatique ou en mathématiques avec la spécialité correspondante [[f-0f8825d8]].

Ma base décrit aussi l'accès à d'autres métiers de ce type, parmi lesquels : actuaire, data scientist, développeur/euse informatique, expert/e en sécurité informatique, ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite... — la liste n'est pas exhaustive. À noter aussi : la filière scientifique prépare aux concours des écoles vétérinaires [[esr-cpge-46496-22]], mais je n'ai pas la fiche du métier de vétérinaire dans ma base, donc je ne peux pas te le détailler.

Deux limites honnêtes : ma base relie les métiers aux diplômes (master, diplôme d'ingénieur), pas à la CPGE elle-même ; et le métier final dépend surtout de l'école et de la spécialisation choisies après le concours. Je n'ai pas non plus de chiffre officiel de salaire pour ces métiers.

Dans quel domaine te vois-tu après l'école (informatique, finance, aéronautique, énergie...) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Après une prépa MPSI, quels concours et quelles écoles sont accessibles ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[esr-cpge-46496-22]] Ministère de l'Enseignement supérieur, « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Les classes préparatoires scientifiques
La filière scientifique prépare aux concours des quatre écoles normales supérieures, des écoles d’ingénieurs, des écoles vétérinaires et des écoles militaires. Elle est structurée en :

8 voies en première année : MPSI, MP2I, PCSI, PTSI, BCPST, TSI, TPC et TB ;
9 voies en seconde année : MP, MPI, PC, PSI, PT, BCPST, TSI, TPC et TB,

Les voies TSI, TPC et TB sont destinées à accueillir les bacheliers technologiques.

Les concours de la filière scientifique s’organisent en 8 grands concours communs ou banques d’épreuves : banques X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto, G2E. Mais chacun d’entre eux se subdivisant en plusieurs concours, selon les voies de CPGE dont sont issus les étudiants, c’est en fait plus d’une vingtaine de concours qui sont proposés aux candidats scientifiques des classes préparatoires.

[[legi-cpge-organisation-1995-01]] Légifrance, « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 2
Afin de permettre une orientation progressive des étudiants vers les cinq classes de seconde année de mathématiques et physique (MP), mathématiques, physique, informatique (MPI), physique et chimie (PC), physique et sciences de l'ingénieur (PSI), physique et technologie (PT), les enseignements de première année sont respectivement organisés dans le cadre des quatre classes de première année de mathématiques, physique et sciences de l'ingénieur (MPSI), mathématiques, physique, ingénierie et informatique (MP2I), physique, chimie et sciences de l'ingénieur (PCSI) et physique, technologie et sciences de l'ingénieur (PTSI).

Les parcours sont organisés ainsi qu'il suit :

La classe de mathématique, physique et sciences de l'ingénieur (MPSI) conduit en seconde année à la classe de mathématique et physique (MP) ou, dans les conditions fixées aux articles 4 et 18 ci-dessous, à la classe de physique et sciences de l'ingénieur (PSI) ou à celle de mathématiques, physique, informatique (MPI) ;

La classe de mathématiques, physique, ingénierie et informatique (MP2I) conduit en seconde année, dans les conditions fixées aux articles 4-1 et 18 ci-dessous, aux classes de mathématiques et physique (MP), mathématiques, physique, informatique (MPI) ou physique et sciences de l'ingénieur (PSI).

[[legi-cpge-organisation-1995-03]] Légifrance, « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 4
En deuxième période, les classes de première année de mathématique, physique et sciences de l'ingénieur (MPSI) et de physique, technologie et sciences de l'ingénieur (PTSI) comportent chacune une option Sciences de l'ingénieur sous la forme d'un module optionnel spécifique, requis des étudiants souhaitant accéder en classe de seconde année de physique et sciences de l'ingénieur (PSI).

L'inscription à cette option s'effectue sur décision et après avis des instances compétentes, à l'issue de la première période.

[[esr-pass-las-04]] Ministère de l'Enseignement supérieur, « Le parcours d'accès spécifique santé (PASS) et la licence "accès santé" (LAS) | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, année 2026-2027, en vigueur
Les formations paramédicales
Un étudiant inscrit dans une formation conduisant à un titre ou à un diplôme d’État d'auxiliaire médical d'une durée de trois années minimum peut présenter sa candidature aux épreuves de sélection pour accéder aux formations formations de médecine, de pharmacie, d'odontologie et de maïeutique (MPOM).

Comme pour une LAS, l'étudiant poursuit une formation qui comprend :

un enseignement relatif à la formation paramédicale suivie dont au moins 10 crédits ECTS indispensables à la poursuite d'études dans les formations MPOM. Ces crédits ECTS sont totalement ou partiellement inclus dans la formation ;
un module de préparation au second groupe d'épreuves épreuves de sélection pour accéder aux formations MPOM et un module de découverte des métiers de santé.

L'étudiant ayant validé au moins 60 crédits ECTS à l'issue de sa première année de formation peut présenter sa candidature aux épreuves de sélection pour accéder aux formations MPOM. Il peut aussi décider de ne pas déposer sa candidature à l'issue de cette première année et privilégier un dépôt de dossier au cours des années de formation suivantes.

Il n'est pas nécessaire que l'étudiant ai terminé sa formation paramédicale pour être en mesure de déposer un dossier pour l'accès aux formations MPOM. Cette candidature peut être déposée aussi à tout moment de la formation pourvu que l'étudiant réponde au critère de validation de 60 puis de 120 ECTS, ainsi que des ECTS santé.
--- sortie 2 ---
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
--- sortie 3 ---
[metiers] « vétérinaire » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['assistant/e en ressources humaines', 'écrivain/e'].
--- sortie 4 ---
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
--- sortie 5 ---
[metiers] Métier : cryptologue.
[[f-5f78ce4e]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-7f2141aa]] master « Cybersécurité » (4 formations de cette mention dans ma base)
- [[m-0e5c6a41]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Cybersécurité » (l'arrêté cite 4 licences compatibles, dont 3 dans ma base ; liste limitée) : [[c-46818085]] « Informatique » ; [[c-0c919859]] « Informatique, mathématiques » ; [[c-840652d6]] « Mathématiques »
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
[[f-0f8825d8]] voie d'accès (texte de la fiche Onisep) : « Le métier de cryptologue requiert un solide bagage scientifique. Il est accessible à bac + 5 après des études orientées mathématiques et informatique. Niveau bac + 5 Diplôme d'ingénieur avec spécialisation en cryptographie et sécurité des systèmes informatiques Master en informatique avec une spécialité en en cryptologie, ou réseaux et protocoles, sécurité informatique ; mention mathématiques, ou mathématiques et applications avec une spécialité codage et et cryptologie... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 48451e8454

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, il te faut le **diplôme d'État d'infirmier** : c'est la formation minimale obligatoire pour exercer [[m-2158b479]], accessible avec un niveau bac + 3 [[f-b2daa1e5]].

**La voie principale : l'IFSI**
- Le DE infirmier se prépare en **3 ans dans un IFSI** (institut de formation aux soins infirmiers), en lien avec une université : le diplôme est délivré par les universités accréditées et confère le **grade de licence** [[legi-arrete-de-infirmier-2026-consolide-01]].
- L'admission se fait **sur dossier via Parcoursup** : chaque IFSI examine les candidatures via une commission d'admission, qui publie un rapport des critères utilisés l'année précédente [[legi-arrete-de-infirmier-2026-consolide-05]] [[f-1f8534ab]].
- Il y a 344 formations de ce diplôme dans ma base, partout en France [[m-2158b479]].

**Des voies d'entrée en cours de cursus existent aussi** (tu n'en auras pas besoin au départ, mais c'est bon à savoir) : des étudiants en PASS ou LAS peuvent intégrer la 2e année du DE infirmier [[legi-arrete-de-infirmier-2026-consolide-12]], et les aides-soignants ou auxiliaires de puériculture non bacheliers peuvent y accéder après 3 ans d'exercice, par une procédure spécifique [[f-1f8534ab]].

Pour te proposer des IFSI concrets avec leurs chiffres (places, taux d'accès), il me manque deux choses :

1. Dans quelle ville ou région veux-tu étudier ?
2. Où en es-tu aujourd'hui (terminale, quelle voie de bac ?) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmier", "santé"]}
--- sortie 2 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 3 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment devenir infirmier : formation IFSI, diplôme d'État, admission sur Parcoursup ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-11]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
I. - Les étudiants inscrits dans l'une des formations conduisant à l'exercice de l'une des professions d'auxiliaire médical mentionnées au livre III de la quatrième partie du code de la santé publique enregistrées au moins au niveau 6 de qualification du cadre national des certifications professionnelles, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la première ou la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
II. - Les étudiants inscrits en première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder au deuxième semestre de la première année de formation conduisant au diplôme d'Etat d'infirmier.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.

[[legi-arrete-de-infirmier-2026-consolide-12]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
III. - Les étudiants ayant validé la première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation mais qui ne poursuivent pas en deuxième année d'une formation de médecine, maïeutique, pharmacie ou odontologie peuvent accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier avec un parcours spécifique fixé par le directeur de l'institut de formation, après avis de la commission d'admission mentionnée à l'article 6, et validé par le président d'université.
IV. - Les étudiants ayant validé la deuxième ou troisième année du premier cycle des filières de médecine, maïeutique, odontologie ou pharmacie, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
V. - Les dispenses d'une ou plusieurs unités d'enseignements et d'examens et de stage de première année pour les candidats mentionnés aux I à IV entrant en deuxième année sont prises par le directeur de l'institut, après avis de la commission d'admission mentionnée à l'article 6, au regard de leur formation antérieure validée, des certifications, titres et diplômes obtenus.

[[legi-arrete-de-infirmier-2026-consolide-01]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 2
Le diplôme d'Etat d'infirmier s'acquiert par la validation des cinq domaines de compétences définis dans le référentiel de formation figurant en annexe III.
Conformément aux articles D. 636-85 à D. 636-87 du code de l'éducation et D. 4311-16 à D. 4311-21 du code de la santé publique, le diplôme d'Etat d'infirmier est délivré par les universités accréditées à cet effet par arrêté du ministre chargé de l'enseignement supérieur.
Le diplôme d'Etat d'infirmier est enregistré au niveau 6 du cadre national des certifications professionnelles et confère le grade de licence.

## Tâche 42b2de2eef

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Super projet ! Voici le chemin classique vers la recherche en maths, tel qu'il ressort des données officielles.

**Le parcours : licence → master → doctorat**

- Le métier d'enseignant-chercheur (maître de conférences, professeur des universités) demande un niveau bac + 8 [[f-567e68ce]], avec ces étapes dans l'ordre : un master, puis un doctorat en mathématiques, puis l'accès au métier [[e-3ac7925e]].
- Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master [[f-9521fc17]].
- Après le doctorat, l'accès aux postes de maître de conférences passe par la qualification du CNU puis des concours de recrutement des établissements [[m-35ff1f8c]] [[f-235cd36b]].

Concrètement, après ton bac : **licence de mathématiques (3 ans à l'université), puis master (2 ans), puis doctorat (environ 3 ans)**. La licence Maths est d'ailleurs très ouverte : la licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026), dont « Mathématiques » (16 masters dans ma base), « Mathématiques et applications » (95) ou encore « Mathématiques appliquées, statistique » (25). Ce n'est pas un relevé de ce que font les diplômés.

Autre voie possible : une classe préparatoire scientifique (2 ans, puis les concours des écoles), qui peut mener à des écoles comme les ENS, très liées à la recherche. Mais la voie licence → master reste la plus directe et la plus courante.

Pour te proposer des licences de maths concrètes (et plus tard des masters), il me manque deux choses :

1. Dans quelle ville ou région veux-tu étudier ?
2. Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, autre) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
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

## Tâche 6836b3e64a

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Super projet ! Voici le chemin classique vers la recherche en maths, tel qu'il ressort des données officielles.

**Le parcours : licence → master → doctorat**

- Le métier d'enseignant-chercheur (maître de conférences, professeur des universités) demande un niveau bac + 8, avec ces étapes dans l'ordre : un master, puis un doctorat en mathématiques, puis l'accès au métier.
- Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master.
- Après le doctorat, l'accès aux postes de maître de conférences passe par la qualification du CNU puis des concours de recrutement des établissements.

Concrètement, après ton bac : **licence de mathématiques (3 ans à l'université), puis master (2 ans), puis doctorat (environ 3 ans)**. La licence Maths est d'ailleurs très ouverte : la licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026), dont « Mathématiques » (16 masters dans ma base), « Mathématiques et applications » (95) ou encore « Mathématiques appliquées, statistique » (25). Ce n'est pas un relevé de ce que font les diplômés.

Autre voie possible : une classe préparatoire scientifique (2 ans, puis les concours des écoles), qui peut mener à des écoles comme les ENS, très liées à la recherche. Mais la voie licence → master reste la plus directe et la plus courante.

Pour te proposer des licences de maths concrètes (et plus tard des masters), il me manque deux choses :

1. Dans quelle ville ou région veux-tu étudier ?
2. Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, autre) ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour la voie que j'ai pu vérifier dans les données officielles : la fiche Onisep de l'enseignant-chercheur indique un niveau d'accès bac + 8 [[f-567e68ce]], et le doctorat y est obligatoire.

Concrètement, dans l'ordre :

1. **Un master** — d'ailleurs, pour s'inscrire en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]] ;
2. **Le doctorat en mathématiques** ;
3. **La qualification aux fonctions de maître de conférences** par une section du CNU (Conseil national des universités) — pour y accéder, il faut être titulaire d'un doctorat [[m-35ff1f8c]] ;
4. **Les concours de recrutement** organisés par les établissements d'enseignement supérieur : les enseignants-chercheurs sont recrutés sur concours après obtention d'un doctorat [[f-235cd36b]].

Pour devenir professeur des universités, il faut en plus une HDR (habilitation à diriger des recherches) et une qualification spécifique du CNU [[f-235cd36b]].

Donc le compte est bon : licence (3 ans) + master (2 ans) + doctorat (environ 3 ans) ≈ 8 ans après le bac.

Une précision honnête : ma base couvre la fiche « enseignant-chercheur ». Il existe aussi des chercheurs hors université (CNRS, INRIA…), mais je n'ai pas de fiche vérifiée pour ces corps-là — je ne peux donc pas te dire avec certitude leurs conditions d'accès.

Tu veux que je cherche des licences de maths près de chez toi ? Dis-moi juste ta ville ou ta région.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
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
[metiers] « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- enseignant/e-chercheur/euse : relié à ma base.
- ingénieur/e de recherche (papiers-cartons) : pas encore relié à ma base.
- pharmacien/ne chercheur/euse : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 6 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Faut-il un doctorat pour faire de la recherche ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.
--- sortie 7 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
