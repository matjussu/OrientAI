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

## Tâche 3d76fbc102

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

Une précision importante pour commencer : la MPSI ne mène pas directement à un métier. C'est la première année d'une classe prépa scientifique, qui conduit en seconde année en MP (maths-physique), PSI (physique et sciences de l'ingénieur) ou MPI (maths, physique, informatique) [[legi-cpge-organisation-1995-01]]. Le métier vient après, selon l'école que tu intègres aux concours.

**Les écoles visées par la filière scientifique**

La filière prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires [[esr-cpge-46496-22]]. Ces concours s'organisent en 8 grandes banques d'épreuves : X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto et G2E — soit plus d'une vingtaine de concours au total [[esr-cpge-46496-22]]. La prépa dure deux ans, en lycée, avec une sélection sur dossier via Parcoursup [[esr-cpge-46496-21]].

**Les métiers, concrètement**

La grande majorité des préparationnaires intègre une école d'ingénieurs, et le métier dépend de la spécialité de l'école. Deux exemples que j'ai pu vérifier dans ma base :

- **ingénieur/e logiciel** : accès à bac + 5, avec un diplôme d'ingénieur en informatique, développement logiciel ou génie logiciel [[f-ade7c058]] [[f-3f1daba7]] ;
- **data scientist** : accès à bac + 5 au minimum, avec notamment un diplôme d'ingénieur à double compétence en mathématiques et informatique [[f-a22d1446]] [[f-a9312cee]].

Parmi les autres métiers d'ingénieur et de numérique reliés dans ma base, il y a notamment actuaire, cryptologue, ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite, développeur/euse informatique et expert/e en sécurité informatique. Je n'ai pas pu vérifier leurs conditions d'accès une par une : j'ai atteint ma limite de recherches pour ce message.

Deux limites honnêtes : ma base détaille surtout l'informatique, le numérique, les maths et la santé — pour les métiers d'ingénieur dans d'autres domaines (aéronautique, génie civil, énergie...), je ne peux pas te donner de détails vérifiés. Et je ne peux pas te dire ce que deviennent concrètement les diplômés, métier par métier : ma base décrit les chemins d'accès aux métiers, pas le devenir des promotions.

Quel domaine t'attire le plus (informatique, finance, espace, recherche...) ? Je pourrai te détailler les métiers et les écoles correspondantes.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Après une classe préparatoire scientifique MPSI, quels concours et quelles écoles sont accessibles ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[esr-cpge-46496-02]] Ministère de l'Enseignement supérieur, « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Les classes préparatoires ATS
Les classes ATS ingénierie industrielle et génie civil offrent une possibilité d’intégration en écoles d’ingénieurs par concours (concours ATS et LP-BUT/BTS) ou sur dossier. Pour les étudiants d’ATS biologie, l’admission en école d’ingénieurs agronomes et en école nationale vétérinaire se fait par la voie C du concours agro-véto. En revanche, la classe ATS métiers de la chimie rend accessibles sans concours les écoles de la Fédération Gay-Lussac ou d’autres écoles d’ingénieurs dans les domaines de la chimie et de la physique, l’évaluation se faisant par contrôle continu et la progression dans le cursus par examen interne.

[[esr-cpge-46496-21]] Ministère de l'Enseignement supérieur, « Classes préparatoires aux grandes écoles (CPGE) | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Présentation
Formations sélectives implantées dans les lycées, les classes préparatoires aux grandes écoles préparent en deux ans aux concours d’entrée dans les grandes écoles (écoles normales supérieures, écoles vétérinaires, militaires, d’ingénieurs et de commerce, etc.) en dispensant une formation pluridisciplinaire approfondie, définie par des programmes nationaux. Elles sont accessibles avec un baccalauréat général ou technologique (ou un titre admis en équivalence), la sélection opérée sur dossier par les lycées, via Parcoursup, tenant compte des résultats et de la cohérence du parcours scolaire avec la formation visée.
--- sortie 2 ---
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
--- sortie 3 ---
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

## Tâche 6fa970a310

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, il te faut le **diplôme d'État d'infirmier** : c'est la formation minimale obligatoire pour exercer [[m-2158b479]]. Il se prépare en 3 ans dans un IFSI (institut de formation aux soins infirmiers), en lien avec l'université, et le niveau d'accès au métier est bac + 3 [[f-b2daa1e5]].

Concrètement :
- **L'admission** se fait sur dossier via Parcoursup [[f-1f8534ab]] — il n'y a pas de concours écrit comme avant.
- Il existe **344 formations** de ce diplôme dans ma base, partout en France [[m-2158b479]].
- À noter : quelques instituts permettent d'intégrer la 2e année du cursus après un PASS ou une LAS (les parcours d'accès en santé à l'université) [[f-1f8534ab]].

Pour te proposer des IFSI concrets près de chez toi, j'ai besoin de deux précisions :

1. **Où veux-tu étudier** (ta ville, ou une zone, par exemple « près de Rennes » ou « toute la Bretagne ») ?
2. **Quel bac prépares-tu** (général, ST2S, autre voie) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Comment devenir infirmier, admission en IFSI via Parcoursup ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.

## Tâche 1119d61f44

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Bien noté : terminale, maths expertes, et l'envie de faire de la recherche en maths. C'est un projet long mais très clair, voici comment ça s'organise.

## Le chemin vers la recherche en maths

La voie la plus directe est l'université :

**Licence de mathématiques (3 ans) → master (2 ans) → doctorat**, soit environ 8 ans d'études après le bac pour obtenir le doctorat [[f-235cd36b]].

Le métier de recherche à l'université est celui d'enseignant-chercheur (maître de conférences, puis professeur des universités) : le niveau d'accès est bac+8 [[f-567e68ce]], et les étapes sont un master, puis un doctorat en mathématiques [[e-3ac7925e]]. Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master [[f-9521fc17]]. Ensuite, les postes de maître de conférences se recrutent sur concours, après le doctorat et la qualification par le CNU [[m-35ff1f8c]].

Après une licence Mathématiques, le ministère juge compatibles 25 mentions de master (liste officielle 2026) : Mathématiques, Mathématiques et applications, Mathématiques appliquées et statistique, mais aussi Informatique, Actuariat, Science des données… Autrement dit, la licence maths te laisse toutes les portes ouvertes, y compris vers la recherche appliquée.

## Les autres voies possibles

- **CPGE scientifique** (2 ans, en lycée) puis une école d'ingénieurs : on peut aussi arriver à la recherche en maths par là, en passant ensuite par un master et le doctorat.
- **Double licence maths-informatique** ou **CUPGE** : des cursus renforcés qui préparent bien à la suite, souvent proposés dans les universités.

Dans tous les cas, le doctorat reste l'étape incontournable pour faire de la recherche.

## Pour t'aider à choisir concrètement

Deux questions :

1. Tu veux étudier dans quelle zone (ta ville, ta région, ou tu es prêt à partir loin) ?
2. Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, SVT…) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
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
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 61527f8beb

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Bien noté : terminale, maths expertes, et l'envie de faire de la recherche en maths. C'est un projet long mais très clair, voici comment ça s'organise.

