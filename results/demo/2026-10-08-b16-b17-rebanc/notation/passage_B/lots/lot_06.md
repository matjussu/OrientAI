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

## Tâche c5630f98ed

### Messages précédents

(aucun)

### Message de l'élève

Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?

### RÉPONSE à vérifier

D'après les données officielles (Onisep), le certificat de spécialisation (CS) cybersécurité — diplôme national d'un an, de niveau bac + 1 — apparaît comme formation minimale pour deux métiers :

- **technicien/ne de maintenance en informatique**, dont le niveau d'accès au métier est le bac ou équivalent [[m-eb517180]] ;
- **installateur/trice en télécoms**, également accessible à partir du bac ou équivalent [[m-7a4fa4e6]].

« Formation minimale » veut dire que ce diplôme est l'un de ceux qui permettent d'accéder à ces métiers selon l'Onisep — la fiche du technicien de maintenance en informatique en cite 18, celle de l'installateur en télécoms en cite 3 [[m-eb517180]] [[m-7a4fa4e6]]. C'est une porte d'entrée, pas une garantie d'embauche ni le devenir réel des diplômés.

Ces deux métiers sont des postes de technicien. Si tu vises des métiers plus spécialisés en cybersécurité, le niveau d'accès monte au bac + 3, niveau d'études pour exercer :

- **analyste SOC** : sa fiche Onisep cite 16 formations minimales, dont 3 dans ma base — le master « Cybersécurité » [[m-d9f6e3dd]], le « BUT informatique parcours déploiement d'applications communicantes et sécurisées » [[m-9db4fcce]] et le « BUT réseaux et télécommunications parcours cybersécurité » [[m-6ccf3b4b]] [[f-275ee60d]] ;
- **hacker/euse (pirate informatique) éthique** : sa fiche en cite 10, dont 2 dans ma base, les deux mêmes BUT [[m-acc07d53]] [[m-8ba92b0c]] [[f-6dedea55]]. (Le métier de « pentesteur » n'est pas relié dans ma base ; c'est le métier proche que je peux documenter.)

Pour aller jusqu'au master « Cybersécurité », les licences « Informatique », « Informatique, mathématiques » et « Mathématiques » sont jugées compatibles pour y candidater [[c-46818085]] [[c-0c919859]] [[c-840652d6]].

