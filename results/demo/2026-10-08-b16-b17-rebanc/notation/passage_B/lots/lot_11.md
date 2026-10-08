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

## Tâche 32e9db20bc

### Messages précédents

(aucun)

### Message de l'élève

Je regarde le BUT Informatique de l'IUT de la Martinique : quels parcours et quels métiers ?

### RÉPONSE à vérifier

Voici ce que je trouve sur le BUT Informatique de l'IUT de la Martinique [[psup:35520]] (campus de Schœlcher, public, formation sélective) — c'est le seul BUT informatique du département.

**Les parcours**

Parcoursup ne publie pas les parcours ouverts par cette formation précise, donc je ne peux pas te dire lesquels sont proposés à Schœlcher : il faut vérifier sur le site de l'IUT. Le BUT informatique en général compte 4 parcours, avec les métiers auxquels chacun donne accès :

- **Réalisation d'applications : conception, développement, validation** → développeur/euse informatique [[m-abfddf92]], intégrateur/trice web [[m-a3878bc6]], testeur/euse en informatique [[m-249ab81c]]
- **Déploiement d'applications communicantes et sécurisées** → administrateur/trice de réseaux [[m-852dca6a]], analyste SOC [[m-9db4fcce]], développeur/euse informatique [[m-a833827d]], hacker éthique (pirate informatique) [[m-acc07d53]]
- **Administration, gestion et exploitation des données** → administrateur/trice de base de données [[m-1b2c2bb8]], développeur/euse informatique [[m-6530eaae]]
- **Intégration d'applications et management du système d'information** → développeur/euse informatique [[m-e774a99f]], intégrateur/trice web [[m-24468feb]]

Ces métiers sont ceux dont le BUT informatique est la formation minimale selon l'Onisep : c'est le chemin d'accès, pas une garantie d'embauche ni le devenir des diplômés.

**Quelques repères sur la formation**

- 22 places (session 2025), taux d'accès de 44 % (session 2025) — c'est la part des candidats qui ont reçu une proposition, pas tes chances personnelles
- Pas d'alternance pour cette formation (session 2025)
- L'insertion professionnelle n'est pas publiée : InserSup ne couvre pas ce diplôme pour cet établissement (effectif trop faible ou diplôme absent du dispositif)

Tu es en terminale en Martinique, ou tu envisages d'y aller ? Si tu me dis ta voie de bac et tes spécialités, je peux te dire comment tu te situes par rapport aux profils admis.

### SORTIES D'OUTIL

