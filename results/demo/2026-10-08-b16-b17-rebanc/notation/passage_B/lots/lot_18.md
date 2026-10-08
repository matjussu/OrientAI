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

## Tâche 3f2f130601

### Messages précédents

Élève : Quels métiers après un BTS CIEL option informatique et réseaux ?
Assistant : Le BTS CIEL (Cybersécurité, Informatique et réseaux, ELectronique) option A « Informatique et réseaux » est indiqué par l'Onisep comme formation minimale pour accéder à ces métiers :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2
- **Hotliner/euse** (téléassistant/e en informatique) — niveau d'accès bac + 2
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

Deux précisions importantes pour bien lire cette liste :

- « Formation minimale » veut dire que ce BTS est le diplôme le plus bas qui permet d'exercer ces métiers. Il est nécessaire, mais pas toujours suffisant : certaines fiches métiers demandent en plus une expérience ou une spécialisation. Et pour chaque métier, ce BTS n'est qu'une voie parmi d'autres : la fiche de l'administrateur de réseaux en cite par exemple 29 formations minimales, celle du technicien de maintenance en informatique 18.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu veux, je peux aussi te chercher les établissements qui proposent ce BTS près de chez toi, ou te parler des poursuites d'études possibles après ce diplôme. Tu es en quelle classe, et dans quelle ville ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

### Message de l'élève

Et avec l'option électronique et réseaux ?

### RÉPONSE à vérifier

Avec l'option B « Électronique et réseaux », le BTS CIEL est indiqué par l'Onisep comme formation minimale pour accéder à ces métiers :

- **Domoticien/ne** — niveau d'accès bac + 2 [[m-c30666e0]]
- **Technicien/ne d'essais** — niveau d'accès bac + 2 [[m-680d8246]]
- **Technicien/ne intégrateur/trice électronique** — niveau d'accès bac + 2 [[m-f33cd37b]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-acf8c090]]

Mêmes précisions que pour l'option A : « formation minimale » veut dire que ce BTS est le diplôme le plus bas qui permet d'exercer ces métiers, nécessaire mais pas toujours suffisant (certaines fiches demandent en plus une expérience ou une spécialisation). Et pour chaque métier, ce BTS n'est qu'une voie parmi d'autres : la fiche du domoticien en cite par exemple 12 formations minimales, celle du technicien d'essais 18. Je n'ai pas non plus de chiffre officiel de salaire pour ces métiers.

Tu vois la différence entre les deux options : l'option A ouvre plutôt vers l'administration de réseaux, la maintenance informatique et l'assistance, tandis que l'option B penche vers l'électronique, la domotique et les essais. Le technicien télécoms et réseaux est accessible par les deux.

