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

## Tâche 94ddd32c34

### Messages précédents

(aucun)

### Message de l'élève

Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.

### RÉPONSE à vérifier

Ta licence de maths ouvre pas mal de portes. Petite précision d'abord : ce que je te donne, ce sont les **conditions d'accès officielles** — les formations minimales pour exercer ces métiers — et non un relevé de ce que deviennent réellement les diplômés.

**Dès la licence (bac + 3)**
La licence Mathématiques est citée comme formation minimale pour deux métiers : médiateur/trice scientifique [[m-99deedbe]] et statisticien/ne [[m-4dad1eaa]].

**Avec un master**
Le ministère juge ta licence compatible avec plusieurs masters. Voici, pour chacun, parmi les métiers dont il est la formation minimale :

- **Actuariat** : actuaire [[m-00af357c]], gestionnaire actif/passif [[m-0a889533]], souscripteur/trice [[m-609196cd]].
- **Mathématiques** : data scientist [[m-d8cd9c60]], biostatisticien/ne [[m-ef360f26]], ingénieur/e traitement de l'image [[m-f039d8fa]], architecte produit industriel [[m-3e4e706f]], responsable biométrie [[m-c12f7e66]], statisticien/ne en analyse sensorielle [[m-cf3b2f38]], médiateur/trice scientifique [[m-f4ee11f7]].
- **Mathématiques appliquées, statistique** : statisticien/ne [[m-fe931367]], data scientist [[m-8960ffbb]], actuaire [[m-ac5090d8]], biostatisticien/ne [[m-039a9a23]], architecte big data [[m-65e03a10]], ingénieur/e financier/ère [[m-47a98437]], économètre statisticien/ne [[m-9fa0cd47]], data manager [[m-2c3d0c6e]], consultant/e web analytique [[m-2676b3d1]], chargé/e d'études média [[m-c96fe1c8]], responsable des produits structurés actions [[m-6b5f2601]], statisticien/ne industriel/le [[m-fb8e318c]], statisticien/ne en analyse sensorielle [[m-edd4ef43]].
- **Mathématiques et applications** : cryptologue [[m-0e5c6a41]], gestionnaire de crise cyber [[m-cdabf6d8]], data scientist [[m-342b491c]], ingénieur/e financier/ère [[m-f96272e3]], ingénieur/e traitement de l'image [[m-82b9e826]], statisticien/ne [[m-803d8451]], statisticien/ne en géomarketing [[m-fe05b35e]], statisticien/ne industriel/le [[m-26862647]], économètre statisticien/ne [[m-7d92b6e1]], gestionnaire actif/passif [[m-138c904d]], responsable biométrie [[m-a3d3cf49]], responsable des produits structurés actions [[m-1dcec4f6]], médiateur/trice scientifique [[m-47a5cf47]], statisticien/ne en analyse sensorielle [[m-a62ca7ab]].
- **MIASHS** (maths et informatique appliquées aux sciences humaines et sociales) : data scientist [[m-7f0e00b5]], data manager [[m-0d8c61d8]], démographe [[m-9409db94]], chargé/e d'études économiques [[m-95556f00]], ingénieur/e financier/ère [[m-99f78336]], économètre statisticien/ne [[m-79ca6b44]].
- **Science des données** : data analyst [[m-35d6cb60]], data scientist [[m-64505320]], data manager [[m-dfe5ffba]], ingénieur/e machine learning [[m-00f362b6]].

**Enseignement**
Pour le métier de professeur/e de maths ou de physique-chimie [[m-2f8b77a7]], la voie reliée à ta licence est celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée. Le chemin passe par le concours externe du CAPES section mathématiques, qui demande une licence (bac + 3) [[e-1a6a6414]], puis par le master M2E mention Professeur du second degré [[e-82f7f157]].

Deux choses à garder en tête : « formation minimale » veut dire nécessaire, pas toujours suffisante — certaines fiches demandent en plus un concours ou une spécialisation. Et je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu veux, je peux te montrer les masters maths ou science des données autour de Lyon, ou creuser un métier précis (data scientist, actuaire, cryptologue...) pour voir ses étapes d'accès.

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

## Tâche 2bb171598c

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Ta licence de maths ouvre pas mal de portes. Petite précision d'abord : ce que je te donne, ce sont les **conditions d'accès officielles** — les formations minimales pour exercer ces métiers — et non un relevé de ce que deviennent réellement les diplômés.

