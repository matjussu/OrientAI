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

## Tâche 1176c3bb16

### Messages précédents

(aucun)

### Message de l'élève

Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.

### RÉPONSE à vérifier

Voici ce qu'ouvre ta licence, d'après les conditions d'accès officielles (Onisep, ministère). Attention : ce sont les diplômes minimums pour exercer ces métiers, pas un relevé de ce que deviennent les diplômés.

**Dès la licence (bac +3)**
La licence Mathématiques est la formation minimale pour deux métiers : médiateur/trice scientifique [[m-99deedbe]] et statisticien/ne [[m-4dad1eaa]].

**Après un master**
Ta licence est jugée compatible avec 25 masters dans ma base. Voici les 8 qui sont la formation minimale de métiers identifiés :

- **Mathématiques appliquées, statistique** : data scientist [[m-8960ffbb]], statisticien/ne [[m-fe931367]], biostatisticien/ne [[m-039a9a23]], économètre statisticien/ne [[m-9fa0cd47]], ingénieur/e financier/ère [[m-47a98437]]
- **Science des données** : data analyst [[m-35d6cb60]], data manager [[m-dfe5ffba]], data scientist [[m-64505320]], ingénieur/e machine learning [[m-00f362b6]]
- **Actuariat** : actuaire [[m-00af357c]], gestionnaire actif/passif [[m-0a889533]], souscripteur/trice [[m-609196cd]]
- **Informatique** : parmi une trentaine de métiers, développeur/euse informatique [[m-64b4783e]], chef/fe de projet informatique [[m-50e4fc6c]], ingénieur/e système [[m-7c1e4498]], ingénieur/e télécoms et réseaux [[m-dc30c22a]]
- **Cybersécurité** : cryptologue [[m-7f2141aa]], analyste SOC [[m-d9f6e3dd]], architecte en cybersécurité [[m-a674ddea]]
- **Mathématiques** : data scientist [[m-d8cd9c60]], biostatisticien/ne [[m-ef360f26]], médiateur/trice scientifique [[m-f4ee11f7]]
- **Mathématiques et applications** : cryptologue [[m-0e5c6a41]], statisticien/ne industriel/le [[m-26862647]], statisticien/ne en géomarketing [[m-fe05b35e]]
- **MIASHS (maths et info appliquées aux sciences humaines et sociales)** : démographe [[m-9409db94]], chargé/e d'études économiques [[m-95556f00]], économètre statisticien/ne [[m-79ca6b44]]

**Pour enseigner les maths**
La voie reliée à ta licence est celle des mathématiques : elle passe par le concours externe du CAPES section mathématiques, qui demande une licence [[e-1a6a6414]], puis le master M2E mention Professeur du second degré [[e-82f7f157]], pour le métier de professeur/e de maths ou de physique-chimie [[m-2f8b77a7]] — la voie reliée ici est uniquement celle des mathématiques, pas celle de la physique-chimie.

En résumé, les grandes familles qui s'ouvrent à toi : la donnée et la statistique, l'actuariat et la finance, l'informatique et la cybersécurité, et l'enseignement des maths.