--- sortie 1 ---
[trouver_formation] les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :
- [psup:35520] BUT - Informatique (spécialité Informatique) | I.U.T de la Martinique | Schœlcher (score 1.0)
- [psup:10175] BUT - Informatique (spécialité Informatique) | IUT d'Amiens | Amiens (score 0.67)
- [psup:10686] BUT - Informatique (spécialité Informatique) | I.U.T du Limousin - site de Limoges | Limoges (score 0.67)
- [psup:10757] BUT - Informatique (spécialité Informatique) | I.U.T de Saint Dié - Université de Lorraine | Saint-Dié-des-Vosges (score 0.67)
- [psup:10825] BUT - Informatique (spécialité Informatique) | IUT Nord Franche-Comté - Site de Belfort | Belfort (score 0.67)
- [psup:10902] BUT - Informatique (spécialité Informatique) | I.U.T d'Orsay - Université Paris-Saclay | Gif-sur-Yvette (score 0.67)
- [psup:11236] BUT - Informatique (spécialité Informatique) | I.U.T de Villetaneuse - Université Sorbonne Paris Nord | Villetaneuse (score 0.67)
- [psup:11349] BUT - Informatique (spécialité Informatique) | I.U.T. de Montreuil | Montreuil (score 0.67)
- [psup:2032] BUT - Informatique (spécialité Informatique) | IUT Lyon1 Site de Bourg-en-Bresse | Bourg-en-Bresse (score 0.67)
- [psup:2250] BUT - Informatique (spécialité Informatique) | I.U.T Nice-Côte d'Azur | Nice (score 0.67)
47 candidats ont le même score que le 10e, dont 38 non montrés : pour les voir tous, utilise chercher_formations avec des filtres (type, commune, intitulé).
--- sortie 2 ---
[lire_fiche] [fiche psup:35520] BUT - Informatique | spécialité Informatique | I.U.T de la Martinique | Schœlcher (Martinique) | Public | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=35520&typeBac=0&originePc=0
- Existe en alternance : non (session 2025, S1). Définition : Pour une formation Parcoursup : la même formation existe aussi en apprentissage (liste dans le détail). Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 146 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
- Candidats ayant choisi d'intégrer la formation : 19 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre d'admis au bilan final (fin de procédure)
- Candidats ayant postulé : 283 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Les candidats de la phase complémentaire
- Candidats ayant pu recevoir une proposition d'admission : 123 candidats (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions envoyées ; le nombre d'admis
- CVEC : 105 euros (2026-2027, S3). Définition : CVEC (détail du coût, présent seulement quand la source le publie)
- Droits d'inscription annuels : 178 euros (2026-2027, S4). Définition : Droits d'inscription annuels (détail du coût, présent seulement quand la source le publie)
- Fiche publique de la session en cours : présente (relevé du 2026-09-25, S2). Définition : « présente » si la formation a une fiche publique de la session en cours (Parcoursup 2026, MonMaster 2026), « absente » sinon : ses chiffres sont alors ceux de la session 2025, jamais actuels
- Insertion professionnelle : non disponible (InserSup ne publie pas ce diplôme pour cet établissement (effectif trop faible ou diplôme absent du dispositif)). Définition : Taux d'emploi des diplômés (InserSup, InserJeunes), une ligne par diplôme source, dans la table insertion_ligne. Ne dit pas : La qualité de l'emploi ; le lien avec le diplôme
- Accès des terminales (general) : 62 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (pro) : 0 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Accès des terminales (techno) : 38 % (session 2025, S6). Définition : Parmi les candidats de terminale qui étaient en position de recevoir une proposition en phase principale, part de ceux de cette série. Ne dit pas : La chance d'un élève de cette série d'avoir une proposition, ni la répartition des admis
- Part des admis dès l'ouverture de la phase principale : 16 % (session 2025, S6). Définition : Part des admis qui ont accepté la proposition dès le début de la phase principale
- Part de boursiers : 38 % (session 2025, S6) ; 47 % (session 2024, S7) ; 56 % (session 2023, S8). Définition : Part de boursiers du secondaire parmi les admis néo-bacheliers (qui viennent d'avoir leur bac)
- Part de filles : 16 % (session 2025, S6) ; 19 % (session 2024, S7) ; 20 % (session 2023, S8). Définition : Part des femmes parmi les admis
- Part d'admis de la même académie : 75 % (session 2025, S6). Définition : Part des admis néo-bacheliers issus de la même académie (Paris, Créteil et Versailles réunies). Ne dit pas : Que la formation refuse les autres académies
- Part mention assez bien : 44 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention assez bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention bien : 19 % (session 2025, S6) ; 16 % (session 2024, S7) ; 17 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part sans mention : 31 % (session 2025, S6). Définition : Part des admis ayant eu leur bac sans mention, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien : 6 % (session 2025, S6) ; 0 % (session 2024, S7) ; 0 % (session 2023, S8). Définition : Part des admis ayant eu leur bac mention très bien, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part mention très bien avec félicitations : 0 % (session 2025, S6). Définition : Part des admis ayant eu leur bac mention très bien avec félicitations, parmi les admis néo-bacheliers (qui viennent d'avoir leur bac). Ne dit pas : Le niveau réel en maths
- Part de néo-bacheliers : 84 % (session 2025, S6). Définition : Libellé officiel : % d'admis néo bacheliers
- Places : 22 places (session 2025, page relevée le 2026-09-25, S2) ; 22 places (session 2024, S7) ; 22 places (session 2023, S8). Définition : Libellé officiel : capacité de l'établissement par formation. Ne dit pas : Le nombre d'admis réels, qui peut être plus haut ou plus bas
- Répartition des admis, autres diplômes : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac général : 68 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac professionnel : 0 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Répartition des admis, bac technologique : 32 % (session 2025, page relevée le 2026-09-25, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : La part parmi les néo-bacheliers seulement
- Taux d'accès : 44 % (session 2025, S6) ; 53 % (session 2024, S7) ; 47 % (session 2023, S8). Définition : la part des candidats qui ont reçu une proposition. Ne dit pas : Pas la chance d'un candidat en particulier ; pas places divisées par vœux
- Candidats en phase principale : 245 candidats (session 2024, S7) ; 271 candidats (session 2023, S8). Définition : Libellé officiel : effectif total des candidats en phase principale. Ne dit pas : Les candidats de la phase complémentaire
Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage, session 2025 ; S2 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S3 Service-Public, fiche F36520 « Droits d'inscription » (page « vérifié le 20 août 2026 »), d'après l'arrêté du 19 avril 2019 ; S4 Tableau ministériel « Montant des droits de scolarité au titre de l'année universitaire 2026-2027, établissements publics relevant du ministre chargé de l'enseignement supérieur », republié par l'Université de Reims (PDF sha256 b2b8c9c003d29331...) ; S5 MESR (SIES), jeu fr-esr-insersup (dispositif InserSup), diplômés, promos 2023 et 2024 ; S6 MESR (SIES), jeu fr-esr-parcoursup, session 2025 ; S7 MESR (SIES), jeu fr-esr-parcoursup_2024, session 2024 ; S8 MESR (SIES), jeu fr-esr-parcoursup_2023, session 2023
--- sortie 3 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "types": ["but"], "filieres": ["Informatique"], "departements": ["972"]}
1 formation(s) trouvée(s)
- [psup:35520] BUT - Informatique | I.U.T de la Martinique | Schœlcher : Places : 22 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 44 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025
--- sortie 4 ---
[metiers] Métiers de [psup:35520] BUT - Informatique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Parcoursup ne publie pas les parcours ouverts par cette formation (cartographie 2025) : métiers de chaque parcours du diplôme.
BUT informatique parcours administration, gestion et exploitation des données :
Formation minimale (Onisep) pour ces métiers :
- [[m-1b2c2bb8]] administrateur/trice de base de données (niveau d'accès au métier : bac + 3 ; sa fiche en cite 11)
- [[m-6530eaae]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
BUT informatique parcours déploiement d'applications communicantes et sécurisées :
Formation minimale (Onisep) pour ces métiers :
- [[m-852dca6a]] administrateur/trice de réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 29)
- [[m-9db4fcce]] analyste SOC (niveau d'accès au métier : bac + 3 ; sa fiche en cite 16)
- [[m-a833827d]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-acc07d53]] hacker/euse (pirate informatique) éthique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 10)
BUT informatique parcours intégration d'applications et management du système d'information :
Formation minimale (Onisep) pour ces métiers :
- [[m-e774a99f]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-24468feb]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
BUT informatique parcours réalisation d'applications : conception, développement, validation :
Formation minimale (Onisep) pour ces métiers :
- [[m-abfddf92]] développeur/euse informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 26)
- [[m-a3878bc6]] intégrateur/trice web (niveau d'accès au métier : bac + 2 ; sa fiche en cite 8)
- [[m-249ab81c]] testeur/euse en informatique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 14)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche 107b70b2dd

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un BTS CIEL option informatique et réseaux ?

### RÉPONSE à vérifier

D'après les fiches métiers de l'Onisep, le BTS cybersécurité, informatique et réseaux, électronique (CIEL) **option A « informatique et réseaux »** est la formation minimale requise pour exercer ces métiers :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2 [[m-776cd1d1]]
- **Hotliner/euse (téléassistant/e en informatique)** — niveau d'accès bac + 2 [[m-ae7b20ae]]
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2 [[m-29e672d8]]
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent [[m-c595e5cb]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-649f66f6]]

