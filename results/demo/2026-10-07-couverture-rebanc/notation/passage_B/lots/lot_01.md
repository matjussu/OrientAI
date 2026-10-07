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

Ta licence de maths ouvre plusieurs familles de débouchés. Une précision d'abord : ce que je te donne, ce sont les **conditions d'accès officielles** aux métiers (le diplôme minimal pour y entrer), pas ce que deviennent réellement les diplômés.

**Avec la licence seule (bac + 3)**
Deux métiers ont la licence comme formation minimale : statisticien/ne [[m-4dad1eaa]] et médiateur/trice scientifique [[m-99deedbe]] — mais sa fiche en cite 12 pour le premier, 17 pour le second : la licence maths est l'un des chemins possibles, pas le seul.

**Avec un master**
Ta licence est jugée compatible avec plusieurs masters, dont chacun est la formation minimale de certains métiers :

- **Actuariat** → actuaire [[m-00af357c]], gestionnaire actif/passif, souscripteur/trice [[c-59e2efbf]]
- **Cybersécurité** → cryptologue, analyste SOC, expert/e en sécurité informatique, délégué/ée à la protection des données [[c-840652d6]]
- **Informatique** → développeur/euse, chef/fe de projet informatique, ingénieur/e système, ingénieur/e machine learning, ingénieur/e télécoms et réseaux [[c-4878fca2]]
- **Mathématiques** et **Mathématiques appliquées, statistique** → data scientist, biostatisticien/ne, statisticien/ne industriel/le, économètre statisticien/ne [[c-4a3709a1]] [[c-e7c4fdac]]
- **Science des données** → data analyst, data scientist, ingénieur/e machine learning [[c-2cf20ffa]]
- **MIASHS** (maths et info appliquées aux sciences humaines et sociales) → démographe, chargé/e d'études économiques [[c-ef143d34]]

« Compatible » veut dire que ta licence te permet de candidater à ces masters, pas qu'elle garantit l'admission.

**Enseignement**
Pour devenir professeur/e de maths, le chemin officiel passe par le concours externe du CAPES, section mathématiques [[e-1a6a6414]], puis le master M2E mention Professeur du second degré [[e-82f7f157]], jusqu'au métier [[m-2f8b77a7]]. Le concours demande une licence (bac + 3).

En résumé, les grandes familles qui s'ouvrent à toi : **données et statistiques**, **finance et assurance** (actuariat, ingénierie financière), **informatique**, **cybersécurité** et **enseignement**. Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu veux, je peux te lister les masters maths ou info autour de Lyon, ou creuser un métier précis (par exemple data scientist ou actuaire) pour voir ses étapes exactes.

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

## Tâche 2bb171598c

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Ta licence de maths ouvre plusieurs familles de débouchés. Une précision d'abord : ce que je te donne, ce sont les **conditions d'accès officielles** aux métiers (le diplôme minimal pour y entrer), pas ce que deviennent réellement les diplômés.

**Avec la licence seule (bac + 3)**
Deux métiers ont la licence comme formation minimale : statisticien/ne et médiateur/trice scientifique — mais sa fiche en cite 12 pour le premier, 17 pour le second : la licence maths est l'un des chemins possibles, pas le seul.

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

**Avec un master**
Ta licence est jugée compatible avec plusieurs masters, dont chacun est la formation minimale de certains métiers :

- **Actuariat** → actuaire, gestionnaire actif/passif, souscripteur/trice
- **Cybersécurité** → cryptologue, analyste SOC, expert/e en sécurité informatique, délégué/ée à la protection des données
- **Informatique** → développeur/euse, chef/fe de projet informatique, ingénieur/e système, ingénieur/e machine learning, ingénieur/e télécoms et réseaux
- **Mathématiques** et **Mathématiques appliquées, statistique** → data scientist, biostatisticien/ne, statisticien/ne industriel/le, économètre statisticien/ne
- **Science des données** → data analyst, data scientist, ingénieur/e machine learning
- **MIASHS** (maths et info appliquées aux sciences humaines et sociales) → démographe, chargé/e d'études économiques

« Compatible » veut dire que ta licence te permet de candidater à ces masters, pas qu'elle garantit l'admission.

**Enseignement**
Pour devenir professeur/e de maths, le chemin officiel passe par le concours externe du CAPES, section mathématiques, puis le master M2E mention Professeur du second degré, jusqu'au métier. Le concours demande une licence (bac + 3).

