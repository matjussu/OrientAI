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

Bonne question — et tu as de la chance, les maths ouvrent beaucoup de portes. Voici ce que disent les données officielles sur les métiers accessibles depuis une licence de Mathématiques.

**Important d'abord** : ce qui suit, ce sont les conditions d'accès aux métiers (le chemin officiel pour y arriver), pas ce que deviennent concrètement les diplômés.

## Accessible dès la licence (bac + 3)

La licence de maths est la formation minimale pour deux métiers :
- **Médiateur/trice scientifique** [[m-99deedbe]]
- **Statisticien/ne** [[m-4dad1eaa]]

## Via un master compatible

Le ministère juge ta licence compatible avec plusieurs mentions de master, qui débouchent chacun sur des métiers différents :

- **Master Actuariat** [[c-59e2efbf]] : actuaire [[m-00af357c]], gestionnaire actif/passif [[m-0a889533]], souscripteur/trice [[m-609196cd]]
- **Master Mathématiques** [[c-4a3709a1]] : data scientist [[m-d8cd9c60]], biostatisticien/ne [[m-ef360f26]], ingénieur traitement de l'image [[m-f039d8fa]], statisticien en analyse sensorielle [[m-cf3b2f38]], responsable biométrie [[m-c12f7e66]]
- **Master Mathématiques appliquées, statistique** [[c-e7c4fdac]] : actuaire [[m-ac5090d8]], architecte big data [[m-65e03a10]], ingénieur financier [[m-47a98437]], économètre statisticien [[m-9fa0cd47]], statisticien industriel [[m-fb8e318c]], chargé d'études média [[m-c96fe1c8]], consultant web analytique [[m-2676b3d1]]
- **Master Mathématiques et applications** [[c-d2984fdd]] : cryptologue [[m-0e5c6a41]], gestionnaire de crise cyber [[m-cdabf6d8]], data scientist [[m-342b491c]], ingénieur financier [[m-f96272e3]], statisticien en géomarketing [[m-fe05b35e]]
- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) [[c-ef143d34]] : démographe [[m-9409db94]], chargé d'études économiques [[m-95556f00]], data manager [[m-0d8c61d8]]
- **Master Science des données** [[c-2cf20ffa]] : data analyst [[m-35d6cb60]], data scientist [[m-64505320]], ingénieur machine learning [[m-00f362b6]]

## L'enseignement

Pour devenir professeur, le chemin officiel est : le concours externe du CAPES section mathématiques [[e-1a6a6414]], puis le master M2E mention Professeur du second degré [[e-82f7f157]], qui mène au métier de professeur/e de maths ou de physique-chimie [[m-2f8b77a7]]. Attention : ce chemin n'est relié que pour la voie mathématiques ; la voie physique-chimie de ce métier n'est pas reliée à ce parcours. Le concours demande une licence (bac + 3), et la section mathématiques évalue les mathématiques.

## En résumé

Trois grandes familles se dessinent : la **data et l'informatique** (data scientist, machine learning), la **finance et l'assurance** (actuaire, ingénieur financier), et les **statistiques appliquées** (biostatistique, industrie, géomarketing). Sans oublier l'enseignement.

Tu veux que je cherche les masters maths ou data autour de Lyon, pour voir ce qui existe près de toi ?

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

## Tâche 57d86e077c

### Messages précédents

Élève : Je suis en L1 maths à Lyon, je veux savoir vers quels métiers ça peut mener.
Assistant : Bonne question — et tu as de la chance, les maths ouvrent beaucoup de portes. Voici ce que disent les données officielles sur les métiers accessibles depuis une licence de Mathématiques.

**Important d'abord** : ce qui suit, ce sont les conditions d'accès aux métiers (le chemin officiel pour y arriver), pas ce que deviennent concrètement les diplômés.

## Accessible dès la licence (bac + 3)

La licence de maths est la formation minimale pour deux métiers :
- **Médiateur/trice scientifique**
- **Statisticien/ne**

Cette liste se limite aux formations de ma base ; la fiche Onisep en cite d'autres.

## Via un master compatible

Le ministère juge ta licence compatible avec plusieurs mentions de master, qui débouchent chacun sur des métiers différents :

