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

## Tâche 64d78f56d2

### Messages précédents

(aucun)

### Message de l'élève

Le certificat de spécialisation cybersécurité, ça mène à quels métiers ?

### RÉPONSE à vérifier

Franchement, pour ce diplôme précis, je n'ai pas de réponse vérifiée : ma base relie des métiers aux licences et masters de maths et d'informatique, et aux diplômes de santé, mais pas au certificat de spécialisation. Je ne trouve d'ailleurs pas de « certificat de spécialisation cybersécurité » dedans — les seules formations avec « cybersécurité » dans l'intitulé que j'y vois sont deux formations professionnelles bac+3 en apprentissage « Administrateur systèmes, réseaux et cybersécurité », à Nevers [[psup_app:49645]] et à Lorient [[psup_app:49646]]. Pour les débouchés du CS lui-même, appuie-toi sur la fiche du diplôme sur l'Onisep ou sur le site de l'établissement qui le propose.

Ce que je peux te donner, ce sont les métiers du domaine cyber que connaît ma base : quatre métiers dont le nom (ou un autre nom de leur fiche Onisep) contient « cybersécurité » — analyste SOC, architecte en cybersécurité, expert/e en sécurité informatique et gestionnaire de crise cyber. Je n'ai eu le temps de lire que la fiche de l'analyste SOC :

- **Niveau d'accès** : bac + 3 [[f-275ee60d]] (niveau d'études pour exercer, pas pour entrer en formation).
- **Formations minimales** : la fiche Onisep en cite 16, dont 3 dans ma base — le master « Cybersécurité » [[m-d9f6e3dd]], le BUT informatique parcours déploiement d'applications communicantes et sécurisées [[m-9db4fcce]] et le BUT réseaux et télécommunications parcours cybersécurité [[m-6ccf3b4b]]. Attention : une formation minimale est nécessaire pour exercer, pas forcément suffisante (la fiche peut demander en plus une expérience ou une spécialisation).
- **Pour candidater au master « Cybersécurité »**, l'arrêté du MESR cite 4 licences compatibles, dont 3 dans ma base : Informatique [[c-46818085]], Informatique, mathématiques [[c-0c919859]] et Mathématiques [[c-840652d6]]. Être compatible permet de candidater, ça ne garantit pas l'admission.
- Je n'ai pas de chiffre officiel de salaire pour ce métier.

Si tu veux les fiches des trois autres métiers, redemande-moi. Et dis-moi : tu viserais ce CS après un BTS ou un BUT ?

### SORTIES D'OUTIL