En résumé, les grandes familles qui s'ouvrent à toi : **données et statistiques**, **finance et assurance** (actuariat, ingénierie financière), **informatique**, **cybersécurité** et **enseignement**. Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si tu veux, je peux te lister les masters maths ou info autour de Lyon, ou creuser un métier précis (par exemple data scientist ou actuaire) pour voir ses étapes exactes.

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Concrètement, le chemin officiel est : **ta licence de maths → un master (bac + 5)**. Voici les étapes, avec ce que j'ai vérifié.

**1. Le niveau et la formation minimale**
Le niveau d'accès au métier d'actuaire est bac + 5 [[f-4f467af1]]. La fiche Onisep cite 7 formations minimales, dont 2 dans ma base : le master **Actuariat** [[m-00af357c]] et le master **Mathématiques appliquées, statistique** [[m-ac5090d8]]. Ta licence « Mathématiques » est jugée compatible avec les deux [[c-59e2efbf]] [[c-e7c4fdac]] : tu pourras y candidater.

**2. Le statut d'actuaire**
L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'ENSAE, Paris-Dauphine, **l'ISFA de Lyon 1**, l'ISUP (Paris 6), Strasbourg, l'Euria (Brest), l'ESSEC [[f-10f26de7]]. D'autres établissements préparent aussi au métier (Iriaf de Poitiers, IMA de l'UCO d'Angers…). Les diplômes cités par la fiche : diplôme d'actuaire, diplôme de statisticien mention actuariat, master mention actuariat, mathématiques appliquées-statistiques ou finance [[f-10f26de7]].

**3. Les masters Actuariat dans ma base : 13 formations**
Bonne nouvelle : il y en a un à Lyon. Capacité d'accueil de la campagne en cours, nombre de candidatures à la campagne précédente, taux d'accès (campagne précédente) :