**Dès la licence (bac + 3)**
La licence Mathématiques est citée comme formation minimale pour deux métiers : médiateur/trice scientifique et statisticien/ne.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Avec un master**
Le ministère juge ta licence compatible avec plusieurs masters. Voici, pour chacun, parmi les métiers dont il est la formation minimale :

- **Actuariat** : actuaire, gestionnaire actif/passif, souscripteur/trice.
- **Mathématiques** : data scientist, biostatisticien/ne, ingénieur/e traitement de l'image, architecte produit industriel, responsable biométrie, statisticien/ne en analyse sensorielle, médiateur/trice scientifique.
- **Mathématiques appliquées, statistique** : statisticien/ne, data scientist, actuaire, biostatisticien/ne, architecte big data, ingénieur/e financier/ère, économètre statisticien/ne, data manager, consultant/e web analytique, chargé/e d'études média, responsable des produits structurés actions, statisticien/ne industriel/le, statisticien/ne en analyse sensorielle.
- **Mathématiques et applications** : cryptologue, gestionnaire de crise cyber, data scientist, ingénieur/e financier/ère, ingénieur/e traitement de l'image, statisticien/ne, statisticien/ne en géomarketing, statisticien/ne industriel/le, économètre statisticien/ne, gestionnaire actif/passif, responsable biométrie, responsable des produits structurés actions, médiateur/trice scientifique, statisticien/ne en analyse sensorielle.
- **MIASHS** (maths et informatique appliquées aux sciences humaines et sociales) : data scientist, data manager, démographe, chargé/e d'études économiques, ingénieur/e financier/ère, économètre statisticien/ne.
- **Science des données** : data analyst, data scientist, data manager, ingénieur/e machine learning.

**Enseignement**
Pour le métier de professeur/e de maths ou de physique-chimie, la voie reliée à ta licence est celle des mathématiques seulement ; celle de la physique-chimie n'est pas reliée. Le chemin passe par le concours externe du CAPES section mathématiques, qui demande une licence (bac + 3), puis par le master M2E mention Professeur du second degré.

Deux choses à garder en tête : « formation minimale » veut dire nécessaire, pas toujours suffisante — certaines fiches demandent en plus un concours ou une spécialisation. Et je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu veux, je peux te montrer les masters maths ou science des données autour de Lyon, ou creuser un métier précis (data scientist, actuaire, cryptologue...) pour voir ses étapes d'accès.

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Concrètement, voici le chemin officiel, et bonne nouvelle : il passe par Lyon.

**Le niveau requis**
Le métier d'actuaire est accessible à bac + 5 [[f-4f467af1]]. La formation minimale citée par l'Onisep est un master Actuariat [[m-00af357c]] (ou un master Mathématiques appliquées, statistique [[m-ac5090d8]]). Ta licence de Mathématiques fait partie des licences que le ministère juge compatibles avec le master Actuariat [[c-59e2efbf]] : tu peux donc y candidater.

**Le statut d'actuaire**
L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé, dont l'ISFA (Institut de science financière et d'assurances) de Lyon 1 — mais aussi l'ENSAE, Paris-Dauphine, l'ISUP de Paris 6, Strasbourg, l'EURIA de Brest et l'ESSEC [[f-10f26de7]]. D'autres établissements préparent au métier sans ce statut, comme l'IRIAF de Poitiers ou l'IMA de l'UCO d'Angers [[f-10f26de7]].

**Le master Actuariat de Lyon 1, à côté de chez toi**
Autour de Lyon (rayon de 100 km), c'est la seule formation Actuariat de ma base : le master Actuariat de l'université Claude Bernard Lyon 1 [[mm:1601962N73AH]]. Ses chiffres :
- 788 candidatures lors de la campagne précédente (relevé du 25/09/2026) ;
- capacité d'accueil de 70 places pour la campagne en cours (relevé du 25/09/2026) ;
- taux d'accès de 18 % à la campagne précédente : c'est la part des candidats qui ont reçu une proposition d'admission, pas une probabilité que tu sois pris — la formation est très demandée, c'est tout ce que ça dit.