## Le chemin vers la recherche en maths

La voie la plus directe est l'université :

**Licence de mathématiques (3 ans) → master (2 ans) → doctorat**, soit environ 8 ans d'études après le bac pour obtenir le doctorat.

Le métier de recherche à l'université est celui d'enseignant-chercheur (maître de conférences, puis professeur des universités) : le niveau d'accès est bac+8, et les étapes sont un master, puis un doctorat en mathématiques. Pour s'inscrire en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master. Ensuite, les postes de maître de conférences se recrutent sur concours, après le doctorat et la qualification par le CNU.

Après une licence Mathématiques, le ministère juge compatibles 25 mentions de master (liste officielle 2026) : Mathématiques, Mathématiques et applications, Mathématiques appliquées et statistique, mais aussi Informatique, Actuariat, Science des données… Autrement dit, la licence maths te laisse toutes les portes ouvertes, y compris vers la recherche appliquée.

## Les autres voies possibles

- **CPGE scientifique** (2 ans, en lycée) puis une école d'ingénieurs : on peut aussi arriver à la recherche en maths par là, en passant ensuite par un master et le doctorat.
- **Double licence maths-informatique** ou **CUPGE** : des cursus renforcés qui préparent bien à la suite, souvent proposés dans les universités.

Dans tous les cas, le doctorat reste l'étape incontournable pour faire de la recherche.

## Pour t'aider à choisir concrètement

Deux questions :

1. Tu veux étudier dans quelle zone (ta ville, ta région, ou tu es prêt à partir loin) ?
2. Quelle est ta deuxième spécialité en terminale (physique-chimie, NSI, SVT…) ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour la recherche en maths à l'université, le doctorat est obligatoire. Voici le chemin exact :

- Le niveau d'accès au métier d'enseignant-chercheur est bac + 8 [[f-567e68ce]].
- Les étapes sont : un master, puis un doctorat en mathématiques, puis le métier [[e-3ac7925e]].
- Pour être inscrit en doctorat, il faut être titulaire d'un master ou d'un diplôme conférant le grade de master [[f-9521fc17]].
- Pour accéder aux postes de maître de conférences, il faut être titulaire d'un doctorat et être qualifié aux fonctions de maître de conférences par une section du CNU ; les enseignants-chercheurs sont recrutés sur concours après le doctorat [[m-35ff1f8c]] [[f-235cd36b]].

Donc concrètement : **licence (3 ans) → master (2 ans) → doctorat (environ 3 ans) → qualification CNU → concours de recrutement**.

Deux nuances utiles :

- Le doctorat n'est pas seulement un diplôme : c'est pendant la thèse que tu fais réellement de la recherche, encadré par un directeur de thèse, souvent avec un contrat doctoral (salaire pendant la thèse).
- Il existe d'autres métiers de la recherche en dehors de l'université (par exemple dans le privé ou les organismes publics), mais je n'ai pas leurs conditions d'accès vérifiées dans ma base — je ne peux pas te dire si le doctorat y est exigé partout.

Sources :
- Onisep : fiche métier enseignant/e-chercheur/euse (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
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
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 6 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 7 ---
[metiers] « chercheur » est le nom de plusieurs fiches métiers de l'Onisep ; je ne choisis pas à ta place. Fiches :
- enseignant/e-chercheur/euse : relié à ma base.
- ingénieur/e de recherche (papiers-cartons) : pas encore relié à ma base.
- pharmacien/ne chercheur/euse : pas encore relié à ma base.
Rappelle metiers avec le nom exact du métier voulu.