Deux précisions importantes :

- « Formation minimale » veut dire que ce BTS est le diplôme le plus bas permettant d'exercer ces métiers : il est nécessaire, mais pas toujours suffisant — certaines fiches métiers demandent en plus une expérience ou une spécialisation.
- Ce ne sont pas les métiers que font forcément les diplômés : je n'ai pas de relevé du devenir des diplômés de ce BTS, et pas de chiffre officiel de salaire pour ces métiers.

Beaucoup d'étudiants continuent aussi après un BTS (licence professionnelle, etc.) pour viser des postes plus élevés. Si tu veux, je peux te chercher les formations accessibles après ce BTS, ou les chiffres d'un BTS CIEL près de chez toi — tu es en terminale, ou tu envisages cette formation pour une autre raison ?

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

## Tâche bc571115ea

### Messages précédents

Élève : Quels métiers après un BTS CIEL option informatique et réseaux ?
Assistant : D'après les fiches métiers de l'Onisep, le BTS cybersécurité, informatique et réseaux, électronique (CIEL) **option A « informatique et réseaux »** est la formation minimale requise pour exercer ces métiers :

- **Administrateur/trice de réseaux** — niveau d'accès bac + 2
- **Hotliner/euse (téléassistant/e en informatique)** — niveau d'accès bac + 2
- **Informaticien/ne industriel/le** — niveau d'accès bac + 2
- **Technicien/ne de maintenance en informatique** — niveau d'accès bac ou équivalent
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

Deux précisions importantes :

