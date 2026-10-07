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

Une prépa MPSI, c'est 2 ans de classe préparatoire, puis les concours des écoles — le débouché classique, c'est l'école d'ingénieurs, et donc le diplôme d'ingénieur (bac + 5).

Dans ma base, la MPSI elle-même n'est pas encore reliée aux métiers : seul le fil des maths l'est. Je te donne donc les métiers de ce fil, qui correspondent bien aux débouchés scientifiques d'une MPSI.

**Après une école d'ingénieurs (bac + 5)**
Exemple concret dans ma base : ingénieur/e calcul. Son niveau d'accès est bac + 5 [[f-59abe109]], avec un diplôme d'ingénieur spécialisé en calcul et modélisation, ou un master comme « Calcul haute performance, simulation » [[f-223bd7a1]].

**Côté maths, à l'université (licence puis master)**
La licence Mathématiques est la formation minimale indiquée pour deux métiers : statisticien/ne [[m-4dad1eaa]] et médiateur/trice scientifique [[m-99deedbe]].

Elle permet aussi de candidater à des masters dits « compatibles » (candidater, sans garantie d'admission). Parmi les métiers dont la formation minimale est l'un de ces masters :
- data scientist (experte en mégadonnées) [[m-8960ffbb]]
- statisticien/ne [[m-fe931367]]
- actuaire [[m-ac5090d8]]
- cryptologue [[m-0e5c6a41]]
- ingénieur/e traitement de l'image [[m-82b9e826]]
- économètre statisticien/ne [[m-7d92b6e1]]
- biostatisticien/ne [[m-039a9a23]]
- ingénieur/e machine learning (apprentissage automatique) [[m-00f362b6]]

**Enseignement**
Le concours externe du CAPES, section mathématiques [[e-1a6a6414]], puis le master M2E, mention Professeur du second degré [[e-82f7f157]], mènent au métier de professeur/e de maths ou de physique-chimie [[m-2f8b77a7]]. Dans ma base, seule la voie des mathématiques est reliée à ce chemin ; celle de la physique-chimie ne l'est pas.

Deux précisions importantes :
- « formation minimale » veut dire le minimum indiqué pour exercer le métier : elle est nécessaire, pas forcément suffisante (certaines fiches demandent en plus une expérience ou une spécialisation) ;
- ma base décrit ces chemins d'accès, pas ce que deviennent réellement les diplômés — et je n'ai pas de chiffre officiel de salaire pour ces métiers.

Tu as une idée du domaine qui t'attire le plus (informatique, finance, physique, données...) ?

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
[metiers] [psup:10021] CPGE - MPSI : je n'ai pas encore relié cette formation à des métiers (seul le fil des maths l'est, après relecture).
--- sortie 3 ---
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
--- sortie 4 ---
[metiers] Métiers de licence Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-99deedbe]] médiateur/trice scientifique (niveau d'accès : bac + 3 ; sa fiche en cite 17)
- [[m-4dad1eaa]] statisticien/ne (niveau d'accès : bac + 3 ; sa fiche en cite 12)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026), et les métiers dont chacun est la formation minimale (Onisep) :
- [[c-59e2efbf]] master « Actuariat » : [[m-00af357c]] actuaire ; [[m-0a889533]] gestionnaire actif/passif ; [[m-609196cd]] souscripteur/trice
- [[c-4a3709a1]] master « Mathématiques » : [[m-3e4e706f]] architecte produit industriel ; [[m-ef360f26]] biostatisticien/ne ; [[m-d8cd9c60]] data scientist (experte en mégadonnées) ; [[m-f039d8fa]] ingénieur/e traitement de l'image ; [[m-f4ee11f7]] médiateur/trice scientifique ; [[m-c12f7e66]] responsable biométrie ; [[m-cf3b2f38]] statisticien/ne en analyse sensorielle
- [[c-e7c4fdac]] master « Mathématiques appliquées, statistique » : [[m-ac5090d8]] actuaire ; [[m-65e03a10]] architecte big data (mégadonnées) ; [[m-039a9a23]] biostatisticien/ne ; [[m-c96fe1c8]] chargé/e d'études média ; [[m-2676b3d1]] consultant/e web analytique ; [[m-2c3d0c6e]] data manager (gestionnaire des données) ; [[m-8960ffbb]] data scientist (experte en mégadonnées) ; [[m-47a98437]] ingénieur/e financier/ère ; [[m-6b5f2601]] responsable des produits structurés actions ; [[m-fe931367]] statisticien/ne ; [[m-edd4ef43]] statisticien/ne en analyse sensorielle ; [[m-fb8e318c]] statisticien/ne industriel/le ; [[m-9fa0cd47]] économètre statisticien/ne
- [[c-d2984fdd]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-ef143d34]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-2cf20ffa]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
Accès par étapes (dans l'ordre) :
[[e-1a6a6414]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 5 ---
[metiers] Métier : ingénieur/e calcul.
[[f-59abe109]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 14 formations minimales, dont 1 dans ma base ; liste limitée :
- [[m-b12bbaf9]] master « Calcul haute performance, simulation » (4 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Calcul haute performance, simulation » (l'arrêté cite 9 licences compatibles, dont 4 dans ma base ; liste limitée) : [[c-8accf46a]] « Informatique » ; [[c-8b5038d3]] « Informatique, mathématiques » ; [[c-1bee3108]] « Mathématiques, physique, chimie, informatique » ; [[c-8d66b521]] « Physique »
[[f-223bd7a1]] voie d'accès (texte de la fiche Onisep) : « Pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master). Niveau bac + 5 Diplôme d'ingénieur avec une spécialisation en calcul et modélisation, calcul scientifique... Master mentions calcul haute performance, simulation ; génie mécanique ; informatique ; mathématiques appliquées, statistique ; mathématiques et applications ; transport, mobilités, réseaux... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 6fa970a310

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation qui te faut est le **diplôme d'État d'infirmier** : 3 ans, en IFSI (Institut de Formation en Soins Infirmiers), en lien avec l'université.

**Comment on y entre :**
- La formation est accessible après le baccalauréat (ou une équivalence/dispense), et il faut avoir au moins 17 ans au 31 décembre de l'année d'entrée en formation [[legi-arrete-de-infirmier-2026-consolide-02]].
- On candidatie via Parcoursup : c'est une formation sélective, où une commission d'admission examine et classe les candidatures selon des critères définis et affichés [[legi-arrete-de-infirmier-2026-consolide-05]]. Certaines formations organisent en plus des épreuves écrites et/ou orales de sélection, dont les modalités sont indiquées dans la fiche formation [[psup-examen-candidatures-04]].
- Il existe aussi des voies d'accès spécifiques : par exemple, un aide-soignant diplômé avec au moins 3 ans d'expérience à temps plein peut entrer directement en 2e année, après un parcours de formation spécifique [[legi-arrete-de-infirmier-2026-consolide-13]].

Pour te proposer des IFSI concrets (et leurs chiffres d'admission), il me manque deux choses :

1. Dans quelle ville ou région veux-tu étudier ?
2. Tu es en quelle classe et dans quelle voie (générale, technologique, professionnelle) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « infirmier » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture).
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment entrer en formation infirmière (IFSI) via Parcoursup : conditions, sélection, procédure ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[psup-examen-candidatures-04]] Parcoursup, « Comment les formations examinent les candidatures ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Comment se déroule l’analyse des candidatures ?
Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe les candidatures à partir des critères préalablement définis et affichés aux candidats. Certaines formations organisent, en plus de l'examen du dossier ou en remplacement, des épreuves écrites et/ou orales de sélection, dont les modalités ont été indiqués aux candidats via la fiche formation. Des candidatures peuvent être refusées et ne sont pas classées, l’information étant portée à la connaissance des candidats concernés via Parcoursup lors de l’ouverture de la phase d’admission. Les candidatures classées sont validées par le chef d’établissement et transmises à Parcoursup. Après que les priorités légales aient été prises en compte (taux de lycéens boursiers, priorités prévues en BTS et BUT, respectivement pour les bacheliers professionnels et technologiques), les places sont ensuite proposées, au moment de la phase d‘admission,  via Parcoursup en suivant l’ordre d’appel des candidats.

[[legi-arrete-de-infirmier-2026-consolide-02]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 4
La formation conduisant au diplôme d'Etat d'infirmier est accessible aux conditions suivantes :
1° Etre titulaire du baccalauréat, ou avoir obtenu l'équivalence ou la dispense de ce grade conformément à l'article L. 612-3 du code de l'éducation ;
2° Etre âgé de dix-sept ans au moins au 31 décembre de l'année d'entrée en formation.
Elle se fait par la voie de :
1° La formation initiale, dont l'apprentissage ;
2° La formation professionnelle continue.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.

[[legi-arrete-de-infirmier-2026-consolide-13]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 20
Les titulaires du diplôme d'Etat d'aide-soignant répondant aux conditions cumulatives suivantes, peuvent intégrer la formation d'infirmier en deuxième année, après avis favorable de la commission d'admission mentionnée à l'article 6 :
1° Disposer d'une expérience professionnelle en cette qualité d'au moins trois ans à temps plein ou l'équivalent à temps partiel, sur la période des cinq dernières années à la date de sélection ;
2° Avoir été sélectionnés par la voie de la formation professionnelle continue ;
3° Avoir validé un parcours spécifique de formation de trois mois.

## Tâche 1119d61f44

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Bien noté : terminale, maths expertes, et l'envie de faire de la recherche en maths. Voici le chemin classique, puis deux questions pour t'aider à concrétiser.

## Le parcours vers la recherche

**Licence Mathématiques (3 ans) → master (2 ans) → doctorat.** Le doctorat est le diplôme de niveau 8, au-dessus du master qui est de niveau 7 [[sp-f199-01]] : c'est le diplôme de la recherche, et c'est pendant la thèse qu'on mène ses premiers travaux de recherche.

Pour passer au master : la plateforme MonMaster est ouverte aux titulaires d'un diplôme de niveau bac+3, et les diplômes conférant le grade de licence (comme la licence) permettent d'y candidater [[mm-info-qui-peut-candidater-01]]. L'admission peut se faire sur dossier, entretien ou concours, et les capacités d'accueil en master sont limitées — d'où l'importance de soigner son dossier et de diversifier ses candidatures [[mm-info-candidater-2-02]].

## Après la licence Maths

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi ces mentions, avec le nombre de masters dans ma base :
- **Mathématiques** : 16 masters
- **Mathématiques et applications** : 95 masters
- **Mathématiques appliquées, statistique** : 25 masters
- et aussi Informatique (220), MIASHS (16), Actuariat (9), Science des données (7)…

## Autres voies possibles

- **CPGE scientifique** (type MPSI/MP) : 2 ans, puis les concours des écoles ; on peut aussi rejoindre l'université en cours de route pour viser le master puis le doctorat.
- **École d'ingénieurs** : on peut ensuite faire une thèse, notamment en maths appliquées.

Avec maths expertes, tu es bien positionné pour toutes ces voies.

Pour aller plus loin, deux questions :
1. Dans quelle ville ou région veux-tu étudier (ou es-tu prêt à partir loin de chez toi) ?
2. Quelle est ta moyenne en maths ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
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
[chercher_connaissance] 2 section(s) trouvée(s) pour « Comment devenir chercheur en mathématiques : doctorat, parcours après le master ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-candidater-2-02]] MonMaster, « La candidature — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de recrutement
Les établissements peuvent subordonner votre admission à l'examen de votre dossier, à un entretien ou au succès à un concours. Les capacités d’accueil en première année de master sont en effet limitées, du fait des capacités d'accueil physiques (locaux), des capacités d’encadrement, mais également des possibilités d’insertion professionnelle et de stage. C'est pourquoi il est important de remplir vos dossiers de candidature avec soin - en fournissant, par exemple, lorsque cela est possible, les pièces et informations facultatives demandées par les établissements - et de diversifier vos candidatures.

À noter : pour la candidature en master, il n'existe pas de priorité géographique. L'examen de la candidature se base sur le mérite académique uniquement : il n'y a pas de priorité donnée aux candidats issus de l'académie dans laquelle se trouve l'établissement où ils candidatent.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.
--- sortie 5 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Qu'est-ce que le doctorat, quel diplôme faut-il pour s'inscrire en doctorat ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[sp-f15984-01]] Service-public.fr, « Quels titres et diplômes sont reconnus comme étant à finalité professionnelle ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Qu'est-ce qu'un titre ou diplôme à finalité professionnelle ?
Les titres et les diplômes reconnus officiellement comme étant à finalité professionnelle sont délivrés au nom de l'État.

Ils prouvent que vous maîtrisez les compétences, aptitudes et connaissances permettant l'exercice d'activités professionnelles qualifiées.

Ils sont créés après avis des instances consultatives (commission des titres d'ingénieurs, par exemple) dans lesquelles siègent les organisations représentatives d'employeurs et de salariés.

Il s'agit notamment des diplômes suivants :

Bac professionnel ou technologique
Certificat d'aptitude professionnelle (CAP)
Brevet professionnel (BP)
Brevet de technicien supérieur (BTS)
Licence professionnelle
Diplôme d'ingénieur.

[[esr-etab-prives-46348-02]] Ministère de l'Enseignement supérieur, « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Délivrance des diplômes
Les établissements d'enseignement supérieur privés ne peuvent pas délivrer de diplômes nationaux tels que la licence, le master ou le doctorat. Cependant, les établissements d'enseignement supérieur libres peuvent délivrer des diplômes en convention avec un établissement d'enseignement supérieur public ou bien, lorsque la convention n'a pas été signée, par les services rectoraux qui organisent le contrôle des connaissances pour l'obtention du diplôme.

Les écoles de commerce et de gestion privées

Elles peuvent être autorisées par le ministère de l'Enseignement supérieur et de la Recherche, après évaluation par la commission d'évaluation des formations de gestion (CEFDG), à délivrer des diplômes visés. Ce visa, qui donne lieu à un arrêté ministériel, est le gage de la qualité de la formation concernée. Certains de ces diplômes visés donnent également lieu à la délivrance du grade de master : www.cefdg.fr

Les écoles d'ingénieurs privées

Elles sont habilitées par le ministère de l'Enseignement supérieur et Recherche et les autres ministères de tutelle à délivrer le titre d'ingénieur diplômé après une décision de la Commission des titres d'ingénieurs (CTI) quant à leur capacité à présenter des programmes et donner un enseignement suffisant pour délivrer des diplômes d'ingénieur suite à l'examen de leur dossier. Cette habilitation donne également lieu à la publication d'un arrêté interministériel annuel. Le diplôme d'ingénieur confère le grade de master : www.cti-commission.fr.

[[mm-info-qui-peut-candidater-01]] MonMaster, « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Qui peut candidater sur Mon Master ?
La plateforme de candidature est ouverte à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3.

Certains diplômes de niveau bac+3 bénéficient d'une reconnaissance nationale : c'est le cas du diplôme national de licence (DNL), et de la licence professionnelle ou du BUT, qui confèrent le grade de licence. Un certain nombre d'établissements proposent également des diplômes qui confèrent le grade de licence (IEP, certaines écoles d'ingénieurs, de journalisme et de commerce).

Les diplômes conférant le grade de licence permettent de candidater en master.

Certains diplômes ne bénéficiant pas de cette reconnaissance par l'État peuvent permettre de candidater en master : cette appréciation est alors à la main de l'établissement, qui peut choisir ou non de retenir la candidature.

## Tâche 61527f8beb

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Bien noté : terminale, maths expertes, et l'envie de faire de la recherche en maths. Voici le chemin classique, puis deux questions pour t'aider à concrétiser.

## Le parcours vers la recherche

**Licence Mathématiques (3 ans) → master (2 ans) → doctorat.** Le doctorat est le diplôme de niveau 8, au-dessus du master qui est de niveau 7 (Service-public.fr) : c'est le diplôme de la recherche, et c'est pendant la thèse qu'on mène ses premiers travaux de recherche.

Pour passer au master : la plateforme MonMaster est ouverte aux titulaires d'un diplôme de niveau bac+3, et les diplômes conférant le grade de licence (comme la licence) permettent d'y candidater (MonMaster). L'admission peut se faire sur dossier, entretien ou concours, et les capacités d'accueil en master sont limitées — d'où l'importance de soigner son dossier et de diversifier ses candidatures (MonMaster).

## Après la licence Maths

La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi ces mentions, avec le nombre de masters dans ma base :
- **Mathématiques** : 16 masters
- **Mathématiques et applications** : 95 masters
- **Mathématiques appliquées, statistique** : 25 masters
- et aussi Informatique (220), MIASHS (16), Actuariat (9), Science des données (7)…

## Autres voies possibles

- **CPGE scientifique** (type MPSI/MP) : 2 ans, puis les concours des écoles ; on peut aussi rejoindre l'université en cours de route pour viser le master puis le doctorat.
- **École d'ingénieurs** : on peut ensuite faire une thèse, notamment en maths appliquées.

Avec maths expertes, tu es bien positionné pour toutes ces voies.

Pour aller plus loin, deux questions :
1. Dans quelle ville ou région veux-tu étudier (ou es-tu prêt à partir loin de chez toi) ?
2. Quelle est ta moyenne en maths ?

Sources :
- Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)
- MonMaster : « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », https://information.monmaster.gouv.fr/qui-peut-candidater-sur-mon-master/ (relevé le 2026-09-27)
- MonMaster : « La candidature — La plateforme nationale des masters », https://information.monmaster.gouv.fr/candidater/ (relevé le 2026-09-27)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui, pour faire de la recherche en maths, le doctorat est le diplôme indispensable. Voici ce que disent les données officielles pour le métier d'enseignant-chercheur (la voie royale de la recherche en maths à l'université) :

- **Niveau d'accès : bac + 8** [[f-567e68ce]], soit environ 8 ans d'études après le bac [[f-235cd36b]].
- **Le chemin, dans l'ordre** : un master, puis un doctorat en mathématiques, puis le métier [[e-3ac7925e]].
- Pour s'inscrire en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours établissant son aptitude à la recherche [[f-9521fc17]].
- Pour devenir maître de conférences, il faut être titulaire d'un doctorat **et** être qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités) ; ensuite on se présente aux concours de recrutement des établissements [[m-35ff1f8c]]. Pour devenir professeur des universités, il faut en plus une HDR (habilitation à diriger des recherches) [[f-235cd36b]].

Concrètement, ça donne : **licence (3 ans) → master (2 ans) → doctorat (environ 3 ans)**, et c'est pendant le doctorat que tu mènes ta première vraie recherche, sous la direction d'un directeur de thèse.

À noter : le doctorat est le diplôme de la recherche, mais il ne garantit pas un poste — après la thèse, il y a la qualification CNU puis les concours. Certains docteurs passent aussi par des post-doctorats ou rejoignent des organismes de recherche ; ma base ne détaille pas ces débouchés précis.

Tu veux que je cherche des licences de maths dans une ville ou une région en particulier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "voie_bac": "generale", "specialites": ["mathematiques", "maths_expertes"], "interets": ["recherche en mathématiques"]}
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
[chercher_connaissance] 2 section(s) trouvée(s) pour « Comment devenir chercheur en mathématiques : doctorat, parcours après le master ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-candidater-2-02]] MonMaster, « La candidature — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de recrutement
Les établissements peuvent subordonner votre admission à l'examen de votre dossier, à un entretien ou au succès à un concours. Les capacités d’accueil en première année de master sont en effet limitées, du fait des capacités d'accueil physiques (locaux), des capacités d’encadrement, mais également des possibilités d’insertion professionnelle et de stage. C'est pourquoi il est important de remplir vos dossiers de candidature avec soin - en fournissant, par exemple, lorsque cela est possible, les pièces et informations facultatives demandées par les établissements - et de diversifier vos candidatures.