Veux-tu que je cherche les établissements qui proposent ces deux options près de chez toi ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métiers de BTS cybersécurité, informatique et réseaux, électronique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option A informatique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-776cd1d1]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-ae7b20ae]] hotliner/euse (téléassistant/e en informatique) (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-29e672d8]] informaticien/ne industriel/le (niveau d'accès au métier : bac + 2 ; sa fiche en cite 23)
- [[m-c595e5cb]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
- [[m-649f66f6]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-c30666e0]] domoticien/ne (niveau d'accès au métier : bac + 2 ; sa fiche en cite 12)
- [[m-680d8246]] technicien/ne d'essais (niveau d'accès au métier : bac + 2 ; sa fiche en cite 18)
- [[m-f33cd37b]] technicien/ne intégrateur/trice électronique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 13)
- [[m-acf8c090]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 2 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10139] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Institut Catholique Supérieur Saint André | Niort (score 1.0)
- [psup:10191] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10192] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Edouard Branly | Amiens (score 1.0)
- [psup:10239] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée La Providence | Amiens (score 1.0)
- [psup:10260] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10263] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Louis Rascol | Albi (score 1.0)
- [psup:10317] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Antoine Bourdelle | Montauban (score 1.0)
- [psup:10334] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée de Lorgues - Thomas Edison | Lorgues (score 1.0)
458 candidats ont le même score que le 10e, dont 448 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 3 ---
[metiers] Métiers de [psup:10192] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-c30666e0]] domoticien/ne (niveau d'accès au métier : bac + 2 ; sa fiche en cite 12)
- [[m-680d8246]] technicien/ne d'essais (niveau d'accès au métier : bac + 2 ; sa fiche en cite 18)
- [[m-f33cd37b]] technicien/ne intégrateur/trice électronique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 13)
- [[m-acf8c090]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche 8206f89f90

### Messages précédents

(aucun)

### Message de l'élève

Avec un BUT Science des données parcours visualisation, est-ce que je peux devenir data analyst ?

### RÉPONSE à vérifier

Oui, c'est une voie reconnue vers ce métier, avec une nuance à connaître.

**Ce que disent les données officielles**

- Le métier de data analyst (analyste de données) a un niveau d'accès de bac + 3 selon la fiche Onisep [[f-d4ff2533]] — c'est le niveau d'études pour exercer, pas pour entrer en formation. Le BUT, en 3 ans, correspond à ce niveau.
- Le « BUT science des données parcours visualisation, conception d'outils décisionnels » est cité par le programme national du diplôme comme un parcours relié au métier de data analyst [[m-f084ec49]].
- En revanche, dans la liste des formations minimales de la fiche Onisep (qui en cite 6, dont 2 dans ma base), ce sont le master « Science des données » [[m-35d6cb60]] et le « BUT science des données parcours exploration et modélisation statistique » [[m-9678ddcb]] qui figurent — pas le parcours visualisation.

**En pratique**

Le parcours visualisation est donc bien un chemin vers le data analyst : il est cité comme tel par le programme national du diplôme, et le niveau bac + 3 du BUT correspond au niveau d'accès du métier. Je ne peux pas te dire que ce diplôme suffit à lui seul pour exercer ni ce que deviennent ses diplômés : mes données décrivent les conditions d'accès au métier, pas le devenir des diplômés. Si tu vises ce métier, garde aussi en tête qu'un master « Science des données » est l'autre formation minimale citée par l'Onisep — le BUT peut être suivi d'une poursuite d'études.

**Si tu veux aller plus loin**

J'ai 15 BUT Science des données dans ma base, partout en France. Dis-moi dans quelle zone tu cherches (une ville, un département, une région), et je te montre ceux près de chez toi avec leurs chiffres d'admission.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : data analyst (analyste de données).
[[f-d4ff2533]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 6 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-35d6cb60]] master « Science des données » (7 formations de cette mention dans ma base)
- [[m-9678ddcb]] « BUT science des données parcours exploration et modélisation statistique » (14 formations de ce diplôme dans ma base)
Cités par le programme national du diplôme (ajout relu, pas une formation minimale Onisep) :
- [[m-f084ec49]] « BUT science des données parcours visualisation, conception d'outils décisionnels »
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Science des données » (l'arrêté cite 18 licences compatibles, dont 10 dans ma base ; liste limitée) : [[c-2f881d1f]] « Droit, informatique » ; [[c-70cad8d2]] « Economie, mathématiques » ; [[c-24c7d79c]] « Informatique » ; [[c-16ef25a7]] « Informatique, mathématiques » ; [[c-c2c09c40]] « Informatique, sciences de la vie » ; [[c-2cf20ffa]] « Mathématiques » ; [[c-9a2f7a8d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-37e36978]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-114d8516]] « Mathématiques, physique, chimie, informatique » ; [[c-102fabf9]] « Mathématiques, sciences de la vie »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["but"], "filieres": ["Science des données"]}
15 formation(s) trouvée(s)
- [psup:10137] BUT - Science des données | I.U.T. Poitiers (site Niort) | Niort : Places : 52 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 70 % (session 2025, S2)
- [psup:10468] BUT - Science des données | I.U.T. d'Avignon | Avignon : Places : 28 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 47 % (session 2025, S2)
- [psup:2327] BUT - Science des données | I.U.T de Nice - Antenne de Valbonne | Valbonne : Places : 25 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 43 % (session 2025, S2)
- [psup:2469] BUT - Science des données | I.U.T de Perpignan (Site de Carcassonne) | Carcassonne : Places : 42 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 76 % (session 2025, S2)
- [psup:24715] BUT - Science des données | I.U.T Clermont Auvergne - site d'Aurillac | Aurillac : Places : 42 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 73 % (session 2025, S2)
- [psup:24848] BUT - Science des données | I.U.T de Villetaneuse - Université Sorbonne Paris Nord | Villetaneuse : Places : 56 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 16 % (session 2025, S2)
- [psup:2937] BUT - Science des données | IUT GRAND OUEST NORMANDIE - Pôle de Caen - Site de Lisieux | Lisieux : Places : 49 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 71 % (session 2025, S2)
- [psup:39197] BUT - Science des données | IUT DE BESANCON - ANTENNE DE DOLE | Dole : Places : 28 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 88 % (session 2025, S2)
- [psup:5136] BUT - Science des données | I.U.T. 2 de Grenoble - site campus universitaire | Saint-Martin-d'Hères : Places : 53 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 53 % (session 2025, S2)
- [psup:6468] BUT - Science des données | I.U.T de Vannes | Vannes : Places : 112 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 72 % (session 2025, S2)
- [psup:6572] BUT - Science des données | I.U.T de Metz - Université de Lorraine | Metz : Places : 56 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 68 % (session 2025, S2)
- [psup:7128] BUT - Science des données | IUT de l'Université de Lille - site de Roubaix | Roubaix : Places : 80 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 40 % (session 2025, S2)
- [psup:7792] BUT - Science des données | I.U.T des Pays de l'Adour | Pau : Places : 56 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 72 % (session 2025, S2)
- [psup:8576] BUT - Science des données | I.U.T LUMIERE Lyon 2 | Bron : Places : 56 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 11 % (session 2025, S2)
- [psup:9516] BUT - Science des données | IUT de Paris - Rives de Seine - Université Paris Cité | Paris : Places : 92 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 14 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025

## Tâche dd86befe2b

### Messages précédents

(aucun)

### Message de l'élève

Avec une licence informatique, est-ce que je peux devenir prof au lycée ?

### RÉPONSE à vérifier

Oui, c'est une voie toute tracée : avec une licence Informatique, tu peux passer le **CAPES, section « numérique et sciences informatiques »**, qui mène au métier de professeur/e de collège et de lycée [[m-aa8ea845]].

**Le chemin officiel, dans l'ordre :**
1. **Une licence** (bac+3) — toutes les licences permettent de s'inscrire aux concours, mais il est recommandé de choisir une licence avec un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]].
2. **Le concours externe du CAPES, section numérique et sciences informatiques** — accessible à bac+3 depuis la session 2026 [[f-ecb3a7a3]].
3. **Le master M2E, mention Professeur du second degré** : 2 ans (120 crédits ECTS), assuré par les Inspé intégrés aux universités [[f-e070aecd]] [[f-54f6e8f1]].
4. **Le métier**, dont le niveau d'accès est bac+5 [[f-21368d6c]].

**À savoir :**
- La formation est rémunérée : environ 1 400 € nets/mois en M1 (élève fonctionnaire) et 1 800 € nets/mois en M2 (fonctionnaire stagiaire) [[f-2e16f710]] — c'est la rémunération pendant la formation, pas le salaire du métier (je n'ai pas de chiffre officiel de salaire).
- À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-0e8b5602]].
- Ton affectation dépend de tes vœux formulés en mai sur la plateforme SIAL et de ton classement au concours [[f-d3d7cbcd]].