- **Lyon 1** (l'ISFA) [[mm:1601962N73AH]] : 70 places, 788 candidatures, taux d'accès 18 %
- Sorbonne Université (Paris) [[mm:1900236GVS5J]] : 52 places, 1038 candidatures, 15 %
- Paris-Saclay, M1 ISADS [[mm:1501354GXU15]] : 18 places, 856 candidatures, 8 %
- Gustave Eiffel (Marne-la-Vallée) [[mm:1501693AC6M3]] : 20 places, 712 candidatures, taux d'accès non publié
- Bordeaux (mention Maths appliquées, statistique) [[mm:1602453XIGN6]] : 25 places, 706 candidatures, 8 %
- Poitiers, SARADS (Niort) [[mm:1800330JW8FP]] : 20 places, 421 candidatures, 23 %
- Rouen [[mm:1701990PLUI6]] : 24 places, 298 candidatures, 35 %
- Brest [[mm:1702707U6ADZ]] : 30 places, 322 candidatures, 12 % (chiffres session 2025, master absent de MonMaster 2026)
- Le Mans [[mm:1703353WK73P]] : 35 places, 288 candidatures, 25 %
- Strasbourg [[mm:1800615USYMI]] : 20 places, 181 candidatures, 15 %
- UCO Angers (mention MIASHS), formation initiale [[mm:1702292T5RGM]] : 10 places, 59 candidatures, 64 %
- UCO Angers, en alternance [[mm:1702292TH74M]] : 25 places, 243 candidatures, taux d'accès non publié
- Poitiers, SARADS en alternance (Niort) [[mm:1800330J63DA]] : 6 places, 361 candidatures, taux non affiché (chiffres session 2025)

Rappel : le taux d'accès, c'est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.

**4. Ce que ça veut dire pour toi, en L1**
Rien à candidater avant la fin de ta L3 (la candidature se fait sur MonMaster). D'ici là, le plus utile est de consolider ton dossier en licence : ces masters sont très demandés (700 à 1000 candidatures pour les plus courus). L'ISFA à Lyon 1, avec 70 places, est le plus gros effectif de la liste — et il est chez toi.

Tu veux que je regarde aussi les masters « Mathématiques appliquées, statistique » autour de Lyon, l'autre porte d'entrée vers le métier ?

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

## Tâche cb7ffb8f9d

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

Devenir actuaire demande un niveau **bac + 5** [[f-4f467af1]]. Voici le parcours type depuis le bac :

## Le parcours classique : licence puis master

**1. Une licence (3 ans)** qui mène au bon master. Les licences jugées compatibles avec le master Actuariat sont, parmi celles de ma base : Mathématiques, Économie, Économie et gestion, Économie-mathématiques, Informatique-mathématiques [[c-59e2efbf]] [[c-a7bc8039]] [[c-dc5e8bfd]] [[c-f5399b04]] [[c-89446b3f]]. Pour le master Mathématiques appliquées, statistique, s'y ajoutent notamment Mathématiques-physique-chimie-informatique et Mathématiques et informatique appliquées aux sciences humaines et sociales [[c-ce7f10ad]] [[c-2ad9395d]].

**2. Un master (2 ans)** : la fiche Onisep cite 7 formations minimales pour exercer, dont 2 dans ma base :
- le master **Actuariat** (9 formations de cette mention dans ma base) [[m-00af357c]]
- le master **Mathématiques appliquées, statistique** (25 formations dans ma base) [[m-ac5090d8]]

## Les formations reconnues par l'Institut des actuaires

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'ENSAE, l'université Paris-Dauphine, l'ISFA (Lyon 1), l'ISUP (Paris 6), l'université de Strasbourg 1, l'EURIA (Brest), et l'ESSEC avec sa filière actuariat-assurance. D'autres établissements préparent aussi au métier, comme l'IRIAF de Poitiers ou l'IMA de l'UCO d'Angers [[f-10f26de7]].

## En pratique

- En terminale, mise sur les **mathématiques** (spécialité maths, idéalement maths expertes) : c'est le cœur du métier.
- Après le bac, tu peux viser directement une **licence de maths ou d'économie-maths**, ou une **classe préparatoire** qui mène aux écoles comme l'ENSAE.
- Le diplôme d'actuaire ou de statisticien mention actuariat arrive au niveau bac + 5 [[f-10f26de7]].

Pour t'aider à concrétiser : tu es en terminale (et avec quelles spécialités), et dans quelle région veux-tu étudier ? Je peux te chercher les licences et masters Actuariat près de chez toi.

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

## Tâche 5474613139

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

Voici les métiers auxquels ce master donne accès, selon les données officielles. Précision importante : ce sont les **conditions d'accès** aux métiers (ce master figure parmi les formations minimales requises pour y accéder), pas un relevé de ce que deviennent réellement les diplômés.

**Métiers dont le master Mathématiques appliquées, statistique est une formation minimale (13 dans ma base) :**

- **Actuaire** [[m-ac5090d8]] — niveau d'accès bac + 5
- **Architecte big data (mégadonnées)** [[m-039a9a23 → m-65e03a10]] — bac + 5
- **Biostatisticien/ne** [[m-039a9a23]] — bac + 5
- **Chargé/e d'études média** [[m-c96fe1c8]] — bac + 5
- **Consultant/e web analytique** [[m-2676b3d1]] — bac + 3
- **Data manager (gestionnaire des données)** [[m-2c3d0c6e]] — bac + 3
- **Data scientist (expert en mégadonnées)** [[m-8960ffbb]] — bac + 5
- **Ingénieur/e financier/ère** [[m-47a98437]] — bac + 5
- **Responsable des produits structurés actions** [[m-6b5f2601]] — bac + 5
- **Statisticien/ne** [[m-fe931367]] — bac + 3
- **Statisticien/ne en analyse sensorielle** [[m-edd4ef43]] — bac + 5
- **Statisticien/ne industriel/le** [[m-fb8e318c]] — bac + 5
- **Économètre statisticien/ne** [[m-9fa0cd47]] — bac + 5

**Une autre voie : la recherche et l'enseignement**
Ce master peut aussi mener au **doctorat en mathématiques** [[e-177ccfcd]], qui ouvre ensuite le métier d'**enseignant/e-chercheur/euse** [[m-35ff1f8c]].

Deux points à garder en tête :
- « Formation minimale » veut dire que ce master est le diplôme de base pour accéder au métier, mais pas toujours suffisant à lui seul : certaines fiches demandent en plus une expérience, un concours ou une spécialisation.
- Je n'ai pas de chiffre officiel de salaire pour ces métiers.

Si l'un de ces métiers t'intéresse, dis-le-moi : je peux te détailler ses formations minimales, ses étapes (concours, doctorat…) et son niveau d'accès.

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
