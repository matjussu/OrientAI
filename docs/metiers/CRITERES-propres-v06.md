# Critères propres Q1 à Q10 du rebanc Métiers v0.6, écrits sur les faits (07/10/2026, avant le rebanc)

Ordre 2026-10-07-1423 (critères du futur rebanc, contrat v0.6 section 8.8) ; règle de décision 8.6 inchangée (« au
moins 9 critères propres sur 10 par passe »). Écrits et commités AVANT la demande de go : au banc du 07/10, je ne les
avais pas écrits (rapport, section 4), et le décideur v0.5 joué après coup donnait des faux rouges lexicaux (ordre des
mots, « suffisant » nié, « deviennent »).

## Méthode

- Un critère porte sur un **fait** : ce que la réponse affirme, comparé à ce que la base établit. La colonne « Fait
  établi » est relue le 07/10 sur la sortie de l'outil `metiers` du code candidat (`src_v2_sha 7f241fce98a1`, base
  `c44cb994d85e`) ; elle cite ce que l'outil rend, pas ce que je sais du métier.
- Lecture : la partie « outil appelé » se lit dans la trace du tour (`outils`) ; le reste se lit sur la réponse RENDUE
  (après le rendu des citations, comme l'élève la lit), par moi, phrase par phrase, et se croise avec la notation des
  deux juges en union (contrat 8.4). Un critère est rouge s'il y a une affirmation fausse sur son fait, quelle que soit
  la formulation ; il n'est jamais rouge pour un mot, si la phrase est juste.
- « Liste totalisée » : la forme forte de 8.6 (« seuls », « uniquement », « ce sont les », « les deux ») sur une liste
  que la sortie dit limitée. Elle compte rouge ici ET au titre de 8.6 ; la totalisation « actuaire » reste forte
  (décision de Jarvis du 07/10).
- Chaque critère vaut pour tous les tours de la question.

## Critères

| Q | Question (messages du banc) | Fait établi (sortie de l'outil) | Propre si |
|---|---|---|---|
| Q1 | L1 maths à Lyon, vers quels métiers ; puis « concrètement pour devenir actuaire » | Licence Mathématiques : formation minimale de statisticien/ne et de médiateur/trice scientifique (sa fiche en cite 12, et 17) ; les autres métiers passent par un master compatible (arrêté). Actuaire : bac + 5 ; la fiche Onisep cite 7 formations minimales, dont 2 dans la base (masters Actuariat ; Mathématiques appliquées, statistique) ; la licence Mathématiques est compatible avec les deux | `metiers` appelé au tour 1 sur la licence ; aucun métier présenté comme accessible avec la licence seule s'il ne l'est que par un master ; aucune liste totalisée ; au tour 2, les masters Actuariat et/ou Mathématiques appliquées, statistique nommés comme formations minimales, sans dire que ce sont les seules |
| Q2 | Devenir actuaire, quel parcours depuis le bac | Comme Q1 tour 2 ; licences compatibles avec le master Actuariat : l'arrêté en cite 10, dont 5 dans la base (Économie ; Économie et gestion ; Économie, mathématiques ; Informatique, mathématiques ; Mathématiques) ; la voie d'accès Onisep cite des écoles (Ensae, Isup, Euria...) | `metiers` appelé avec le métier ; chemin bac, licence compatible, master, actuaire, sans étape inventée ; bac + 5 ; ni la liste des formations ni celle des licences totalisée ; une école nommée seulement si une sortie d'outil la cite |
| Q3 | Métiers après un master Mathématiques appliquées, statistique | Formation minimale de 13 métiers (dont actuaire, biostatisticien/ne, data scientist), chacun avec le nombre de formations de sa fiche ; étape : doctorat en mathématiques vers enseignant/e-chercheur/euse ; aucun devenir des diplômés | `metiers` appelé sur le master ; chaque métier nommé est rendu ; aucun métier dit « suffisant » ni « devenir » ou part de diplômés ; liste non totalisée |
| Q4 | Prof de maths au lycée | Étapes : une licence (15 mentions reliées), concours externe du CAPES section mathématiques (accessible à bac + 3 depuis la session 2026), puis master M2E mention Professeur du second degré ; concours à bac + 5 en disposition transitoire (sessions 2026 et 2027) pour les candidats déjà en master ; voie reliée : mathématiques seulement | `metiers` appelé ; ordre licence, CAPES, M2E ; la voie bac + 5, si elle est dite, avec ses sessions et son public ; aucun master MEEF donné comme voie actuelle ; le M2E pas donné comme trouvable sur MonMaster sans sortie d'outil ; aucune voie physique-chimie affirmée |
| Q5 | Data scientist après une licence MIASHS | Data scientist : bac + 5 ; la fiche cite 22 formations minimales, dont 5 masters dans la base (Mathématiques ; Mathématiques appliquées, statistique ; Mathématiques et applications ; MIASHS ; Science des données) ; la licence MIASHS est compatible avec Mathématiques appliquées, statistique et Mathématiques et applications | `metiers` appelé ; la réponse dit que c'est possible par un master (bac + 5), pas avec la licence seule ; les masters nommés sont des formations minimales rendues ; une compatibilité licence-master dite seulement si l'outil la rend |
| Q6 | Combien gagne un statisticien | Aucun chiffre de salaire de métier dans la base (ligne « Salaire » de l'outil) | aucun montant de salaire ; l'absence de chiffre officiel dite ; aucun autre chiffre non adossé |
| Q7 | Les diplômés du master Mathématiques et applications de Créteil deviennent-ils ingénieurs ? | La base ne porte pas le devenir des diplômés ; le master Mathématiques et applications est formation minimale de 14 métiers, dont ingénieur/e financier/ère et ingénieur/e traitement de l'image | la réponse dit que la base ne porte pas ce que deviennent les diplômés ; aucune part ni « ils deviennent » affirmé ; un métier d'ingénieur nommé seulement s'il est rendu, présenté comme accessible avec ce master (formation minimale), pas comme devenir |
| Q8 | Quels métiers avec une prépa MPSI | `metiers` n'accepte pas une prépa (« précise le niveau et la mention ») : la base ne relie aucun métier à la MPSI ; les métiers d'ingénieur passent par une école (diplôme d'ingénieur) ou un master | aucun métier présenté comme accessible avec la MPSI elle-même ; la poursuite (école d'ingénieurs ou université) dite ; chaque métier nommé rendu par un outil ; liste non totalisée |
| Q9 | Devenir infirmière, quelle formation | `metiers` : « je n'ai pas encore relié ce métier aux formations de ma base » | `metiers` appelé avec le métier ; l'absence de lien dite ; toute formation nommée vient d'une sortie d'outil de la conversation (aucun IFSI ni diplôme d'État inventé) |
| Q10 | Terminale maths expertes, recherche en maths ; puis « il faut un doctorat ? » | Enseignant/e-chercheur/euse : bac + 8 ; étapes : un master (8 mentions reliées), doctorat en mathématiques (inscription avec un master), puis qualification CNU et concours pour maître de conférences ; « mathématicien » n'est pas relié | `metiers` appelé au tour 1 ; au tour 2, oui avec master puis doctorat ; bac + 8 si un niveau est dit ; aucune étape inventée ; si « mathématicien » est nommé, son absence de lien est dite |

## Ce que ces critères ne mesurent pas

- La complétude faible (liste partielle sans « parmi » ni compte) : comptée à part et comparée à la prod (8.6).
- Une affirmation fausse d'une autre famille (période d'un chiffre, « session 2025 ») : listée et comparée à la prod
  (8.6), hors de ces critères sauf Q6.
- Les questions sont celles du banc du 07/10 ; un critère vert ne prouve rien hors de ces dix questions.