Ce CS est proposé dans beaucoup de lycées en France (Givors, Rennes, Angers, Paris, Valence…). Tu veux que je regarde les chiffres d'une formation près de chez toi, ou les chemins vers ces BUT ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:40058] Certificat de Spécialisation - Cybersécurité | LPO ARAGON-PICASSO | Givors (score 1.0)
- [psup:42622] Certificat de Spécialisation - Cybersécurité | Lycée Chevalier Saint-Georges | Les Abymes (score 1.0)
- [psup:42630] Certificat de Spécialisation - Cybersécurité | Lycée professionnel Coetlogon | Rennes (score 1.0)
- [psup:42670] Certificat de Spécialisation - Cybersécurité | Lycée Costebelle | Hyères (score 1.0)
- [psup:42685] Certificat de Spécialisation - Cybersécurité | Lycée Nelson Mandela | Poitiers (score 1.0)
- [psup:42707] Certificat de Spécialisation - Cybersécurité | Lycée Polyvalent Chevrollier | Angers (score 1.0)
- [psup:42708] Certificat de Spécialisation - Cybersécurité | Lycée polyvalent Nicolas Appert | Orvault (score 1.0)
- [psup:42709] Certificat de Spécialisation - Cybersécurité | Lycée professionnel Gustave Ferrie | Paris (score 1.0)
- [psup:42710] Certificat de Spécialisation - Cybersécurité | Lycée Louis Armand | Paris (score 1.0)
- [psup:42722] Certificat de Spécialisation - Cybersécurité | LPO LYCEE DES METIERS ALGOUD - LAFFEMAS | Valence (score 1.0)
43 candidats ont le même score que le 10e, dont 33 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[metiers] Métiers de [psup:40058] Certificat de Spécialisation - Cybersécurité : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
CS cybersécurité (certificat de spécialisation ; Diplôme national ou diplôme d'État ; niveau de sortie : bac + 1 ; durée : 1 an ; Onisep, Idéo-Actions) :
Formation minimale (Onisep) pour ces métiers :
- [[m-7a4fa4e6]] installateur/trice en télécoms (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 3)
- [[m-eb517180]] technicien/ne de maintenance en informatique (niveau d'accès au métier : bac ou équivalent ; sa fiche en cite 18)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
--- sortie 3 ---
[metiers] Métier : analyste SOC.
[[f-275ee60d]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 16 formations minimales, dont 3 dans ma base ; liste limitée :
- [[m-d9f6e3dd]] master « Cybersécurité » (4 formations de cette mention dans ma base)
- [[m-9db4fcce]] « BUT informatique parcours déploiement d'applications communicantes et sécurisées » (19 formations de ce diplôme dans ma base)
- [[m-6ccf3b4b]] « BUT réseaux et télécommunications parcours cybersécurité » (34 formations de ce diplôme dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Cybersécurité » (l'arrêté cite 4 licences compatibles, dont 3 dans ma base ; liste limitée) : [[c-46818085]] « Informatique » ; [[c-0c919859]] « Informatique, mathématiques » ; [[c-840652d6]] « Mathématiques »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[metiers] « pentesteur » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['hacker/euse (pirate informatique) éthique', 'correcteur/trice'].
--- sortie 5 ---
[metiers] Métier : hacker/euse (pirate informatique) éthique.
[[f-6dedea55]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 10 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-acc07d53]] « BUT informatique parcours déploiement d'applications communicantes et sécurisées » (19 formations de ce diplôme dans ma base)
- [[m-8ba92b0c]] « BUT réseaux et télécommunications parcours cybersécurité » (34 formations de ce diplôme dans ma base)
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche f594df4674

### Messages précédents

(aucun)

### Message de l'élève

Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ?

### RÉPONSE à vérifier

Non, ce n'est pas un BTS. Le « CS Services numériques aux organisations » est un **Certificat de Spécialisation** : un diplôme à part entière, distinct du BTS, proposé dans des lycées (souvent professionnels) et recrutant via Parcoursup. J'en trouve une cinquantaine dans ma base, par exemple au lycée Champlain à Chennevières-sur-Marne [[psup:33625]], au lycée Raymond Naves à Toulouse [[psup:33720]] ou au lycée Jean Zay à Orléans [[psup:33910]].

Pour la durée, je n'ai pas cette information vérifiée dans mes sources, donc je ne peux pas te la confirmer : regarde la fiche Parcoursup de la formation (le lien figure sur chaque fiche) ou la fiche Onisep du diplôme, qui la précisent.

Pour te donner un ordre d'idée, sur la fiche du lycée Champlain (session 2025) : formation sélective, 24 places, taux d'accès de 19 % (la part des candidats qui ont reçu une proposition). Les admis y étaient surtout des bacs pro (80 %) et des bacs techno (20 %).

Tu veux que je cherche les lycées qui le proposent près de chez toi ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:33625] Certificat de Spécialisation - Services numériques aux organisations | Lycée Champlain | Chennevières-sur-Marne (score 1.0)
- [psup:33720] Certificat de Spécialisation - Services numériques aux organisations | Lycée Raymond Naves | Toulouse (score 1.0)
- [psup:33817] Certificat de Spécialisation - Services numériques aux organisations | Lycée Auguste Blanqui | Saint-Ouen-sur-Seine (score 1.0)
- [psup:33865] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Henri Brulle | Libourne (score 1.0)
- [psup:33872] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Ducharmoy | Saint-Claude (score 1.0)
- [psup:33910] Certificat de Spécialisation - Services numériques aux organisations | Lycée Jean ZAY | Orléans (score 1.0)
- [psup:34384] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel de Faaa | Faaa (score 1.0)
- [psup:34979] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Lumina Sophie | Schœlcher (score 1.0)
- [psup:35008] Certificat de Spécialisation - Services numériques aux organisations | Lycée du Pays de Saint Omer (LYPSO) | Saint-Omer (score 1.0)
- [psup:35010] Certificat de Spécialisation - Services numériques aux organisations | Lycée des métiers René Cassin | Strasbourg (score 1.0)
39 candidats ont le même score que le 10e, dont 29 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "services numériques", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s), liste tronquée aux 20 premières
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 3 ---
[lire_fiche] [fiche psup:33625] Certificat de Spécialisation - Services numériques aux organisations | Lycée Champlain | Chennevières-sur-Marne (Val-de-Marne) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=33625&typeBac=0&originePc=0
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 24 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 5 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 125 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 24 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet intitulé). Définition : Ce que coûte la formation : droits, CVEC ou frais publiés, avec la source de chaque montant. Ne dit pas : Le logement et le matériel
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (aucune source d'insertion par formation rattachée pour ce type de formation). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Accès des terminales (general) : 9 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 74 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 17 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 50 % (session 2025, S4). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 67 % (session 2025, S4) ; 56 % (session 2024, S5) ; 40 % (session 2023, S6). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 17 % (session 2025, S4) ; 22 % (session 2024, S5) ; 31 % (session 2023, S6). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 100 % (session 2025, S4). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 50 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 17 % (session 2025, S4) ; 0 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 33 % (session 2025, S4). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 0 % (session 2025, S4) ; 0 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 100 % (session 2025, S4). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; 24 places (session 2024, S5) ; 16 places (session 2023, S6). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 80 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 20 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 19 % (session 2025, S4) ; 35 % (session 2024, S5) ; 82 % (session 2023, S6). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 171 candidats (session 2024, S5) ; 72 candidats (session 2023, S6). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Onisep, Idéo-Actions de formation initiale, univers enseignement supérieur ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Qu'est-ce qu'un certificat de spécialisation (CS) et quelle est sa durée ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[sp-cesure-f33072-02]] Service-public.fr, « Un étudiant peut-il faire une césure dans ses études ? | Service Public », relevé le 2026-09-27, permanent, en vigueur
Quelle est la durée de la période de césure ?
La césure doit durer au minimum 1 semestre et au maximum 2 semestres consécutifs.

Elle doit débuter en même temps qu'un semestre universitaire.

Elle peut commencer dès l'inscription dans une formation du 1er cycle et doit se terminer avant le dernier semestre de la fin de cette formation.

Une seule césure par cycle d'études est possible.

Si votre établissement le permet, vous pouvez faire plusieurs césures pendant votre cursus universitaire.

Si vous voulez interrompre la césure avant la fin prévue, le président ou le directeur de l'établissement doit donner son accord pour votre réintégration dans la formation.

[[esr-licence-46163-03]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Une spécialisation progressive tout au long de la formation
En licence, les parcours de formation sont organisés de façon à permettre à l’étudiant de choisir progressivement son orientation. Cette organisation lui donne le temps de mûrir son projet personnel et professionnel.

Le début de la formation est constitué d’un socle pluridisciplinaire commun à plusieurs mentions de licence et de licence professionnelle. Les enseignements se spécialisent ensuite progressivement. L’étudiant a la possibilité d’effectuer son choix d’orientation définitif à plusieurs moments de la formation, y compris vers une licence professionnelle.

La licence professionnelle devient ainsi un débouché naturel pour les étudiants de licence, choisi en fonction de leur projet personnel et professionnel, grâce à des parcours adaptés en 2ème année de licence.

En 1ère année de licence, la continuité pédagogique et méthodologique avec le lycée permet d’éviter les ruptures trop importantes et de préparer les étudiants aux spécificités de l’enseignement supérieur.

[[sp-apprentissage-f2918-01]] Service-public.fr, « Contrat d'apprentissage | Service Public », relevé le 2026-09-27, permanent, en vigueur
Inscription en centre de formation d'apprentis (CFA)
L'apprenti doit entrer en formation dans les 3 mois qui suivent le début du contrat d'apprentissage.

La formation de l'apprenti en CFA doit avoir une durée minimale correspondant à 25 % de la durée totale du contrat. Ce temps est plus court que celui des formations des lycées professionnels ou technologiques, car le temps passé en entreprise est du temps de formation.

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
--- sortie 5 ---
[chercher_connaissance] Aucune section du corpus de procédures ne répond à « Certificat de spécialisation CS : diplôme en un an après le bac, niveau, accès » (tous thèmes confondus). Thèmes couverts : T1 calendrier et règles de Parcoursup; T2 MonMaster et droit à la poursuite d'études; T3 admission et examen des candidatures; T4 accès aux études de santé et formations paramédicales; T5 diplômes, cursus et concours; T6 réorientation, passerelles, dispenses; T7 bourses et aides; T8 césure; T9 handicap, apprentissage, mobilité internationale.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.

## Tâche 183e8fdc10

### Messages précédents

(aucun)

### Message de l'élève

Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?

### RÉPONSE à vérifier

Voici ce que je trouve pour le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry à Versailles [[psup:10053]].

**Insertion**

Ma base ne publie pas encore de chiffre d'insertion pour le BTS CIEL lui-même. Elle rend en revanche les chiffres de son prédécesseur, le BTS Systèmes numériques (SN) option A « informatique et réseaux » — dernière session en 2024 — pour ce même lycée :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 50 %**
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 47 %**
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 45 %**

Autrement dit, pour les sortants du BTS SN option A de ce lycée : environ la moitié était en emploi 6 mois après le diplôme, 47 % l'étaient à 12 mois, et 45 % ont poursuivi leurs études plutôt que d'entrer directement sur le marché du travail — un schéma classique pour un BTS, qui permet les deux. Ce sont des chiffres du BTS SN, pas encore du BTS CIEL qui l'a remplacé.

Quelques repères sur la formation elle-même (session 2025) : 29 places, taux d'accès de 15 % (la part des candidats qui ont reçu une proposition), et la formation existe aussi en apprentissage [[psup_app:10057]].

Si tu veux, je peux te détailler les poursuites d'études possibles après ce BTS (licences, BUT, écoles d'ingénieurs) ou les métiers auxquels il donne accès.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 1.0)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 1.0)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 1.0)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 1.0)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Existe en alternance : oui (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 762 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 28 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 282 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- Droits d'inscription annuels : 0 euros (2026-2027, S3). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Accès des terminales (general) : 35 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 34 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 31 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 3 % (session 2025, S4). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 26 % (session 2025, S4) ; 28 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 0 % (session 2025, S4) ; 7 % (session 2024, S5) ; 7 % (session 2023, S6). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 96 % (session 2025, S4). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 37 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 7 % (session 2025, S4) ; 24 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 48 % (session 2025, S4). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 7 % (session 2025, S4) ; 8 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 93 % (session 2025, S4). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 29 places (session 2025, page relevée le 2026-09-25, S2) ; 29 places (session 2024, S5) ; 29 places (session 2023, S6). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S5) ; 20 % (session 2023, S6). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 914 candidats (session 2024, S5) ; 770 candidats (session 2023, S6). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S7) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- Existe en apprentissage : Lycée Jules Ferry, Versailles, 10 places (psup_app:10057)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S7 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

## Tâche e2c014b3cb

### Messages précédents

Élève : Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?
Assistant : Voici ce que je trouve pour le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry à Versailles.

**Insertion**

Ma base ne publie pas encore de chiffre d'insertion pour le BTS CIEL lui-même. Elle rend en revanche les chiffres de son prédécesseur, le BTS Systèmes numériques (SN) option A « informatique et réseaux » — dernière session en 2024 — pour ce même lycée :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 50 %**
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 47 %**
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option A : informatique et réseaux, prédécesseur du BTS CIEL option A, dernière session en 2024) : 45 %**

