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

## Tâche c8df1d52cd

### Messages précédents

(aucun)

### Message de l'élève

Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.

### RÉPONSE à vérifier

Ta licence de maths ouvre pas mal de portes. Voici ce que disent les données officielles — attention, ce sont les **conditions d'accès** aux métiers (le diplôme minimum requis), pas ce que deviennent les diplômés.

**Dès la licence (bac + 3)**

Deux métiers listent la licence de maths comme formation minimale :
- médiateur/trice scientifique [[m-99deedbe]]
- statisticien/ne [[m-4dad1eaa]]

**Via un master compatible avec ta licence**

Le ministère juge ta licence compatible avec plusieurs mentions de master, qui donnent chacune accès à des métiers :

- **Master Actuariat** [[c-59e2efbf]] : actuaire [[m-00af357c]], gestionnaire actif/passif [[m-0a889533]], souscripteur/trice [[m-609196cd]]
- **Master Mathématiques** [[c-4a3709a1]] : data scientist [[m-d8cd9c60]], biostatisticien/ne [[m-ef360f26]], ingénieur/e traitement de l'image [[m-f039d8fa]], statisticien/ne en analyse sensorielle [[m-cf3b2f38]], responsable biométrie [[m-c12f7e66]]
- **Master Mathématiques appliquées, statistique** [[c-e7c4fdac]] : actuaire [[m-ac5090d8]], architecte big data [[m-65e03a10]], ingénieur/e financier/ère [[m-47a98437]], économètre statisticien/ne [[m-9fa0cd47]], statisticien/ne industriel/le [[m-fb8e318c]], chargé/e d'études média [[m-c96fe1c8]], consultant/e web analytique [[m-2676b3d1]]
- **Master Mathématiques et applications** [[c-d2984fdd]] : cryptologue [[m-0e5c6a41]], gestionnaire de crise cyber [[m-cdabf6d8]], data scientist [[m-342b491c]], ingénieur/e financier/ère [[m-f96272e3]], statisticien/ne en géomarketing [[m-fe05b35e]]
- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) [[c-ef143d34]] : chargé/e d'études économiques [[m-95556f00]], démographe [[m-9409db94]], économètre statisticien/ne [[m-79ca6b44]]
- **Master Science des données** [[c-2cf20ffa]] : data analyst [[m-35d6cb60]], data manager [[m-dfe5ffba]], ingénieur/e machine learning [[m-00f362b6]]

**Pour enseigner les maths**

Il y a une voie par étapes : le concours externe du CAPES section mathématiques [[e-1a6a6414]], qui demande une licence, puis le master M2E mention Professeur du second degré [[e-82f7f157]], pour devenir professeur/e de maths [[m-2f8b77a7]].

En gros, ça se regroupe en trois familles : **la data et les stats**, **la finance et l'actuariat**, et **l'enseignement/la médiation**. Est-ce qu'un de ces domaines t'attire plus ? Si tu veux, je peux ensuite chercher les masters correspondants autour de Lyon.

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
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

## Tâche 4817645df8

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Ta licence de maths ouvre pas mal de portes. Voici ce que disent les données officielles — attention, ce sont les **conditions d'accès** aux métiers (le diplôme minimum requis), pas ce que deviennent les diplômés.

**Dès la licence (bac + 3)**

Deux métiers listent la licence de maths comme formation minimale :
- médiateur/trice scientifique
- statisticien/ne

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Via un master compatible avec ta licence**

Le ministère juge ta licence compatible avec plusieurs mentions de master, qui donnent chacune accès à des métiers :

- **Master Actuariat** : actuaire, gestionnaire actif/passif, souscripteur/trice
- **Master Mathématiques** : data scientist, biostatisticien/ne, ingénieur/e traitement de l'image, statisticien/ne en analyse sensorielle, responsable biométrie
- **Master Mathématiques appliquées, statistique** : actuaire, architecte big data, ingénieur/e financier/ère, économètre statisticien/ne, statisticien/ne industriel/le, chargé/e d'études média, consultant/e web analytique
- **Master Mathématiques et applications** : cryptologue, gestionnaire de crise cyber, data scientist, ingénieur/e financier/ère, statisticien/ne en géomarketing
- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) : chargé/e d'études économiques, démographe, économètre statisticien/ne
- **Master Science des données** : data analyst, data manager, ingénieur/e machine learning

