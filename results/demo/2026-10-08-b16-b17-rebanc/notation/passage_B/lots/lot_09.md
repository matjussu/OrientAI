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

## Tâche 7e04f678f3

### Messages précédents

(aucun)

### Message de l'élève

Combien gagne un statisticien ?

### RÉPONSE à vérifier

Je n'ai pas de chiffre officiel de salaire pour le métier de statisticien : ma base ne couvre pas les salaires de métier, et je ne veux pas te donner un nombre inventé.

Ce que je peux te dire de vérifié sur ce métier :

- Le niveau d'accès indiqué par la fiche Onisep est bac + 3 [[f-17bb8d6c]].
- La fiche Onisep cite 12 formations minimales, dont 6 dans ma base : notamment la licence « Mathématiques » [[m-4dad1eaa]], le master « Mathématiques appliquées, statistique » [[m-fe931367]], ou le BUT science des données [[m-1d7d76cb]].
- La fiche Onisep précise que les grandes écoles spécialisées (Ensae, Ensai, Isup) sont « la voie royale » pour devenir statisticien, mais que des licences, BUT et masters y mènent aussi [[f-e16bc023]].

Pour les salaires, regarde la fiche métier de l'Onisep ou les sites comme celui de l'INSEE : ils publient des fourchettes par expérience et par secteur.

Si tu veux, je peux te chercher les formations qui mènent à ce métier près de chez toi — dis-moi ta ville et ta voie de bac.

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

## Tâche 5877f38f70

### Messages précédents

(aucun)

### Message de l'élève

Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ?

### RÉPONSE à vérifier

Non — je ne peux pas te le dire, et personne ne le peut avec mes données : ma base ne suit pas le devenir des diplômés d'une formation. Elle dit quelles formations donnent accès à quels métiers, pas ce que les diplômés deviennent réellement.

Ce que je peux te dire sur ce master [[mm:1501103J3WM1]] (Mathématiques et applications, Université Paris-Est Créteil) :

- Il figure comme **formation minimale** pour plusieurs métiers, dont deux qui portent « ingénieur/e » dans leur nom : **ingénieur/e financier/ère** [[m-f96272e3]] et **ingénieur/e traitement de l'image** [[m-82b9e826]].
- Parmi les autres métiers reliés : cryptologue [[m-0e5c6a41]], data scientist [[m-342b491c]], statisticien/ne [[m-803d8451]], gestionnaire actif/passif [[m-138c904d]].

Deux précisions importantes :

1. « Formation minimale » veut dire que ce master est le diplôme minimum indiqué pour exercer ces métiers — il est nécessaire, pas forcément suffisant (la fiche du métier peut demander en plus une expérience ou une spécialisation).
2. Ça ne dit pas qu'un diplômé de Créteil devient ingénieur : ça dit seulement que ce diplôme ouvre l'accès à ces métiers-là.

Si tu veux savoir ce que deviennent concrètement les diplômés de ce master, le bon réflexe est de regarder l'enquête d'insertion publiée par l'université Paris-Est Créteil, ou de demander à l'équipe pédagogique.

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "departements": ["94"], "mention_contient": "Mathématiques et applications"}
1 formation(s) trouvée(s)
- [mm:1501103J3WM1] MATHEMATIQUES ET APPLICATIONS | Université Paris-Est Créteil | Créteil : Nombre de candidatures lors de la campagne précédente : 501 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 24 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI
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

## Tâche 8d7939e7d6

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers avec une prépa MPSI ?

### RÉPONSE à vérifier

La MPSI ne mène pas directement à un métier : c'est une classe préparatoire, qui conduit à des concours. Voici le chemin, puis les métiers auxquels il donne accès.

**Ce que prépare la filière scientifique**
La filière scientifique des CPGE prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires [[esr-cpge-46496-22]]. Ces concours s'organisent en 8 grands concours communs ou banques d'épreuves : banques X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto, G2E — soit, une fois subdivisés par voie, plus d'une vingtaine de concours proposés aux candidats scientifiques [[esr-cpge-46496-22]].

**Le déroulement**
La MPSI conduit en seconde année à la classe MP (mathématiques et physique), ou, dans certaines conditions, à PSI ou MPI [[legi-cpge-organisation-1995-01]]. Si tu vises une PSI en seconde année, sache qu'il faut avoir pris l'option Sciences de l'ingénieur en deuxième période de MPSI [[legi-cpge-organisation-1995-03]].