- « Formation minimale » veut dire que ce BTS est le diplôme le plus bas permettant d'exercer ces métiers : il est nécessaire, mais pas toujours suffisant — certaines fiches métiers demandent en plus une expérience ou une spécialisation.
- Ce ne sont pas les métiers que font forcément les diplômés : je n'ai pas de relevé du devenir des diplômés de ce BTS, et pas de chiffre officiel de salaire pour ces métiers.

Beaucoup d'étudiants continuent aussi après un BTS (licence professionnelle, etc.) pour viser des postes plus élevés. Si tu veux, je peux te chercher les formations accessibles après ce BTS, ou les chiffres d'un BTS CIEL près de chez toi — tu es en terminale, ou tu envisages cette formation pour une autre raison ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)

### Message de l'élève

Et avec l'option électronique et réseaux ?

### RÉPONSE à vérifier

Avec l'**option B « électronique et réseaux »** du BTS CIEL, la formation minimale requise selon l'Onisep donne accès à ces métiers :

- **Domoticien/ne** — niveau d'accès bac + 2 [[m-c30666e0]]
- **Technicien/ne d'essais** — niveau d'accès bac + 2 [[m-680d8246]]
- **Technicien/ne intégrateur/trice électronique** — niveau d'accès bac + 2 [[m-f33cd37b]]
- **Technicien/ne télécoms et réseaux** — niveau d'accès bac + 2 [[m-acf8c090]]

Mêmes précisions que pour l'option A :

- « Formation minimale » = le diplôme le plus bas pour exercer le métier : nécessaire, mais pas toujours suffisant (certaines fiches demandent en plus expérience ou spécialisation).
- Ce n'est pas le devenir des diplômés : je n'ai pas de relevé de ce qu'ils deviennent, ni de chiffre officiel de salaire pour ces métiers.

À noter : **technicien télécoms et réseaux** est accessible par les deux options, ce qui est cohérent puisque les deux partagent le tronc commun réseaux. La vraie différence se joue sur l'électronique (domotique, essais, intégration électronique) côté option B, contre l'informatique (administration de réseaux, maintenance, support) côté option A.

Tu hésites entre les deux options, ou tu veux que je regarde les chiffres d'un BTS CIEL (taux d'accès, places) dans ta région ?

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
[metiers] Métiers de BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
BTS cybersécurité, informatique et réseaux, électronique option B électronique et réseaux :
Formation minimale (Onisep) pour ces métiers :
- [[m-c30666e0]] domoticien/ne (niveau d'accès au métier : bac + 2 ; sa fiche en cite 12)
- [[m-680d8246]] technicien/ne d'essais (niveau d'accès au métier : bac + 2 ; sa fiche en cite 18)
- [[m-f33cd37b]] technicien/ne intégrateur/trice électronique (niveau d'accès au métier : bac + 2 ; sa fiche en cite 13)
- [[m-acf8c090]] technicien/ne télécoms et réseaux (niveau d'accès au métier : bac + 2 ; sa fiche en cite 15)
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.

## Tâche a2aacb6134

### Messages précédents

(aucun)

### Message de l'élève

Avec un BUT Science des données parcours visualisation, est-ce que je peux devenir data analyst ?

### RÉPONSE à vérifier

Oui, c'est une voie reconnue vers ce métier, avec une nuance à connaître.

**Ce que disent les données officielles :**

- La fiche Onisep du métier **data analyst** indique un niveau d'accès de **bac + 3** (niveau d'études pour exercer) [[f-d4ff2533]]. Le BUT étant un diplôme bac + 3, il correspond à ce niveau.
- Le **parcours « visualisation, conception d'outils décisionnels »** du BUT Science des données est cité par le programme national du diplôme comme menant au métier de data analyst [[m-f084ec49]].
- En revanche, dans les **formations minimales** listées par la fiche Onisep du métier (6 citées, dont 2 dans ma base), on trouve le BUT Science des données **parcours « exploration et modélisation statistique »** [[m-9678ddcb]] et le **master « Science des données »** [[m-35d6cb60]] — mais pas le parcours visualisation.

**En pratique :** le parcours visualisation est donc bien présenté comme un débouché data analyst par le programme du diplôme, même si c'est le parcours exploration et modélisation statistique qu'on retrouve comme formation minimale côté Onisep. Si tu veux maximiser cette visée, tu peux aussi envisager de poursuivre après le BUT par un master Science des données, qui figure lui aussi parmi les formations minimales [[m-35d6cb60]].

Si tu cherches où faire ce BUT, dis-moi ta zone : j'ai 15 formations BUT Science des données dans ma base, je peux te les trier par ville ou par taux d'accès.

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