--- sortie 1 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["titre_pro"], "intitule_contient": "cybersécurité", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
2 formation(s) trouvée(s)
- [psup_app:49645] Formation professionnelle - Administrateur systèmes,réseaux et cybersécurité (Bac +3) - en apprentissage | ECOLE SUPERIEURE D'INFORMATIQUE | Nevers : Places : 15 places (session 2025, S1)
- [psup_app:49646] Formation professionnelle - Administrateur systèmes,réseaux et cybersécurité (Bac +3) - en apprentissage | FACULTE DES METIERS - Campus de Lorient - CCI 56 | Lorient : Places : 20 places (session 2025, S1)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025
--- sortie 2 ---
[metiers] [psup_app:49645] Formation professionnelle - Administrateur systèmes,réseaux et cybersécurité (Bac +3) - en apprentissage : je n'ai pas encore relié cette formation à des métiers (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé).
--- sortie 3 ---
[metiers] « cybersécurité » n'est le nom exact d'aucun métier de ma base. Métiers reliés dont le nom, ou un autre nom de leur fiche Onisep, contient ces mots :
- analyste SOC (par un autre nom de sa fiche Onisep)
- architecte en cybersécurité
- expert/e en sécurité informatique (par un autre nom de sa fiche Onisep)
- gestionnaire de crise cyber (par un autre nom de sa fiche Onisep)
Rappelle metiers avec le nom exact du métier voulu.
--- sortie 4 ---
[metiers] « administrateur systèmes et réseaux » : je n'ai pas encore relié ce métier aux formations de ma base (sont reliés, après relecture : les licences et masters des maths et de l'informatique, et des diplômes de santé). Métiers proches que je connais : ['administrateur/trice de réseaux', 'ingénieur/e télécoms et réseaux'].
--- sortie 5 ---
[metiers] Métier : analyste SOC.
[[f-275ee60d]] niveau d'accès au métier (fiche Onisep) : bac + 3 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 16 formations minimales, dont 3 dans ma base ; liste limitée :
- [[m-d9f6e3dd]] master « Cybersécurité » (4 formations de cette mention dans ma base)
- [[m-9db4fcce]] « BUT informatique parcours déploiement d'applications communicantes et sécurisées » (19 formations de ce diplôme dans ma base)
- [[m-6ccf3b4b]] « BUT réseaux et télécommunications parcours cybersécurité » (34 formations de ce diplôme dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Cybersécurité » (l'arrêté cite 4 licences compatibles, dont 3 dans ma base ; liste limitée) : [[c-46818085]] « Informatique » ; [[c-0c919859]] « Informatique, mathématiques » ; [[c-840652d6]] « Mathématiques »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 891d748c7e

### Messages précédents

(aucun)

### Message de l'élève

Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ?

### RÉPONSE à vérifier

Non, ce n'est pas un BTS : le « CS Services numériques aux organisations » est un **Certificat de Spécialisation**, un diplôme d'un autre type que le BTS. Il se prépare dans des lycées (le plus souvent des lycées professionnels) et on y postule via Parcoursup.

**Pour la durée, je n'ai pas d'information vérifiée dans mes sources** : je ne peux donc pas te la donner. Elle est indiquée sur la fiche Parcoursup de chaque formation (le lien est dans les fiches ci-dessous) et sur le site de l'Onisep.

**Où le trouver :** dans ma base, pour la session 2025, je compte 39 formations de ce CS : 32 en voie scolaire et 7 en apprentissage. Quelques exemples en voie scolaire : Lycée Champlain à Chennevières-sur-Marne [[psup:33625]], Lycée Raymond Naves à Toulouse [[psup:33720]], Lycée Jean Zay à Orléans [[psup:33910]].

**En alternance, oui, ça existe — selon l'établissement.** Voici exactement ce que j'ai vérifié :
- la fiche du Lycée Champlain [[psup:33625]] indique « Existe en alternance : non » (session 2025) : c'est propre à cette formation-là, pas au CS en général ;
- dans ma base, 7 formations de ce CS existent en apprentissage (session 2025) : Lycée Jean Renou à La Réole [[psup_app:40135]], Lycée Porte-Océane au Havre [[psup_app:40253]], Lycée Anna Rodier à Moulins [[psup_app:41751]], Lycée Emmanuel Chabrier à Yssingeaux [[psup_app:41908]], Lycée Beaupré à Haubourdin [[psup_app:47065]], Lycée professionnel des Coteaux à Cannes [[psup_app:48660]], Lycée professionnel les Palmiers à Nice [[psup_app:48661]] ;
- deux lycées proposent les deux formules : Haubourdin (voie scolaire [[psup:45603]] et apprentissage [[psup_app:47065]]) et Cannes ([[psup:36480]] et [[psup_app:48660]]).

Ma base ne couvre l'apprentissage qu'en partie : il peut donc en exister d'autres que celles-ci.

Sur l'exemple que j'ai lu en détail, le Lycée Champlain [[psup:33625]] (public, formation sélective) :
- **24 places** (session 2025) ;
- **taux d'accès de 19 %** (session 2025) : la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — pas une probabilité d'être admis pour toi ;
- répartition des admis : **80 % de bacs professionnels** et 20 % de bacs technologiques (session 2025).

Tu cherches cette formation dans une ville ou une région en particulier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:33625] Certificat de Spécialisation - Services numériques aux organisations | Lycée Champlain | Chennevières-sur-Marne (score 0.75)
- [psup:33720] Certificat de Spécialisation - Services numériques aux organisations | Lycée Raymond Naves | Toulouse (score 0.75)
- [psup:33817] Certificat de Spécialisation - Services numériques aux organisations | Lycée Auguste Blanqui | Saint-Ouen-sur-Seine (score 0.75)
- [psup:33865] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Henri Brulle | Libourne (score 0.75)
- [psup:33872] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Ducharmoy | Saint-Claude (score 0.75)
- [psup:33910] Certificat de Spécialisation - Services numériques aux organisations | Lycée Jean ZAY | Orléans (score 0.75)
- [psup:34384] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel de Faaa | Faaa (score 0.75)
- [psup:34979] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Lumina Sophie | Schœlcher (score 0.75)
- [psup:35008] Certificat de Spécialisation - Services numériques aux organisations | Lycée du Pays de Saint Omer (LYPSO) | Saint-Omer (score 0.75)
- [psup:35010] Certificat de Spécialisation - Services numériques aux organisations | Lycée des métiers René Cassin | Strasbourg (score 0.75)
39 candidats ont le même score que le 10e, dont 29 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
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
--- sortie 3 ---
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
--- sortie 4 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "Services numériques aux organisations", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s), liste tronquée aux 50 premières
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 5 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "apprentissage": true, "intitule_contient": "Services numériques aux organisations", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s), liste tronquée aux 50 premières
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 6 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "numériques", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
44 formation(s) trouvée(s)
- [psup:15536] C.M.I - Cursus Master en Ingénierie - Informatique - Ingénierie des contenus numériques | La Rochelle Université | La Rochelle : Places : 20 places (session 2025, S1) ; Taux d'accès : 57 % (session 2025, S1)
- [psup:33625] Certificat de Spécialisation - Services numériques aux organisations | Lycée Champlain | Chennevières-sur-Marne : Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 19 % (session 2025, S1)
- [psup:33720] Certificat de Spécialisation - Services numériques aux organisations | Lycée Raymond Naves | Toulouse : Places : 20 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 17 % (session 2025, S1)
- [psup:33817] Certificat de Spécialisation - Services numériques aux organisations | Lycée Auguste Blanqui | Saint-Ouen-sur-Seine : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 55 % (session 2025, S1)
- [psup:33865] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Henri Brulle | Libourne : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 49 % (session 2025, S1)
- [psup:33872] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Ducharmoy | Saint-Claude : Places : 16 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 72 % (session 2025, S1)
- [psup:33910] Certificat de Spécialisation - Services numériques aux organisations | Lycée Jean ZAY | Orléans : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 51 % (session 2025, S1)
- [psup:34384] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel de Faaa | Faaa : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 94 % (session 2025, S1)
- [psup:34979] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Lumina Sophie | Schœlcher : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 78 % (session 2025, S1)
- [psup:35008] Certificat de Spécialisation - Services numériques aux organisations | Lycée du Pays de Saint Omer (LYPSO) | Saint-Omer : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 63 % (session 2025, S1)
- [psup:35010] Certificat de Spécialisation - Services numériques aux organisations | Lycée des métiers René Cassin | Strasbourg : Places : 14 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 47 % (session 2025, S1)
- [psup:35024] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Rene Cassin | Paris : Places : 16 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 35 % (session 2025, S1)
- [psup:36219] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Guynemer | Oloron-Sainte-Marie : Places : 14 places (session 2025, S1) ; Taux d'accès : 21 % (session 2025, S1)
- [psup:36361] Licence - Portail Sciences des systèmes communicants - Sciences numériques, informatique embarqué et objets communicants | Université de Bretagne Sud - Site de Lorient | Lorient : Places : 20 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 87 % (session 2025, S1)
- [psup:36387] Licence - Portail Sciences des systèmes communicants - Sciences numériques, informatique embarqué et objets communicants | Université de Bretagne Sud - Site de Lorient | Lorient : Places : 10 places (session 2025, S1) ; Taux d'accès : 89 % (session 2025, S1)
- [psup:36428] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Isabelle Viviani | Épinal : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 27 % (session 2025, S1)
- [psup:36429] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Jean Mace | Fameck : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 21 % (session 2025, S1)
- [psup:36457] Certificat de Spécialisation - Services numériques aux organisations | Lycée Felix Le Dantec | Lannion : Places : 16 places (session 2025, S1) ; Taux d'accès : 51 % (session 2025, S1)
- [psup:36480] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel des Coteaux | Cannes : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 27 % (session 2025, S1)
- [psup:36493] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Claret | Toulon : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 31 % (session 2025, S1)
- [psup:36809] Certificat de Spécialisation - Services numériques aux organisations | Lycée Monge | Charleville-Mézières : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 48 % (session 2025, S1)
- [psup:37710] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Saint-Jean De Montmartre | Paris : Places : 20 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 53 % (session 2025, S1)
- [psup:39114] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Le Dolmen | Poitiers : Places : 12 places (session 2025, S1) ; Taux d'accès : 65 % (session 2025, S1)
- [psup:39360] Certificat de Spécialisation - Services numériques aux organisations | LPO Nelson Mandela | Saint-Benoît : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 100 % (session 2025, S1)
- [psup:39835] DEUST - Infrastructures numériques | Université de Lille | Lille : Places : 16 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 66 % (session 2025, S1)
- [psup:41200] Certificat de Spécialisation - Services numériques aux organisations | Lycée Polyvalent Saint-Charles Sainte-Croix | Le Mans : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 100 % (session 2025, S1)
- [psup:41890] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Cevenol | Alès : Places : 13 places (session 2025, S1) ; Taux d'accès : 50 % (session 2025, S1)
- [psup:42675] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel des métiers René Cassin | Rive-de-Gier : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 51 % (session 2025, S1)
- [psup:44678] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Jean Moulin | Vincennes : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 32 % (session 2025, S1)
- [psup:45599] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Henri Senez | Hénin-Beaumont : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 45 % (session 2025, S1)
- [psup:45603] Certificat de Spécialisation - Services numériques aux organisations | Lycée Beaupré | Haubourdin : Places : 24 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 25 % (session 2025, S1)
- [psup:46354] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Lavoisier | Méru : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 23 % (session 2025, S1)
- [psup:46535] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Saint Joseph | Lyon : Places : 12 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 75 % (session 2025, S1)
- [psup:47085] Certificat de Spécialisation - Services numériques aux organisations | Lycée Saint-Nicolas | Paris : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 65 % (session 2025, S1)
- [psup:47557] Certificat de Spécialisation - Services numériques aux organisations | Lycée Antoine de Saint Exupéry | Les Avirons : Places : 15 places (session 2025, page relevée le 2026-09-25, S2) ; Taux d'accès : 94 % (session 2025, S1)
- [psup:48757] Certificat de Spécialisation - Services numériques aux organisations | Lycée professionnel Cluny Ste Suzanne | Sainte-Suzanne : Places : 15 places (session 2025, S1) ; Taux d'accès : 94 % (session 2025, S1)
- [psup_app:40135] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée Jean Renou | La Réole : Places : 10 places (session 2025, S3)
- [psup_app:40253] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée Porte-Océane | Le Havre : Places : 12 places (session 2025, S3)
- [psup_app:41751] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée Anna Rodier | Moulins : Places : 8 places (session 2025, S3)
- [psup_app:41908] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée Emmanuel Chabrier | Yssingeaux : Places : 15 places (session 2025, S3)
- [psup_app:45793] Formation professionnelle - Développeur de solutions numériques sécurisées (Bac +3) - en apprentissage | ESIEE IT Site de Pontoise CFA CCI Paris Ile-de-France | Pontoise : Places : 5 places (session 2025, S3)
- [psup_app:47065] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée Beaupré | Haubourdin : Places : 12 places (session 2025, S3)
- [psup_app:48660] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée professionnel des Coteaux | Cannes : Places : 5 places (session 2025, S3)
- [psup_app:48661] Certificat de Spécialisation - Services numériques aux organisations - en apprentissage | Lycée professionnel les Palmiers | Nice : Places : 12 places (session 2025, S3)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