**Comment candidater**
Les candidatures en première année de master passent par la plateforme nationale MonMaster (monmaster.gouv.fr), avec un calendrier national et un dossier candidat commun à toutes tes candidatures [[mm-info-plateforme-02]]. Elle est ouverte aux titulaires ou étudiants en cours d'obtention d'un diplôme de niveau bac + 3 — donc tu candidateras en L3 [[mm-info-qui-peut-candidater-01]]. Chaque fiche de master indique les diplômes conseillés, les attendus et les critères d'examen des candidatures [[mm-info-plateforme-03]].

Je n'ai pas de chiffre officiel de salaire pour ce métier.

Si tu veux, je peux te chercher les autres masters Actuariat de France (Dauphine, Strasbourg, Brest...) pour comparer leurs taux d'accès, ou te détailler les attendus du master de Lyon 1.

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
[chercher_masters] Filtres appliqués : {"session": "2025", "pres_de": {"code_insee": "69123", "commune": "Lyon", "rayon_km": 100.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}, "mention_contient": "Actuariat"}
1 formation(s) trouvée(s)
- [mm:1601962N73AH] ACTUARIAT | Université Claude Bernard - Lyon 1 | Lyon | 0,0 km : Nombre de candidatures lors de la campagne précédente : 788 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 70 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 18 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI
--- sortie 5 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Quand et comment un étudiant en L3 candidat-t-il à un master sur MonMaster ? ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-plateforme-02]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Mon Master permet de candidater en première année de master
Depuis la rentrée universitaire 2023, les candidatures en première année des formations conduisant au diplôme national de master (DNM) se déroulent via la plateforme monmaster.gouv.fr. Cette plateforme remplace les plateformes existant auparavant (comme e-candidat par exemple) et les modalités de candidature précédentes.

le calendrier est national et vaut pour tous les établissements ;
vous remplissez un dossier candidat commun à toutes vos candidatures ;

[[mm-info-plateforme-03]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Sur Mon Master, vous pouvez :
Consulter la fiche détaillée de chaque master, qui indique notamment :
la mention et le parcours  ;
les places disponibles ;
les diplômes conseillés pour être admis dans la formation, les attendus, qui précisent les compétences et les connaissances attendues des étudiants pour réussir dans la formation, les critères d’examen des candidatures utilisés par les établissements pour le recrutement des candidats ;
le taux d’accès à la formation, c’est-à-dire le taux de candidats ayant reçu une proposition d’admission l’an dernier, par rapport au nombre total de candidats dans la formation ;
les pièces et informations complémentaires demandées par le responsable de la formation pour pouvoir y candidater ;
les taux d’insertion professionnelle et de poursuite d’études à l’issue de la formation ;

[[mm-info-qui-peut-candidater-01]] MonMaster, « Qui peut candidater sur Mon Master ? — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Qui peut candidater sur Mon Master ?
La plateforme de candidature est ouverte à toutes les personnes titulaires ou en cours d'obtention d'un diplôme de niveau bac+3.

Certains diplômes de niveau bac+3 bénéficient d'une reconnaissance nationale : c'est le cas du diplôme national de licence (DNL), et de la licence professionnelle ou du BUT, qui confèrent le grade de licence. Un certain nombre d'établissements proposent également des diplômes qui confèrent le grade de licence (IEP, certaines écoles d'ingénieurs, de journalisme et de commerce).

Les diplômes conférant le grade de licence permettent de candidater en master.

Certains diplômes ne bénéficiant pas de cette reconnaissance par l'État peuvent permettre de candidater en master : cette appréciation est alors à la main de l'établissement, qui peut choisir ou non de retenir la candidature.

[[mm-info-saisine-04]] MonMaster, « La saisine du recteur — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de saisine du recteur
Constituer votre dossier en déposant :
La preuve de l’obtention de votre diplôme national de licence (diplôme ou, à défaut, attestation de réussite au diplôme) ;
Les relevés de notes de vos trois années de licence ;
Votre CV.

Si vous avez candidaté en master via Mon Master, toutes les attestations de refus obtenues via la plateforme seront automatiquement ajoutées à votre dossier de saisine.

Si vous avez obtenu des attestations de refus pour des candidatures en master effectuées en dehors de Mon Master, vous pouvez les déposer dans votre dossier.

Vous devez également renseigner quatre champs qui vous permettent d'expliciter vos motivations pour rentrer en master.

## Tâche cb7ffb8f9d

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

