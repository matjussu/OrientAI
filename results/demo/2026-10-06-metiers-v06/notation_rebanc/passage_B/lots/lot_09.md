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

La prépa MPSI ne débouche pas directement sur un métier : c'est 2 ans de classe préparatoire, puis les concours des écoles, d'ingénieurs notamment. Le métier se joue donc après, selon l'école ou le master que tu intègres.

Une précision honnête d'abord : ma base n'a pas encore relié la MPSI elle-même à une liste de métiers (elle relie surtout le fil maths). En revanche, j'ai vérifié des métiers dont la voie d'accès correspond bien à ce parcours — bac + 5, via un diplôme d'ingénieur ou un master de maths/informatique :

- **Ingénieur/e calcul** : accès à bac + 5 [[f-59abe109]], avec un diplôme d'ingénieur spécialisé en calcul et modélisation, ou un master (calcul haute performance, simulation ; génie mécanique ; informatique ; mathématiques appliquées...) [[f-223bd7a1]].
- **Data scientist (experte en mégadonnées)** : recruté au niveau bac + 5 minimum [[f-a22d1446]], via un master (statistiques, data science, mathématiques et applications...) ou un diplôme d'ingénieur avec double compétence maths-informatique ; une première expérience, par exemple de data analyst, est souvent demandée [[f-a9312cee]].
- **Cryptologue** : accessible à bac + 5 [[f-5f78ce4e]], via un diplôme d'ingénieur avec spécialisation en cryptographie et sécurité des systèmes informatiques, ou un master de maths avec spécialité codage et cryptologie [[f-0f8825d8]].