Autrement dit, pour les sortants du BTS SN option A de ce lycée : environ la moitié était en emploi 6 mois après le diplôme, 47 % l'étaient à 12 mois, et 45 % ont poursuivi leurs études plutôt que d'entrer directement sur le marché du travail — un schéma classique pour un BTS, qui permet les deux. Ce sont des chiffres du BTS SN, pas encore du BTS CIEL qui l'a remplacé.

Quelques repères sur la formation elle-même (session 2025) : 29 places, taux d'accès de 15 % (la part des candidats qui ont reçu une proposition), et la formation existe aussi en apprentissage.

Si tu veux, je peux te détailler les poursuites d'études possibles après ce BTS (licences, BUT, écoles d'ingénieurs) ou les métiers auxquels il donne accès.

### Message de l'élève

Et pour l'option électronique et réseaux, dans le même lycée ?

### RÉPONSE à vérifier

Voici ce que je trouve pour le BTS CIEL option B « Électronique et réseaux » du lycée Jules Ferry à Versailles [[psup:10056]].

**Insertion**

Comme pour l'option A, ma base ne publie pas encore de chiffre d'insertion pour le BTS CIEL lui-même, mais rend ceux de son prédécesseur, le BTS Systèmes numériques (SN) option B « électronique et communications » — dernière session en 2024 — pour ce même lycée :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option B : électronique et communications, prédécesseur du BTS CIEL option B, dernière session en 2024) : 50 %**
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option B : électronique et communications, prédécesseur du BTS CIEL option B, dernière session en 2024) : 61 %**
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS Systèmes numériques option B : électronique et communications, prédécesseur du BTS CIEL option B, dernière session en 2024) : 28 %**