- **Master Actuariat** : actuaire, gestionnaire actif/passif, souscripteur/trice
- **Master Mathématiques** : data scientist, biostatisticien/ne, ingénieur traitement de l'image, statisticien en analyse sensorielle, responsable biométrie
- **Master Mathématiques appliquées, statistique** : actuaire, architecte big data, ingénieur financier, économètre statisticien, statisticien industriel, chargé d'études média, consultant web analytique
- **Master Mathématiques et applications** : cryptologue, gestionnaire de crise cyber, data scientist, ingénieur financier, statisticien en géomarketing
- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) : démographe, chargé d'études économiques, data manager
- **Master Science des données** : data analyst, data scientist, ingénieur machine learning

## L'enseignement

Pour devenir professeur, le chemin officiel est : le concours externe du CAPES section mathématiques, puis le master M2E mention Professeur du second degré, qui mène au métier de professeur/e de maths ou de physique-chimie. Attention : ce chemin n'est relié que pour la voie mathématiques ; la voie physique-chimie de ce métier n'est pas reliée à ce parcours. Le concours demande une licence (bac + 3), et la section mathématiques évalue les mathématiques.

## En résumé

Trois grandes familles se dessinent : la **data et l'informatique** (data scientist, machine learning), la **finance et l'assurance** (actuaire, ingénieur financier), et les **statistiques appliquées** (biostatistique, industrie, géomarketing). Sans oublier l'enseignement.

Tu veux que je cherche les masters maths ou data autour de Lyon, pour voir ce qui existe près de toi ?

Sources :
- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)
- MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions de licence avec les mentions de master
- Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES et master M2E (3 pages, relevé du 05/10/2026)

### Message de l'élève

Et concrètement pour devenir actuaire ?

### RÉPONSE à vérifier

Très bonne cible pour un profil maths. Voici le chemin officiel, étape par étape.

## Le diplôme qu'il te faut

Le niveau d'accès au métier d'actuaire est le bac + 5 [[f-4f467af1]]. La fiche Onisep cite 7 formations minimales, dont 2 dans ma base : le master **Actuariat** [[m-00af357c]] et le master **Mathématiques appliquées, statistique** [[m-ac5090d8]]. Bonne nouvelle : la licence **Mathématiques** est l'une des licences compatibles avec ces deux masters [[c-59e2efbf]] [[c-e7c4fdac]] — ta L1 actuelle est donc exactement sur le chemin.