**Pour enseigner les maths**

Il y a une voie par étapes : le concours externe du CAPES section mathématiques, qui demande une licence, puis le master M2E mention Professeur du second degré, pour devenir professeur/e de maths.

En gros, ça se regroupe en trois familles : **la data et les stats**, **la finance et l'actuariat**, et **l'enseignement/la médiation**. Est-ce qu'un de ces domaines t'attire plus ? Si tu veux, je peux ensuite chercher les masters correspondants autour de Lyon.

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Voici le chemin concret, étape par étape.

**Le diplôme qu'il te faut**

- Niveau d'accès au métier : bac + 5 [[f-4f467af1]].
- Formations minimales : la fiche Onisep en cite 7, dont 2 dans ma base — le master **Actuariat** [[m-00af357c]] et le master **Mathématiques appliquées, statistique** [[m-ac5090d8]].
- Ta licence de maths est jugée compatible avec ces deux mentions de master [[c-59e2efbf]] [[c-e7c4fdac]] : tu peux y candidater (ça ne garantit pas l'admission).

**Un repère utile : l'Institut des actuaires**

La fiche Onisep précise que l'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé, dont l'ENSAE, l'université Paris-Dauphine, l'ISFA de Lyon 1, l'ISUP de Paris 6, l'université de Strasbourg, l'EURIA de Brest et l'ESSEC. Comme diplômes, elle cite le diplôme d'actuaire, le diplôme de statisticien mention actuariat, ou un master mention actuariat, mathématiques appliquées-statistiques ou finance [[f-10f26de7]].

**Les masters dont la mention contient « Actuariat » (13 dans ma base)**

- **Université Claude Bernard Lyon 1** [[mm:1601962N73AH]] — 70 places (campagne en cours), 788 candidatures et taux d'accès de 18 % (campagne précédente). L'ISFA, reconnu par l'Institut des actuaires, est justement à Lyon 1.
- **Sorbonne Université** (Paris) [[mm:1900236GVS5J]] — 52 places, 1038 candidatures, taux d'accès 15 %.
- **Université Gustave Eiffel** (Marne-la-Vallée) [[mm:1501693AC6M3]] — 20 places, 712 candidatures, taux d'accès non publié sur la fiche.
- **Le Mans Université** [[mm:1703353PLUI6]] — 35 places, 288 candidatures, taux d'accès 25 %.
- **Université de Strasbourg** [[mm:1800615USYMI]] — 20 places, 181 candidatures, taux d'accès 15 %.
- **Université de Rouen Normandie** [[mm:1701990PLUI6]] — 24 places, 298 candidatures, taux d'accès 35 %.
- **Université Paris-Saclay** (M1 ISADS) [[mm:1501354GXU15]] — 18 places, 856 candidatures, taux d'accès 8 %.
- **Université de Bordeaux** [[mm:1602453XIGN6]] — 25 places, 706 candidatures, taux d'accès 8 %.
- **Université de Bretagne Occidentale** (Brest) [[mm:1702707U6ADZ]] — 30 places, 322 candidatures, taux d'accès 12 % (session 2025 ; master absent de MonMaster 2026).
- Il en existe aussi à Poitiers (Niort) et Angers ; et le master **Mathématiques appliquées, statistique** (25 formations de cette mention dans ma base) reste une voie d'accès au métier [[m-ac5090d8]].

Attention : le taux d'accès, c'est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.

**La procédure, quand tu y seras**

- La plateforme est ouverte aux personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3 ; le diplôme national de licence confère le grade de licence, qui permet de candidater en master [[mm-info-qui-peut-candidater-01]]. Concrètement, tu candidateras depuis ta licence, avant même de l'avoir obtenue.
- Les candidatures en première année des formations conduisant au diplôme national de master se déroulent via **monmaster.gouv.fr** ; le calendrier est national et vaut pour tous les établissements, et tu remplis un dossier candidat commun à toutes tes candidatures [[mm-info-plateforme-02]].
- Filet de sécurité : si tu n'as reçu aucune réponse positive à tes candidatures en première année de master, après avoir effectué au moins cinq candidatures, dans deux mentions de master distinctes, dans au moins deux établissements d'enseignement supérieur différents (s'il en existe au moins deux dans ta région académique), tu peux saisir le recteur de région académique — il doit alors te présenter trois propositions d'admission, compatibles avec ton projet et avec la licence que tu auras obtenue. Ce dispositif est réservé aux titulaires du diplôme national de licence [[mm-info-plateforme-05]].

En résumé : licence de maths → master Actuariat (idéalement dans une formation reconnue par l'Institut des actuaires) → métier d'actuaire. Tu as l'avantage d'être à Lyon, où se trouve l'ISFA. Veux-tu que je détaille la fiche du master Actuariat de Lyon 1 ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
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
--- sortie 3 ---
[metiers] Métier : actuaire.
[[f-4f467af1]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-00af357c]] master « Actuariat » (9 formations de cette mention dans ma base)
- [[m-ac5090d8]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-a7bc8039]] « Economie » ; [[c-dc5e8bfd]] « Economie et gestion » ; [[c-f5399b04]] « Economie, mathématiques » ; [[c-89446b3f]] « Informatique, mathématiques » ; [[c-59e2efbf]] « Mathématiques »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
[[f-10f26de7]] voie d'accès (texte de la fiche Onisep) : « L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé à l'Institut : l'Ensae (École nationale de la statistique et de l'administration économique) ; l'Université Paris-Dauphine ; l'Isfa (Institut de science financière et d'assurances) de Lyon 1 ; l'Isup (Institut de statistiques) de Paris 6 ; l'université de Strasbourg 1 ; l'Euria (Euro-Institut d'actuariat) de Brest ; l'Essec (École supérieure des sciences économiques et commerciales), qui propose à ses élèves une filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs. D'autres établissements préparent au métier d'actuaire en formation initiale, notamment l'Iriaf (Institut des risques industriels, assurantiels et financiers) de Poitiers, l'IMA (Institut de mathématiques appliquées) de l'UCO d'Angers, etc. Niveau bac + 5 Diplôme d'actuaire Diplôme de statisticien mention actuariat Master mention actuariat ; mention mathématiques appliquées, statistiques ; mention finance. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 4 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "mention_contient": "Actuariat"}
13 formation(s) trouvée(s)
- [mm:1501354GXU15] MATHEMATIQUES ET APPLICATIONS - M1 Ingénierie Statistique, Actuariat et Data science (ISADS) (PR1221) | Université Paris-Saclay | Versailles : Nombre de candidatures lors de la campagne précédente : 856 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1501693AC6M3] ACTUARIAT | Université Gustave Eiffel | MARNE-LA-VALLÉE CEDEX : Nombre de candidatures lors de la campagne précédente : 712 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1601962N73AH] ACTUARIAT | Université Claude Bernard - Lyon 1 | Lyon : Nombre de candidatures lors de la campagne précédente : 788 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 70 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 18 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1602453XIGN6] MATHEMATIQUES APPLIQUEES, STATISTIQUE - Ingénierie des risques économiques et financiers - Finance, Actuariat, Economic Risks and Data Science | Université de Bordeaux | Pessac : Nombre de candidatures lors de la campagne précédente : 706 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1701990PLUI6] ACTUARIAT - Actuariat et Ingénierie Mathématique pour l'Assurance et la Finance | Université de Rouen Normandie | Saint-Étienne-du-Rouvray : Nombre de candidatures lors de la campagne précédente : 298 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 24 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 35 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292T5RGM] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en  formation initiale | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 59 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 10 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 64 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292TH74M] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en alternance | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 243 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1702707U6ADZ] ACTUARIAT | Université de Bretagne Occidentale | Brest : Nombre de candidatures lors de la campagne précédente : 322 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 30 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 12 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
- [mm:1703353WK73P] ACTUARIAT | Le Mans Université | Le Mans : Nombre de candidatures lors de la campagne précédente : 288 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 35 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 25 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800330J63DA] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 361 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 6 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : non disponible (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, taux d'accès non affiché pour un master en alternance (règle de la page))
- [mm:1800330JW8FP] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 421 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 23 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800615USYMI] ACTUARIAT | Université de Strasbourg | Strasbourg : Nombre de candidatures lors de la campagne précédente : 181 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900236GVS5J] ACTUARIAT | Sorbonne Université | Paris : Nombre de candidatures lors de la campagne précédente : 1038 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 52 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-mon_master, session 2025
--- sortie 5 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Quand et comment un étudiant en licence candidat-t-il à un master sur MonMaster ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-plateforme-02]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Mon Master permet de candidater en première année de master
Depuis la rentrée universitaire 2023, les candidatures en première année des formations conduisant au diplôme national de master (DNM) se déroulent via la plateforme monmaster.gouv.fr. Cette plateforme remplace les plateformes existant auparavant (comme e-candidat par exemple) et les modalités de candidature précédentes.