## Tâche 4ffc8ec433

### Messages précédents

(aucun)

### Message de l'élève

Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?

### RÉPONSE à vérifier

Voici ce que j'ai trouvé pour le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry à Versailles [[psup:10053]].

**L'insertion publiée pour ce lycée**

Les chiffres d'insertion disponibles portent sur le **BTS Systèmes numériques (SN) option A : informatique et réseaux**, le prédécesseur du BTS CIEL option A (dernière session en 2024) — ce ne sont donc pas des chiffres du BTS CIEL, trop récent pour avoir les siens :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 47 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 45 %

Autrement dit, pour les diplômés du BTS SN de ce lycée : environ la moitié sont en emploi dans les 6 mois, et près d'un sur deux poursuit ses études. Le BTS CIEL, qui remplace le SN, n'a pas encore de chiffres propres.

**À savoir aussi**

- La version en apprentissage de ce même BTS [[psup_app:10057]] n'a pas de chiffre d'insertion publié : InserJeunes ne couvre que la voie scolaire, pas l'apprentissage.
- La formation est sélective : taux d'accès de 15 % à la session 2025 (part des candidats qui ont reçu une proposition), pour 29 places.

Si tu veux, je peux te dire quelles poursuites d'études sont possibles après ce BTS (BUT, licences, écoles d'ingénieurs...) ou quels métiers il ouvre.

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
[lire_fiche] Définitions données une fois par notion, avec la première fiche qui la porte.

[fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 29 places (session 2025, page relevée le 2026-09-25, S1) ; 29 places (session 2024, S2) ; 29 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S2) ; 20 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S5) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10057&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 10 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025

## Tâche 31a9db9290

### Messages précédents

Élève : Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?
Assistant : Voici ce que j'ai trouvé pour le BTS CIEL option A « Informatique et réseaux » du lycée Jules Ferry à Versailles.

**L'insertion publiée pour ce lycée**

Les chiffres d'insertion disponibles portent sur le **BTS Systèmes numériques (SN) option A : informatique et réseaux**, le prédécesseur du BTS CIEL option A (dernière session en 2024) — ce ne sont donc pas des chiffres du BTS CIEL, trop récent pour avoir les siens :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 47 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 45 %

Autrement dit, pour les diplômés du BTS SN de ce lycée : environ la moitié sont en emploi dans les 6 mois, et près d'un sur deux poursuit ses études. Le BTS CIEL, qui remplace le SN, n'a pas encore de chiffres propres.

**À savoir aussi**

- La version en apprentissage de ce même BTS n'a pas de chiffre d'insertion publié : InserJeunes ne couvre que la voie scolaire, pas l'apprentissage.
- La formation est sélective : taux d'accès de 15 % à la session 2025 (part des candidats qui ont reçu une proposition), pour 29 places.