## Le statut d'actuaire associé

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé : l'Ensae, l'université Paris-Dauphine, l'Isfa (Institut de science financière et d'assurances) de Lyon 1, l'Isup de Paris 6, l'université de Strasbourg 1, l'Euria de Brest, et l'Essec (filière actuariat-assurance en partenariat avec l'Isup et le collège des Ingénieurs). D'autres établissements préparent aussi au métier, comme l'Iriaf de Poitiers ou l'IMA de l'UCO d'Angers. Les diplômes cités à bac + 5 : diplôme d'actuaire, diplôme de statisticien mention actuariat, master mention actuariat, mathématiques appliquées-statistiques ou finance [[f-10f26de7]].

## Les masters Actuariat dans ma base

J'en trouve 13 dont l'intitulé contient « Actuariat ». Celui qui devrait t'intéresser en premier :

**Master Actuariat, université Claude Bernard Lyon 1** [[mm:1601962N73AH]] — la même université que l'Isfa cité ci-dessus : capacité d'accueil de 70 places (campagne en cours), 788 candidatures lors de la campagne précédente, taux d'accès de 18 % (campagne précédente).

Quelques autres, pour te donner une idée du paysage :
- Sorbonne Université [[mm:1900236GVS5J]] : 52 places, 1038 candidatures (campagne précédente), taux d'accès 15 %
- Paris-Saclay, parcours ISADS [[mm:1501354GXU15]] : 18 places, 856 candidatures, taux d'accès 8 %
- Bordeaux [[mm:1602453XIGN6]] : 25 places, 706 candidatures, taux d'accès 8 %
- Strasbourg [[mm:1800615USYMI]] : 20 places, 181 candidatures, taux d'accès 15 %
- Le Mans [[mm:1703353WK73P]] : 35 places, 288 candidatures, taux d'accès 25 %
- Rouen [[mm:1701990PLUI6]] : 24 places, 298 candidatures, taux d'accès 35 %
- Brest (UBO) [[mm:1702707U6ADZ]] : 30 places, taux d'accès 12 % — chiffres de la session 2025, ce master étant absent de MonMaster 2026

Certains existent aussi en alternance (Poitiers, UCO Angers). Attention : le taux d'accès est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être pris, et ces chiffres auront bougé d'ici ta candidature.

## Ton plan concret

1. **Terminer ta licence** (3 ans au total, tu es en L1) — la mention Mathématiques te rend éligible aux masters Actuariat.
2. **En L3, candidater sur MonMaster** : le master Actuariat de Lyon 1 en priorité vu ta localisation, plus quelques vœux ailleurs (Strasbourg et Le Mans semblent moins tendus que Paris).
3. **Le master dure 2 ans**, ce qui t'amène au bac + 5 requis.

Tu veux que je compare côte à côte Lyon 1 avec deux ou trois autres masters, ou que je te détaille la procédure MonMaster (calendrier, dossier) ?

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

## Tâche 8689a9ef33

### Messages précédents

(aucun)

### Message de l'élève

Je veux devenir actuaire, quel parcours depuis le bac ?

### RÉPONSE à vérifier

C'est un métier de niveau **bac + 5** [[f-4f467af1]] : depuis le bac, le parcours le plus courant passe par une licence puis un master. Voici le chemin.

**Étape 1 : une licence en 3 ans**

Ce que j'ai vérifié dans Parcoursup : une recherche sur les formations dont l'intitulé contient « actuariat » ne donne aucun résultat dans ma base ; en élargissant à « actu », je trouve 3 formations, toutes au Mans Université. La plus intéressante pour toi : la double licence Mathématiques / Économie, parcours « Sciences actuarielles et financières » [[psup:17173]] — 40 places et un taux d'accès de 54 % (session 2025). Les deux autres [[psup:26994]] [[psup:8745]] sont le même portail Mathématiques et Applications, hors parcours actuariel. Je n'ai donc trouvé, dans ma base, aucune formation post-bac dédiée à l'actuariat (type BTS ou BUT) ni d'autre licence à intitulé actuariel — mais ma base ne couvre pas tout : si tu veux être sûr, cherche « actuariat » directement sur Parcoursup.

En pratique, on commence presque toujours par une licence généraliste à dominante maths ou économie. Le ministère juge 10 licences compatibles avec le master Actuariat, dont 5 dans ma base : Mathématiques [[c-59e2efbf]], Économie [[c-a7bc8039]], Économie et gestion [[c-dc5e8bfd]], Économie-mathématiques [[c-f5399b04]] et Informatique-mathématiques [[c-89446b3f]]. Une licence de maths (ou maths-éco) est la voie la plus directe, le métier étant très centré sur les probabilités et les statistiques. Le parcours du Mans illustre bien cette logique : une double licence maths-éco, et la même université propose un master Actuariat [[mm:1703353WK73P]].

**Étape 2 : un master en 2 ans**

La fiche Onisep du métier cite 7 formations minimales, dont 2 dans ma base : le master « Actuariat » [[m-00af357c]] et le master « Mathématiques appliquées, statistique » [[m-ac5090d8]].

J'ai 13 masters d'actuariat dans ma base. Quelques exemples, avec leurs chiffres :
- Master Actuariat de l'université Lyon 1 (l'ISFA, reconnu par l'Institut des actuaires) [[mm:1601962N73AH]] : capacité d'accueil de 70 places (campagne en cours), 788 candidatures lors de la campagne précédente, taux d'accès de 18 % (campagne précédente).
- Master Actuariat de Sorbonne Université (l'ISUP, lui aussi reconnu) [[mm:1900236GVS5J]] : 52 places, 1038 candidatures, taux d'accès de 15 %.
- Master Actuariat de Strasbourg [[mm:1800615USYMI]] : 20 places, 181 candidatures, taux d'accès de 15 %.
- Master Actuariat de Brest (l'EURIA) [[mm:1702707U6ADZ]] : 30 places, 322 candidatures, taux d'accès de 12 % (session 2025, master absent de MonMaster 2026).
- Master Actuariat du Mans [[mm:1703353WK73P]] : 35 places, 288 candidatures, taux d'accès de 25 %.

Précision importante : le taux d'accès, c'est la part des candidats qui ont reçu une proposition, jusqu'au rang du dernier appelé — ce n'est pas une probabilité d'être admis pour toi.

**L'autre grande voie : les formations reconnues par l'Institut des actuaires**

L'Institut des actuaires reconnaît 8 formations initiales donnant accès au statut d'actuaire associé, parmi lesquelles l'ENSAE, l'université Paris-Dauphine, l'ISFA (Lyon 1), l'ISUP (Paris 6), l'université de Strasbourg 1, l'EURIA (Brest) et l'ESSEC (filière actuariat-assurance en partenariat avec l'ISUP) [[f-10f26de7]]. D'autres établissements préparent aussi au métier, comme l'IRIAF de Poitiers ou l'IMA de l'UCO d'Angers [[f-10f26de7]].

Pour affiner (licence la mieux placée pour toi, masters près de chez toi), deux questions :
- Tu es en quelle voie de bac, et avec quelles spécialités ?
- Tu as une idée de la région où tu voudrais étudier ?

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
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "actuariat", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
0 formation(s) trouvée(s)
0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail l'informatique, le numérique, la santé et les maths, et l'apprentissage seulement en partie. Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma base », jamais « il n'en existe pas ».
--- sortie 4 ---
[mettre_a_jour_profil] Profil enregistré : {"interets": ["actuaire", "actuariat"]}
--- sortie 5 ---
[chercher_formations] Filtres appliqués : {"session": "2025", "intitule_contient": "actu", "intitule_regle": "chaque mot du motif commence un mot de l'intitulé ; sigles dépliés"}
3 formation(s) trouvée(s)
- [psup:17173] Double licence - Mathématiques / Economie - DOUBLE licence Économie - Mathématiques parcours Sciences actuarielles et financières | Le Mans Université | Le Mans : Places : 40 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 54 % (session 2025, S2)
- [psup:26994] Licence - Portail Mathématiques - Mathématiques et Applications - HORS parcours Sciences actuarielles et financières | Le Mans Université | Le Mans : Places : 5 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 95 % (session 2025, S2)
- [psup:8745] Licence - Portail Mathématiques - Mathématiques et Applications - HORS parcours Sciences actuarielles et financières | Le Mans Université | Le Mans : Places : 55 places (session 2025, page relevée le 2026-09-25, S1) ; Taux d'accès : 100 % (session 2025, S2)
Sources : S1 Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI ; S2 MESR (SIES), jeu fr-esr-parcoursup, session 2025

## Tâche b05a741017

### Messages précédents

(aucun)

### Message de l'élève

Quels métiers après un master Mathématiques appliquées, statistique ?

### RÉPONSE à vérifier

Voici ce que ma base officielle (Onisep) relie à ce master. Précision importante : ce sont les **conditions d'accès** aux métiers — ce master y est cité comme formation minimale — pas un relevé de ce que deviennent les diplômés.

**Métiers dont ce master est une formation minimale :**

*Données et numérique*
- data scientist (niveau d'accès : bac + 5) [[m-8960ffbb]]
- architecte big data (niveau d'accès : bac + 5) [[m-039a9a23]]
- data manager (niveau d'accès : bac + 3) [[m-2c3d0c6e]]
- consultant web analytique (niveau d'accès : bac + 3) [[m-2676b3d1]]

*Statistique et recherche*
- statisticien/ne (niveau d'accès : bac + 3) [[m-fe931367]]
- statisticien/ne industriel/le (niveau d'accès : bac + 5) [[m-fb8e318c]]
- statisticien/ne en analyse sensorielle (niveau d'accès : bac + 5) [[m-edd4ef43]]
- biostatisticien/ne (niveau d'accès : bac + 5) [[m-039a9a23]]
- économètre statisticien/ne (niveau d'accès : bac + 5) [[m-9fa0cd47]]

*Finance et assurance*
- actuaire (niveau d'accès : bac + 5) [[m-ac5090d8]]
- ingénieur/e financier/ère (niveau d'accès : bac + 5) [[m-47a98437]]
- responsable des produits structurés actions (niveau d'accès : bac + 5) [[m-6b5f2601]]

*Médias et études*
- chargé/e d'études média (niveau d'accès : bac + 5) [[m-c96fe1c8]]

**La voie recherche :** ce master peut aussi mener vers un doctorat en mathématiques, puis vers le métier d'enseignant/e-chercheur/euse [[e-177ccfcd]] [[m-35ff1f8c]].

Deux nuances à garder en tête :
- Pour les métiers affichés à bac + 3 (statisticien, data manager, consultant web analytique), la fiche Onisep cite aussi des formations plus courtes : le master est l'un des chemins possibles, pas le seul.
- « Formation minimale » veut dire nécessaire pour accéder au métier, pas suffisante : certaines fiches demandent en plus une expérience, un concours ou une spécialisation.

Je n'ai pas de chiffre officiel de salaire pour ces métiers. Si l'un d'eux t'intéresse (actuaire, data scientist, biostatisticien...), dis-le-moi et je te détaille ses formations d'accès et ses étapes.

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