le calendrier est national et vaut pour tous les établissements ;
vous remplissez un dossier candidat commun à toutes vos candidatures ;

[[mm-info-qui-peut-candidater-01]] MonMaster, « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Qui peut candidater sur Mon Master ?
La plateforme de candidature est ouverte à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3.

Certains diplômes de niveau bac+3 bénéficient d'une reconnaissance nationale : c'est le cas du diplôme national de licence (DNL), et de la licence professionnelle ou du BUT, qui confèrent le grade de licence. Un certain nombre d'établissements proposent également des diplômes qui confèrent le grade de licence (IEP, certaines écoles d'ingénieurs, de journalisme et de commerce).

Les diplômes conférant le grade de licence permettent de candidater en master.

Certains diplômes ne bénéficiant pas de cette reconnaissance par l'État peuvent permettre de candidater en master : cette appréciation est alors à la main de l'établissement, qui peut choisir ou non de retenir la candidature.

[[mm-info-plateforme-05]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Le droit à la poursuite d’études et la saisine du recteur de région académique
- n’avoir reçu aucune réponse positive à ses candidatures en première année de master.

- avoir effectué au moins cinq candidatures, dans deux mentions de master distinctes, dans au moins deux établissements d’enseignement supérieur différents, s’il existe au moins deux établissements dans sa région académique.

Le recteur doit alors lui présenter trois propositions d’admission, compatibles avec son projet et avec la licence qu’il a obtenue.

Vous pouvez consulter la liste des régions académiques et des académies, ainsi que la liste des établissements par région académique ici.

À noter : seuls les étudiants titulaires d’un diplôme nationale de licence sont éligibles à ce dispositif. Les étudiants titulaires d’un autre diplôme national (licence professionnelle, BUT), d’un diplôme conférant le grade de licence ou d’autres types de diplômes de niveau bac+3 ne pourront pas saisir le recteur de région académique.

[[mm-info-saisine-04]] MonMaster, « La saisine du recteur — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de saisine du recteur
Constituer votre dossier en déposant :
La preuve de l’obtention de votre diplôme national de licence (diplôme ou, à défaut, attestation de réussite au diplôme) ;
Les relevés de notes de vos trois années de licence ;
Votre CV.

Si vous avez candidaté en master via Mon Master, toutes les attestations de refus obtenues via la plateforme seront automatiquement ajoutées à votre dossier de saisine.

Si vous avez obtenu des attestations de refus pour des candidatures en master effectuées en dehors de Mon Master, vous pouvez les déposer dans votre dossier.

Vous devez également renseigner quatre champs qui vous permettent d'expliciter vos motivations pour rentrer en master.

## Tâche a98ebac5da

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

Devenir actuaire, c'est viser un niveau **bac + 5** [[f-4f467af1]]. Voici le parcours le plus courant depuis le bac.

## Le chemin classique : licence puis master

**1. Une licence en 3 ans** (180 crédits, à l'université) [[esr-licence-46163-01]]. Pour viser l'actuariat, les licences utiles sont celles en maths ou en économie. Le ministère juge compatibles avec le master Actuariat, entre autres : « Mathématiques », « Économie, mathématiques », « Économie et gestion », « Économie », « Informatique, mathématiques » [[c-59e2efbf]] [[c-f5399b04]] [[c-dc5e8bfd]] [[c-a7bc8039]] [[c-89446b3f]]. L'entrée en licence se fait via Parcoursup, la plateforme nationale d'inscription en 1re année du supérieur [[sp-parcoursup-f23476-01]].

**2. Un master Actuariat en 2 ans.** La fiche Onisep du métier cite comme formations minimales le diplôme d'actuaire, le diplôme de statisticien mention actuariat, ou un master mention actuariat, mathématiques appliquées/statistiques, ou finance [[f-10f26de7]]. Dans ma base, il y a 9 masters Actuariat et 25 masters « Mathématiques appliquées, statistique » [[m-00af357c]] [[m-ac5090d8]]. Les candidatures en 1re année de master passent par la plateforme nationale MonMaster, avec un dossier commun à toutes tes candidatures [[mm-info-plateforme-02]] ; elle est ouverte aux titulaires d'un diplôme bac+3 conférant le grade de licence, dont la licence et le BUT [[mm-info-qui-peut-candidater-01]].

Quelques masters Actuariat pour te donner une idée (taux d'accès = part des candidats ayant reçu une proposition, jusqu'au rang du dernier appelé, campagne précédente) :
- Actuariat, Sorbonne Université (Paris) : 52 places, taux d'accès 15 % [[mm:1900236GVS5J]]
- Actuariat, Université Lyon 1 : 70 places, taux d'accès 18 % [[mm:1601962N73AH]]
- Actuariat, Université de Strasbourg : 20 places, taux d'accès 15 % [[mm:1800615USYMI]]
- Actuariat, Université de Bretagne Occidentale (Brest) : 30 places, taux d'accès 12 % (session 2025) [[mm:1702707U6ADZ]]

## L'autre voie : les écoles reconnues par l'Institut des actuaires

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'Ensae, l'Université Paris-Dauphine, l'Isfa (Lyon 1), l'Isup (Paris 6), l'université de Strasbourg 1, l'Euria (Brest), et l'Essec via sa filière actuariat-assurance [[f-10f26de7]]. On y entre généralement après une classe préparatoire ou une licence, selon l'école.

## En résumé

Le parcours le plus direct : **licence de maths (ou éco-maths) → master Actuariat**, soit 5 ans après le bac. Les maths sont le cœur du métier : si tu es en terminale générale, les spécialités mathématiques (idéalement maths expertes) sont quasi indispensables.

Tu es en terminale ou déjà dans le supérieur ? Et as-tu une idée de la région où tu voudrais étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métier : actuaire.
[[f-4f467af1]] niveau d'accès (fiche Onisep) : bac + 5.
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-00af357c]] master « Actuariat » (9 formations de cette mention dans ma base)
- [[m-ac5090d8]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-a7bc8039]] « Economie » ; [[c-dc5e8bfd]] « Economie et gestion » ; [[c-f5399b04]] « Economie, mathématiques » ; [[c-89446b3f]] « Informatique, mathématiques » ; [[c-59e2efbf]] « Mathématiques »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
[[f-10f26de7]] voie d'accès (texte de la fiche Onisep) : « L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé à l'Institut : l'Ensae (École nationale de la statistique et de l'administration économique) ; l'Université Paris-Dauphine ; l'Isfa (Institut de science financière et d'assurances) de Lyon 1 ; l'Isup (Institut de statistiques) de Paris 6 ; l'université de Strasbourg 1 ; l'Euria (Euro-Institut d'actuariat) de Brest ; l'Essec (École supérieure des sciences économiques et commerciales), qui propose à ses élèves une filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs. D'autres établissements préparent au métier d'actuaire en formation initiale, notamment l'Iriaf (Institut des risques industriels, assurantiels et financiers) de Poitiers, l'IMA (Institut de mathématiques appliquées) de l'UCO d'Angers, etc. Niveau bac + 5 Diplôme d'actuaire Diplôme de statisticien mention actuariat Master mention actuariat ; mention mathématiques appliquées, statistiques ; mention finance. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.
--- sortie 2 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "mention_contient": "actuariat"}
13 formation(s) trouvée(s)
- [mm:1501354GXU15] MATHEMATIQUES ET APPLICATIONS - M1 Ingénierie Statistique, Actuariat et Data science (ISADS) (PR1221) | Université Paris-Saclay | Versailles : Nombre de candidatures lors de la campagne précédente : 856 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 18 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1501693AC6M3] ACTUARIAT | Université Gustave Eiffel | MARNE-LA-VALLÉE CEDEX : Nombre de candidatures lors de la campagne précédente : 712 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1601962N73AH] ACTUARIAT | Université Claude Bernard - Lyon 1 | Lyon : Nombre de candidatures lors de la campagne précédente : 788 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 70 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 18 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1602453XIGN6] MATHEMATIQUES APPLIQUEES, STATISTIQUE - Ingénierie des risques économiques et financiers - Finance, Actuariat, Economic Risks and Data Science | Université de Bordeaux | Pessac : Nombre de candidatures lors de la campagne précédente : 706 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 8 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1701990PLUI6] ACTUARIAT - Actuariat et Ingénierie Mathématique pour l'Assurance et la Finance | Université de Rouen Normandie | Saint-Étienne-du-Rouvray : Nombre de candidatures lors de la campagne précédente : 298 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 24 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 35 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292T5RGM] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en  formation initiale | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 59 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 10 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 64 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1702292TH74M] MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES -MIASHS - Ingénierie de la donnée et actuariat-finance en alternance | Facultés libres de l'Ouest | Angers : Nombre de candidatures lors de la campagne précédente : 243 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 25 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : non disponible (campagne précédente, relevé du 2026-09-25, la fiche publique n'affiche pas ce chiffre pour ce master)
- [mm:1702707U6ADZ] ACTUARIAT | Université de Bretagne Occidentale | Brest : Nombre de candidatures lors de la campagne précédente : 322 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 30 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : 12 % (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2)
- [mm:1703353WK73P] ACTUARIAT | Le Mans Université | Le Mans : Nombre de candidatures lors de la campagne précédente : 288 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 35 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 25 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800330J63DA] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 361 candidatures (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Capacité d'accueil : non disponible (master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025) ; 6 places (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, S2) ; Taux d'accès : non disponible (session 2025 ; master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page, taux d'accès non affiché pour un master en alternance (règle de la page))
- [mm:1800330JW8FP] ACTUARIAT - SARADS | Université de Poitiers | Niort : Nombre de candidatures lors de la campagne précédente : 421 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 23 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1800615USYMI] ACTUARIAT | Université de Strasbourg | Strasbourg : Nombre de candidatures lors de la campagne précédente : 181 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 20 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
- [mm:1900236GVS5J] ACTUARIAT | Sorbonne Université | Paris : Nombre de candidatures lors de la campagne précédente : 1038 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 52 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 15 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-mon_master, session 2025
--- sortie 3 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["actuariat"]}
--- sortie 4 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Comment s'inscrire en licence après le bac (Parcoursup) et comment candidater à un master après la licence (MonMaster) ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-qui-peut-candidater-01]] MonMaster, « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Qui peut candidater sur Mon Master ?
La plateforme de candidature est ouverte à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3.