Si tu veux, je peux te dire quelles poursuites d'études sont possibles après ce BTS (BUT, licences, écoles d'ingénieurs...) ou quels métiers il ouvre.

### Message de l'élève

Et pour l'option électronique et réseaux, dans le même lycée ?

### RÉPONSE à vérifier

Voici ce que j'ai trouvé pour le BTS CIEL option B « Électronique et réseaux » du lycée Jules Ferry à Versailles [[psup:10056]].

**L'insertion publiée pour ce lycée**

Les chiffres d'insertion disponibles portent sur le **BTS Systèmes numériques (SN) option B : électronique et communications**, le prédécesseur du BTS CIEL option B (dernière session en 2024) — ce ne sont donc pas des chiffres du BTS CIEL, trop récent pour avoir les siens :

- **Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 50 %
- **Insertion, taux d'emploi à 12 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 61 %
- **Insertion, poursuite d'études (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option b : electronique et communications (prédécesseur du BTS CIEL option B, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option))** : 28 %

Autrement dit, pour les diplômés du BTS SN option B de ce lycée : la moitié sont en emploi dans les 6 mois, et l'emploi progresse à 61 % à 12 mois ; en revanche, seule une petite partie poursuit ses études, contrairement à l'option A où c'était près d'un diplômé sur deux.

**À savoir aussi**

- La version en apprentissage de cette option n'a pas de chiffre d'insertion publié : InserJeunes ne couvre que la voie scolaire, pas l'apprentissage.
- La formation est sélective : taux d'accès de 31 % à la session 2025 (part des candidats qui ont reçu une proposition), pour 29 places.

Si tu hésites entre les deux options, je peux te les comparer côte à côte (admission, profils des admis, insertion).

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
[lire_fiche] Définitions données une fois par notion, avec la première fiche qui la porte.

[fiche psup:10053] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10053&typeBac=0&originePc=0
- Candidats ayant postulé : 1840 candidats (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Places : 29 places (session 2025, page relevée le 2026-09-25, S1) ; 29 places (session 2024, S2) ; 29 places (session 2023, S3). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, bac général : 7 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 43 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 50 % (session 2025, page relevée le 2026-09-25, S1). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 15 % (session 2025, S4) ; 20 % (session 2024, S2) ; 20 % (session 2023, S3). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Insertion (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a : informatique et reseaux (prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5, et annexe VI pour l'option), Lycée polyvalent Jules Ferry, S5) : taux d'emploi à 6 mois 50 % ; taux d'emploi à 12 mois 47 % ; poursuite d'études 45 %
- 21 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Existe en alternance, Candidats classés par la formation, Candidats ayant choisi d'intégrer la formation, Candidats ayant pu recevoir une proposition d'admission, Droits d'inscription annuels, Fiche publique de la session en cours, Accès des terminales (general), Accès des terminales (pro), Accès des terminales (techno), Part des admis dès l'ouverture de la phase principale, Part de boursiers, Part de filles, et 9 autres
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S3 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023 ; S4 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S5 DEPP-DARES, jeu fr-en-inserjeunes-lycee_pro-formation-fine, BTS

---

[fiche psup_app:10057] BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux - en apprentissage | spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux | Lycée Jules Ferry | Versailles (Yvelines) | Public | formation sélective | en apprentissage | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=10057&typeBac=0&originePc=0
- Insertion professionnelle : non disponible (l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés (InserJeunes lycée ne couvre que la voie scolaire)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Places : 10 places (session 2025, S1)
- 8 autres chiffres sur cette fiche (lire_fiche avec detail=true), dont : Gratuit pour l'apprenti, Texte publié par la source, Fiche publique de la session en cours, Propositions d'admission, Refus après examen du dossier, Refus faute de place, Candidats en recherche de contrat, Candidats (vœux)
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025
--- sortie 3 ---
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