**Deux précisions :**
- La voie reliée à la licence Informatique est celle du numérique et des sciences informatiques. Pour le CAPES section mathématiques, une licence Informatique n'y prépare pas à elle seule [[e-de2ce0c7]]. Le CAPES propose aussi d'autres sections (lettres, histoire-géographie, physique-chimie, SVT, etc.) [[f-d7f9acf4]].
- Le concours à bac+5 continue d'exister sur une période transitoire (sessions 2026 et 2027), mais uniquement pour les étudiants déjà en master ; toi, tu passerais le concours à bac+3 [[f-3b9222c3]].

Si tu veux, je peux chercher des licences informatique avec parcours enseignant près de chez toi — dis-moi juste ta ville.

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de lycée » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- professeur/e de collège et de lycée
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
[metiers] Métiers de licence Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Informatique :
Formation minimale (Onisep) pour ces métiers :
- [[m-0bde4363]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-54bd80d4]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 41 dans ma base ; les 10 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 41 sont dans l'outil suites :
- [[c-aa1944f8]] master « Audiovisuel, médias interactifs numériques, jeux » : [[m-83bb7e8b]] animateur/trice 2D et 3D ; [[m-f6c81e55]] chef/fe de projet multimédia ; [[m-f06c16ac]] concepteur/trice de jeux vidéo ; [[m-4182e8c1]] concepteur/trice de niveaux de jeu Web ; [[m-4c03b19f]] concepteur/trice multimédia ; [[m-771bd84d]] designer/euse sonore
- [[c-8accf46a]] master « Calcul haute performance, simulation » : [[m-b12bbaf9]] ingénieur/e calcul
- [[c-46818085]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-39365e1d]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
- [[c-7eb167c5]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-c5a06679]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-aa9d43a8]] master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » : [[m-2950ba64]] administrateur/trice de base de données ; [[m-91c8eefb]] administrateur/trice de logiciels de laboratoire ; [[m-0d020af8]] administrateur/trice de réseaux ; [[m-203f15d9]] architecte des systèmes d'information ; [[m-1ea29b5e]] chargé/e des méthodes outils et qualité en informatique ; [[m-d066e5ae]] chef/fe de projet informatique ; [[m-cc1ca51b]] consultant/e en informatique décisionnelle ; [[m-407cd75c]] consultant/e informatique ; [[m-474c4cb3]] gestionnaire de contrats informatiques ; [[m-65055096]] ingénieur/e logiciel ; [[m-f9816a95]] ingénieur/e technico-commercial/e en informatique ; [[m-d93705ae]] spécialiste de l'accessibilité numérique
- [[c-c10401f0]] master « Réseaux et télécommunication » : [[m-c2ba3ddc]] administrateur/trice de réseaux ; [[m-527f727d]] architecte des systèmes d'information ; [[m-d5ec4540]] architecte produit industriel ; [[m-e7bc9a22]] architecte réseaux ; [[m-59fa6b0b]] architecte web ; [[m-86301e41]] gestionnaire de parc informatique ; [[m-d24aebc4]] ingénieur/e intégration satellite ; [[m-7d00689f]] ingénieur/e support ; [[m-5327709b]] ingénieur/e système ; [[m-e3c2ebcb]] ingénieur/e systèmes embarqués ; [[m-421e226c]] ingénieur/e technico-commercial/e ; [[m-1ede24c9]] ingénieur/e télécoms et réseaux ; [[m-6283f5e2]] responsable du soutien logistique intégré ; [[m-d78ad946]] spécialiste de l'accessibilité numérique
- [[c-24c7d79c]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
- [[c-7f463262]] master « Traitement du signal et des images » : [[m-e79e90a8]] ingénieur/e traitement de l'image
Accès par étapes (dans l'ordre) :
[[e-0f355a8a]] Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] métier : professeur/e de collège et de lycée (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Le concours demande une licence (bac+3) ; la section numérique et sciences informatiques évalue cette discipline.
Accès par étapes (dans l'ordre) :
[[e-de2ce0c7]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques. Une licence Informatique n'y prépare pas à elle seule.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[metiers] Métier : professeur/e de collège et de lycée.
[[f-21368d6c]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-6cebeed7]] une licence (6 mentions de licence de ma base y sont reliées) ; puis Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] le métier (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Concours externe du CAPES, section numérique et sciences informatiques :
  [[f-ecb3a7a3]] « Depuis la session 2026, le concours externe du Capes est accessible à bac+3. »
  [[f-d018a662]] « Si toutes les licences permettent de s’inscrire aux concours, il est recommandé de suivre une licence proposant un parcours "enseignant" ou un module de préparation aux concours pour devenir professeur. »
  [[f-d7f9acf4]] « Le Capes est un concours qui peut être organisé dans les sections suivantes : arts plastiques, documentation, éducation musicale et chant choral, histoire et géographie, langue corse, langues régionales, langues vivantes étrangères, langue des signes française, langues kanak, lettres, mathématiques, numérique et sciences informatiques, philosophie, physique chimie, sciences économiques et sociales, sciences de la vie et de la Terre, »
  [[f-3b9222c3]] « Le concours à bac+5 continue d’être organisé sur une période transitoire (sessions 2026 et 2027), afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. » (disposition transitoire, jusqu'en 2027)
  Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un lycéen ou un étudiant de licence passera le concours à bac+3.
Master M2E, mention Professeur du second degré :
  [[f-e070aecd]] « Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS, contiennent un ensemble d'enseignements couvrant à la fois l'apprentissage des disciplines et les compétences nécessaires à l'exercice du métier de professeur des écoles, de professeur du second degré ou de conseiller principal d'éducation. »
  [[f-0e8b5602]] « À leur titularisation, les lauréats ayant suivi ces deux années de formation s’engageront à servir pendant 4 ans dans la fonction publique . »
  [[f-54f6e8f1]] « Cette formation diplômante est assurée par les instituts nationaux supérieurs du professorat et de l’éducation (Inspé), intégrés aux universités. »
  [[f-d3d7cbcd]] « L’affectation se fait en fonction des vœux d'affectation qu'ils devront formuler en mai sur la plateforme SIAL et du classement au concours. »
  [[f-2e16f710]] « En M1, en tant qu' élève fonctionnaire , leur rémunération est d’environ 1 400 € nets/mois En M2 , en tant que fonctionnaire stagiaire , leur rémunération est d’environ 1 800 € nets/mois »
[[m-aa8ea845]] accès au métier : « Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. »
[[f-e2f58d7b]] voie d'accès (texte de la fiche Onisep) : « Avec la réforme du recrutement et de la formation initiale des professeurs, les professeurs de collège et lycée seront recrutés sur concours de l'Éducation nationale dès la L3 (3e année de licence), à partir de la session 2026. Toutes les mentions de licences disciplinaires correspondant à l'une des matières enseignées au collège ou au lycée, et celles proposant un parcours « enseignant » ou un module de préparation aux concours pour devenir professeur, permettent de passer le concours de l'enseignement du 2d degré, parmi lesquels le CAPES (certificat d'aptitude au professorat de l'enseignement du second degré), le CAPET (certificat d'aptitude au professorat de l'enseignement technique), le CAPLP (certificat d'aptitude au professorat de lycée professionnel), le CAPEPS (certificat d'aptitude au professorat d'éducation physique et sportive), ou encore le CAFEP (certificat d'aptitude au professorat de l'enseignement privé) pour enseigner dans les établissements privés sous contrat. Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. En M1, en tant qu'élève fonctionnaire, la rémunération est d’environ 1400 € net/mois ; en M2, en tant que fonctionnaire stagiaire, d’environ 1800 € net/mois. Niveau bac + 5 Master M2E (enseignement et éducation) mention professorat du 2d degré »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["informatique", "enseignement"]}

## Tâche 5e465aee04

### Messages précédents

(aucun)

### Message de l'élève

Je veux enseigner l'informatique (NSI) au lycée, quel parcours d'études ?

### RÉPONSE à vérifier

Pour enseigner NSI au lycée, le parcours passe par trois étapes : une licence, le concours du CAPES, puis le master qui forme au métier.

**1. Une licence (3 ans)**

Le CAPES est accessible dès la licence (bac + 3) depuis la session 2026 [[f-ecb3a7a3]]. Toutes les licences permettent de s'y inscrire, mais il est recommandé d'en choisir une proposant un parcours « enseignant » ou un module de préparation aux concours [[f-d018a662]]. Dans ma base, 6 mentions de licence sont reliées à la section « numérique et sciences informatiques » du concours, dont la licence Informatique [[e-6cebeed7]] : c'est la voie la plus directe pour NSI, puisque cette section du concours évalue justement l'informatique [[e-0f355a8a]].

**2. Le CAPES, section « numérique et sciences informatiques »**

C'est le concours de l'Éducation nationale pour devenir professeur du second degré, et « numérique et sciences informatiques » est l'une de ses sections [[f-d7f9acf4]]. Tu le passeras à bac + 3 [[f-ecb3a7a3]] ; le concours à bac + 5 continue d'exister de façon transitoire pour les sessions 2026 et 2027, mais seulement pour les étudiants déjà en master, pas pour toi qui démarres [[f-3b9222c3]].

**3. Le master M2E, mention « Professeur du second degré » (2 ans)**

Une fois le concours réussi, tu entres dans ce master de 2 ans (120 crédits ECTS), qui couvre à la fois la discipline et les compétences du métier de professeur [[f-e070aecd]]. Il est dispensé dans les Inspé, intégrés aux universités [[f-54f6e8f1]], et il est rémunéré : environ 1 400 € nets par mois en M1 (élève fonctionnaire), environ 1 800 € en M2 (fonctionnaire stagiaire) [[f-2e16f710]]. À la titularisation, tu t'engages à servir 4 ans dans la fonction publique [[f-0e8b5602]], et ton affectation dépend de tes vœux (formulés en mai sur la plateforme SIAL) et de ton classement au concours [[f-d3d7cbcd]].

Au bout du compte, le métier est « professeur/e de collège et de lycée », avec un niveau d'accès bac + 5 [[f-21368d6c]]. Si tu vises l'enseignement privé sous contrat, il existe aussi le CAFEP [[f-e2f58d7b]].

Pour te proposer des licences concrètes, deux questions : quelle voie de bac prépares-tu (par exemple générale, avec maths et NSI) ? Et dans quelle ville ou région chercherais-tu ta licence ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] « professeur de lycée » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- professeur/e de collège et de lycée
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 2 ---
[chercher_connaissance] 1 section(s) trouvée(s) pour « Comment devenir professeur d'informatique NSI au lycée, concours CAPES informatique ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[edu-reforme-formation-profs-462747-05]] Ministère de l'Éducation nationale, « La réforme de la formation initiale des professeurs | Ministère de l'Education nationale », relevé le 2026-09-27, permanent, en vigueur
Les différentes sections du concours
certificat d’aptitude au professorat de l’enseignement du second degré (Capes) ;
certificat d’aptitude au professorat d’éducation physique et sportive (Capeps) ;
conseiller principal d’éducation (CPE) ;
certificat d’aptitude au professorat de l’enseignement technique (Capet) : dès lors que ces sessions sont toutes actuellement organisées au niveau bac + 5, elles seront concernées par la réforme et donc accessibles à bac + 3.
Certificat d’aptitude au professorat de lycée professionnel (CAPLP) : seules les sections d’enseignement général (section anglais-langues vivantes ; section économie et gestion ; section langues vivantes-lettres ; section lettres-histoire et géographie ; section mathématiques-physique chimie) seront concernées par le concours à bac + 3.
--- sortie 3 ---
[metiers] Métier : professeur/e de collège et de lycée.
[[f-21368d6c]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Accès par étapes (dans l'ordre) :
[[e-6cebeed7]] une licence (6 mentions de licence de ma base y sont reliées) ; puis Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] le métier (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Concours externe du CAPES, section numérique et sciences informatiques :
  [[f-ecb3a7a3]] « Depuis la session 2026, le concours externe du Capes est accessible à bac+3. »
  [[f-d018a662]] « Si toutes les licences permettent de s’inscrire aux concours, il est recommandé de suivre une licence proposant un parcours "enseignant" ou un module de préparation aux concours pour devenir professeur. »
  [[f-d7f9acf4]] « Le Capes est un concours qui peut être organisé dans les sections suivantes : arts plastiques, documentation, éducation musicale et chant choral, histoire et géographie, langue corse, langues régionales, langues vivantes étrangères, langue des signes française, langues kanak, lettres, mathématiques, numérique et sciences informatiques, philosophie, physique chimie, sciences économiques et sociales, sciences de la vie et de la Terre, »
  [[f-3b9222c3]] « Le concours à bac+5 continue d’être organisé sur une période transitoire (sessions 2026 et 2027), afin de permettre aux étudiants en cours de master et de préparation de s’y présenter. » (disposition transitoire, jusqu'en 2027)
  Cette disposition transitoire ne concerne que les candidats déjà en master pendant ces sessions ; un lycéen ou un étudiant de licence passera le concours à bac+3.
Master M2E, mention Professeur du second degré :
  [[f-e070aecd]] « Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS, contiennent un ensemble d'enseignements couvrant à la fois l'apprentissage des disciplines et les compétences nécessaires à l'exercice du métier de professeur des écoles, de professeur du second degré ou de conseiller principal d'éducation. »
  [[f-0e8b5602]] « À leur titularisation, les lauréats ayant suivi ces deux années de formation s’engageront à servir pendant 4 ans dans la fonction publique . »
  [[f-54f6e8f1]] « Cette formation diplômante est assurée par les instituts nationaux supérieurs du professorat et de l’éducation (Inspé), intégrés aux universités. »
  [[f-d3d7cbcd]] « L’affectation se fait en fonction des vœux d'affectation qu'ils devront formuler en mai sur la plateforme SIAL et du classement au concours. »
  [[f-2e16f710]] « En M1, en tant qu' élève fonctionnaire , leur rémunération est d’environ 1 400 € nets/mois En M2 , en tant que fonctionnaire stagiaire , leur rémunération est d’environ 1 800 € nets/mois »
[[m-aa8ea845]] accès au métier : « Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. »
[[f-e2f58d7b]] voie d'accès (texte de la fiche Onisep) : « Avec la réforme du recrutement et de la formation initiale des professeurs, les professeurs de collège et lycée seront recrutés sur concours de l'Éducation nationale dès la L3 (3e année de licence), à partir de la session 2026. Toutes les mentions de licences disciplinaires correspondant à l'une des matières enseignées au collège ou au lycée, et celles proposant un parcours « enseignant » ou un module de préparation aux concours pour devenir professeur, permettent de passer le concours de l'enseignement du 2d degré, parmi lesquels le CAPES (certificat d'aptitude au professorat de l'enseignement du second degré), le CAPET (certificat d'aptitude au professorat de l'enseignement technique), le CAPLP (certificat d'aptitude au professorat de lycée professionnel), le CAPEPS (certificat d'aptitude au professorat d'éducation physique et sportive), ou encore le CAFEP (certificat d'aptitude au professorat de l'enseignement privé) pour enseigner dans les établissements privés sous contrat. Les lauréats du concours accèdent ensuite au M2E (master enseignement et éducation) mention professorat du 2d degré, formation professionnalisante rémunérée en 2 ans, qui articule formation académique, pratique professionnelle et stages et les prépare aux métiers de l’enseignement. En M1, en tant qu'élève fonctionnaire, la rémunération est d’environ 1400 € net/mois ; en M2, en tant que fonctionnaire stagiaire, d’environ 1800 € net/mois. Niveau bac + 5 Master M2E (enseignement et éducation) mention professorat du 2d degré »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Master MEEF informatique préparation CAPES, contenu et durée de la formation des enseignants » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.
--- sortie 5 ---
[metiers] Métiers de licence Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Informatique :
Formation minimale (Onisep) pour ces métiers :
- [[m-0bde4363]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-54bd80d4]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 41 dans ma base ; les 10 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 41 sont dans l'outil suites :
- [[c-aa1944f8]] master « Audiovisuel, médias interactifs numériques, jeux » : [[m-83bb7e8b]] animateur/trice 2D et 3D ; [[m-f6c81e55]] chef/fe de projet multimédia ; [[m-f06c16ac]] concepteur/trice de jeux vidéo ; [[m-4182e8c1]] concepteur/trice de niveaux de jeu Web ; [[m-4c03b19f]] concepteur/trice multimédia ; [[m-771bd84d]] designer/euse sonore
- [[c-8accf46a]] master « Calcul haute performance, simulation » : [[m-b12bbaf9]] ingénieur/e calcul
- [[c-46818085]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-39365e1d]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
- [[c-7eb167c5]] master « Mathématiques et applications » : [[m-0e5c6a41]] cryptologue ; [[m-342b491c]] data scientist (experte en mégadonnées) ; [[m-138c904d]] gestionnaire actif/passif ; [[m-cdabf6d8]] gestionnaire de crise cyber ; [[m-f96272e3]] ingénieur/e financier/ère ; [[m-82b9e826]] ingénieur/e traitement de l'image ; [[m-47a5cf47]] médiateur/trice scientifique ; [[m-a3d3cf49]] responsable biométrie ; [[m-1dcec4f6]] responsable des produits structurés actions ; [[m-803d8451]] statisticien/ne ; [[m-a62ca7ab]] statisticien/ne en analyse sensorielle ; [[m-fe05b35e]] statisticien/ne en géomarketing ; [[m-26862647]] statisticien/ne industriel/le ; [[m-7d92b6e1]] économètre statisticien/ne
- [[c-c5a06679]] master « Mathématiques et informatique appliquées aux sciences humaines et sociales - MIASHS » : [[m-95556f00]] chargé/e d'études économiques ; [[m-0d8c61d8]] data manager (gestionnaire des données) ; [[m-7f0e00b5]] data scientist (experte en mégadonnées) ; [[m-9409db94]] démographe ; [[m-99f78336]] ingénieur/e financier/ère ; [[m-79ca6b44]] économètre statisticien/ne
- [[c-aa9d43a8]] master « Méthodes informatiques appliquées à la gestion des entreprises-MIAGE » : [[m-2950ba64]] administrateur/trice de base de données ; [[m-91c8eefb]] administrateur/trice de logiciels de laboratoire ; [[m-0d020af8]] administrateur/trice de réseaux ; [[m-203f15d9]] architecte des systèmes d'information ; [[m-1ea29b5e]] chargé/e des méthodes outils et qualité en informatique ; [[m-d066e5ae]] chef/fe de projet informatique ; [[m-cc1ca51b]] consultant/e en informatique décisionnelle ; [[m-407cd75c]] consultant/e informatique ; [[m-474c4cb3]] gestionnaire de contrats informatiques ; [[m-65055096]] ingénieur/e logiciel ; [[m-f9816a95]] ingénieur/e technico-commercial/e en informatique ; [[m-d93705ae]] spécialiste de l'accessibilité numérique
- [[c-c10401f0]] master « Réseaux et télécommunication » : [[m-c2ba3ddc]] administrateur/trice de réseaux ; [[m-527f727d]] architecte des systèmes d'information ; [[m-d5ec4540]] architecte produit industriel ; [[m-e7bc9a22]] architecte réseaux ; [[m-59fa6b0b]] architecte web ; [[m-86301e41]] gestionnaire de parc informatique ; [[m-d24aebc4]] ingénieur/e intégration satellite ; [[m-7d00689f]] ingénieur/e support ; [[m-5327709b]] ingénieur/e système ; [[m-e3c2ebcb]] ingénieur/e systèmes embarqués ; [[m-421e226c]] ingénieur/e technico-commercial/e ; [[m-1ede24c9]] ingénieur/e télécoms et réseaux ; [[m-6283f5e2]] responsable du soutien logistique intégré ; [[m-d78ad946]] spécialiste de l'accessibilité numérique
- [[c-24c7d79c]] master « Science des données » : [[m-35d6cb60]] data analyst (analyste de données) ; [[m-dfe5ffba]] data manager (gestionnaire des données) ; [[m-64505320]] data scientist (experte en mégadonnées) ; [[m-00f362b6]] ingénieur/e machine learning (apprentissage automatique)
- [[c-7f463262]] master « Traitement du signal et des images » : [[m-e79e90a8]] ingénieur/e traitement de l'image
Accès par étapes (dans l'ordre) :
[[e-0f355a8a]] Concours externe du CAPES, section numérique et sciences informatiques ; puis [[e-fe07c622]] Master M2E, mention Professeur du second degré ; puis [[m-aa8ea845]] métier : professeur/e de collège et de lycée (voie reliée : celle du numérique et des sciences informatiques seulement ; les autres sections du concours ne sont pas reliées).
Le concours demande une licence (bac+3) ; la section numérique et sciences informatiques évalue cette discipline.
Accès par étapes (dans l'ordre) :
[[e-de2ce0c7]] Concours externe du CAPES, section mathématiques ; puis [[e-82f7f157]] Master M2E, mention Professeur du second degré ; puis [[m-2f8b77a7]] métier : professeur/e de maths ou de physique-chimie (voie reliée : celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée).
Le concours demande une licence (bac+3) ; la section mathématiques évalue les mathématiques. Une licence Informatique n'y prépare pas à elle seule.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