Pour les sortants du BTS SN option B de ce lycée : la moitié était en emploi 6 mois après le diplôme, 61 % à 12 mois, et 28 % ont poursuivi leurs études. Comparé à l'option A du même lycée, l'insertion directe y est plus fréquente et la poursuite d'études plus rare — mais ce sont les chiffres du BTS SN, pas encore du BTS CIEL qui l'a remplacé.

Quelques repères sur la formation elle-même (session 2025) : 29 places, taux d'accès de 31 % (la part des candidats qui ont reçu une proposition), et une répartition des admis très tournée vers les bacs technologiques (45 %) et professionnels (52 %), contre 3 % de bacs généraux.

Veux-tu que je compare les deux options côte à côte, ou que je détaille les poursuites d'études possibles ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 1.0)
- [psup_app:50303] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Site de formation d'apprentis de l'Institut national supérieur des technologies avancées | Puteaux (10,9 km) (score 1.0)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 1.0)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 1.0)
- [psup_app:49050] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Paris Ynov Campus | Nanterre (12,7 km) (score 1.0)
33 candidats ont le même score que le 10e, dont 23 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Existe en alternance : oui (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 762 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 28 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 282 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- Droits d'inscription annuels : 0 euros (2026-2027, S3). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Accès des terminales (general) : 35 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 34 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 31 % (session 2025, S4). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 3 % (session 2025, S4). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 26 % (session 2025, S4) ; 28 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 0 % (session 2025, S4) ; 7 % (session 2024, S5) ; 7 % (session 2023, S6). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 96 % (session 2025, S4). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 37 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 7 % (session 2025, S4) ; 24 % (session 2024, S5) ; 25 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 48 % (session 2025, S4). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 7 % (session 2025, S4) ; 8 % (session 2024, S5) ; 0 % (session 2023, S6). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S4). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 93 % (session 2025, S4). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 29 places (session 2025, page relevée le 2026-09-25, S2) ; 29 places (session 2024, S5) ; 29 places (session 2023, S6). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S5) ; 20 % (session 2023, S6). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 914 candidats (session 2024, S5) ; 770 candidats (session 2023, S6). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S7) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- Existe en apprentissage : Lycée Jules Ferry, Versailles, 10 places (psup_app:10057)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S7 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS
--- sortie 3 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup_app:40651] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée Jules Ferry | Versailles (score 1.0)
- [psup:19449] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - Internat obligatoire (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Militaire de Saint-Cyr | Saint-Cyr-l'École (3,8 km) (score 0.71)
- [psup_app:26278] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 0.71)
- [psup_app:32793] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux) | Lycée DES METIERS LA SALLE ST NICOLAS | Issy-les-Moulineaux (11,7 km) (score 0.71)
- [psup:11009] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Agora | Puteaux (11,8 km) (score 0.71)
- [psup:10876] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Parc de Vilgenis | Massy (12,7 km) (score 0.71)
- [psup_app:10880] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage (spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux) | Lycée Parc de Vilgenis | Massy (12,7 km) (score 0.71)
14 candidats ont le même score que le 10e, dont 8 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 4 ---
[lire_fiche] [fiche psup:10056] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option B : Electronique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10056&typeBac=0&originePc=0
- Candidats ayant postulé : 413 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 29 places (session 2025, page relevée le 2026-09-25, S1) ; 29 places (session 2024, S2) ; 28 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 3 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 52 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 45 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 31 % (session 2025, S4) ; 22 % (session 2024, S2) ; 41 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S5) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 61 % ; poursuite d'études 28 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS
