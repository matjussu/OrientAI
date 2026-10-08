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

Une prépa MPSI ne mène pas directement à un métier : c'est une classe préparatoire de 2 ans, dont le but est de te préparer aux concours des grandes écoles. Le métier que tu feras dépend donc de l'école que tu intègres après, pas de la prépa elle-même.

**Ce à quoi la MPSI prépare**

La filière scientifique prépare aux concours des quatre écoles normales supérieures, des écoles d'ingénieurs, des écoles vétérinaires et des écoles militaires [[esr-cpge-46496-22]]. Ces concours s'organisent en 8 grandes banques d'épreuves : X-ENS et inter-ENS, Mines-Ponts, Centrale-Supélec, CCINP, e3a Polytech, banque filière PT, banque agro-véto et G2E [[esr-cpge-46496-22]].

Côté parcours : la MPSI conduit en seconde année en MP (mathématiques et physique), ou, sous conditions, en PSI (physique et sciences de l'ingénieur) ou en MPI (mathématiques, physique, informatique) [[legi-cpge-organisation-1995-01]]. Pour viser la PSI, il faut avoir pris en MPSI l'option Sciences de l'ingénieur [[legi-cpge-organisation-1995-03]].

**Les métiers ensuite**

Le chemin est donc : MPSI → concours → école → métier. La voie la plus large est l'école d'ingénieurs, qui ouvre des métiers d'ingénieur dans presque tous les domaines. Pour te donner des exemples concrets, voici des métiers dont la fiche est reliée au mot « ingénieur » dans ma base (12 montrés, et 13 autres) : ingénieur/e logiciel, ingénieur/e calcul, ingénieur/e financier/ère, ingénieur/e intégration satellite, data scientist (experte en mégadonnées), cryptologue, expert/e en sécurité informatique, développeur/euse informatique, actuaire, administrateur/trice de base de données, chef/fe de produit technique en informatique, chargé/e des méthodes outils et qualité en informatique.

Deux précisions honnêtes :
- je n'ai pas vérifié les conditions d'accès de chacun de ces métiers une par une, donc je ne peux pas te dire lesquels exigent précisément quel diplôme ;
- ma base relie les métiers à des diplômes (licence, master, BTS, diplômes de santé), pas aux prépas : je n'ai donc pas de liste « métiers après MPSI » toute faite.

Quel domaine t'attire le plus (l'informatique, la physique, la finance, l'aéronautique) ?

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
[chercher_connaissance] 4 section(s) trouvée(s) pour « Après une CPGE scientifique MPSI, quels cursus et concours sont accessibles ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

## Tâche 6fa970a310

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation à viser est le **diplôme d'État d'infirmier**, en 3 ans dans un IFSI (institut de formation aux soins infirmiers), en lien avec l'université [[m-2158b479]]. C'est la formation minimale obligatoire pour exercer : elle se prépare en 3 ans, et les IFSI sélectionnent sur dossier via Parcoursup [[f-1f8534ab]].

Ce qu'il faut savoir pour y entrer :
- il faut être titulaire du baccalauréat (toutes voies : général, technologique ou professionnel) et avoir au moins 17 ans au 31 décembre de l'année d'entrée en formation [[legi-arrete-de-infirmier-2026-consolide-02]] ;
- la sélection se fait sur dossier : bulletins de première et de terminale, notes du bac, fiche Avenir du lycée, et parfois des pièces complémentaires ou une lettre de motivation selon la formation [[psup-examen-candidatures-02]] ;
- c'est une formation sélective : une commission examine et classe les candidatures selon des critères affichés sur la fiche Parcoursup, et certaines formations ajoutent des épreuves écrites ou orales [[psup-examen-candidatures-04]].

Il existe aussi des passerelles : quelques instituts permettent d'entrer directement en 2e année après un PASS ou une LAS, et les aide-soignants ou auxiliaires de puériculture non bacheliers peuvent y accéder par une procédure spécifique après 3 ans d'exercice [[f-1f8534ab]].

Pour te proposer des IFSI concrets avec leurs chiffres (places, taux d'accès), il me manque deux choses :

1. Dans quelle ville ou quelle région veux-tu étudier ?
2. Tu es en quelle classe et dans quelle voie de bac (général, ST2S, autre) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : infirmier/ère.
[[f-b2daa1e5]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 1 formation minimale, dans ma base ; liste complète :
- [[m-2158b479]] « diplôme d'État d'infirmier » (344 formations de ce diplôme dans ma base)
[[f-1f8534ab]] voie d'accès (texte de la fiche Onisep) : « Le DE (diplôme d'État) infirmier est obligatoire pour exercer. Il se prépare en 3 ans dans les Ifsi (instituts de formation aux soins infirmiers), qui sélectionnent sur dossier via Parcoursup. Quelques instituts proposent d'intégrer la 2e année du cursus après un PASS ou une LAS. Les titulaires des diplômes d'Etat d'aide-soignant et d'auxiliaire de puériculture non titulaires du bac peuvent, après 3 années d'exercice, bénéficier d'une procédure spécifique d'accès (sur entretien et épreuves) au DE d'infirmier. Niveau bac + 3 DE infirmier »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment entre-t-on en formation infirmier IFSI, admission Parcoursup ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-02]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 4
La formation conduisant au diplôme d'Etat d'infirmier est accessible aux conditions suivantes :
1° Etre titulaire du baccalauréat, ou avoir obtenu l'équivalence ou la dispense de ce grade conformément à l'article L. 612-3 du code de l'éducation ;
2° Etre âgé de dix-sept ans au moins au 31 décembre de l'année d'entrée en formation.
Elle se fait par la voie de :
1° La formation initiale, dont l'apprentissage ;
2° La formation professionnelle continue.

[[psup-examen-candidatures-04]] Parcoursup, « Comment les formations examinent les candidatures ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Comment se déroule l’analyse des candidatures ?
Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe les candidatures à partir des critères préalablement définis et affichés aux candidats. Certaines formations organisent, en plus de l'examen du dossier ou en remplacement, des épreuves écrites et/ou orales de sélection, dont les modalités ont été indiqués aux candidats via la fiche formation. Des candidatures peuvent être refusées et ne sont pas classées, l’information étant portée à la connaissance des candidats concernés via Parcoursup lors de l’ouverture de la phase d’admission. Les candidatures classées sont validées par le chef d’établissement et transmises à Parcoursup. Après que les priorités légales aient été prises en compte (taux de lycéens boursiers, priorités prévues en BTS et BUT, respectivement pour les bacheliers professionnels et technologiques), les places sont ensuite proposées, au moment de la phase d‘admission,  via Parcoursup en suivant l’ordre d’appel des candidats.

[[psup-examen-candidatures-02]] Parcoursup, « Comment les formations examinent les candidatures ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Les éléments transmis aux formations supérieures
Parcoursup, c’est simple : vous n’avez qu’un dossier à constituer et l’essentiel des informations est récupéré automatiquement auprès de votre lycée.

Parcoursup se charge de faire le lien avec les formations auxquelles vous candidatez. À ce titre, la plateforme transmet aux formations les éléments nécessaires à l'examen de vos candidatures.

Chaque formation disposera des éléments suivants pour analyser votre dossier :

Les bulletins scolaires et les notes du baccalauréat
Année de Première :
Les bulletins scolaires
Les notes obtenues pour le baccalauréat, notamment les épreuves anticipées de français et celles obtenues au titre du contrôle continu (pour les lycéens généraux et technologiques)
Année de Terminale
Les bulletins scolaires des 1er et 2ème trimestres (ou 1er semestre)
L’attestation nationale de certification des compétences numériques (Pix), si vous l’avez passée en classe de terminale.
La rubrique « Activités et centres d’intérêt », une rubrique facultative pour mettre en valeur vos compétences, vos expériences et engagements.
La fiche Avenir renseignée par le lycée pour chaque vœu formulé
Les pièces complémentaires demandées par certaines formations
La lettre de motivation, quand elle est demandée par la formation.

[[psup-phase-admission-03]] Parcoursup, « Nos conseils pour la phase d'admission | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Les 4 types de réponses possibles des formations
Oui : c’est une proposition d’admission.

Oui, avec aménagement (anciennement affichée "Oui-si") : cette réponse n'est possible que pour les vœux en licence. C’est également une proposition d’admission et si vous l’acceptez, vous vous engagez à suivre un dispositif d’accompagnement pour renforcer certaines compétences et vous aider à réussir votre 1ère année. Ce dispositif d'aménagement du parcours pour la réussite est une chance en plus, l’engagement d’un accompagnement personnalisé pour vous permettre de réussir dans vos études, en renforçant vos acquis disciplinaires et/ou méthodologiques.

En liste d’attente : votre position dans la liste d’attente est indiquée dans votre dossier et elle évoluera en fonction des places qui se libèrent.

Non (uniquement pour un vœu en formation sélective) : la commission d’examen des vœux de la formation n’a pas retenu votre dossier.

Parcoursup garantit votre droit à l’information : une notification signée du chef d’établissement vous informe de la décision de refus d’admission dans votre dossier et vous informe de vos droits : vous pouvez écrire au responsable de la formation (coordonnées indiquées sur la notification) sur les critères utilisés et les motifs de cette décision.

Pour les formations publiques, vous avez la possibilité de contester la décision formant un éventuel recours auprès du tribunal administratif.
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["infirmière", "soins infirmiers"]}