Certains diplômes de niveau bac+3 bénéficient d'une reconnaissance nationale : c'est le cas du diplôme national de licence (DNL), et de la licence professionnelle ou du BUT, qui confèrent le grade de licence. Un certain nombre d'établissements proposent également des diplômes qui confèrent le grade de licence (IEP, certaines écoles d'ingénieurs, de journalisme et de commerce).

Les diplômes conférant le grade de licence permettent de candidater en master.

Certains diplômes ne bénéficiant pas de cette reconnaissance par l'État peuvent permettre de candidater en master : cette appréciation est alors à la main de l'établissement, qui peut choisir ou non de retenir la candidature.

[[sp-parcoursup-f23476-01]] Service-public.fr, « Parcoursup | Service Public », relevé le 2026-09-27, permanent, en vigueur
Élèves et étudiants concernés par Parcoursup
Vous devez utiliser Parcoursup pour vous inscrire en 1re année d'études supérieures si vous êtes dans l'une des situations suivantes :

Vous préparez le bac (général, technologique, professionnel) en candidat libre, dans un lycée public ou privé en France, en Europe ou dans un lycée de l'Agence française pour l'enseignement français à l'étranger (Agence française pour l'enseignement français à l'étranger - AEFE)
Vous préparez un diplôme de fin d'études secondaires étranger (diplôme équivalent au bac)
Vous êtes en 1re année d'enseignement supérieur et vous voulez vous réorienter (dans le même ou dans un autre établissement) pour la prochaine rentrée
Vous avez le bac ou un diplôme de fin d'études secondaires étranger et vous voulez reprendre vos études.

