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

Une prépa MPSI ne mène pas directement à un métier : c'est une première année, qui conduit en seconde année en MP (maths-physique) ou, sous conditions, en PSI ou en MPI (maths-physique-informatique) [[legi-cpge-organisation-1995-01]]. Le métier vient après, via les concours que la filière scientifique prépare : ceux des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires [[esr-cpge-46496-22]].

Concrètement, le débouché dépend de l'école que tu intègres à l'issue des concours :
- **écoles d'ingénieurs** : la voie de sortie la plus courante, vers des métiers d'ingénieur dans tous les secteurs (industrie, informatique, énergie, transport...) ;
- **écoles normales supérieures (ENS)** : vers l'enseignement et la recherche ;
- **écoles vétérinaires** : vers la santé animale ;
- **écoles militaires** : vers les carrières d'officier.

Ces concours s'organisent en 8 grandes banques d'épreuves : X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto et G2E [[esr-cpge-46496-22]].

Sur les métiers précis, deux précisions honnêtes :
- Ma base ne relie pas encore les prépas MPSI aux métiers fiche par fiche (seul le fil des maths l'est). Et le métier « ingénieur » n'y figure pas sous ce nom exact : les métiers proches dans ma base sont notamment actuaire, cryptologue, data scientist, développeur informatique, ingénieur calcul, ingénieur financier, ingénieur machine learning, ingénieur traitement de l'image et statisticien industriel. Côté enseignement, ma base couvre enseignant-chercheur et professeur de maths ou de physique-chimie.
- Ma base détaille surtout le numérique, les maths et la santé : pour le vétérinaire ou les carrières militaires, je ne peux pas te donner les conditions d'accès vérifiées ici.

Quel domaine t'attire le plus (informatique, finance, physique, enseignement) ? Je pourrai alors te détailler les métiers et le chemin exact pour y arriver.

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
--- sortie 3 ---
[metiers] [psup:10021] CPGE - MPSI : je n'ai pas encore relié cette formation à des métiers (seul le fil des maths l'est, après relecture).
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Après une prépa MPSI, quelles écoles et quels débouchés ? Concours des écoles d'ingénieurs ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[legi-cpge-organisation-1995-04]] Légifrance, « Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des classes préparatoires scientifiques aux grandes écoles, accessibles aux titulaires d'un baccalauréat ou d'un titre admis en équivalence ou d'une dispense - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 4-1
En deuxième période, la classe de première année de mathématiques, physique, ingénierie et informatique (MP2I) comporte des enseignements communs et des enseignements à option.

L'affectation des étudiants, dont on a préalablement recueilli les vœux, soit en option sciences informatiques, soit en option sciences industrielles, est effectuée sur décision et après avis des instances compétentes, à l'issue de la première période.

Elle détermine l'accès des étudiants en classe de seconde année, l'option sciences industrielles conduisant en classe de mathématiques et physique (MP) ou de physique et sciences de l'ingénieur (PSI), et l'option de sciences informatiques en classe de mathématiques, physique, informatique (MPI).
--- sortie 5 ---
[metiers] « enseignant » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom contient ces mots :
- enseignant/e-chercheur/euse
- professeur/e de maths ou de physique-chimie
Rappelle metiers avec le nom exact du métier voulu.

## Tâche 48451e8454

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation qui mène au métier est le **diplôme d'État d'infirmier** : 3 ans, en IFSI (Institut de formation en soins infirmiers), en lien avec l'université. On y postule via Parcoursup, et ces formations sont dans ma base — je peux te chercher des IFSI avec leurs chiffres (places, taux d'accès, répartition des admis par bac).

Je n'ai pas en revanche d'information vérifiée sur les modalités précises d'admission en IFSI (critères de sélection, épreuves éventuelles) : pour ça, le mieux est de consulter directement Parcoursup ou l'Onisep.

Deux questions pour t'aider concrètement :

1. Dans quelle ville ou région veux-tu étudier ?
2. Quel bac prépares-tu (générale, ST2S, autre) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « infirmier » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture).
--- sortie 2 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmière"]}
--- sortie 3 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Comment devenir infirmier : formation IFSI, admission via Parcoursup ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.

## Tâche 42b2de2eef

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

La recherche en maths, très bon projet ! Voici le chemin classique vers ce métier, tel qu'il est défini officiellement :

**Le cursus vers la recherche en mathématiques**