Devenir actuaire demande un niveau **bac + 5** selon la fiche Onisep du métier [[f-4f467af1]]. Voici le parcours type depuis le bac.

## 1. Après le bac : une licence à dominante maths

Le master Actuariat est l'une des formations minimales vers ce métier [[m-00af357c]]. Pour y candidater, le ministère juge compatibles plusieurs mentions de licence, dont dans ma base : « Mathématiques », « Économie et gestion », « Économie, mathématiques », « Informatique, mathématiques » [[c-89446b3f]]. En pratique, la licence de mathématiques (éventuellement avec de l'économie) est la voie la plus directe.

## 2. Puis un master Actuariat

Ma base contient **13 masters** liés à l'actuariat. Quelques exemples, avec leurs chiffres de la campagne précédente :

- **Actuariat** à l'Université Claude Bernard Lyon 1 : 70 places, 788 candidatures, taux d'accès 18 % [[mm:1601962N73AH]]
- **Actuariat** à la Sorbonne Université (Paris) : 52 places, 1038 candidatures, taux d'accès 15 % [[mm:1900236GVS5J]]
- **Actuariat** à l'Université de Strasbourg : 20 places, 181 candidatures, taux d'accès 15 % [[mm:1800615USYMI]]
- **Actuariat** au Mans Université : 35 places, 288 candidatures, taux d'accès 25 % [[mm:1703353WK73P]]
- **Actuariat** à l'Université de Rouen Normandie : 24 places, 298 candidatures, taux d'accès 35 % [[mm:1701990PLUI6]]

Le taux d'accès, c'est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé : ces masters sont donc très demandés.

## 3. La voie reconnue par l'Institut des actuaires

La fiche Onisep précise que l'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé, dont l'ENSAE, Paris-Dauphine, l'ISFA de Lyon 1, l'ISUP de Paris 6, l'université de Strasbourg et l'EURIA de Brest [[f-10f26de7]]. Ces cursus se rejoignent souvent après une classe préparatoire ou une licence.

**En résumé** : licence de maths (ou éco-maths) → master Actuariat, ou prépa → école type ENSAE/Dauphine. Dans les deux cas, les maths sont le cœur du parcours.

Pour t'aider à choisir, dis-moi : tu es en quelle classe et avec quelles spécialités ?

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
[mettre_a_jour_profil] Profil enregistré : {"interets": ["actuariat", "mathématiques", "statistiques"]}

## Tâche 5474613139

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

D'après les données officielles de l'Onisep, un master Mathématiques appliquées, statistique figure parmi les formations minimales pour accéder à ces métiers :

**Côté données et statistique**
- Data scientist (experte en mégadonnées) [[m-8960ffbb]]
- Architecte big data (mégadonnées) [[m-65e03a10]]
- Statisticien/ne [[m-fe931367]]
- Statisticien/ne industriel/le [[m-fb8e318c]]
- Statisticien/ne en analyse sensorielle [[m-edd4ef43]]
- Biostatisticien/ne [[m-039a9a23]]
- Data manager (gestionnaire des données) [[m-2c3d0c6e]]
- Économètre statisticien/ne [[m-9fa0cd47]]

**Côté finance et conseil**
- Actuaire [[m-ac5090d8]]
- Ingénieur/e financier/ère [[m-47a98437]]
- Responsable des produits structurés actions [[m-6b5f2601]]
- Chargé/e d'études média [[m-c96fe1c8]]
- Consultant/e web analytique [[m-2676b3d1]]

**Côté recherche**
- Enseignant/e-chercheur/euse, accessible via un doctorat en mathématiques après le master [[e-177ccfcd]] [[m-35ff1f8c]]

Deux précisions importantes :
- Ce sont les **conditions d'accès** à ces métiers (le master est la formation minimale requise selon l'Onisep), pas ce que deviennent concrètement les diplômés. Pour certains métiers, la fiche demande en plus une expérience ou une spécialisation — je peux détailler un métier en particulier si tu veux.
- Certains métiers (statisticien, data manager, consultant web analytique) sont accessibles dès le bac + 3 : le master n'y est pas indispensable, mais il reste une voie d'accès citée.

Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Tu veux que je creuse un métier en particulier (par exemple data scientist ou actuaire), ou que je cherche les masters Mathématiques appliquées, statistique dans une ville ou une région ?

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