## Tâche 1119d61f44

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Super profil pour ça : avec maths expertes, tu es bien positionné. Voici comment on arrive jusqu'à la recherche en maths.

## Le chemin vers la recherche

Le métier de chercheur en maths, c'est le plus souvent **enseignant-chercheur** à l'université. Le niveau d'accès est bac + 8 [[f-567e68ce]], et les étapes sont :

1. **Licence de mathématiques** (3 ans à l'université) ;
2. **Master** — parmi les masters reliés à ce métier, il y a un master, puis le Doctorat en mathématiques, puis l'accès au métier [[e-3ac7925e]] ;
3. **Doctorat en mathématiques** : pour s'y inscrire, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, établissant l'aptitude à la recherche [[f-9521fc17]] ;
4. **Recrutement** : les postes de maîtres de conférences demandent d'être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU, puis de passer les concours organisés par les établissements [[m-35ff1f8c]] [[f-235cd36b]].

## Après le bac, trois grandes portes

- **La licence de maths à l'université** : la voie directe et la plus courante pour la recherche. La licence Mathématiques fait partie des licences que le ministère juge compatibles avec le master Mathématiques et applications (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Au total, 25 mentions de master sont jugées compatibles avec cette licence, dont Mathématiques et applications (95 masters dans ma base), Mathématiques (16) ou Mathématiques appliquées, statistique (25).
- **Une CPGE (MPSI ou MP2I)** : 2 ans, puis les concours des écoles — mais on peut aussi rejoindre l'université en cours de route vers la recherche.
- **Une école d'ingénieurs avec prépa intégrée** (5 ans après le bac) : possible aussi, puisqu'un diplôme conférant le grade de master ouvre l'inscription en doctorat [[f-9521fc17]].

Deux questions pour t'aider à concrétiser :

1. Dans quelle ville ou région veux-tu étudier (ou jusqu'où es-tu prêt à t'éloigner de chez toi) ?
2. Tu te vois plutôt entrer directement à l'université, ou tenter une classe prépa d'abord ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
--- sortie 3 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 4 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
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

## Tâche 61527f8beb

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Super profil pour ça : avec maths expertes, tu es bien positionné. Voici comment on arrive jusqu'à la recherche en maths.

## Le chemin vers la recherche

Le métier de chercheur en maths, c'est le plus souvent **enseignant-chercheur** à l'université. Le niveau d'accès est bac + 8, et les étapes sont :

1. **Licence de mathématiques** (3 ans à l'université) ;
2. **Master** — parmi les masters reliés à ce métier, il y a un master, puis le Doctorat en mathématiques, puis l'accès au métier ;
3. **Doctorat en mathématiques** : pour s'y inscrire, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, établissant l'aptitude à la recherche ;
4. **Recrutement** : les postes de maîtres de conférences demandent d'être titulaire d'un doctorat et qualifié aux fonctions de maître de conférences par une section du CNU, puis de passer les concours organisés par les établissements.

## Après le bac, trois grandes portes

- **La licence de maths à l'université** : la voie directe et la plus courante pour la recherche. La licence Mathématiques fait partie des licences que le ministère juge compatibles avec le master Mathématiques et applications (liste officielle 2026) — ce n'est pas un relevé de ce que font les diplômés. Au total, 25 mentions de master sont jugées compatibles avec cette licence, dont Mathématiques et applications (95 masters dans ma base), Mathématiques (16) ou Mathématiques appliquées, statistique (25).
- **Une CPGE (MPSI ou MP2I)** : 2 ans, puis les concours des écoles — mais on peut aussi rejoindre l'université en cours de route vers la recherche.
- **Une école d'ingénieurs avec prépa intégrée** (5 ans après le bac) : possible aussi, puisqu'un diplôme conférant le grade de master ouvre l'inscription en doctorat.

Deux questions pour t'aider à concrétiser :

1. Dans quelle ville ou région veux-tu étudier (ou jusqu'où es-tu prêt à t'éloigner de chez toi) ?
2. Tu te vois plutôt entrer directement à l'université, ou tenter une classe prépa d'abord ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article 11 (Légifrance, version en vigueur depuis le 01/09/2022)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour la voie que je t'ai décrite (enseignant-chercheur à l'université), le doctorat est obligatoire :

- Le niveau d'accès au métier est **bac + 8** [[f-567e68ce]].
- Pour accéder aux postes de **maîtres de conférences**, il faut être titulaire d'un doctorat et être qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités) ; une fois la qualification obtenue, on se présente aux concours de recrutement organisés par les établissements [[m-35ff1f8c]].
- Et pour s'inscrire en doctorat, il faut déjà être titulaire d'un master ou d'un autre diplôme conférant le grade de master, établissant l'aptitude à la recherche [[f-9521fc17]].

Donc l'enchaînement complet : licence → master → doctorat → qualification CNU → concours [[f-235cd36b]].

Deux précisions utiles :

- Pour devenir **professeur des universités** (le grade au-dessus), il faut en plus une HDR (habilitation à diriger des recherches) et une inscription sur la liste de qualification du CNU [[f-235cd36b]].
- Il existe aussi des postes de chercheur **hors université** (CNRS, INRIA…). Je n'ai pas d'information vérifiée dans ma base sur leurs conditions de recrutement : pour ça, regarde directement sur leurs sites officiels. Le doctorat y est en pratique le passage habituel, mais je ne peux pas te le certifier chiffres et textes en main.

En résumé : si tu vises la recherche en maths, pars du principe que le doctorat s'impose — et donc que licence et master sont les deux premières marches, dès la rentrée prochaine.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['statisticien/ne', 'domoticien/ne'].
--- sortie 3 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 4 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 5 ---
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
--- sortie 6 ---
[metiers] « chercheur en mathématiques » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['professeur/e de maths ou de physique-chimie', 'enseignant/e-chercheur/euse', 'testeur/euse en informatique'].
--- sortie 7 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès au métier (fiche Onisep) : bac + 8 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