À noter : pour la candidature en master, il n'existe pas de priorité géographique. L'examen de la candidature se base sur le mérite académique uniquement : il n'y a pas de priorité donnée aux candidats issus de l'académie dans laquelle se trouve l'établissement où ils candidatent.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.
--- sortie 5 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Qu'est-ce que le doctorat, quel diplôme faut-il pour s'inscrire en doctorat ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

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

[[sp-f15984-01]] Service-public.fr, « Quels titres et diplômes sont reconnus comme étant à finalité professionnelle ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Qu'est-ce qu'un titre ou diplôme à finalité professionnelle ?
Les titres et les diplômes reconnus officiellement comme étant à finalité professionnelle sont délivrés au nom de l'État.

Ils prouvent que vous maîtrisez les compétences, aptitudes et connaissances permettant l'exercice d'activités professionnelles qualifiées.

Ils sont créés après avis des instances consultatives (commission des titres d'ingénieurs, par exemple) dans lesquelles siègent les organisations représentatives d'employeurs et de salariés.

Il s'agit notamment des diplômes suivants :

Bac professionnel ou technologique
Certificat d'aptitude professionnelle (CAP)
Brevet professionnel (BP)
Brevet de technicien supérieur (BTS)
Licence professionnelle
Diplôme d'ingénieur.

[[esr-etab-prives-46348-02]] Ministère de l'Enseignement supérieur, « Les établissements d'enseignement supérieur privés | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Délivrance des diplômes
Les établissements d'enseignement supérieur privés ne peuvent pas délivrer de diplômes nationaux tels que la licence, le master ou le doctorat. Cependant, les établissements d'enseignement supérieur libres peuvent délivrer des diplômes en convention avec un établissement d'enseignement supérieur public ou bien, lorsque la convention n'a pas été signée, par les services rectoraux qui organisent le contrôle des connaissances pour l'obtention du diplôme.

Les écoles de commerce et de gestion privées

Elles peuvent être autorisées par le ministère de l'Enseignement supérieur et de la Recherche, après évaluation par la commission d'évaluation des formations de gestion (CEFDG), à délivrer des diplômes visés. Ce visa, qui donne lieu à un arrêté ministériel, est le gage de la qualité de la formation concernée. Certains de ces diplômes visés donnent également lieu à la délivrance du grade de master : www.cefdg.fr

Les écoles d'ingénieurs privées

Elles sont habilitées par le ministère de l'Enseignement supérieur et Recherche et les autres ministères de tutelle à délivrer le titre d'ingénieur diplômé après une décision de la Commission des titres d'ingénieurs (CTI) quant à leur capacité à présenter des programmes et donner un enseignement suffisant pour délivrer des diplômes d'ingénieur suite à l'examen de leur dossier. Cette habilitation donne également lieu à la publication d'un arrêté interministériel annuel. Le diplôme d'ingénieur confère le grade de master : www.cti-commission.fr.

[[mm-info-qui-peut-candidater-01]] MonMaster, « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Qui peut candidater sur Mon Master ?
La plateforme de candidature est ouverte à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3.

Certains diplômes de niveau bac+3 bénéficient d'une reconnaissance nationale : c'est le cas du diplôme national de licence (DNL), et de la licence professionnelle ou du BUT, qui confèrent le grade de licence. Un certain nombre d'établissements proposent également des diplômes qui confèrent le grade de licence (IEP, certaines écoles d'ingénieurs, de journalisme et de commerce).

Les diplômes conférant le grade de licence permettent de candidater en master.

Certains diplômes ne bénéficiant pas de cette reconnaissance par l'État peuvent permettre de candidater en master : cette appréciation est alors à la main de l'établissement, qui peut choisir ou non de retenir la candidature.
--- sortie 6 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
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