1. **Licence de mathématiques** — 3 ans après le bac (6 semestres, 180 crédits ECTS), à l'université [[esr-licence-46163-01]]. Elle prépare à la fois à la poursuite d'études et à l'insertion, et permet de solliciter une inscription en cursus master [[esr-licence-46163-01]].
2. **Master** — un cursus en 2 ans, avec recrutement à l'entrée en première année [[mm-info-saisine-01]]. La licence Mathématiques fait partie des licences que le ministère juge compatibles avec le master Mathématiques et applications (liste officielle 2026) — 95 masters de cette mention dans ma base —, avec le master Mathématiques appliquées, statistique (25 dans ma base) ou encore le master Mathématiques (16 dans ma base). Ce n'est pas un relevé de ce que font les diplômés.
3. **Doctorat** — le diplôme de recherche, au niveau 8 de la nomenclature nationale des diplômes, le plus élevé (au-dessus du master, niveau 7) [[sp-f199-01]].

Il existe aussi une autre voie d'accès à la recherche : une classe préparatoire scientifique (2 ans, puis les concours des écoles), certaines écoles menant ensuite aussi vers un master et un doctorat.

Pour te proposer des licences de maths concrètes, j'ai besoin de deux précisions :
- Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, SVT...) ?
- Dans quelle ville ou région aimerais-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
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
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Quel est le cursus pour devenir chercheur en mathématiques : licence, master, doctorat ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[esr-licence-46163-01]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Trois années d’études après le baccalauréat
La licence est un diplôme national de l’enseignement supérieur qui se prépare en six semestres à l’université. La licence valide l’obtention de 180 crédits E.C.T.S.

La délivrance du diplôme donne lieu à la délivrance conjointe d’un supplément au diplôme qui décrit les compétences associées à la licence obtenue.

Le diplôme de licence prépare à la fois à la poursuite d’études et à l’insertion professionnelle. Il atteste l’acquisition d’un socle de compétences diversifiées : des compétences disciplinaires, préprofessionnelles, transversales et linguistiques. Ces compétences sont précisées pour chaque mention dans les référentiels de compétences en licence.

La licence permet de solliciter une inscription en cursus master.

[[sp-f199-01]] Service-public.fr, « Quelle est la nomenclature des diplômes par niveau ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Quelle est la nomenclature des diplômes par niveau ?
La nomenclature des diplômes par niveau permet d'indiquer le type de formation nécessaire pour occuper un poste dans le monde professionnel.

Elle est utilisée, en particulier, pour les concours de l'administration.

Tableau - Formation et niveau de diplôme correspondant

Titre du diplôme

Niveau de diplôme

CAP, BEP

3 (anciennement V)

Baccalauréat, BP

4 (anciennement IV)

DEUG, BTS, DUT, DEUST

5 (anciennement III)

Licence, licence professionnelle, BUT

6 (anciennement II)

Maîtrise

6 (anciennement II)

Master, diplôme d'études approfondies, diplôme d'études supérieures spécialisées, diplôme d'ingénieur

7 (anciennement I)

Doctorat, habilitation à diriger des recherches

8 (anciennement I)

[[mm-info-saisine-01]] MonMaster, « La saisine du recteur — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
La saisine du recteur de région académique
Le code de l’éducation pose deux principes d'organisation du cursus conduisant au diplôme national de master (DNM) :

Il s’agit d'un cursus en deux ans (sans sélection entre la première et la seconde année) mais qui repose sur un processus de recrutement à l'entrée en première année ;
Tout titulaire d'un diplôme national de licence français (DNL) qui le souhaite doit se voir proposer une poursuite d'études dans un cursus conduisant au DNM.

[[esr-licence-46163-02]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Une offre de formation simplifiée
Dans un souci de meilleure lisibilité, l’offre de formation de licence est simplifiée à partir de la rentrée 2014 : les mentions de licence sont réduites à 45 intitulés, répartis entre quatre domaines :

arts, lettres, langues
droit, économie, gestion
sciences humaines et sociales
sciences, technologies, santé

Chaque mention de licence peut proposer plusieurs parcours types en fonction de la spécialisation choisie par l’étudiant au cours de son cursus.

## Tâche 6836b3e64a

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : La recherche en maths, très bon projet ! Voici le chemin classique vers ce métier, tel qu'il est défini officiellement :

**Le cursus vers la recherche en mathématiques**

1. **Licence de mathématiques** — 3 ans après le bac (6 semestres, 180 crédits ECTS), à l'université (Ministère de l'Enseignement supérieur). Elle prépare à la fois à la poursuite d'études et à l'insertion, et permet de solliciter une inscription en cursus master (Ministère de l'Enseignement supérieur).
2. **Master** — un cursus en 2 ans, avec recrutement à l'entrée en première année (MonMaster). La licence Mathématiques fait partie des licences que le ministère juge compatibles avec le master Mathématiques et applications (liste officielle 2026) — 95 masters de cette mention dans ma base —, avec le master Mathématiques appliquées, statistique (25 dans ma base) ou encore le master Mathématiques (16 dans ma base). Ce n'est pas un relevé de ce que font les diplômés.
3. **Doctorat** — le diplôme de recherche, au niveau 8 de la nomenclature nationale des diplômes, le plus élevé (au-dessus du master, niveau 7) (Service-public.fr).

Il existe aussi une autre voie d'accès à la recherche : une classe préparatoire scientifique (2 ans, puis les concours des écoles), certaines écoles menant ensuite aussi vers un master et un doctorat.

Pour te proposer des licences de maths concrètes, j'ai besoin de deux précisions :
- Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, SVT...) ?
- Dans quelle ville ou région aimerais-tu étudier ?