Tu veux que je détaille un métier en particulier (ses étapes, ses concours), ou que je te liste les 25 masters compatibles avec ta licence ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
[metiers] Métiers de licence Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-99deedbe]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
- [[m-4dad1eaa]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 25 dans ma base ; les 8 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 25 sont dans l'outil suites :
- [[c-59e2efbf]] master « Actuariat » : [[m-00af357c]] actuaire ; [[m-0a889533]] gestionnaire actif/passif ; [[m-609196cd]] souscripteur/trice
- [[c-840652d6]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-4878fca2]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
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

## Tâche f7a0b27580

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Voici ce qu'ouvre ta licence, d'après les conditions d'accès officielles (Onisep, ministère). Attention : ce sont les diplômes minimums pour exercer ces métiers, pas un relevé de ce que deviennent les diplômés.

**Dès la licence (bac +3)**
La licence Mathématiques est la formation minimale pour deux métiers : médiateur/trice scientifique et statisticien/ne.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Après un master**
Ta licence est jugée compatible avec 25 masters dans ma base. Voici les 8 qui sont la formation minimale de métiers identifiés :

- **Mathématiques appliquées, statistique** : data scientist, statisticien/ne, biostatisticien/ne, économètre statisticien/ne, ingénieur/e financier/ère
- **Science des données** : data analyst, data manager, data scientist, ingénieur/e machine learning
- **Actuariat** : actuaire, gestionnaire actif/passif, souscripteur/trice
- **Informatique** : parmi une trentaine de métiers, développeur/euse informatique, chef/fe de projet informatique, ingénieur/e système, ingénieur/e télécoms et réseaux
- **Cybersécurité** : cryptologue, analyste SOC, architecte en cybersécurité
- **Mathématiques** : data scientist, biostatisticien/ne, médiateur/trice scientifique
- **Mathématiques et applications** : cryptologue, statisticien/ne industriel/le, statisticien/ne en géomarketing
- **MIASHS (maths et info appliquées aux sciences humaines et sociales)** : démographe, chargé/e d'études économiques, économètre statisticien/ne

**Pour enseigner les maths**
La voie reliée à ta licence est celle des mathématiques : elle passe par le concours externe du CAPES section mathématiques, qui demande une licence, puis le master M2E mention Professeur du second degré, pour le métier de professeur/e de maths ou de physique-chimie — la voie reliée ici est uniquement celle des mathématiques, pas celle de la physique-chimie.

En résumé, les grandes familles qui s'ouvrent à toi : la donnée et la statistique, l'actuariat et la finance, l'informatique et la cybersécurité, et l'enseignement des maths.

Tu veux que je détaille un métier en particulier (ses étapes, ses concours), ou que je te liste les 25 masters compatibles avec ta licence ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Concrètement, voici le chemin vers le métier d'actuaire, d'après la fiche officielle.

**Le niveau requis**
Le niveau d'accès au métier est bac + 5 [[f-4f467af1]].

**Les formations minimales**
La fiche Onisep cite 7 formations minimales, dont 2 dans ma base : le master Actuariat (9 formations de cette mention dans ma base) [[m-00af357c]] et le master Mathématiques appliquées, statistique (25 formations) [[m-ac5090d8]]. Ta licence de Mathématiques est justement l'une des licences compatibles avec ces deux masters [[c-59e2efbf]] [[c-e7c4fdac]] — c'est-à-dire qu'elle te permet d'y candidater, sans garantir l'admission.

**Le statut d'actuaire**
L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'Ensae, Paris-Dauphine, l'Isfa de Lyon 1, l'Isup de Paris 6, l'université de Strasbourg 1, l'Euria de Brest, et l'Essec (filière actuariat-assurance en partenariat avec l'Isup et le Collège des ingénieurs) [[f-10f26de7]]. D'autres établissements préparent aussi au métier, comme l'Iriaf de Poitiers ou l'IMA de l'UCO d'Angers [[f-10f26de7]].

Point qui t'intéresse directement : **l'Isfa (Institut de science financière et d'assurances) est à Lyon 1** [[f-10f26de7]] — tu es donc dans la ville d'une des formations reconnues par l'Institut des actuaires.

Les diplômes cités par la fiche pour exercer : diplôme d'actuaire, diplôme de statisticien mention actuariat, ou master mention actuariat, mathématiques appliquées-statistiques, ou finance [[f-10f26de7]].

Je n'ai pas de chiffre officiel de salaire pour ce métier.

Tu veux que je cherche les masters Actuariat et Maths appliquées-statistique accessibles autour de Lyon, avec leurs chiffres (places, taux d'accès) ?

### SORTIES D'OUTIL

--- sortie 1 ---
[mettre_a_jour_profil] Profil enregistré : {"statut": "etudiant", "niveau_actuel": "bac+1", "commune": "Lyon", "interets": ["mathématiques"], "code_insee": "69123"}
--- sortie 2 ---
[metiers] Métiers de licence Mathématiques : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Licence Mathématiques :
Formation minimale (Onisep) pour ces métiers :
- [[m-99deedbe]] médiateur/trice scientifique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 17)
- [[m-4dad1eaa]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
Masters compatibles avec cette licence (MESR, arrêté du 29/06/2026) : 25 dans ma base ; les 8 ci-dessous sont la formation minimale (Onisep) de métiers reliés, avec ces métiers ; les 25 sont dans l'outil suites :
- [[c-59e2efbf]] master « Actuariat » : [[m-00af357c]] actuaire ; [[m-0a889533]] gestionnaire actif/passif ; [[m-609196cd]] souscripteur/trice
- [[c-840652d6]] master « Cybersécurité » : [[m-d9f6e3dd]] analyste SOC ; [[m-a674ddea]] architecte en cybersécurité ; [[m-7f2141aa]] cryptologue ; [[m-b124ebc6]] délégué/ée à la protection des données (data protection officer) ; [[m-d155afde]] expert/e en sécurité informatique ; [[m-1bce95e6]] gestionnaire de crise cyber
- [[c-4878fca2]] master « Informatique » : [[m-07ca0abd]] administrateur/trice de logiciels de laboratoire ; [[m-5f0f3e7d]] architecte big data (mégadonnées) ; [[m-92c8a91f]] architecte des systèmes d'information ; [[m-cb2a0df1]] architecte produit industriel ; [[m-0acc45fc]] architecte web ; [[m-c18bbf6c]] chargé/e des méthodes outils et qualité en informatique ; [[m-89333247]] chef/fe de produit technique en informatique ; [[m-50e4fc6c]] chef/fe de projet informatique ; [[m-18c7ba9d]] chef/fe de projet web-mobile ; [[m-c44e2ed4]] consultant/e SaaS (logiciel à la demande) ; [[m-004fbab0]] consultant/e informatique ; [[m-64b4783e]] développeur/euse informatique ; [[m-e6323c11]] expert/e en sécurité informatique ; [[m-dfa62fd8]] formateur/trice en informatique ; [[m-e8b43956]] gestionnaire de parc informatique ; [[m-074fc45e]] informaticien/ne industriel/le ; [[m-610bf4f7]] ingénieur/e financier/ère ; [[m-8ba8e8e2]] ingénieur/e logiciel ; [[m-d144ea3a]] ingénieur/e machine learning (apprentissage automatique) ; [[m-4fc8e4a7]] ingénieur/e réalité virtuelle ; [[m-b2f60382]] ingénieur/e support ; [[m-7c1e4498]] ingénieur/e système ; [[m-956f53dc]] ingénieur/e systèmes embarqués ; [[m-31f83304]] ingénieur/e technico-commercial/e ; [[m-2c64024b]] ingénieur/e traitement de l'image ; [[m-dc30c22a]] ingénieur/e télécoms et réseaux ; [[m-755fb102]] ingénieur/e études et développement en logiciels de simulation ; [[m-1c463521]] product owner (responsable de produit numérique) ; [[m-74d4f85b]] spécialiste de l'accessibilité numérique ; [[m-ced07439]] testeur/euse en informatique ; [[m-9bbd6b56]] webmestre (administrateur/trice de site)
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
[[f-4f467af1]] niveau d'accès au métier (fiche Onisep) : bac + 5 (niveau d'études pour exercer, pas pour entrer en formation).
Formation minimale (Onisep) : la fiche Onisep cite 7 formations minimales, dont 2 dans ma base ; liste limitée :
- [[m-00af357c]] master « Actuariat » (9 formations de cette mention dans ma base)
- [[m-ac5090d8]] master « Mathématiques appliquées, statistique » (25 formations de cette mention dans ma base)
Licences compatibles avec ces masters (MESR, arrêté du 29/06/2026) :
- master « Actuariat » (l'arrêté cite 10 licences compatibles, dont 5 dans ma base ; liste limitée) : [[c-a7bc8039]] « Economie » ; [[c-dc5e8bfd]] « Economie et gestion » ; [[c-f5399b04]] « Economie, mathématiques » ; [[c-89446b3f]] « Informatique, mathématiques » ; [[c-59e2efbf]] « Mathématiques »
- master « Mathématiques appliquées, statistique » (l'arrêté cite 12 licences compatibles, dont 9 dans ma base ; liste limitée) : [[c-7a254b0d]] « Economie » ; [[c-9a9def9e]] « Economie et gestion » ; [[c-26b53117]] « Economie, mathématiques » ; [[c-c47da3ca]] « Informatique, mathématiques » ; [[c-e7c4fdac]] « Mathématiques » ; [[c-2ad9395d]] « Mathématiques et informatique appliquées aux sciences humaines et sociales » ; [[c-1733ac6e]] « Mathématiques, physique et sciences pour l'ingénieur » ; [[c-ce7f10ad]] « Mathématiques, physique, chimie, informatique » ; [[c-d7a965e6]] « Mathématiques, sciences de la vie »
[[f-10f26de7]] voie d'accès (texte de la fiche Onisep) : « L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé à l'Institut : l'Ensae (École nationale de la statistique et de l'administration économique) ; l'Université Paris-Dauphine ; l'Isfa (Institut de science financière et d'assurances) de Lyon 1 ; l'Isup (Institut de statistiques) de Paris 6 ; l'université de Strasbourg 1 ; l'Euria (Euro-Institut d'actuariat) de Brest ; l'Essec (École supérieure des sciences économiques et commerciales), qui propose à ses élèves une filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs. D'autres établissements préparent au métier d'actuaire en formation initiale, notamment l'Iriaf (Institut des risques industriels, assurantiels et financiers) de Poitiers, l'IMA (Institut de mathématiques appliquées) de l'UCO d'Angers, etc. Niveau bac + 5 Diplôme d'actuaire Diplôme de statisticien mention actuariat Master mention actuariat ; mention mathématiques appliquées, statistiques ; mention finance. »
Salaire : je n'ai pas de chiffre officiel de salaire pour ce métier.

## Tâche 801f94c8ec

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

Devenir actuaire, c'est viser un niveau **bac + 5** : c'est le niveau d'accès au métier selon la fiche Onisep [[f-4f467af1]]. Voici le parcours classique depuis le bac.

## Les formations qui mènent au métier

La fiche Onisep cite 7 formations minimales, dont 2 dans ma base : le master « Actuariat » [[m-00af357c]] et le master « Mathématiques appliquées, statistique » [[m-ac5090d8]]. Elle précise aussi que l'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'Ensae, l'université Paris-Dauphine, l'Isfa (Lyon 1), l'Isup (Paris 6), l'université de Strasbourg 1, l'Euria (Brest), l'Essec [[f-10f26de7]].

## Étape 1 : une licence maths ou éco-maths (3 ans)

Pour candidater à un master Actuariat, l'arrêté du ministère cite 10 licences compatibles, dont 5 dans ma base : « Mathématiques » [[c-59e2efbf]], « Économie, mathématiques » [[c-f5399b04]], « Informatique, mathématiques » [[c-89446b3f]], « Économie » [[c-a7bc8039]] et « Économie et gestion » [[c-dc5e8bfd]]. La licence de maths (ou éco-maths) est donc la voie la plus directe après le bac.

## Étape 2 : le master Actuariat (2 ans)

J'ai trouvé 13 masters liés à l'actuariat dans ma base. Quelques exemples, avec leur capacité d'accueil (campagne en cours) et leurs candidatures et taux d'accès (campagne précédente) :

- **Master Actuariat, Université Claude Bernard Lyon 1** [[mm:1601962N73AH]] : 70 places, 788 candidatures, taux d'accès 18 %
- **Master Actuariat, Sorbonne Université** [[mm:1900236GVS5J]] : 52 places, 1038 candidatures, taux d'accès 15 %
- **Master Actuariat, Le Mans Université** [[mm:1703353WK73P]] : 35 places, 288 candidatures, taux d'accès 25 %
- **Master Actuariat, Université de Strasbourg** [[mm:1800615USYMI]] : 20 places, 181 candidatures, taux d'accès 15 %
- **Master Actuariat, Université de Rouen Normandie** [[mm:1701990PLUI6]] : 24 places, 298 candidatures, taux d'accès 35 %
- **Master Actuariat, Université de Bretagne Occidentale (Brest)** [[mm:1702707U6ADZ]] : 30 places, 322 candidatures, taux d'accès 12 % (chiffres de la session 2025 ; ce master est absent de MonMaster 2026)

À noter : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.

## Autres voies

La fiche Onisep cite aussi des écoles reconnues par l'Institut des actuaires, comme l'Ensae, l'Essec ou Paris-Dauphine [[f-10f26de7]] : des cursus sélectifs qui aboutissent au même niveau bac + 5.

Pour affiner, deux questions : tu es en quelle voie de bac et avec quelles spécialités ? Et tu as une idée de la région où tu voudrais étudier ?

### SORTIES D'OUTIL

--- sortie 1 ---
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
--- sortie 2 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "domaines": ["maths"], "mention_contient": "actuariat"}
13 formation(s) trouvée(s)
Par type : master 13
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
[mettre_a_jour_profil] Profil enregistré : {"interets": ["actuaire"]}

## Tâche 6878351554

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

Voici les métiers auxquels un master Mathématiques appliquées, statistique donne accès, au sens des conditions d'accès officielles (ce sont les formations minimales requises selon l'Onisep, pas un relevé de ce que deviennent les diplômés) :

**Niveau d'accès bac +5 :**
- actuaire [[m-ac5090d8]]
- architecte big data (mégadonnées) [[m-65e03a10]]
- biostatisticien/ne [[m-039a9a23]]
- chargé/e d'études média [[m-c96fe1c8]]
- data scientist (experte en mégadonnées) [[m-8960ffbb]]
- ingénieur/e financier/ère [[m-47a98437]]
- responsable des produits structurés actions [[m-6b5f2601]]
- statisticien/ne en analyse sensorielle [[m-edd4ef43]]
- statisticien/ne industriel/le [[m-fb8e318c]]
- économètre statisticien/ne [[m-9fa0cd47]]

**Niveau d'accès bac +3 (le master est donc plus que le minimum) :**
- consultant/e web analytique [[m-2676b3d1]]
- data manager (gestionnaire des données) [[m-2c3d0c6e]]
- statisticien/ne [[m-fe931367]]

**Voie de la recherche :** ce master peut aussi mener au doctorat en mathématiques [[e-177ccfcd]], puis au métier d'enseignant/e-chercheur/euse [[m-35ff1f8c]].

Deux précisions honnêtes : ces fiches citent parfois d'autres formations minimales que ce master (par exemple, la fiche du métier de data scientist en cite 22), et je n'ai pas de chiffre officiel de salaire pour ces métiers.

Tu veux que je détaille l'un d'eux (ses formations minimales, ses étapes), ou que je cherche les masters Mathématiques appliquées, statistique disponibles dans une région qui t'intéresse ?

### SORTIES D'OUTIL

--- sortie 1 ---
[metiers] Métiers de master Mathématiques appliquées, statistique : conditions d'accès selon des sources officielles, pas le devenir des diplômés.
Master Mathématiques appliquées, statistique :
Formation minimale (Onisep) pour ces métiers :
- [[m-ac5090d8]] actuaire (niveau d'accès au métier : bac + 5 ; sa fiche en cite 7)
- [[m-65e03a10]] architecte big data (mégadonnées) (niveau d'accès au métier : bac + 5 ; sa fiche en cite 11)
- [[m-039a9a23]] biostatisticien/ne (niveau d'accès au métier : bac + 5 ; sa fiche en cite 3)
- [[m-c96fe1c8]] chargé/e d'études média (niveau d'accès au métier : bac + 5 ; sa fiche en cite 10)
- [[m-2676b3d1]] consultant/e web analytique (niveau d'accès au métier : bac + 3 ; sa fiche en cite 7)
- [[m-2c3d0c6e]] data manager (gestionnaire des données) (niveau d'accès au métier : bac + 3 ; sa fiche en cite 9)
- [[m-8960ffbb]] data scientist (experte en mégadonnées) (niveau d'accès au métier : bac + 5 ; sa fiche en cite 22)
- [[m-47a98437]] ingénieur/e financier/ère (niveau d'accès au métier : bac + 5 ; sa fiche en cite 13)
- [[m-6b5f2601]] responsable des produits structurés actions (niveau d'accès au métier : bac + 5 ; sa fiche en cite 15)
- [[m-fe931367]] statisticien/ne (niveau d'accès au métier : bac + 3 ; sa fiche en cite 12)
- [[m-edd4ef43]] statisticien/ne en analyse sensorielle (niveau d'accès au métier : bac + 5 ; sa fiche en cite 8)
- [[m-fb8e318c]] statisticien/ne industriel/le (niveau d'accès au métier : bac + 5 ; sa fiche en cite 6)
- [[m-9fa0cd47]] économètre statisticien/ne (niveau d'accès au métier : bac + 5 ; sa fiche en cite 9)
Accès par étapes (dans l'ordre) :
[[e-177ccfcd]] Doctorat en mathématiques ; puis [[m-35ff1f8c]] métier : enseignant/e-chercheur/euse.
Conditions et extraits officiels de ces étapes : appelle metiers avec le métier.
Salaire : je n'ai pas de chiffre officiel de salaire pour ces métiers.