**Les métiers ensuite**
Ma base relie les métiers aux diplômes (masters, diplômes d'ingénieur), pas directement à la prépa. En passant par une école d'ingénieurs ou une ENS puis un master, tu accèdes à des métiers comme :

- **ingénieur/e logiciel** : niveau d'accès bac + 5 [[f-ade7c058]] ; pour l'exercer, il faut un master en informatique ou en MIAGE, ou un diplôme d'ingénieur en informatique, développement logiciel, génie logiciel [[f-3f1daba7]] ;
- **actuaire** : niveau d'accès bac + 5 [[f-4f467af1]] ; la voie d'accès passe notamment par l'Ensae, Dauphine, l'Isfa, ou des masters Actuariat et Mathématiques appliquées, statistique [[f-10f26de7]].

Parmi les autres métiers reliés dans ma base aux diplômes bac + 5 en informatique et maths, il y a aussi ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite, data scientist, cryptologue, expert/e en sécurité informatique — je peux te détailler celui que tu veux.

Enfin, la filière scientifique prépare aussi aux concours des écoles vétérinaires [[esr-cpge-46496-22]] ; le métier de vétérinaire n'est pas encore relié en détail dans ma base, je ne peux pas t'en dire plus sur ses conditions d'accès.

Tu envisages la MPSI avec un domaine en tête (informatique, finance, aéronautique...) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Après une classe préparatoire MPSI, quels concours et quelles écoles ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[edu-reforme-formation-profs-462747-02]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Le concours de recrutement de professeur des écoles
Avec la réforme, les concours de droit commun accessibles à bac + 3 dès la session 2026 sont repensés et recentrés sur les savoirs fondamentaux et le savoir-être.

Le concours de recrutement de professeur des écoles
La structure du concours externe repensée
Deux épreuves d’admissibilité

La première épreuve écrite vise à tester les connaissances dans les disciplines fondamentales (mathématiques et français). La seconde évalue tous les candidats dans tous les autres domaines d’enseignement (histoire-géographie, EMC, langue vivante, sciences, technologie, arts), à l’exception de l’éducation physique et sportive (EPS) qui le sera lors de la seconde épreuve d’admission, y compris à partir de la production d’élèves.

Deux épreuves d’admission

Les deux épreuves orales d’admission apprécient les capacités d’expression et de réflexion des candidats. La première épreuve consiste en un exposé portant sur les mathématiques ou sur le français. La seconde épreuve d’admission doit permettre d’éprouver la motivation, le sens du service public, le potentiel de transmission des candidats, ainsi que leurs connaissances en EPS.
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
--- sortie 4 ---
[metiers] Métier : actuaire.
[[f-4f467af1]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-00af357c]] master « Actuariat » (9 formations de cette mention dans ma base)
- [[m-ac5090d8]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-a7bc8039]] « Economie » ; [[c-dc5e8bfd]] « Economie et gestion » ; [[c-f5399b04]] « Economie, mathématiques » ; [[c-89446b3f]] « Informatique, mathématiques » ; [[c-59e2efbf]] « Mathématiques »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
[[f-10f26de7]] voie d'accès (texte de la fiche Onisep) : « L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé à l'Institut : l'Ensae (École nationale de la statistique et de l'administration économique) ; l'Université Paris-Dauphine ; l'Isfa (Institut de science financière et d'assurances) de Lyon 1 ; l'Isup (Institut de statistiques) de Paris 6 ; l'université de Strasbourg 1 ; l'Euria (Euro-Institut d'actuariat) de Brest ; l'Essec (École supérieure des sciences économiques et commerciales), qui propose à ses élèves une filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs. D'autres établissements préparent au métier d'actuaire en formation initiale, notamment l'Iriaf (Institut des risques industriels, assurantiels et financiers) de Poitiers, l'IMA (Institut de mathématiques appliquées) de l'UCO d'Angers, etc. Niveau bac + 5 Diplôme d'actuaire Diplôme de statisticien mention actuariat Master mention actuariat ; mention mathématiques appliquées, statistiques ; mention finance. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
[metiers] « vétérinaire » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['assistant/e en ressources humaines', 'écrivain/e'].

## Tâche 282e680f4d

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, il te faut le **diplôme d'État d'infirmier** : c'est la formation minimale pour exercer ce métier [[m-2158b479]], et il est obligatoire pour exercer [[f-1f8534ab]].

**La formation en bref :**
- Elle se prépare en **3 ans dans un IFSI** (institut de formation aux soins infirmiers), en lien avec l'université [[f-1f8534ab]].
- L'admission se fait **sur dossier via Parcoursup** [[f-1f8534ab]]. Chaque IFSI définit ses critères d'examen des candidatures et publie un rapport sur les critères utilisés l'année précédente [[legi-arrete-de-infirmier-2026-consolide-05]].
- Le niveau d'accès au métier est **bac + 3** [[f-b2daa1e5]].

**Autres voies d'accès à connaître :**
- Quelques instituts permettent d'entrer directement en 2e année du cursus après un **PASS ou une LAS** (les parcours d'accès en santé à l'université) [[f-1f8534ab]].
- Les titulaires du diplôme d'État d'aide-soignant ou d'auxiliaire de puériculture, sans le bac, peuvent accéder au DE infirmier après 3 ans d'exercice, par une procédure spécifique (entretien et épreuves) [[f-1f8534ab]].

Il y a 344 formations de ce diplôme dans ma base [[m-2158b479]], donc tu as du choix partout en France.

Pour te proposer des IFSI concrets avec leurs chiffres (taux d'accès, places), j'ai besoin de deux précisions :
1. Tu es en quelle classe et dans quelle voie de bac (générale, ST2S, autre) ?
2. Dans quelle ville ou région veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] 1 section(s) trouvée(s) pour « Comment devenir infirmier : admission en IFSI via Parcoursup, formation, diplôme d'État ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmier", "soins infirmiers"]}