Sources :
- Ministère de l'Enseignement supérieur : « La licence | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/la-licence-46163 (relevé le 2026-09-27)
- MonMaster : « La saisine du recteur — La plateforme nationale des masters », https://information.monmaster.gouv.fr/la-saisine-du-recteur/ (relevé le 2026-09-27)
- Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour faire de la recherche, le doctorat est le diplôme clé. Voici ce que disent les textes officiels :

**Le doctorat, diplôme de la recherche**
- Le doctorat est au niveau 8 de la nomenclature nationale des diplômes, le plus élevé, au-dessus du master (niveau 7) [[sp-f199-01]].
- Pour être inscrit en doctorat, il faut être titulaire d'un master ou d'un autre diplôme conférant le grade de master [[f-9521fc17]].

**Vers le métier d'enseignant-chercheur** (le métier de la recherche à l'université, celui que ma base documente)
- Niveau d'accès : bac + 8 [[f-567e68ce]].
- Les étapes, dans l'ordre : un master, puis le doctorat en mathématiques, puis le métier [[e-3ac7925e]].
- Le recrutement se fait sur concours après le doctorat : pour accéder aux postes de maître de conférences, il faut être titulaire d'un doctorat et être qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités) [[m-35ff1f8c]] [[f-235cd36b]]. Pour devenir professeur des universités, il faut en plus une HDR (habilitation à diriger des recherches) [[f-235cd36b]].

Concrètement, ton parcours ressemblerait à : **licence de maths (3 ans) → master (2 ans) → doctorat (environ 3 ans)**, soit 8 ans après le bac.

Une précision honnête : le métier de « chercheur en mathématiques » à part entière (recherche sans enseignement, par exemple dans un organisme public) n'est pas encore relié aux formations dans ma base, donc je ne peux pas te donner ses conditions d'accès vérifiées. Le chemin documenté est celui de l'enseignant-chercheur, qui fait de la recherche et enseigne à l'université.

Pour te trouver des licences de maths concrètes : quelle est ta deuxième spécialité, et dans quelle ville ou région veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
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
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Quel est le cursus pour devenir chercheur en mathématiques : licence, master, doctorat ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[esr-licence-46163-01]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Trois années d’études après le baccalauréat
La licence est un diplôme national de l’enseignement supérieur qui se prépare en six semestres à l’université. La licence valide l’obtention de 180 crédits E.C.T.S.

La délivrance du diplôme donne lieu à la délivrance conjointe d’un supplément au diplôme qui décrit les compétences associées à la licence obtenue.

Le diplôme de licence prépare à la fois à la poursuite d’études et à l’insertion professionnelle. Il atteste l’acquisition d’un socle de compétences diversifiées : des compétences disciplinaires, préprofessionnelles, transversales et linguistiques. Ces compétences sont précisées pour chaque mention dans les référentiels de compétences en licence.

La licence permet de solliciter une inscription en cursus master.

[[sp-f199-01]] Service-public.fr, « Quelle est la nomenclature des diplômes par niveau ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Quelle est la nomenclature des diplômes par niveau ?
La nomenclature des diplômes par niveau permet d'indiquer le type de formation nécessaire pour occuper un poste dans le monde professionnel.

Elle est utilisée, en particulier, pour les concours de l'administration.

Tableau - Formation et niveau de diplôme correspondant

Titre du diplôme

Niveau de diplôme

CAP, BEP

3 (anciennement V)

Baccalauréat, BP

4 (anciennement IV)

DEUG, BTS, DUT, DEUST

5 (anciennement III)

Licence, licence professionnelle, BUT

6 (anciennement II)

Maîtrise

6 (anciennement II)

Master, diplôme d'études approfondies, diplôme d'études supérieures spécialisées, diplôme d'ingénieur

7 (anciennement I)