D'autres métiers de ma base sont proches de ce profil, mais je n'ai pas pu ouvrir leur fiche à temps (j'ai atteint ma limite de recherches sur ce message) : actuaire, développeur/euse informatique, ingénieur/e machine learning, ingénieur/e traitement de l'image, ingénieur/e financier/ère, statisticien/ne industriel/le.

Dernière chose à garder en tête : ces fiches décrivent comment accéder au métier, pas ce que deviennent les diplômés d'une prépa.

Quel domaine t'attire le plus (informatique, finance, recherche, physique) ?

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
[metiers] Métier : ingénieur/e calcul.
[[f-59abe109]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 14 formations minimales, dont 1 dans ma base ; liste limitée :
- [[m-b12bbaf9]] master « Calcul haute performance, simulation » (4 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Calcul haute performance, simulation » (l'arrêté cite 9 licences compatibles, dont 4 dans ma base ; liste limitée) : [[c-8accf46a]] « Informatique » ; [[c-8b5038d3]] « Informatique, mathématiques » ; [[c-1bee3108]] « Mathématiques, physique, chimie, informatique » ; [[c-8d66b521]] « Physique »
[[f-223bd7a1]] voie d'accès (texte de la fiche Onisep) : « Pour devenir ingénieur calcul, il faut être titulaire d'un bac + 5 (diplôme d'ingénieur, master). Niveau bac + 5 Diplôme d'ingénieur avec une spécialisation en calcul et modélisation, calcul scientifique... Master mentions calcul haute performance, simulation ; génie mécanique ; informatique ; mathématiques appliquées, statistique ; mathématiques et applications ; transport, mobilités, réseaux... »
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
- master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » (l'arrêté cite 17 licences compatibles, dont 8 dans ma base ; liste limitée) : [[c-bdf90c2d]] « Economie » ; [[c-e60e9337]] « Economie et gestion » ; [[c-e671c9d7]] « Economie, mathématiques » ; [[c-c5a06679]] « Informatique » ; [[c-3c064ad7]] « Informatique, mathématiques » ; [[c-ef143d34]] « Mathématiques » ; [[c-ac5222a1]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-0316f974]] « Mathématiques, physique, chimie, informatique »
- master « Science des données » (l'arrêté cite 18 licences compatibles, dont 8 dans ma base ; liste limitée) : [[c-70cad8d2]] « Economie, mathématiques » ; [[c-24c7d79c]] « Informatique » ; [[c-16ef25a7]] « Informatique, mathématiques » ; [[c-2cf20ffa]] « Mathématiques » ; [[c-9a2f7a8d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-37e36978]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-114d8516]] « Mathématiques, physique, chimie, informatique » ; [[c-102fabf9]] « Mathématiques, sciences de la vie »
[[f-a9312cee]] voie d'accès (texte de la fiche Onisep) : « Les data scientist (experts en mégadonnées) sont recrutés au niveau bac + 5 au minimum. Une première expérience, par exemple de data analyst (analyste de données), est souvent demandée. La connaissance d'un secteur d'application (industrie, médical, assurance, finance, etc.) est un plus qui peut s'acquérir au cours d'un stage long. Niveau bac + 5 Master : datamining, statistiques, informatique, MIAGE, big data et fouille de données, data science, big data, données et systèmes connectés, machine learning et data mining, mathématiques et applications, mathématiques appliquées statistiques, sciences des données, mathématiques et informatiques appliquées... Master of science spécialisé data, statistiques et marketing, informatique statistique, etc. Diplôme d'ingénieur avec double compétence en mathématiques et informatique ou spécialisation big data. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 6 ---
[metiers] Métier : cryptologue.
[[f-5f78ce4e]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 1 dans ma base ; liste limitée :
- [[m-0e5c6a41]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
[[f-0f8825d8]] voie d'accès (texte de la fiche Onisep) : « Le métier de cryptologue requiert un solide bagage scientifique. Il est accessible à bac + 5 après des études orientées mathématiques et informatique. Niveau bac + 5 Diplôme d'ingénieur avec spécialisation en cryptographie et sécurité des systèmes informatiques Master en informatique avec une spécialité en en cryptologie, ou réseaux et protocoles, sécurité informatique ; mention mathématiques, ou mathématiques et applications avec une spécialité codage et et cryptologie... »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche f43a87b466

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir infirmière, quelle formation ?

### RÉPONSE à vérifier

Pour devenir infirmière, la formation qui te faut, c'est le **diplôme d'État d'infirmier**, préparé en **IFSI** (institut de formation en soins infirmiers), en 3 ans après le bac. C'est une formation sélective : tu candidates via Parcoursup, et une commission d'admission examine les candidatures selon des critères définis et affichés, en respectant les critères généraux d'examen des vœux de Parcoursup [[legi-arrete-de-infirmier-2026-consolide-05]]. Comme pour toutes les formations sélectives, la commission classe les candidatures et les places sont ensuite proposées via Parcoursup en suivant l'ordre d'appel [[psup-examen-candidatures-04]].

À la clé : le diplôme d'État d'infirmier est délivré par les universités accréditées, il est enregistré au niveau 6 du cadre national des certifications professionnelles et **confère le grade de licence** [[legi-arrete-de-infirmier-2026-consolide-01]].

Deux points utiles à connaître :
- **Tous les bacs peuvent candidater** : général, technologique (notamment ST2S) ou professionnel. Il n'y a pas de spécialité exigée au lycée.
- **Des passerelles existent** si tu changes de route en cours d'études : par exemple, des étudiants de première année PASS ou LAS peuvent rejoindre la formation en cours de parcours, avec avis de la commission d'admission [[legi-arrete-de-infirmier-2026-consolide-12]].

Pour t'aider à choisir tes IFSI (il y en a partout en France, et la sélectivité varie beaucoup selon les villes), dis-moi :
1. **Dans quelle zone veux-tu étudier** (ta ville, ou une région qui t'attire) ?
2. **Tu es en quelle classe et quelle voie de bac** (général, ST2S, pro...) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « infirmier » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture).
--- sortie 2 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment devenir infirmier : admission en IFSI, formation, diplôme d'État ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-de-infirmier-2026-consolide-11]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
I. - Les étudiants inscrits dans l'une des formations conduisant à l'exercice de l'une des professions d'auxiliaire médical mentionnées au livre III de la quatrième partie du code de la santé publique enregistrées au moins au niveau 6 de qualification du cadre national des certifications professionnelles, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la première ou la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
II. - Les étudiants inscrits en première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder au deuxième semestre de la première année de formation conduisant au diplôme d'Etat d'infirmier.

[[legi-arrete-de-infirmier-2026-consolide-05]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 9
Pour l'admission dans la formation conduisant au diplôme d'Etat d'infirmier par la voie de la formation initiale, la commission d'admission mentionnée à l'article 6 assure les missions de la commission d'examen des vœux mentionnée à l'article D. 612-1-13 du code de l'éducation.
La commission d'admission définit les modalités et les critères d'examen des candidatures dans le respect des critères généraux d'examen des vœux mentionnés à l'article D. 612-1-5 du code de l'éducation. Elle procède à l'examen des vœux et organise la publication, sous la forme d'un rapport, des critères en fonction desquels les candidatures ont été examinées l'année précédente.

[[legi-arrete-de-infirmier-2026-consolide-01]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 2
Le diplôme d'Etat d'infirmier s'acquiert par la validation des cinq domaines de compétences définis dans le référentiel de formation figurant en annexe III.
Conformément aux articles D. 636-85 à D. 636-87 du code de l'éducation et D. 4311-16 à D. 4311-21 du code de la santé publique, le diplôme d'Etat d'infirmier est délivré par les universités accréditées à cet effet par arrêté du ministre chargé de l'enseignement supérieur.
Le diplôme d'Etat d'infirmier est enregistré au niveau 6 du cadre national des certifications professionnelles et confère le grade de licence.

[[legi-arrete-de-infirmier-2026-consolide-12]] Légifrance, « Arrêté du 20 février 2026 relatif au diplôme d'Etat d'infirmier - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article 19
III. - Les étudiants ayant validé la première année de l'un des parcours de formation mentionnés au 1° ou 2° du I de l'article R. 631-1 du code de l'éducation mais qui ne poursuivent pas en deuxième année d'une formation de médecine, maïeutique, pharmacie ou odontologie peuvent accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier avec un parcours spécifique fixé par le directeur de l'institut de formation, après avis de la commission d'admission mentionnée à l'article 6, et validé par le président d'université.
IV. - Les étudiants ayant validé la deuxième ou troisième année du premier cycle des filières de médecine, maïeutique, odontologie ou pharmacie, peuvent, après avis de la commission d'admission mentionnée à l'article 6, accéder à la deuxième année de formation conduisant au diplôme d'Etat d'infirmier.
V. - Les dispenses d'une ou plusieurs unités d'enseignements et d'examens et de stage de première année pour les candidats mentionnés aux I à IV entrant en deuxième année sont prises par le directeur de l'institut, après avis de la commission d'admission mentionnée à l'article 6, au regard de leur formation antérieure validée, des certifications, titres et diplômes obtenus.
--- sortie 3 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Admission en IFSI via Parcoursup : candidature, sélection, qui peut candidater ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[psup-examen-candidatures-04]] Parcoursup, « Comment les formations examinent les candidatures ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Comment se déroule l’analyse des candidatures ?
Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe les candidatures à partir des critères préalablement définis et affichés aux candidats. Certaines formations organisent, en plus de l'examen du dossier ou en remplacement, des épreuves écrites et/ou orales de sélection, dont les modalités ont été indiqués aux candidats via la fiche formation. Des candidatures peuvent être refusées et ne sont pas classées, l’information étant portée à la connaissance des candidats concernés via Parcoursup lors de l’ouverture de la phase d’admission. Les candidatures classées sont validées par le chef d’établissement et transmises à Parcoursup. Après que les priorités légales aient été prises en compte (taux de lycéens boursiers, priorités prévues en BTS et BUT, respectivement pour les bacheliers professionnels et technologiques), les places sont ensuite proposées, au moment de la phase d‘admission,  via Parcoursup en suivant l’ordre d’appel des candidats.

[[psup-examen-candidatures-03]] Parcoursup, « Comment les formations examinent les candidatures ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Comment se déroule l’analyse des candidatures ?
Pour les formations universitaires, dites non sélectives (licences non sélectives, LPE et PASS) : les candidats peuvent accéder aux formations de leur choix à l’université, dans la limite des places disponibles. Toutes les candidatures sont prises en compte. Si le nombre de candidatures confirmées est supérieur au nombre de places disponibles, les candidatures sont analysées par la commission d’examen des vœux (les enseignants de la formation) à partir des critères préalablement définis et affichés aux candidats. Cette analyse donne lieu à un classement que le chef d’établissement valide et qui est transmis à Parcoursup. Après que les priorités légales aient été prises en compte (taux de lycéens boursiers, taux de priorité aux candidats du secteur), les places sont ensuite proposées, au moment de la phase d'admission, via Parcoursup en suivant l’ordre d’appel des candidats.

[[psup-qui-est-concerne-01]] Parcoursup, « Qui est concerné par Parcoursup ? | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
Les lycéens et les étudiants en réorientation
Les lycéens préparant leur baccalauréat ou les étudiants, déjà titulaires du baccalauréat qui souhaitent s’inscrire en première année de l’enseignement supérieur en France doivent constituer un dossier et candidater via Parcoursup.

Ne sont pas concernés :

les étudiants qui redoublent leur première année : ils doivent directement se réinscrire dans leur établissement ;
les candidats internationaux hors Union Européenne, soumis à une demande d’admission préalable (DAP) pour l’accès aux formations universitaires, ou qui ne sont ni lycéens ni étudiants ;
les candidats qui ne souhaitent candidater qu’à des formations d’enseignement supérieur situées à l’étranger: ils doivent s’adresser directement aux formations qui les intéressent ;
les étudiants qui souhaitent reprendre la formation dans laquelle ils étaient inscrits au terme de leur période de césure: ils ont un droit de réintégration ou de réinscription à l’issue de leur césure.

[[psup-phase-admission-02]] Parcoursup, « Nos conseils pour la phase d'admission | Parcoursup », relevé le 2026-09-27, permanent, en vigueur
La phase d'admission : comment ça se passe ?
Vous devez obligatoirement répondre à chaque proposition d’admission reçue avant la date limite indiquée dans votre dossier.
Vous pouvez recevoir une ou plusieurs propositions d’admission, en même temps ou à des dates différentes. Mais n’oubliez pas, vous ne pouvez en accepter qu’une seule à la fois.
Lorsque vous acceptez une proposition, la plateforme vous demande à chaque fois si vous souhaitez conserver ou non des vœux en attente et le cas échéant de préciser lesquels.
Parcoursup, c’est aussi la solidarité entre les candidats : à chaque fois qu’un candidat fait un choix entre plusieurs propositions d’admission, il libère des places pour d’autres candidats en liste d’attente. Ainsi un vœu en attente peut se transformer en proposition d’admission.
--- sortie 4 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["devenir infirmière"]}

## Tâche 152f35c773

### Messages précédents

(aucun)

### Message de l'élève

Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.

### RÉPONSE à vérifier

Voici le chemin vers la recherche en maths, avec ce que ma base peut vérifier.

**Le parcours le plus direct : l'université**
Une licence de mathématiques (3 ans à l'université), puis un master (2 ans après la licence). La recherche en tant que telle se fait ensuite en doctorat — mais je n'ai pas de page vérifiée dans ma base sur le doctorat (conditions d'inscription, durée, financement) : pour ça, regarde directement sur le site du ministère de l'Enseignement supérieur ou de l'Onisep.

L'autre grande route est la classe préparatoire (2 ans), puis les concours des écoles.

**Ce que dit ma base métiers**
Ma base ne couvre pas encore le métier de « mathématicien » (chercheur) : je ne peux donc pas te donner ses conditions d'accès officielles. Le métier le plus proche qu'elle connaît est statisticien/ne, avec un niveau d'accès bac + 3 [[f-17bb8d6c]]. La licence « Mathématiques » figure parmi ses formations minimales [[m-4dad1eaa]] (123 formations de cette mention dans ma base), et sa voie d'accès passe aussi par des masters de maths ou de statistiques, ou par des écoles spécialisées comme l'Ensae, l'Ensai ou l'Isup [[f-e16bc023]].

**Après une licence Maths**
La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi celles qui ont des masters dans ma base :
- Mathématiques et applications : 95 masters
- Mathématiques appliquées, statistique : 25 masters
- Mathématiques : 16 masters
- MIASHS (maths et informatique appliquées aux sciences humaines et sociales) : 16 masters
- Informatique : 220 masters
- Actuariat : 9 masters, Science des données : 7 masters

« Compatible » veut dire que tu peux candidater à ces masters, pas que l'admission est garantie.

**Deux questions pour aller plus loin**
1. Tu préfères commencer par une licence à l'université ou par une classe prépa ?
2. Dans quelle ville ou région veux-tu étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
[metiers] Métier : statisticien/ne.
[[f-17bb8d6c]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 12 formations minimales, dont 4 dans ma base ; liste limitée :
- [[m-fe931367]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
- [[m-803d8451]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
- [[m-4dad1eaa]] licence « Mathématiques » (123 formations de cette mention dans ma base)
- [[m-4d519844]] licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » (36 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
[[f-e16bc023]] voie d'accès (texte de la fiche Onisep) : « Les grandes écoles spécialisées sont la voie royale pour devenir statisticien. Mais d'autres formations, courtes ou universitaires, sont également envisageables. Niveau bac + 3 Licence mention économie et gestion, mention mathématiques et informatique appliquées aux sciences humaines et sociales (MIASHS) Licence pro mention métiers du décisionnel et de la statistique BUT science des données Niveau bac + 5 Master mention économétrie, statistiques ; mention mathématiques appliquées, statistiques ; mention mathématiques et applications, mention mathématiques... Diplôme d'une des 3 écoles de statistique : Ensae (École nationale supérieure de l'administration économique), Ensai (École nationale de la statistique et de l'analyse de l'information) ou Isup (Institut de statistique de l'université Pierre et Marie Curie) »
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
[chercher_connaissance] 1 section(s) trouvée(s) pour « Comment devenir chercheur en mathématiques : doctorat après un master, cursus études longues ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.
--- sortie 6 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Doctorat : durée, inscription en thèse, conditions pour faire de la recherche après un master ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-code-educ-titre3-sante-02]] Légifrance, « Titre III : Les formations de santé (Articles R631-1 à D636-87) - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article D633
I.-Le troisième cycle court des études pharmaceutiques est accessible aux étudiants et élèves pharmaciens des armées ayant obtenu la validation du deuxième cycle des études pharmaceutiques.

Sa durée est d'un an, composé de deux semestres.

Les diplômes d'études spécialisées du troisième cycle court des études pharmaceutiques, dont la liste est fixée par arrêté des ministres chargés de l'enseignement supérieur, de la santé et du ministre de la défense, sont délivrés par les universités, accréditées à cet effet par arrêté du ministre chargé de l'enseignement supérieur.

II.-Le diplôme d'Etat de docteur en pharmacie est conféré après validation d'un troisième cycle et soutenance avec succès d'une thèse d'exercice.

[[legi-arrete-etudes-maieutique-2024-01]] Légifrance, « Arrêté du 3 juillet 2024 relatif au régime des études en vue du diplôme d'Etat de docteur en maïeutique - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en maïeutique se composent de trois cycles :

1° Le premier cycle est sanctionné par le diplôme de formation générale en sciences maïeutiques. Il comprend six semestres de formation validés par l'obtention de 180 crédits du système européen d'unités d'enseignements capitalisables et transférables ("système européen de crédits-ECTS") et conférant le grade licence ;

2° Le deuxième cycle est sanctionné par le diplôme de formation approfondie en sciences maïeutiques. Il comprend quatre semestres de formation validés par l'obtention de 120 crédits ECTS conférant le grade master ;

3° Le troisième cycle est sanctionné par le diplôme d'Etat de docteur en maïeutique. Il est délivré après la soutenance avec succès d'une thèse d'exercice. Il comprend deux semestres de formation, validés par l'obtention de 60 crédits ECTS.

[[legi-arrete-etudes-odontologie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en chirurgie dentaire - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en chirurgie dentaire se composent de trois cycles :
1° Le diplôme de formation générale en sciences odontologiques sanctionne le premier cycle ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens, correspondant au niveau licence ;

2° Le diplôme de formation approfondie en sciences odontologiques, défini au présent arrêté, sanctionne le deuxième cycle ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens correspondant au niveau master ;
3° Le troisième cycle comporte :
― soit un cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences odontologiques, défini au présent arrêté ;
― soit un cycle long, en application des dispositions de l'article L. 634-1 du code de l'éducation, de six à huit semestres de formation pour les étudiants reçus au concours de l'internat en odontologie ;
― la soutenance de la thèse.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.

## Tâche 036b7a7737

### Messages précédents

Élève : Je suis en terminale avec maths expertes, je voudrais faire de la recherche en maths.
Assistant : Voici le chemin vers la recherche en maths, avec ce que ma base peut vérifier.

**Le parcours le plus direct : l'université**
Une licence de mathématiques (3 ans à l'université), puis un master (2 ans après la licence). La recherche en tant que telle se fait ensuite en doctorat — mais je n'ai pas de page vérifiée dans ma base sur le doctorat (conditions d'inscription, durée, financement) : pour ça, regarde directement sur le site du ministère de l'Enseignement supérieur ou de l'Onisep.

L'autre grande route est la classe préparatoire (2 ans), puis les concours des écoles.

**Ce que dit ma base métiers**
Ma base ne couvre pas encore le métier de « mathématicien » (chercheur) : je ne peux donc pas te donner ses conditions d'accès officielles. Le métier le plus proche qu'elle connaît est statisticien/ne, avec un niveau d'accès bac + 3. La licence « Mathématiques » figure parmi ses formations minimales (123 formations de cette mention dans ma base), et sa voie d'accès passe aussi par des masters de maths ou de statistiques, ou par des écoles spécialisées comme l'Ensae, l'Ensai ou l'Isup.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Après une licence Maths**
La licence Mathématiques fait partie des licences que le ministère juge compatibles avec 25 mentions de master (liste officielle 2026). Ce n'est pas un relevé de ce que font les diplômés. Parmi celles qui ont des masters dans ma base :
- Mathématiques et applications : 95 masters
- Mathématiques appliquées, statistique : 25 masters
- Mathématiques : 16 masters
- MIASHS (maths et informatique appliquées aux sciences humaines et sociales) : 16 masters
- Informatique : 220 masters
- Actuariat : 9 masters, Science des données : 7 masters

« Compatible » veut dire que tu peux candidater à ces masters, pas que l'admission est garantie.

**Deux questions pour aller plus loin**
1. Tu préfères commencer par une licence à l'université ou par une classe prépa ?
2. Dans quelle ville ou région veux-tu étudier ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

### Message de l'élève

Il faut un doctorat ?

### RÉPONSE à vérifier

Oui. Pour le métier d'enseignant/e-chercheur/euse (maître de conférences ou professeur des universités), le doctorat est obligatoire : le niveau d'accès est bac + 8 [[f-567e68ce]].

**Le chemin, dans l'ordre** [[e-3ac7925e]] :
1. un master (8 mentions de master de ma base y sont reliées) ;
2. puis le Doctorat en mathématiques ;
3. puis le métier.

**Le doctorat** : pour être inscrit en doctorat, il faut être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant l'aptitude à la recherche [[f-9521fc17]].

**Après le doctorat** : pour accéder aux postes de maîtres de conférences, il faut être titulaire d'un doctorat et être qualifié aux fonctions de maître de conférences par une section du CNU (Conseil national des universités) ; une fois la qualification obtenue, on se présente aux concours de recrutement organisés par les établissements d'enseignement supérieur [[m-35ff1f8c]]. Pour les postes de professeurs des universités, il faut en plus une HDR (habilitation à diriger des recherches) et l'inscription sur la liste de qualification du CNU [[f-235cd36b]].

Donc concrètement pour toi : licence de maths (3 ans) → master (2 ans) → doctorat (3 ans environ, pour arriver au niveau bac + 8) → qualification et concours.

Ma base ne connaît pas le métier de « chercheur » hors université (par exemple au CNRS) : je ne peux pas te confirmer ses conditions d'accès. Mais pour la recherche à l'université, le chemin ci-dessus est vérifié.

Tu veux que je te cherche des licences de maths ou des masters, selon ta ville ou ta région ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "lyceen", "niveau_actuel": "terminale", "specialites": ["maths_expertes"], "interets": ["recherche en mathématiques"]}
--- sortie 2 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 3 ---
[metiers] Métier : statisticien/ne.
[[f-17bb8d6c]] niveau d'accès (fiche Onisep) : bac + 3.
Formation minimale (Onisep) : la fiche Onisep cite 12 formations minimales, dont 4 dans ma base ; liste limitée :
- [[m-fe931367]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
- [[m-803d8451]] master « Mathématiques et applications » (95 formations de cette mention dans ma base)
- [[m-4dad1eaa]] licence « Mathématiques » (123 formations de cette mention dans ma base)
- [[m-4d519844]] licence « Mathématiques et informatique appliquées aux sciences humaines et sociales » (36 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
- master « Mathématiques et applications » (l'arrêté cite 15 licences compatibles, dont 11 dans ma base ; liste limitée) : [[c-68b7aefc]] « Economie » ; [[c-d0e3e131]] « Economie et gestion » ; [[c-ffc589aa]] « Economie, mathématiques » ; [[c-7eb167c5]] « Informatique » ; [[c-32ffb5e5]] « Informatique, mathématiques » ; [[c-d2984fdd]] « Mathématiques » ; [[c-647d90bb]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-6ba96e0e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-6ce14325]] « Mathématiques, physique, chimie, informatique » ; [[c-e2f9031c]] « Mathématiques, sciences de la vie » ; [[c-35c2cd69]] « Physique »
[[f-e16bc023]] voie d'accès (texte de la fiche Onisep) : « Les grandes écoles spécialisées sont la voie royale pour devenir statisticien. Mais d'autres formations, courtes ou universitaires, sont également envisageables. Niveau bac + 3 Licence mention économie et gestion, mention mathématiques et informatique appliquées aux sciences humaines et sociales (MIASHS) Licence pro mention métiers du décisionnel et de la statistique BUT science des données Niveau bac + 5 Master mention économétrie, statistiques ; mention mathématiques appliquées, statistiques ; mention mathématiques et applications, mention mathématiques... Diplôme d'une des 3 écoles de statistique : Ensae (École nationale supérieure de l'administration économique), Ensai (École nationale de la statistique et de l'analyse de l'information) ou Isup (Institut de statistique de l'université Pierre et Marie Curie) »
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
[chercher_connaissance] 1 section(s) trouvée(s) pour « Comment devenir chercheur en mathématiques : doctorat après un master, cursus études longues ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.
--- sortie 6 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Doctorat : durée, inscription en thèse, conditions pour faire de la recherche après un master ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[legi-code-educ-titre3-sante-02]] Légifrance, « Titre III : Les formations de santé (Articles R631-1 à D636-87) - Légifrance », relevé le 2026-09-27, année 2026-2027, en vigueur
Article D633
I.-Le troisième cycle court des études pharmaceutiques est accessible aux étudiants et élèves pharmaciens des armées ayant obtenu la validation du deuxième cycle des études pharmaceutiques.

Sa durée est d'un an, composé de deux semestres.

Les diplômes d'études spécialisées du troisième cycle court des études pharmaceutiques, dont la liste est fixée par arrêté des ministres chargés de l'enseignement supérieur, de la santé et du ministre de la défense, sont délivrés par les universités, accréditées à cet effet par arrêté du ministre chargé de l'enseignement supérieur.

II.-Le diplôme d'Etat de docteur en pharmacie est conféré après validation d'un troisième cycle et soutenance avec succès d'une thèse d'exercice.

[[legi-arrete-etudes-maieutique-2024-01]] Légifrance, « Arrêté du 3 juillet 2024 relatif au régime des études en vue du diplôme d'Etat de docteur en maïeutique - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en maïeutique se composent de trois cycles :

1° Le premier cycle est sanctionné par le diplôme de formation générale en sciences maïeutiques. Il comprend six semestres de formation validés par l'obtention de 180 crédits du système européen d'unités d'enseignements capitalisables et transférables ("système européen de crédits-ECTS") et conférant le grade licence ;

2° Le deuxième cycle est sanctionné par le diplôme de formation approfondie en sciences maïeutiques. Il comprend quatre semestres de formation validés par l'obtention de 120 crédits ECTS conférant le grade master ;

3° Le troisième cycle est sanctionné par le diplôme d'Etat de docteur en maïeutique. Il est délivré après la soutenance avec succès d'une thèse d'exercice. Il comprend deux semestres de formation, validés par l'obtention de 60 crédits ECTS.

[[legi-arrete-etudes-odontologie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en chirurgie dentaire - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en chirurgie dentaire se composent de trois cycles :
1° Le diplôme de formation générale en sciences odontologiques sanctionne le premier cycle ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens, correspondant au niveau licence ;

2° Le diplôme de formation approfondie en sciences odontologiques, défini au présent arrêté, sanctionne le deuxième cycle ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens correspondant au niveau master ;
3° Le troisième cycle comporte :
― soit un cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences odontologiques, défini au présent arrêté ;
― soit un cycle long, en application des dispositions de l'article L. 634-1 du code de l'éducation, de six à huit semestres de formation pour les étudiants reçus au concours de l'internat en odontologie ;
― la soutenance de la thèse.

[[legi-arrete-etudes-pharmacie-2013-01]] Légifrance, « Arrêté du 8 avril 2013 relatif au régime des études en vue du diplôme d'Etat de docteur en pharmacie - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article 1
Les études en vue du diplôme d'Etat de docteur en pharmacie se composent de trois cycles :

1. Le diplôme de formation générale en sciences pharmaceutiques sanctionne le premier cycle et confère le grade de licence ; il comprend six semestres de formation validés par l'obtention de 180 crédits européens.

2. Le diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté, sanctionne le deuxième cycle et confère le grade de master ; il comprend quatre semestres de formation validés par l'obtention de 120 crédits européens.

3. Le diplôme d'Etat de docteur en pharmacie est délivré après la soutenance avec succès d'une thèse à l'issue :

― soit d'un troisième cycle court de deux semestres de formation au-delà du diplôme de formation approfondie en sciences pharmaceutiques, défini au présent arrêté ;

― soit d'un troisième cycle long pour les étudiants reçus au concours de l'internat en pharmacie, en application des dispositions de l'article L. 633-2 du code de l'éducation ;

― soit de la phase d'approfondissement pour les étudiants de troisième cycle spécialisé des études pharmaceutiques et les assistants des hôpitaux des armées inscrits au diplôme d'études spécialisées de pharmacie hospitalière.
--- sortie 7 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Faut-il un doctorat pour faire de la recherche en mathématiques ? » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.
--- sortie 8 ---
[metiers] « mathématicien » : je n'ai pas encore relié ce métier aux formations de ma base (seul le fil des maths l'est, après relecture). Métiers proches que je connais : ['statisticien/ne'].
--- sortie 9 ---
[metiers] Métier : enseignant/e-chercheur/euse.
[[f-567e68ce]] niveau d'accès (fiche Onisep) : bac + 8.
Accès par étapes (dans l'ordre) :
[[e-3ac7925e]] un master (8 mentions de master de ma base y sont reliées) ; puis Doctorat en mathématiques ; puis [[m-35ff1f8c]] le métier.
Doctorat en mathématiques :
  [[f-9521fc17]] « Pour être inscrit en doctorat, le candidat doit être titulaire d'un diplôme national de master ou d'un autre diplôme conférant le grade de master, à l'issue d'un parcours de formation ou d'une expérience professionnelle établissant son aptitude à la recherche. »
[[m-35ff1f8c]] accès au métier : « Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). »
[[f-235cd36b]] voie d'accès (texte de la fiche Onisep) : « Les enseignants-chercheurs ou enseignantes-chercheuses, maître de conférence et professeur d'université, sont recrutés sur concours après obtention d'un doctorat. Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des universités). Une fois la qualification obtenue, ils peuvent se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. Les maîtres de conférences titulaires sont dispensés de la qualification pour candidater au corps des professeurs des universités. Pour accéder aux postes de professeurs des universités, les candidats doivent être titulaires d'une HDR (habilitation à diriger des recherches), obtenir leur inscription sur la liste de qualification délivrée par le CNU (Conseil national des universités) aux fonctions de professeur des universités et se présenter aux concours de recrutement organisés par les établissements d'enseignement supérieur. À noter : dans les disciplines juridiques, politiques, économiques et de gestion, les professeurs sont recrutés par le concours de l'agrégation. Niveau bac + 8 8 ans pour obtenir un doctorat avant d'être recruté sur concours organisés par les établissements d'enseignement supérieur. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