[[mm-info-plateforme-02]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Mon Master permet de candidater en première année de master
Depuis la rentrée universitaire 2023, les candidatures en première année des formations conduisant au diplôme national de master (DNM) se déroulent via la plateforme monmaster.gouv.fr. Cette plateforme remplace les plateformes existant auparavant (comme e-candidat par exemple) et les modalités de candidature précédentes.

le calendrier est national et vaut pour tous les établissements ;
vous remplissez un dossier candidat commun à toutes vos candidatures ;

[[esr-licence-46163-01]] Ministère de l'Enseignement supérieur, « La licence | enseignementsup-recherche.gouv.fr », relevé le 2026-09-27, permanent, en vigueur
Trois années d’études après le baccalauréat
La licence est un diplôme national de l’enseignement supérieur qui se prépare en six semestres à l’université. La licence valide l’obtention de 180 crédits E.C.T.S.

La délivrance du diplôme donne lieu à la délivrance conjointe d’un supplément au diplôme qui décrit les compétences associées à la licence obtenue.

Le diplôme de licence prépare à la fois à la poursuite d’études et à l’insertion professionnelle. Il atteste l’acquisition d’un socle de compétences diversifiées : des compétences disciplinaires, préprofessionnelles, transversales et linguistiques. Ces compétences sont précisées pour chaque mention dans les référentiels de compétences en licence.

La licence permet de solliciter une inscription en cursus master.

## Tâche 475446962e

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

Voici les métiers auxquels un master Mathématiques appliquées, statistique donne accès : ce sont les métiers pour lesquels l'Onisep indique ce master comme formation minimale requise — autrement dit, ce diplôme est le chemin d'entrée vers ces métiers, sans que je puisse te dire ce que les diplômés deviennent réellement.

**Métiers accessibles avec ce master comme formation minimale :**

- **Actuaire** [[m-ac5090d8]] (niveau d'accès : bac + 5)
- **Architecte big data (mégadonnées)** [[m-039a9a23]]... pardon : [[m-65e03a10]] (niveau d'accès : bac + 5)
- **Biostatisticien/ne** [[m-039a9a23]] (niveau d'accès : bac + 5)
- **Chargé/e d'études média** [[m-c96fe1c8]] (niveau d'accès : bac + 5)
- **Data scientist (experte en mégadonnées)** [[m-8960ffbb]] (niveau d'accès : bac + 5)
- **Ingénieur/e financier/ère** [[m-47a98437]] (niveau d'accès : bac + 5)
- **Responsable des produits structurés actions** [[m-6b5f2601]] (niveau d'accès : bac + 5)
- **Statisticien/ne en analyse sensorielle** [[m-edd4ef43]] (niveau d'accès : bac + 5)
- **Statisticien/ne industriel/le** [[m-fb8e318c]] (niveau d'accès : bac + 5)
- **Économètre statisticien/ne** [[m-9fa0cd47]] (niveau d'accès : bac + 5)

Pour certains métiers, le niveau d'accès officiel est plus bas (bac + 3), mais le master reste une formation qui y mène :
- **Consultant/e web analytique** [[m-2676b3d1]] (niveau d'accès : bac + 3)
- **Data manager (gestionnaire des données)** [[m-2c3d0c6e]] (niveau d'accès : bac + 3)
- **Statisticien/ne** [[m-fe931367]] (niveau d'accès : bac + 3)

**Une autre voie possible :** après ce master, tu peux aussi viser un **doctorat en mathématiques** [[e-177ccfcd]], qui mène au métier d'**enseignant/e-chercheur/euse** [[m-35ff1f8c]].

Deux précisions importantes :
- « Formation minimale » veut dire que le diplôme est nécessaire pour exercer, mais pas toujours suffisant : certaines fiches métiers demandent en plus une expérience, un concours ou une spécialisation. Si un métier t'intéresse, dis-le-moi et je te détaille ses étapes.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Tu veux que je creuse un métier en particulier, ou que je cherche les masters Mathématiques appliquées, statistique disponibles dans une zone qui t'intéresse ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métiers de master Mathématiques appliquées, statistique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Master Mathématiques appliquées, statistique :
Formation minimale (Onisep) pour ces métiers :
- [[m-ac5090d8]] actuaire (niveau d'accès : bac + 5 ; sa fiche en cite 7)
- [[m-65e03a10]] architecte big data (mégadonnées) (niveau d'accès : bac + 5 ; sa fiche en cite 11)
- [[m-039a9a23]] biostatisticien/ne (niveau d'accès : bac + 5 ; sa fiche en cite 3)
- [[m-c96fe1c8]] chargé/e d'études média (niveau d'accès : bac + 5 ; sa fiche en cite 10)
- [[m-2676b3d1]] consultant/e web analytique (niveau d'accès : bac + 3 ; sa fiche en cite 7)
- [[m-2c3d0c6e]] data manager (gestionnaire des données) (niveau d'accès : bac + 3 ; sa fiche en cite 9)
- [[m-8960ffbb]] data scientist (experte en mégadonnées) (niveau d'accès : bac + 5 ; sa fiche en cite 22)
- [[m-47a98437]] ingénieur/e financier/ère (niveau d'accès : bac + 5 ; sa fiche en cite 13)
- [[m-6b5f2601]] responsable des produits structurés actions (niveau d'accès : bac + 5 ; sa fiche en cite 15)
- [[m-fe931367]] statisticien/ne (niveau d'accès : bac + 3 ; sa fiche en cite 12)
- [[m-edd4ef43]] statisticien/ne en analyse sensorielle (niveau d'accès : bac + 5 ; sa fiche en cite 8)
- [[m-fb8e318c]] statisticien/ne industriel/le (niveau d'accès : bac + 5 ; sa fiche en cite 6)
- [[m-9fa0cd47]] économètre statisticien/ne (niveau d'accès : bac + 5 ; sa fiche en cite 9)
Accès par étapes (dans l'ordre) :
[[e-177ccfcd]] Doctorat en mathématiques ; puis [[m-35ff1f8c]] métier : enseignant/e-chercheur/euse.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
