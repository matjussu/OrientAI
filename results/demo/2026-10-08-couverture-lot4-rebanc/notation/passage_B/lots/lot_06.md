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

## Tâche 5b4ad4a7b0

### Messages précédents

(aucun)

### Message de l'élève

Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.

### RÉPONSE à vérifier

Bonne nouvelle : une licence de maths ouvre beaucoup de portes. Voici ce que disent les données officielles (conditions d'accès aux métiers, pas le devenir des diplômés).

**Directement avec la licence (bac + 3)**

La licence Mathématiques est la formation minimale pour deux métiers : médiateur/trice scientifique [[m-99deedbe]] et statisticien/ne [[m-4dad1eaa]]. Attention, « minimale » veut dire nécessaire, pas toujours suffisante : la fiche du métier de statisticien cite 12 formations, celle de médiateur scientifique 17.

**Après un master (bac + 5)**

Le ministère juge 25 mentions de master compatibles avec ta licence ; parmi elles, 8 sont la formation minimale de métiers bien identifiés :

- **Données et statistiques** : data scientist, data analyst, data manager, ingénieur machine learning via le master Science des données [[c-2cf20ffa]] ; biostatisticien, statisticien industriel, économètre via les masters Mathématiques appliquées, statistique [[c-e7c4fdac]], Mathématiques et applications [[c-d2984fdd]] ou MIASHS [[c-ef143d34]].
- **Finance et assurance** : actuaire, gestionnaire actif/passif, souscripteur via le master Actuariat [[c-59e2efbf]], ou ingénieur financier via plusieurs masters.
- **Informatique et cybersécurité** : le master Informatique [[c-4878fca2]] mène à une trentaine de métiers (développeur, chef de projet, ingénieur système, télécoms, traitement de l'image...) ; le master Cybersécurité [[c-840652d6]] à cryptologue, analyste SOC, architecte en cybersécurité, etc.
- **Recherche et industrie** : le master Mathématiques [[c-4a3709a1]] donne accès à data scientist, biostatisticien, responsable biométrie, traitement de l'image.

**L'enseignement**

Une autre voie : le CAPES externe section mathématiques (accessible avec une licence), suivi du master M2E mention Professeur du second degré, mène au métier de professeur de maths [[e-1a6a6414]] [[e-82f7f157]] [[m-2f8b77a7]].

Deux précisions honnêtes : ces listes disent quels métiers sont accessibles par ce chemin, pas ce que deviennent réellement les diplômés ; et une licence compatible avec un master te permet d'y candidater, sans garantir l'admission.

Si tu veux, je peux te montrer les masters maths ou data autour de Lyon, ou creuser un métier qui t'attire (actuaire, data scientist, cryptologue...) pour voir ses étapes exactes.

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

## Tâche 57d86e077c

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Bonne nouvelle : une licence de maths ouvre beaucoup de portes. Voici ce que disent les données officielles (conditions d'accès aux métiers, pas le devenir des diplômés).

**Directement avec la licence (bac + 3)**

La licence Mathématiques est la formation minimale pour deux métiers : médiateur/trice scientifique et statisticien/ne. Attention, « minimale » veut dire nécessaire, pas toujours suffisante : la fiche du métier de statisticien cite 12 formations, celle de médiateur scientifique 17.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Après un master (bac + 5)**

Le ministère juge 25 mentions de master compatibles avec ta licence ; parmi elles, 8 sont la formation minimale de métiers bien identifiés :

- **Données et statistiques** : data scientist, data analyst, data manager, ingénieur machine learning via le master Science des données ; biostatisticien, statisticien industriel, économètre via les masters Mathématiques appliquées, statistique, Mathématiques et applications ou MIASHS.
- **Finance et assurance** : actuaire, gestionnaire actif/passif, souscripteur via le master Actuariat, ou ingénieur financier via plusieurs masters.
- **Informatique et cybersécurité** : le master Informatique mène à une trentaine de métiers (développeur, chef de projet, ingénieur système, télécoms, traitement de l'image...) ; le master Cybersécurité à cryptologue, analyste SOC, architecte en cybersécurité, etc.
- **Recherche et industrie** : le master Mathématiques donne accès à data scientist, biostatisticien, responsable biométrie, traitement de l'image.

**L'enseignement**

Une autre voie : le CAPES externe section mathématiques (accessible avec une licence), suivi du master M2E mention Professeur du second degré, mène au métier de professeur de maths.

Deux précisions honnêtes : ces listes disent quels métiers sont accessibles par ce chemin, pas ce que deviennent réellement les diplômés ; et une licence compatible avec un master te permet d'y candidater, sans garantir l'admission.

Si tu veux, je peux te montrer les masters maths ou data autour de Lyon, ou creuser un métier qui t'attire (actuaire, data scientist, cryptologue...) pour voir ses étapes exactes.

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Voici le chemin complet, étape par étape.

**Le niveau et les diplômes**

Le niveau d'accès au métier est bac + 5 [[f-4f467af1]]. La fiche Onisep cite 7 formations minimales, dont 2 dans ma base : le master Actuariat [[m-00af357c]] et le master Mathématiques appliquées, statistique [[m-ac5090d8]]. Elle cite aussi, à bac + 5, le diplôme d'actuaire, le diplôme de statisticien mention actuariat, et les masters mention actuariat, mathématiques appliquées/statistiques ou finance [[f-10f26de7]].

Ta licence Mathématiques est justement l'une des licences compatibles avec ces deux mentions de master [[c-59e2efbf]] [[c-e7c4fdac]] — compatible veut dire que tu peux y candidater, pas que l'admission est garantie.

**La particularité du métier**

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'ENSAE, Paris-Dauphine, l'ISFA de Lyon 1, l'ISUP de Paris 6, Strasbourg, l'EURIA de Brest, l'ESSEC (filière actuariat-assurance avec l'ISUP). D'autres établissements préparent aussi au métier, comme l'IRIAF de Poitiers ou l'IMA d'Angers [[f-10f26de7]].

**Concrètement, à Lyon**

Dans un rayon de 100 km autour de Lyon, je trouve un seul master actuariat : le master Actuariat de l'université Claude Bernard Lyon 1 [[mm:1601962N73AH]] — 788 candidatures lors de la campagne précédente, capacité d'accueil de 70 places pour la campagne en cours, taux d'accès de 18 % à la campagne précédente. Précision : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis.

**Ailleurs en France**

J'ai trouvé 13 masters avec « actuariat » dans l'intitulé. Quelques exemples (candidatures et taux d'accès : campagne précédente ; capacité : campagne en cours) :
- Sorbonne Université, Paris [[mm:1900236GVS5J]] : 1038 candidatures, 52 places, taux d'accès 15 %
- Université Gustave Eiffel, Marne-la-Vallée [[mm:1501693AC6M3]] : 712 candidatures, 20 places, taux d'accès non publié sur la fiche
- Strasbourg [[mm:1800615USYMI]] : 181 candidatures, 20 places, 15 %
- Le Mans [[mm:1703353WK73P]] : 288 candidatures, 35 places, 25 %
- Rouen [[mm:1701990PLUI6]] : 298 candidatures, 24 places, 35 %

À noter : les masters de Brest et de Poitiers (SARADS) sont absents de MonMaster 2026, leurs chiffres sont ceux de la session 2025.

**Comment candidater**

Depuis la rentrée 2023, les candidatures en première année de master passent par la plateforme monmaster.gouv.fr, avec un dossier candidat commun à toutes tes candidatures [[mm-info-plateforme-02]]. Il n'existe pas de priorité géographique : l'examen se base sur le mérite académique uniquement [[mm-info-candidater-2-02]]. Les établissements peuvent subordonner l'admission à l'examen du dossier, à un entretien ou à un concours — d'où l'importance de soigner ton dossier et de diversifier tes candidatures [[mm-info-candidater-2-02]]. En cas de refus partout, une saisine du recteur reste possible (diplôme de licence, relevés des trois années, CV) [[mm-info-saisine-04]].

Si tu veux, je peux comparer en détail le master de Lyon 1 avec deux ou trois autres, ou regarder s'il propose une alternance.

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
--- sortie 4 ---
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
--- sortie 5 ---
[chercher_masters] Filtres appliqués : {"session": "2025", "domaines": ["maths"], "pres_de": {"code_insee": "69123", "commune": "Lyon", "rayon_km": 100.0, "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}, "mention_contient": "actuariat"}
1 formation(s) trouvée(s)
Par type : master 1
- [mm:1601962N73AH] ACTUARIAT | Université Claude Bernard - Lyon 1 | Lyon | 0,0 km : Nombre de candidatures lors de la campagne précédente : 788 candidatures (campagne précédente, relevé du 2026-09-25, S1) ; Capacité d'accueil : 70 places (campagne en cours, relevé du 2026-09-25, S1) ; non disponible (la fiche publique affiche la capacité de la campagne en cours (2026)) ; Taux d'accès : 18 % (campagne précédente, relevé du 2026-09-25, S1)
Sources : S1 Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI
--- sortie 6 ---
[chercher_connaissance] 4 section(s) trouvée(s) pour « Calendrier et modalités de candidature MonMaster pour entrer en master 1re année ». Cite chaque fait tiré d'une section par sa référence entre doubles crochets.

[[mm-info-plateforme-02]] MonMaster, « La plateforme Mon Master — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Mon Master permet de candidater en première année de master
Depuis la rentrée universitaire 2023, les candidatures en première année des formations conduisant au diplôme national de master (DNM) se déroulent via la plateforme monmaster.gouv.fr. Cette plateforme remplace les plateformes existant auparavant (comme e-candidat par exemple) et les modalités de candidature précédentes.

le calendrier est national et vaut pour tous les établissements ;
vous remplissez un dossier candidat commun à toutes vos candidatures ;

[[mm-info-candidater-2-02]] MonMaster, « La candidature — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de recrutement
Les établissements peuvent subordonner votre admission à l'examen de votre dossier, à un entretien ou au succès à un concours. Les capacités d’accueil en première année de master sont en effet limitées, du fait des capacités d'accueil physiques (locaux), des capacités d’encadrement, mais également des possibilités d’insertion professionnelle et de stage. C'est pourquoi il est important de remplir vos dossiers de candidature avec soin - en fournissant, par exemple, lorsque cela est possible, les pièces et informations facultatives demandées par les établissements - et de diversifier vos candidatures.

À noter : pour la candidature en master, il n'existe pas de priorité géographique. L'examen de la candidature se base sur le mérite académique uniquement : il n'y a pas de priorité donnée aux candidats issus de l'académie dans laquelle se trouve l'établissement où ils candidatent.

[[mm-info-saisine-04]] MonMaster, « La saisine du recteur — La plateforme nationale des masters », relevé le 2026-09-27, permanent, en vigueur
Modalités de saisine du recteur
Constituer votre dossier en déposant :
La preuve de l’obtention de votre diplôme national de licence (diplôme ou, à défaut, attestation de réussite au diplôme) ;
Les relevés de notes de vos trois années de licence ;
Votre CV.

Si vous avez candidaté en master via Mon Master, toutes les attestations de refus obtenues via la plateforme seront automatiquement ajoutées à votre dossier de saisine.

Si vous avez obtenu des attestations de refus pour des candidatures en master effectuées en dehors de Mon Master, vous pouvez les déposer dans votre dossier.

Vous devez également renseigner quatre champs qui vous permettent d'expliciter vos motivations pour rentrer en master.

[[legi-d612-master-01]] Légifrance, « Section 2 : Le deuxième cycle (Articles D612-33 à D612-36-4) - Légifrance », relevé le 2026-09-27, permanent, en vigueur
Article D612-36-2
II.-La procédure dématérialisée de recrutement comprend une phase principale, une phase complémentaire et une phase de gestion des désistements.

Le calendrier de ces différentes phases est défini annuellement par arrêté du ministre chargé de l'enseignement supérieur.

La phase principale et la phase complémentaire permettent de candidater en première année des formations conduisant au diplôme national de master.

La phase de gestion des désistements permet d'adresser des propositions d'admission aux candidats qui, au terme de la phase complémentaire, disposent de placements sur liste d'attente ou de placements en recherche de contrat.

La phase principale et la phase complémentaire comportent chacune une phase de dépôt des candidatures par le candidat, une phase d'examen des candidatures par les établissements selon des modalités propres à chacun d'eux et une phase d'admission. Les établissements ne peuvent demander aux candidats ni hiérarchisation de leurs candidatures ni informations relatives à leurs autres candidatures.

## Tâche 8689a9ef33

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

Devenir actuaire, c'est viser un niveau **bac + 5** : c'est le niveau d'études pour exercer ce métier [[f-4f467af1]].

## Le parcours classique

**Bac → licence (3 ans) → master Actuariat (2 ans)**

La formation minimale citée par l'Onisep est un **master « Actuariat »** [[m-00af357c]] ou un **master « Mathématiques appliquées, statistique »** [[m-ac5090d8]]. Pour y candidater, le ministère juge compatibles plusieurs licences, dont : **Mathématiques** [[c-59e2efbf]], **Économie, mathématiques** [[c-f5399b04]], **Informatique, mathématiques** [[c-89446b3f]], **Économie et gestion** [[c-dc5e8bfd]] ou **Économie** [[c-a7bc8039]]. Le cœur du métier étant les probabilités et les statistiques, une licence très mathématique est la voie la plus directe.

## Les formations reconnues par l'Institut des actuaires

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'ENSAE, Paris-Dauphine, l'ISFA de Lyon 1, l'ISUP de Paris 6, l'université de Strasbourg, l'EURIA de Brest, l'ESSEC (filière actuariat-assurance), et d'autres établissements préparent aussi au métier comme l'IRIAF de Poitiers ou l'IMA de l'UCO d'Angers [[f-10f26de7]]. On y accède soit directement après une classe préparatoire ou une licence (selon l'école), soit via un master.

## En résumé, deux grandes voies depuis le bac

1. **Université** : licence de maths (ou éco-maths) → master Actuariat ;
2. **Grandes écoles** : CPGE (souvent scientifique ou ECG) → ENSAE, ESSEC, ou écoles avec filière actuariat.

Dans tous les cas, un profil **solide en maths** est indispensable.

Pour te proposer des formations concrètes, deux questions :
- Tu es en quel niveau, avec quelles spécialités (par exemple maths + NSI, ou maths + SES) ?
- Tu vis dans quelle ville ou région, et jusqu'où es-tu prêt à partir pour étudier ?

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

## Tâche b05a741017

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

Voici les métiers pour lesquels un master Mathématiques appliquées, statistique figure comme formation minimale selon l'Onisep. Attention : c'est la liste des métiers auxquels ce diplôme donne accès au sens des conditions d'accès, pas un relevé de ce que deviennent les diplômés.

**Métiers à bac + 5 :**
- actuaire [[m-ac5090d8]]
- architecte big data (mégadonnées) [[m-039a9a23]]
- biostatisticien/ne [[m-039a9a23]]
- chargé/e d'études média [[m-c96fe1c8]]
- data scientist (experte en mégadonnées) [[m-8960ffbb]]
- ingénieur/e financier/ère [[m-47a98437]]
- responsable des produits structurés actions [[m-6b5f2601]]
- statisticien/ne en analyse sensorielle [[m-edd4ef43]]
- statisticien/ne industriel/le [[m-fb8e318c]]
- économètre statisticien/ne [[m-9fa0cd47]]

**Métiers dont le niveau d'accès est bac + 3** (ton master dépasse donc le minimum requis) :
- consultant/e web analytique [[m-2676b3d1]]
- data manager (gestionnaire des données) [[m-2c3d0c6e]]
- statisticien/ne [[m-fe931367]]

**La voie de la recherche :** ce master peut aussi mener vers un doctorat en mathématiques, puis au métier d'enseignant/e-chercheur/euse [[e-177ccfcd]].

Deux précisions importantes :
- « formation minimale » veut dire que ce diplôme est le minimum pour exercer ces métiers, pas qu'il suffit à lui seul : certaines fiches demandent en plus une expérience, un concours ou une spécialisation.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si l'un d'eux t'intéresse, dis-le-moi : je peux te détailler ses étapes d'accès (concours, formations complémentaires) ou les masters qui y mènent.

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