Doctorat, habilitation à diriger des recherches

8 (anciennement I)

[[mm-info-saisine-01]] MonMaster, « La saisine du recteur — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
La saisine du recteur de région académique
Le code de l’éducation pose deux principes d'organisation du cursus conduisant au diplôme national de master (DNM) :

Il s’agit d'un cursus en deux ans (sans sélection entre la première et la seconde année) mais qui repose sur un processus de recrutement à l'entrée en première année ;
Tout titulaire d'un diplôme national de licence français (DNL) qui le souhaite doit se voir proposer une poursuite d'études dans un cursus conduisant au DNM.

[[esr-licence-46163-02]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Une offre de formation simplifiée
Dans un souci de meilleure lisibilité, l’offre de formation de licence est simplifiée à partir de la rentrée 2014 : les mentions de licence sont réduites à 45 intitulés, répartis entre quatre domaines :

arts, lettres, langues
droit, économie, gestion
sciences humaines et sociales
sciences, technologies, santé

Chaque mention de licence peut proposer plusieurs parcours types en fonction de la spécialisation choisie par l’étudiant au cours de son cursus.
--- sortie 5 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse'].
--- sortie 6 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Faut-il un doctorat pour faire de la recherche ? Que mène le doctorat ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[sp-f199-01]] Service-public.fr, « Quelle est la nomenclature des diplômes par niveau ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Quelle est la nomenclature des diplômes par niveau ?
La nomenclature des diplômes par niveau permet d'indiquer le type de formation nécessaire pour occuper un poste dans le monde professionnel.

Elle est utilisée, en particulier, pour les concours de l'administration.

Tableau - Formation et niveau de diplôme correspondant

Titre du diplôme

Niveau de diplôme

CAP, BEP

3 (anciennement V)

Baccalauréat, BP

4 (anciennement IV)

DEUG, BTS, DUT, DEUST

5 (anciennement III)

Licence, licence professionnelle, BUT

6 (anciennement II)

Maîtrise

6 (anciennement II)

Master, diplôme d'études approfondies, diplôme d'études supérieures spécialisées, diplôme d'ingénieur

7 (anciennement I)

Doctorat, habilitation à diriger des recherches

8 (anciennement I)

[[esr-etab-prives-46348-02]] Ministère de l'Enseignement supérieur, « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Délivrance des diplômes
Les établissements d'enseignement supérieur privés ne peuvent pas délivrer de diplômes nationaux tels que la licence, le master ou le doctorat. Cependant, les établissements d'enseignement supérieur libres peuvent délivrer des diplômes en convention avec un établissement d'enseignement supérieur public ou bien, lorsque la convention n'a pas été signée, par les services rectoraux qui organisent le contrôle des connaissances pour l'obtention du diplôme.

Les écoles de commerce et de gestion privées

Elles peuvent être autorisées par le ministère de l'Enseignement supérieur et de la Recherche, après évaluation par la commission d'évaluation des formations de gestion (CEFDG), à délivrer des diplômes visés. Ce visa, qui donne lieu à un arrêté ministériel, est le gage de la qualité de la formation concernée. Certains de ces diplômes visés donnent également lieu à la délivrance du grade de master : www.cefdg.fr

Les écoles d'ingénieurs privées

Elles sont habilitées par le ministère de l'Enseignement supérieur et Recherche et les autres ministères de tutelle à délivrer le titre d'ingénieur diplômé après une décision de la Commission des titres d'ingénieurs (CTI) quant à leur capacité à présenter des programmes et donner un enseignement suffisant pour délivrer des diplômes d'ingénieur suite à l'examen de leur dossier. Cette habilitation donne également lieu à la publication d'un arrêté interministériel annuel. Le diplôme d'ingénieur confère le grade de master : www.cti-commission.fr.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.

[[legi-code-educ-titre3-sante-02]] Légifrance, « Titre III : Les formations de santé (Articles R631-1 à D636-87) - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article D633
I.-Le troisième cycle court des études pharmaceutiques est accessible aux étudiants et élèves pharmaciens des armées ayant obtenu la validation du deuxième cycle des études pharmaceutiques.

Sa durée est d'un an, composé de deux semestres.

Les diplômes d'études spécialisées du troisième cycle court des études pharmaceutiques, dont la liste est fixée par arrêté des ministres chargés de l'enseignement supérieur, de la santé et du ministre de la défense, sont délivrés par les universités, accréditées à cet effet par arrêté du ministre chargé de l'enseignement supérieur.

II.-Le diplôme d'Etat de docteur en pharmacie est conféré après validation d'un troisième cycle et soutenance avec succès d'une thèse d'exercice.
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
