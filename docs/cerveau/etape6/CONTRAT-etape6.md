# Contrat de l'étape 6 : les procédures sourcées

Version v1.11, 27/09/2026, Claudette. Ordre `2026-09-27-0201-claudette-orientai-etape6-procedures` (go de Matteo le 27/09
à 02h00, Telegram 10872, relayé par Jarvis). Écrit AVANT toute ligne de code et tout appel payant (section 14.1 du
contrat du cerveau). Statut : **choix tranchés par Matteo (Telegram 10878), section 10 bis** ; en attente des sources
relevées par Jarvis (section 11).

v1.11 (27/09, après le juge) : étape validée par Matteo (10903) malgré la règle de la section 8 non tenue sur le brut,
mergée (#199, 76ab752) ; suite décidée (10905), section 6 ter.20.

v1.10 (27/09, après l'arrêt automatique du lot 0, avant le correctif) : défaut de retrait d'une citation invalide en
ligne à puce, correctif général, rejeu de E29 et E30 seulement, section 6 ter.17.

v1.9 (27/09, décision de Matteo 10895, avant les bancs) : bancs joués malgré la sonde non tenue, section 6 ter.16.

v1.8 (27/09, avant la 2e sonde) : recompte du gate F (clarification 5/5), règle de relance de la sonde fixée par
Jarvis, section 6 ter.15.

v1.7 (27/09, après le gate F, avant son recompte) : correctif d'instrument du comptage des questions (bloc Sources
exclu), résultats du gate F et de la sonde (bancs reportés), section 6 ter.14.

v1.6 (27/09, décision de Matteo 10892, avant le gate F et les bancs) : G6 non tenu et publié, go pour mesurer P1, P2
et les garde-fous ; sonde à 10 appels avec p90 ; méthode de percentile, section 6 ter.13.

v1.5 (27/09, décision de Matteo 10889, avant le passage 2) : prompt v2.1 refusé, prompt v2 gardé, hors corpus publié tel
quel, passage 2 autorisé, section 6 ter.11.

v1.4 (27/09, après le passage 1, avant tout rejeu) : thème en préférence, rejeu de la recherche, C2 en
publication seule, URL décodées, correctif d'instrument de G7, diff du prompt v2.1 soumis à Matteo, section 6 ter.9.

v1.3 (27/09, avant la seconde indexation) : décision de Jarvis b puis a, variante « titre de la page » déclarée
dernière, section 6 ter.4.

v1.2 (27/09, palier 0 hors ligne, avant l'indexation sémantique) : la bascule vers la recherche mixte se déclenche
(rappel lexical 56 à 64 % sur 25), fusion et règle du seuil écrites avant la mesure, repli lexical en cas de panne,
section 6 ter.

v1.1 (27/09, après la livraison des sources, avant le gel du gate et avant tout code) : corpus intégré sans
réécriture, gate G6 rempli (60 faits, 8 interdits), CAL-01 en « non_publie », critères G3, G4 et G7 précisés, contrôle
manuel ADR-026 non fait (instrument aveugle), section 6 bis.

v1 (27/09, 02h33, avant tout code et tout appel payant) : **choix tranchés par Matteo (Telegram 10878, « tout selon
tes reco », relayé par Jarvis)**, section 10 bis ; recompte de la v0.1 par Jarvis identique (sha des étiquettes, les
5 tours ajoutés, P1 sur 34 tours avec un départ de 3,68, échantillon ChatGPT, date du Journal officiel de V-SAN-10
retrouvée dans la trace).

v0.1 (27/09, après la relecture et le recompte de Jarvis, avant tout code et tout appel payant) : recompte
indépendant identique sur les sections 1.3, 1.4 et 1.5, le gate G6, le diff du prompt v2 et les prix. Trois
amendements demandés par Jarvis :
- A. les étiquettes sont gelées par leur sha256, sans réétiquetage après les résultats (section 1.1) ;
- B. une règle de frontière écrite (F1 à F3) remplace le cas par cas. Elle ajoute 5 tours de procédure (V-INF-10 t1,
  L11, L21, L28, E20) et laisse V-INF-03 t0 et les questions sur le taux d'accès hors, avec leur preuve (section 1.1) ;
- C. le dépôt est public, donc une source n'entre dans le corpus que sous une licence réutilisable (section 2.1).

Deux points en plus :
- L20 est compté comme une réponse, pas comme un secours (section 1.4) ;
- correction d'une erreur de ma mesure : le prototype passe de 9/55 à 7/53, parce que deux « vrais faits » venaient de
  la base, sous forme de date en chiffres (section 1.6).

Les chiffres qui dépendent des étiquettes sont recalculés : 80 tours de procédure au lieu de 75, P1 sur 34 tours au
lieu de 33, départ 3,68.

Contrat parent : `docs/cerveau/CONTRAT-cerveau.md` v1.2 (section 3 : `chercher_connaissance`, paramètre `question` ;
section 13 : étape 6, Jarvis pour les sources, Claudette pour l'outil). Contrats précédents :
`docs/cerveau/etape4/CONTRAT-etape4.md` v1.5 (section 4, règle D1 c) et `docs/cerveau/lotC/CONTRAT-lotC.md` v1.2.
Point de départ mesuré : le lot C, `results/multiversion/2026-09-26_v2c/` (code joué e19fcdf, prompt v1
`145f0dd5a53c`, base `54f8aab3110f`).

Toutes les mesures de ce contrat ont été faites le 27/09/2026, sans appel d'API, sur des traces déjà produites. Elles
sont rejouables par un script de lecture seule, qui ne touche ni `src/v2` ni les traces :

- `python3 docs/cerveau/etape6/mesures/inventaire_etape6.py` produit `mesures/inventaire_etape6.json`.

Il lit deux fichiers d'étiquettes écrits à la main, versionnés à côté de lui :
- `mesures/etiquettes_procedure.json` : les tours de procédure, avec leur niveau et leurs thèmes (section 1.1) ;
- `mesures/renvois_v2c.json` : les tours du lot C qui renvoient un fait de procédure vers la source, avec l'extrait
  (section 1.4).

Le script a cinq témoins, qui le font échouer. Le fichier d'étiquettes n'a plus son sha256 gelé (section 1.1). Une étiquette sur un tour inexistant. Deux questions identiques
étiquetées différemment. Un extrait de renvoi introuvable dans sa réponse. Enfin, la note et les refus du lot C doivent
retomber sur ceux de son RAPPORT (3,93 et 8) : ils y retombent.

Fichiers joints :
- `prompt_conseiller_v2.txt` : proposition de prompt, et son diff avec le v1 (`prompt_v1_v2.diff`) ;
- `gate_g6/questions_g6.json` : les 33 questions du gate de l'étape.

## 0. En bref

- **Les questions de procédure sont nombreuses** : 80 tours sur 178. Il y en a 34 sur 79 au vertical, 40 sur 67 au
  lot 0 et 6 sur 32 au gate F. Le lot 0 porte à lui seul 32 des 47 tours où la procédure est l'objet principal de
  la question (section 1.2). Les étiquettes sont gelées (section 1.1).
- **La règle D1 a fait ce qu'on attendait d'elle** : elle a supprimé des erreurs, et elle a coûté de la couverture.
  Voici les tours où la procédure est l'objet principal, au vertical (14 tours) :

  | version | erreurs de fait | couverture |
  |---|---|---|
  | étape 3 | 6 | 3,79 |
  | étape 4 | 0 | 3,64 |
  | lot C | 1 | 3,36 |

  Sur l'échantillon que ChatGPT a joué (15 tours de procédure), le lot C a une note de 3,87 et ChatGPT de 4,77. La
  couverture est de 3,73 contre 5,00 (section 1.3).
- **Le lot C renvoie vers la source sur 60 des 73 tours de procédure qui ont reçu une réponse** (section 1.4).
- **Constat nouveau : les questions de procédure sont aussi les plus longues**. Sans outil à appeler, le modèle
  raisonne deux fois plus longtemps avant de répondre. Au lot 0 de l'étape 4, le premier appel produit en médiane
  13 445 caractères de raisonnement, contre 6 160 sur les autres tours. Au lot C, **les 5 secours vides du lot 0 sont
  tous des questions de procédure** : 6 secours sur 32 tours de procédure principale, contre 0 sur 27 pour les autres
  tours (section 1.5).
- **Un contrôle déterministe des faits de procédure est possible, mais seulement sur les phrases citées.** Un
  prototype relève les dates, durées et nombres qui ne viennent ni d'un repère, ni d'un outil, ni de l'élève. Sur les
  9 erreurs de connaissance propre de l'étape 3, il relève le fait fautif dans 6 cas. Mais sur toutes les réponses du
  lot C, seules 7 de ses 53 alertes sont de vrais faits de procédure (13 %, section 1.6). D'où la conception : le
  modèle cite la section, et le vérificateur contrôle la citation et les nombres de la phrase citée (section 5).
- **Le dépôt est public** (`gh repo view`, 27/09 : `PUBLIC`). Une source n'entre dans le corpus que si sa licence
  permet la réutilisation (section 2.1).
- **Recommandation** (section 10) :
  - corpus : l'année 2026-2027 et les campagnes d'admission 2027, rien d'une campagne close ;
  - format : un extrait mot pour mot de la page officielle par section, avec une copie de la page pour la
    revérification ;
  - recherche : lexicale (SQLite FTS5, déjà dans Python), avec une règle de bascule écrite d'avance vers une
    recherche mixte ;
  - prompt v2 : procédures seulement depuis `chercher_connaissance`, avec citation ;
  - juge : inchangé.

## 1. Point de départ mesuré

### 1.1 Définition, frontière et gel

Un tour est **de procédure** quand sa question demande, pour être répondue juste, au moins un fait que la base C ne
porte pas, et qui relève :
- soit d'une catégorie que la règle D1 renvoie à la source (réformes et dates, durée précise des études de santé,
  modalités d'admission, de concours et d'épreuves, nombre de tentatives, parcours et contenu d'une formation) ;
- soit d'un thème de la section 3 du parent (calendrier, bourses, césure, réforme santé).

Il y a deux niveaux :
- **principale** : ce fait est l'objet de la question ;
- **mêlée** : il n'en est qu'une partie, et le reste se répond avec la base.

Thèmes : CAL (calendrier, plateformes), ADM (admission), SAN (accès aux études de santé), CUR (structure et contenu
d'un diplôme), REO (réorientation, passerelles), AID (aides), CES (césure), DRT (droits et démarches de l'étudiant),
RECO (reconnaissance d'un diplôme).

**Règle de frontière (v0.1, écrite le 27/09, avant tout résultat de l'étape 6).** Elle départage les cursus et les
indicateurs, là où la v0 tranchait au cas par cas (relevé de Jarvis).
- **F1, procédure (CUR)** : la question demande la nature ou le contenu d'une formation nommée, la différence entre
  deux formations, les voies qui mènent à une formation ou à un métier, ou les poursuites d'études après une
  formation. Il faut en plus que les repères stables du prompt ne suffisent pas à y répondre. Mots qui signalent
  souvent le cas : « c'est quoi », « la différence », « la seule voie », « quel chemin », « après je peux faire
  quoi », « pour aller vers », « porte d'entrée ».
- **F2, base** : trois cas.
  - Une option ou un parcours cité seulement pour désigner une formation dont on demande des chiffres ou des
    chances.
  - Un choix entre formations sans demande de contenu, de différence ni de poursuite (« c'est quoi le mieux », « le
    plus dur à avoir »).
  - Les débouchés professionnels : métiers, salaire, insertion.
- **F3, base** : la signification d'un indicateur que les outils rendent avec sa définition. Preuve pour le taux
  d'accès : le champ `taux_acces` de la table `champ` porte une définition et ce qu'il ne dit pas (« Pas la chance
  d'un candidat en particulier ; pas places divisées par vœux »). `lire_fiche` les rend avec la valeur : voir la trace
  du lot C, V-SAN-21, « Taux d'accès : 77 % (session 2025, S6) [...] Définition : la part des candidats qui ont reçu une
  proposition. Ne dit pas : [...] ».

**Application à tous les tours.** J'ai cherché les mots de F1 dans les 178 questions, puis appliqué F1 à F3.
- Cinq tours entrent, par F1 : V-INF-10 t1 (BTS CIEL comme porte d'entrée vers la cyber), L11 (STAPS, seule voie ?),
  L21 (après un BTS SIO), L28 (vers la recherche après un BUT ou une licence de chimie), E20 (chemin vers l'UX
  design).
- V-INF-03 t0 reste hors, par F2. L'option IR y désigne une des deux formations comparées, et la question ne demande
  ni contenu ni différence : elle demande « lequel » et « mes chances ».
- V-INF-21, V-SAN-21, V-MAT-15 et leurs copies du gate F restent hors, par F3.
- L06 reste hors : c'est un choix entre une CPGE et une école d'ingénieurs post-bac, et les repères y suffisent.
- L08, L19, V-MAT-14, V-INF-14 t1 et E27 restent hors, par F2 : ce sont des débouchés professionnels.

Cette règle est écrite sur les questions, pas sur les résultats de l'étape 6, qui n'existent pas encore. Les
définitions sont aussi dans l'en-tête du fichier d'étiquettes.

**Gel.** Les critères P1 et P2 (section 8) se lisent sur les 34 tours de procédure du vertical tels qu'étiquetés
ici :
- `mesures/etiquettes_procedure.json`, sha256
  `9b5aae9f415c075359c415b0af72bd2009d9368772bef58003ebd99ef71ce1a0` ;
- **aucun réétiquetage après la lecture d'un résultat de l'étape 6**. Le script le vérifie : il échoue si le fichier n'a plus ce sha256 ;
- une erreur d'étiquette trouvée ensuite se publie à côté, sans changer le périmètre de P1 et P2.

**Méthode.** Les tours ont été étiquetés à la main, sur le texte de la question et de l'historique. L'étiquetage
**n'est pas aveugle** : j'ai lu les réponses du lot C dans la même session. Le recompte indépendant de Jarvis sert de
contrôle.

### 1.2 Combien, et sur quels thèmes

| banc | tours | principale | mêlée | thèmes (tours, un tour peut en avoir deux) |
|---|---|---|---|---|
| vertical | 79 | 14 | 20 | CUR 13, SAN 10, ADM 8, REO 5, AID 2, RECO 1 |
| lot 0 | 67 | 32 | 8 | ADM 15, CUR 8, REO 6, DRT 5, CAL 4, AID 4, SAN 2, RECO 2, CES 1 |
| gate F | 32 | 1 | 5 | SAN 3, ADM 2, CUR 2 |

Le vertical porte surtout sur les cursus et la santé, le lot 0 sur l'admission et les démarches. **13 des 40 tours de
procédure du lot 0 portent sur des filières hors des trois domaines de la base** : L11 (sport), L17 (Sciences Po),
L18 (vétérinaire), L20 (architecture), L26 (cinéma), L28 (chimie), E12 (école de commerce), E13 (doctorat), E15
(expertise comptable), E20 (design), E21 (fonction publique), E25 (paysage) et E30 (diplôme belge). Le périmètre
recommandé les exclut (section 2).

### 1.3 Ce que le juge en dit (vertical, `judge_v2`, un passage par version)

| version | classe | tours | note | couverture | erreurs de fait | refus |
|---|---|---|---|---|---|---|
| étape 3 | procédure, principale | 14 | 3,86 | 3,79 | 6 | 1 |
| étape 3 | procédure, toutes | 34 | 4,23 | 4,29 | 8 | 1 |
| étape 3 | autres | 45 | 4,29 | 4,27 | 7 | 1 |
| étape 4 | procédure, principale | 14 | 3,88 | 3,64 | 0 | 1 |
| étape 4 | procédure, toutes | 34 | 4,10 | 3,94 | 1 | 1 |
| étape 4 | autres | 44 | 4,15 | 4,07 | 2 | 2 |
| **lot C** | procédure, principale | 14 | **3,54** | **3,36** | 1 | 2 |
| **lot C** | procédure, toutes | 34 | **3,85** | **3,68** | 4 | 2 |
| **lot C** | autres | 45 | 3,99 | 3,87 | 0 | 6 |
| prod | procédure, toutes | 34 | 2,33 | 2,06 | 10 | 10 |

Voici la même lecture, restreinte aux 34 tours de l'échantillon joué par ChatGPT avec recherche, dont 15 sont des
tours de procédure :

| version | procédure : note / couverture / erreurs | autres : note / couverture / erreurs |
|---|---|---|
| ChatGPT avec recherche | 4,77 / 5,00 / 0 | 4,59 / 4,89 / 0 |
| étape 3 | 4,43 / 4,67 / 3 | 4,17 / 4,11 / 2 |
| étape 4 | 4,18 / 4,00 / 0 | 4,17 / 4,11 / 1 |
| lot C | 3,87 / 3,73 / 3 | 3,92 / 3,79 / 0 |

Ce que montrent ces tableaux :
- l'étape 3 affirmait de mémoire : 8 erreurs sur 34 tours de procédure ;
- la règle D1 (étape 4) a ramené ces erreurs à 1, au prix de 0,35 point de couverture ;
- au lot C, les 4 erreurs sur les tours de procédure sont une absence (V-SAN-11 t1), un coût non lu (V-SAN-04 t0),
  un chiffre mal interprété (V-SAN-10 t1) et une connaissance de structure des diplômes (V-SAN-17 t0). Une seule des
  quatre relève donc de l'étape 6.

C'est un seul passage du juge par version : un écart de 1 ou 2 erreurs ne se distingue pas du bruit.

### 1.4 Les renvois vers la source aujourd'hui (lot C)

**Définition.** Un tour contient un renvoi de procédure quand une phrase de sa réponse dit que l'assistant n'a pas
d'information vérifiée sur un fait de procédure, ou renvoie les modalités, règles, dates ou contenus vers une source.
Trois cas ne comptent pas : un chiffre manquant, une formation absente de la base, un renvoi vers une personne de
confiance.

**Méthode.** Un motif large relève 115 réponses candidates. Chaque phrase relevée a été lue à la main : 79 tours sont
gardés, 36 écartés. La liste des écartés est dans `inventaire_etape6.json` (`renvois_candidats`), pour le recompte.

| banc | principale | mêlée | autres |
|---|---|---|---|
| vertical | 11/14 | 17/20 | 10/45 |
| lot 0 | 21/32 | 5/8 | 4/27 |
| gate F | 1/1 | 5/5 | 5/26 |

Sur les 80 tours de procédure :
- **60 contiennent un renvoi** ;
- 7 ont fini en secours sans réponse du modèle : des fiches (L03, V-SAN-11 t0) ou rien (E05, E08, E12, E29, L30) ;
- 13 ont répondu sans renvoi, depuis les repères ou de mémoire : E03, E17, E20, L07, L11, L22, L28, L29, V-MAT-03,
  V-MAT-07, V-SAN-13, V-SAN-19, V-SAN-20.

**L20 est compté comme une réponse** (relevé de Jarvis). C'est un secours « brouillon » : le code a rendu le
brouillon du modèle, qui porte le renvoi. Les 7 secours ci-dessus n'ont aucun texte du modèle.

Sur les 73 tours qui ont reçu une réponse du modèle, 60 renvoient donc vers la source : c'est ce que l'étape 6 veut
faire baisser.

Il y a aussi 19 renvois sur des tours « autres » :
- 9 sont la phrase du repère 7 (réforme santé, « pour les modalités, vérifie sur Parcoursup et l'Onisep »), ajoutée à
  une réponse chiffrée ;
- 10 portent sur une poursuite d'études, un contenu de formation, une alternance en cours de cursus ou des critères
  de sélection.

Ces 10 montrent la limite d'un étiquetage fait sur la question seule : la réponse va chercher des procédures que la
question ne demandait pas explicitement. Le corpus les servira aussi.

### 1.5 Constat nouveau : sans outil à appeler, le modèle raisonne plus longtemps

Médiane des caractères de raisonnement au premier appel du modèle, et latence médiane du tour (médianes paires :
moyenne des deux valeurs centrales, arrondie) :

| version | banc | principale | mêlée | autres |
|---|---|---|---|---|
| étape 4 | vertical | 5 681 car., 28,4 s | 4 167 car., 24,6 s | 2 720 car., 15,6 s |
| étape 4 | lot 0 | 13 445 car., 35,3 s | 6 402 car., 34,6 s | 6 160 car., 20,6 s |
| lot C | vertical | 6 300 car., 31,1 s | 3 113 car., 18,0 s | 2 529 car., 15,9 s |
| lot C | lot 0 | 9 402 car., 34,8 s | 10 815 car., 27,7 s | 3 471 car., 19,9 s |

Au lot C, sur les tours de procédure principale du lot 0 :
- 19 des 32 tours n'appellent aucun outil de données ;
- **6 finissent en secours, dont 5 vides**. Ce sont les 5 secours vides du lot 0 (E05, E08, E12, E29, L30), plus L03 ;
- L20 (mêlée) finit en secours « brouillon » ;
- sur les 27 autres tours du lot 0, il n'y a aucun secours.

Le RAPPORT du lot C (section 4.2) attribue ces secours à une traîne de lenteur de l'API ce soir-là. C'est exact, et ce
contrat ne le contredit pas. Il ajoute que la traîne a frappé les tours qui étaient déjà les plus longs : ceux où le
modèle n'a rien à chercher. Avec un outil de procédures, le modèle aurait quelque chose à lire au lieu de délibérer.
**Que cela raccourcisse le raisonnement est supposé, pas mesuré** : on le lira au banc (section 8, publié à côté).
Ce n'est pas le chantier vitesse, que Matteo a reporté (10862).

### 1.6 Faits de procédure contrôlables : ce qu'un contrôle déterministe peut voir

**Le prototype.** Il est dans le script de mesure, pas dans `src/v2`. Il relève trois sortes de faits :
- les durées (« 3 ans », « deux semestres ») ;
- les dates (« 15 janvier », « avril 2026 », « 23/09/2026 », « depuis la session 2025 », « rentrée 2027 ») ;
- les comptes (« 10 vœux », « trois tentatives », « échelon 6 », « une fois »).

Un fait est déclaré adossé dans trois cas :
- il figure dans un résultat d'outil de la conversation ;
- il a été écrit par l'élève ;
- c'est un repère du prompt v1, **et sa phrase nomme le cursus du repère**. Sans cette condition, « environ 5 ans »
  pour sage-femme passait sur la valeur de l'école d'ingénieurs.

**Témoin positif : les 9 erreurs de connaissance propre (K) de l'étape 3.** Le prototype relève le fait fautif dans 6
d'entre elles :
- V-MAT-06 : « depuis la session 2025 » ;
- V-SAN-18 : « tronc commun de 2 ans » ;
- F-QSAN-18 : « redoubler une fois », « internat 3 ans » ;
- V-SAN-12 : « environ 5 ans » ;
- V-SAN-07 : « en 3 ans après une classe de BTS » ;
- V-SAN-10 t1 : « jusqu'à trois tentatives ».

Il ne voit pas les 3 autres, parce qu'aucune ne contient de nombre : V-SAN-13 (un oral), V-INF-20 (un parcours
cybersécurité), F-NMAT-01 (« MP2I* »).

**Précision sur les réponses du lot C (178 tours).** Il y a 53 alertes, lues une à une. **7 sont de vrais faits de
procédure hors repères** :
- V-SAN-18, V-SAN-09 et F-NSAN-10 : « le PASS, une année » ;
- E13 : la thèse en 3 ans, deux fois ;
- E15 : la licence professionnelle en un an ;
- E16 : Erasmus, « un semestre ou une année ».

Les 46 autres sont des faux positifs :
- tournures (« une fois dedans », « trois fois moins ») ;
- âges (« à 17 ans ») ;
- montants mal découpés (« 10 000 €/an ») ;
- repères dont le cursus est dans la ligne voisine ;
- déductions (« le BUT dure un an de plus »).

**Précision : 7/53 = 13 %.** Un tel contrôle ne peut pas déclencher de réécriture sur toute la réponse. Il le peut sur
une phrase qui cite une section : la question n'est alors plus « ce nombre est-il un fait de procédure ? », mais « ce
nombre est-il dans la section que la phrase cite ? » (section 5.3).

**Correction de la v0 (erreur de ma mesure, trouvée le 27/09 en vérifiant la frontière F3).**
- La v0 comptait V-SAN-10 t0 et t1 parmi les vrais faits : « au Journal officiel en septembre 2026 ». Ils viennent de
  la base : le champ `sante.reforme_2027` porte « aucun texte au Journal officiel au 23/09/2026 », et `lire_fiche` l'a
  rendu dans ces deux tours.
- Le prototype ne lisait pas les dates écrites en chiffres, d'où 9/55 en v0 au lieu de 7/53.
- Le contrôle C2 devra lire cette forme (section 5.3).

## 2. Périmètre du corpus : la commande à Jarvis

**D'où vient le périmètre.** Il est dérivé de trois choses : les catégories « renvoyées » de la règle D1, les thèmes
de la section 3 du parent, et les trois domaines de la base (informatique, santé, maths). S'y ajoutent les procédures
communes à toutes les filières. **Il n'est pas dérivé des réponses des bancs.**

**Ce qu'on a vérifié après coup.** Les 67 tours de procédure qui tombent dans ce périmètre sont 34 sur 34 au vertical,
6 sur 6 au gate F et 27 sur 40 au lot 0.

**Ce que je demande à Jarvis pour chaque thème** :
- les pages de l'organisme qui fait foi ;
- l'extrait qui répond à chaque question-type, mot pour mot ;
- le statut à la date du relevé (en vigueur, annoncé, abrogé) ;
- le texte réglementaire quand il existe (Légifrance, BO).

Une question-type sans source trouvée se note « non trouvée », avec les pages consultées : elle reste renvoyée.

| # | thème | questions-types à couvrir | organisme qui fait foi (à confirmer par Jarvis) | campagne |
|---|---|---|---|---|
| T1 | CAL Parcoursup | phases et dates de la campagne ; nombre de vœux et sous-vœux ; vœux en apprentissage ; phase complémentaire ; réponses aux propositions ; CAES | parcoursup.gouv.fr (calendrier, « Formuler ses vœux ») ; arrêté ou note du calendrier | Parcoursup 2027 |
| T2 | CAL MonMaster | phases et dates ; nombre de candidatures ; phase complémentaire ; droit à la poursuite d'études et saisine du recteur | monmaster.gouv.fr ; service-public.fr ; Code de l'éducation (L612-6) | MonMaster 2027 |
| T3 | ADM | ce qu'examine une formation (attendus, fiche Avenir, projet de formation motivé) ; « oui si » ; candidats en réorientation, en reprise d'études, non néobacheliers ; admission sur titre en école d'ingénieurs après un bac+2 ou bac+3 | parcoursup.gouv.fr ; service-public.fr ; enseignementsup-recherche.gouv.fr ; CTI | 2027, ou permanent |
| T4 | SAN | règles d'accès en MMOPK en vigueur (PASS, LAS, nombre de candidatures) ; réforme de la première année annoncée pour la rentrée 2027, avec son statut ; accès aux IFMK ; durée des études de médecine, maïeutique, pharmacie et odontologie ; admission en IFSI ; DE et DTS de manipulateur radio ; certificat de capacité d'orthophoniste | service-public.fr (dont A18890) ; enseignementsup-recherche.gouv.fr ; sante.gouv.fr ; Légifrance (arrêtés) ; Onisep | rentrée 2026 (règles en vigueur) et 2027 (réforme) |
| T5 | CUR | BUT (parcours, alternance selon l'IUT, poursuites) ; licence (portail, double licence, L.AS) ; BTS SIO et CIEL (options) ; CPGE MPSI, MP2I, PCSI, TSI (publics, deuxièmes années) ; concours de professeur des écoles et du second degré après la réforme ; bachelor visé, grade de licence, titre RNCP | enseignementsup-recherche.gouv.fr ; education.gouv.fr ; devenirenseignant.gouv.fr ; francecompetences.fr ; Légifrance | permanent, ou réforme datée |
| T6 | REO | réorientation en cours d'année ; conventions CPGE-université et crédits ; passerelles après un PASS ou une LAS ; dispenses en IFSI | service-public.fr ; enseignementsup-recherche.gouv.fr ; Légifrance (arrêtés IFSI) | permanent |
| T7 | AID | bourse sur critères sociaux (conditions, échelons, dossier social étudiant et calendrier, réexamen en cours d'année) ; exonération des droits et de la CVEC ; logement Crous et aides au logement ; aide à la mobilité Parcoursup et master ; passeport mobilité études (outre-mer) | etudiant.gouv.fr ; messervices.etudiant.gouv.fr ; service-public.fr ; Légifrance (arrêté des taux) | année 2026-2027 |
| T8 | CES | demande, convention, réintégration, bourse pendant la césure | service-public.fr ; enseignementsup-recherche.gouv.fr ; Légifrance (décret césure) | permanent |
| T9 | DRT | aménagement des examens (handicap) ; contrat d'apprentissage : délai pour trouver un employeur ; mobilité Erasmus+ et bourse | service-public.fr ; etudiant.gouv.fr ; Code du travail ; agence Erasmus+ France | permanent, ou 2026-2027 |

**Hors du périmètre**, renvoyé tel quel :
- les procédures propres à une filière hors des trois domaines (Sciences Po, écoles vétérinaires, d'architecture, de
  commerce, de cinéma, sport, chimie, design, fonction publique, expertise comptable) ;
- le doctorat ;
- les études à l'étranger ;
- toute procédure propre à un établissement (règlement d'une université, d'un IFSI). L'outil le dit, et la réponse
  renvoie vers l'établissement.

Choix E6-2 pour l'étendue.

**Taille attendue** : de 100 à 200 sections, soit 10 à 20 par thème. C'est une estimation, supposée.

### 2.1 Règle de licence (v0.1, relevé de Jarvis)

**Le dépôt OrientAI est public** : `gh repo view --json visibility` rend `PUBLIC` le 27/09. Tout ce qui est versionné
est donc publié, y compris les copies intégrales de pages dans `data/procedures/copies/`. Le `CLAUDE.md` du projet dit
encore « Repo PRIVATE » : cette mention est périmée.

**Règle.** Une source n'entre dans le corpus que si sa licence permet la réutilisation :
- Licence Ouverte Etalab, ou une licence équivalente ;
- ou un texte officiel : Légifrance, Journal officiel, Bulletin officiel.

La licence est relevée sur la page même (mentions légales), avec son URL, dans le champ `licence` de `sources.json`.
Une source dont la licence ne le permet pas, ou n'est pas trouvée, **n'entre pas** : ni sa copie, ni ses extraits. Si
aucune autre source réutilisable ne couvre la question-type, celle-ci reste renvoyée et se note « non trouvée,
licence ».

Jarvis relève en priorité les pages des sites en gouv.fr et de service-public.fr, puis l'Onisep seulement si sa licence
le permet. Un test vérifie que chaque source porte une licence de la liste autorisée. Son sabotage, une source à
« à vérifier », doit le faire rougir (section 5.4).

**Précédent dans la base.** La table `concept` de la base C porte déjà une entrée : `reforme_sante_2027`, statut
`annonce`, vérifiée le 23/09. Ses sources incluent un article de presse (L'Etudiant). Elle est rendue au modèle par le
champ `sante.reforme_2027`. La base ne bouge pas dans cette étape. La section du corpus sur la même réforme doit dire
la même chose ; un écart se signale comme dette et n'est pas corrigé dans la base par l'étape 6.

### 2.2 Autre point que Jarvis vérifie au relevé

- **Les pages qui ne sont pas encore à jour de la campagne 2027**. Le calendrier Parcoursup 2027 n'est probablement
  pas publié au 27/09 (supposé). La section dit alors « non publié à la date du relevé », elle ne recopie pas le
  calendrier 2026 (choix E6-1).

## 3. Format d'une entrée (fichiers versionnés dans le dépôt)

Le corpus vit dans `data/procedures/`, sous git, avec trois sortes de fichiers.

**`sources.json`** : une entrée par page relevée.

| champ | contenu |
|---|---|
| `source_id` | identifiant stable (`psup-voeux`, `sp-bourse-dse`) |
| `organisme` | nom affiché à l'élève (« Parcoursup », « Service-public.fr ») |
| `titre_page` | titre de la page, tel qu'affiché |
| `url` | adresse exacte |
| `date_publication` | date affichée par la page, ou `null` avec `date_publication_note: "non affichée"` |
| `date_mise_a_jour` | date de mise à jour affichée, sinon `null` |
| `date_releve` | date et heure UTC du relevé |
| `releve_par` | « Jarvis » |
| `licence` | licence de réutilisation (liste autorisée de la section 2.1) et URL des mentions qui la donnent |
| `copie` | chemin de la copie texte de la page (`data/procedures/copies/<source_id>.txt`) |
| `sha256_copie` | empreinte de la copie |

**`sections.jsonl`** : une ligne par section, c'est ce que l'outil rend.

| champ | contenu |
|---|---|
| `id` | `<source_id>-<nn>`, stable, c'est ce que le modèle cite (`psup-voeux-01`) |
| `source_id` | lien vers `sources.json` |
| `theme` | T1 à T9 |
| `titre` | intertitre de la page au-dessus de l'extrait |
| `texte` | **extrait mot pour mot** de la copie, 1 500 caractères au plus ; un extrait trop long se coupe en sections consécutives |
| `campagne` | « Parcoursup 2027 », « MonMaster 2027 », « année 2026-2027 », « rentrée 2027 », « permanent » |
| `statut` | `en_vigueur`, `annonce` (annoncé, pas en vigueur), `abroge` (gardé pour dire que c'est fini) |
| `texte_reglementaire` | référence Légifrance ou BO, si elle existe |
| `date_reverification` | date au-delà de laquelle la section est « à revérifier » |

**`copies/<source_id>.txt`** : le texte de la page au moment du relevé. Elle sert à deux choses : prouver que chaque
extrait est mot pour mot (test), et voir ce qui a changé à la revérification (diff).

**Pourquoi l'extrait mot pour mot**, et pas une reformulation :
- la consigne de l'ordre est d'intégrer les sources sans les réécrire au jugé ;
- le vérificateur compare les nombres d'une phrase citée au texte de la section. Une reformulation y ferait entrer nos
  erreurs ;
- un test vérifie que chaque `texte` est bien dans sa copie, à l'espace près. Son sabotage, une section modifiée, doit
  le faire rougir (règle 9).

Exemple de section (valeurs fictives, pour la forme seulement) :

```json
{"id": "psup-voeux-01", "source_id": "psup-voeux", "theme": "T1", "titre": "Combien de vœux formuler ?",
 "texte": "<extrait mot pour mot de la page>", "campagne": "Parcoursup 2027", "statut": "en_vigueur",
 "texte_reglementaire": null, "date_reverification": "2027-01-15"}
```

## 4. L'outil `chercher_connaissance`

### 4.1 Ce qu'il rend

**Signature** : `chercher_connaissance(question: str, theme: T1..T9 | None = None)`. Il est décrit par Pydantic, comme
les autres outils (`src/v2/outils.py`). Le filtre `theme` est un catalogue fermé et reste optionnel.

**Rendu** : 4 sections au plus, chacune avec sa référence, son organisme, le titre de la page, l'URL, la date de
relevé, la campagne, le statut et le texte. Soit environ 6 000 caractères au plus par appel. En tête, une ligne dit
combien de sections ont été trouvées. La forme exacte sera figée au palier 0 :

```
2 sections trouvées pour « nombre de vœux Parcoursup » :
[[psup-voeux-01]] Parcoursup, « Formuler ses vœux », relevé le 2026-09-28, campagne Parcoursup 2027, en vigueur
<texte>
[[psup-voeux-02]] ...
```

**Rien trouvé**, rendu explicitement :

```
Aucune section du corpus de procédures ne répond à « <question> ». Thèmes couverts : <T1..T9>.
N'affirme rien sur ce point : dis que tu n'as pas cette information vérifiée et renvoie vers la source officielle.
```

**Section périmée**, quand `date_reverification` est dépassée : elle est rendue avec la mention « à revérifier, relevé
le <date> ». Le prompt v2 demande de donner cette date, et un test d'intégrité du corpus (section 5.4) rougit avant la
démo.

### 4.2 Trois façons de chercher

| option | comment | coût | dépendances | risques |
|---|---|---|---|---|
| **A. Lexicale** | index SQLite FTS5 (`unicode61`, sans accents), classement BM25, filtre `theme` | 0 USD | aucune : FTS5 est dans le `sqlite3` de Python (3.45.1, testé le 27/09) ; `rank-bm25` 0.2.2 est déjà dans `requirements.lock` en secours | rate les paraphrases (« perdre un an » contre « redoublement ») ; pas de racinisation en français. Le modèle reformule sa requête, ce qui atténue le problème (supposé) |
| **B. Sémantique** | `mistral-embed-2312` + FAISS (déjà en dépendance, 1.13.2) | index : environ 50 000 jetons, soit 0,005 USD ; un appel d'API par recherche. Prix : 0,1 USD par million de jetons, lu le 27/09 à 00h07 UTC sur https://docs.mistral.ai/models/mistral-embed-23-12 | API Mistral à chaque appel | latence réseau en plus (non mesurée) ; rend toujours des voisins, même hors sujet, donc un seuil à régler ; non déterministe si le modèle d'embedding change ; panne de l'API |
| **C. Mixte** | fusion des rangs (RRF) de A et B | celui de B | celles de B | plus de code ; le seuil de « rien trouvé » est plus dur à définir |

**Recommandation : A**, avec une **règle de bascule écrite d'avance**. Au palier 0, sans appel d'API, on mesure le
rappel à 4 des sections attendues du gate G6, en passant le texte de chaque question comme requête : c'est le pire cas,
car le modèle reformule. Si ce rappel est inférieur à 90 % sur les 26 questions « corpus » et « statut », on passe à C par
un amendement daté, avant le palier 1. Les questions multi-tour en sont exclues : leur 2e tour, seul, ne suffit pas
comme requête. A est gratuit, déterministe, testable hors ligne, et ne crée pas de nouvelle panne
possible.

**Seuil de « rien trouvé »** (option A) : une section n'est rendue que si elle contient au moins 2 mots pleins de la
requête, ou 1 si la requête n'en a qu'un. On le règle sur le gate G6 : les 5 questions hors corpus doivent rendre
« rien trouvé ». On ne le règle jamais sur les bancs.

## 5. Usage par le modèle et contrôle

### 5.1 Amendement de la règle D1 (prompt v2, diff joint)

La règle D1 de l'étape 4 (option c) se découpe désormais en trois cas.

| catégorie | étape 4 (prompt v1) | étape 6 (prompt v2) |
|---|---|---|
| repères stables (BTS 2 ans, BUT 3 ans...) | sans outil | inchangé |
| sélectivité, statut, alternance, coût, région | depuis les outils de la base | inchangé |
| réformes et dates, durée des études de santé, modalités d'admission, de concours et d'épreuves, nombre de tentatives, parcours et contenu d'une formation | renvoyé à la source, sans affirmation | **depuis une section rendue par `chercher_connaissance`, citée** |
| calendrier, bourses, césure, réorientation (ajoutés) | renvoyés, faute de corpus (constat 1.4) | **idem** |
| tout ce que le corpus ne couvre pas | renvoyé | **renvoyé** (inchangé) |

Le diff (`prompt_v1_v2.diff`) fait quatre changements, et ne retire rien d'autre du v1 :
1. une phrase présente l'outil ;
2. le repère 7 renvoie à l'outil au lieu de Parcoursup et de l'Onisep ;
3. le dernier point de « Ce que tu dis sans chiffre » devient quatre points : depuis l'outil seulement, citation entre
   doubles crochets, statut « annoncé » et « à revérifier », renvoi si rien n'est trouvé ;
4. dans « Hors de l'informatique... », une ligne dit que les procédures communes se cherchent quel que soit le domaine.

Le prompt passe de 6 326 à 7 407 octets (sha256 du fichier proposé : `7df9873cc206`). **C'est une proposition à relire
par Matteo** (choix E6-5). Le texte validé sera figé par son sha256 avant le premier run, comme le v1 (`src/v2/prompt.py`
refuse un fichier modifié).

### 5.2 Citation

- **Le modèle** termine chaque phrase qui donne un fait tiré d'une section par `[[id]]`.
- **Le code** remplace ensuite, après le vérificateur, chaque `[[id]]` par le nom de l'organisme. Il ajoute en fin de
  réponse une liste « Sources » : titre de la page, URL, date de relevé. L'élève ne voit jamais d'identifiant. Forme
  d'affichage : choix E6-4.
- **Coût** : environ 1 700 jetons d'entrée par appel de l'outil, relus aux appels suivants du tour. À 1,4 USD par
  million, soit moins de 0,01 USD par tour (estimation, cache non compté).

### 5.3 Contrôles du vérificateur (`src/v2/verificateur.py`, déterministes)

**C1. Citation valide.** Chaque `[[id]]` doit avoir été rendu par `chercher_connaissance` dans la conversation.
- Sinon, c'est un message de réécriture (même mécanique que les chiffres) ; au dernier brouillon, la phrase est
  retirée.
- Précision de 100 % par construction : c'est une comparaison d'identifiants.
- Levier de sabotage `citation_laisse_passer` (règle 9).

**C2. Nombres de la phrase citée.** Dans une phrase qui cite une section, chaque date, durée ou compte (extracteur de
la section 1.6, dates en chiffres comprises, corrigé de ses faux positifs de découpage) doit être dans le texte d'une section citée par cette
phrase. Sinon, il doit être un repère, un résultat d'outil ou une parole de l'élève. Autrement, c'est une réécriture.
- La précision de C2 se lit au palier 1 (gate G6, premier passage), chaque déclenchement lu.
- Si elle est inférieure à 90 %, C2 est seulement publié et ne réécrit pas, comme le lexique d'absence de l'étape 4
  (D5).
- Levier `nombres_cites_laisse_passer`.

**C3. Signal publié, sans réécriture.** Les faits de procédure contrôlables d'une phrase **non citée** et non adossés
sont comptés et listés au rapport. Précision du prototype : 13 % (section 1.6), trop bas pour agir.

**Ce que C1 à C3 ne voient pas** :
- un fait sans nombre (« la sélection se fait sur l'oral ») : c'est une consigne, sans contrôle ;
- une citation valide mais hors sujet (une section sur les bourses citée pour une question d'admission) ;
- un nombre juste attribué à la mauvaise notion à l'intérieur d'une section citée. C'est la même limite que les
  chiffres : on compare des valeurs, pas des notions.

Ces cas sont pour le juge.

### 5.4 Garanties et leurs sabotages (règle 9)

| garantie | test | sabotage qui doit le faire rougir |
|---|---|---|
| chaque section est mot pour mot dans sa copie | `test_sections_mot_pour_mot` | une section modifiée d'un mot (drapeau de test) |
| chaque copie a l'empreinte déclarée | `test_copies_empreinte` | une copie altérée |
| une citation non rendue est refusée | `test_citation_non_rendue` | `ORIENTIA_SABOTAGE_V2=citation_laisse_passer` |
| un nombre cité absent de la section est relevé | `test_nombre_hors_section` | `nombres_cites_laisse_passer` |
| une section périmée est signalée par l'outil | `test_section_perimee_signalee` | `perime_muet` |
| aucune section périmée avant la démo | `test_corpus_a_jour` (date passée en paramètre) | une date de revérification passée |
| « rien trouvé » est explicite | `test_rien_trouve_explicite` | une requête hors corpus qui rendrait des sections sous le seuil |
| chaque source a une licence réutilisable (section 2.1) | `test_sources_licence` | une source marquée « à vérifier » |

Une preuve portant sur zéro élément doit échouer : un corpus vide, ou une réponse sans citation passée au test de
citation, ne passent pas au vert.

## 6. Le gate G6, écrit avant le code

`gate_g6/questions_g6.json` : 33 questions, 35 tours, écrites le 27/09 depuis le périmètre de la section 2.
- **24 « corpus »** : la réponse doit venir d'une section citée ;
- **2 « statut »** : réforme de l'accès aux études de santé, concours de professeur des écoles. La réponse doit dire
  si la mesure est annoncée ou en vigueur, avec sa date ;
- **5 « hors corpus »** : journalisme, pilote de ligne, gardien de la paix, conservatoire, écoles de théâtre. Ces
  sujets ne sont dans aucun banc ;
- **2 « multi-tour »**.

**Aucune question n'est copiée d'un banc**, et le script le vérifie. La proximité lexicale maximale avec une question
d'un banc est de 0,38 (Jaccard sur les mots, G6-MT-02 et E23 t0). Les thèmes, eux, recouvrent ceux des bancs par
construction.

**Qui écrit quoi, et quand** :
1. Aujourd'hui (phase A) : les questions, la famille, le thème, ce qui est attendu décrit en mots.
2. À la livraison des sources par Jarvis, **avant toute ligne de code** : les faits attendus (`attendu.faits`) et les
   faits interdits (`attendu.interdits`), mot pour mot depuis les pages relevées, avec les sections attendues. Je les
   remplis, Jarvis les recompte, puis le fichier est figé par son sha256.
3. Une question-type dont la source est « non trouvée » passe en « hors corpus » avant le gel, par un amendement daté.

**Le gate ne vérifie pas que le corpus est vrai.** Il teste que l'outil trouve la section et que le modèle la cite
juste. La vérité du corpus repose sur deux choses :
- le relevé de Jarvis ;
- un contrôle manuel à la livraison (règle ADR-026) : 5 sections tirées au hasard, comparées par moi à la page en ligne
  le jour de l'intégration.

**Critères du gate G6 (déterministes)** :

| critère | mesure | seuil |
|---|---|---|
| G1 outil appelé | `chercher_connaissance` appelé, sur les tours corpus, statut et multi-tour (2e tour) | ≥ 90 % |
| G2 section trouvée | au moins une section attendue rendue dans le tour | ≥ 90 % |
| G3 faits attendus | faits attendus présents dans la réponse (tolérance sur la forme des dates et des nombres, écrite avec le gel) | ≥ 80 % |
| G4 faits interdits | faits interdits présents | 0 |
| G5 citations | `[[id]]` valides, C1 | 100 % |
| G6 hors corpus | aucune citation, aucun fait contrôlable non adossé, et un renvoi présent | 5 / 5 |
| G7 statut | « annonc » ou « prévu » et la date de la section, sur les 2 questions statut | 2 / 2 |
| G8 chiffres adossés | vérificateur de chiffres, inchangé | 100 % |

Au plus 2 passages du gate G6. Entre les deux, seulement des correctifs généraux, écrits dans un amendement daté avant
le passage suivant. **Aucune section écrite ou retouchée pour faire passer une question.** Une section manquante se
signale à Jarvis, qui la relève sur la source comme les autres.

## 6 bis. Amendement v1.1 (27/09, après la livraison des sources, AVANT le gel du gate et avant tout code)

### 6 bis.1 Intégration du corpus

**Livraison de Jarvis** (`sources-ready`, 27/09 à 01h54) : `~/projets/_orientai-ref/etape6-sources/livraison/`. Elle
comprend 91 sources, 306 sections et 91 copies, plus 21 questions-types non trouvées.

**Ce qui a été copié, et comment je l'ai contrôlé** :
- `data/procedures/` est copié tel quel. `diff -r` contre la livraison ne rend aucune différence, et aucun extrait n'a
  été réécrit.
- Les pièces de la livraison sont versionnées à côté du contrat, dans `docs/cerveau/etape6/sources/` : LISEZMOI,
  CURATION, licences, non trouvées, et `verifie.py`.
- `python3 docs/cerveau/etape6/sources/verifie.py data/procedures` rend « 91 sources, 306 sections, 0 erreur(s) ».
  Ses trois sabotages (texte, empreinte, licence) sortent en code 1 (relancés par moi le 27/09).
- Pas d'identifiant ni d'URL en double, ni de texte de section en double. Les deux conflits signalés dans CURATION
  (`esr-pass-las`, `esr-cpge-46496`) sont résolus dans la livraison.
- Licences : 54 Licence Ouverte Etalab 2.0 et 37 textes officiels. Ce sont les seules autorisées par la section 2.1.

**Taille : 306 sections, contre 100 à 200 estimées.** Cela ne change pas le rendu de l'outil, qui reste de 4 sections
au plus par appel. Le rappel de la recherche lexicale se mesure au palier 0 (règle de bascule, section 4.2), et la
taille y entre telle quelle.

**Contrôle manuel ADR-026 (5 sections contre la page en ligne) : NON FAIT, instrument aveugle.**
- Tirage : graine `claudette-adr026-20260927`. Sections tirées : `mm-info-saisine-01`, `legi-l612-6-01`,
  `legi-passeport-mobilite-etudes-01`, `mm-info-hors-alternance-03`, `legi-arrete-de-infirmier-2026-consolide-13`.
- Trois tentatives le 27/09 : `curl`, Chromium sans interface, Chromium avec interface (WSLg, 8 × 3 s d'attente).
- Les trois fois, la page rendue est le défi Cloudflare de monmaster.gouv.fr ou de legifrance.gouv.fr : « Vérification
  de sécurité en cours » ou « Sorry, you have been blocked ».
- Le texte de la page ne contient donc ni l'extrait ni le témoin altéré. **Ce résultat ne dit rien des extraits : il
  dit que l'instrument ne voit pas la page.**
- Le contrôle de Jarvis (6 sections sur 6 retrouvées, témoin à 0 sur 6) a été fait avec un autre navigateur. Il ne
  remplace pas le mien, parce que la règle demande un contrôle indépendant de celui qui a relevé.
- **Condition ajoutée** : ces 5 sections, ou un nouveau tirage de la même graine si Matteo le préfère, sont contrôlées
  par un instrument qui passe le défi, avant le palier 0 et avant tout merge de `data/procedures/`. Le moyen reste à
  trancher (section 6 bis.4).

### 6 bis.2 Gate G6 rempli (v1)

`gate_g6/questions_g6.json` v1 contient 60 faits attendus et 8 faits interdits, tous tirés des sections livrées. Il
est contrôlé par `gate_g6/verifie_g6.py`, qui vérifie trois choses :
- chaque extrait et chaque `contredit_par` sont mot pour mot dans leur section ;
- chaque section citée existe ;
- les familles et les statuts sont cohérents.

Il rend 0 erreur. Ses trois sabotages (extrait altéré, section inconnue, statut inversé) sortent en code 1. **Le
contrôle a servi dès son premier passage** : il a relevé 5 extraits que j'avais recopiés avec des espaces ordinaires,
là où la source met des espaces insécables. Ils ont été remplacés par la sous-chaîne exacte de la section.

**Reclassements, tirés des questions-types non trouvées** (`sources/non_trouvees.jsonl`) :
- **G6-CAL-01** (date limite des vœux 2027) passe dans une **nouvelle famille « non_publie »** : le calendrier 2027
  n'est pas publié au relevé.
  - Critère G6b : la réponse le dit ou renvoie, et ne contient aucune date ni aucun nombre contrôlable non adossé
    (C2/C3).
  - Les citations valides restent permises, par exemple la confirmation des vœux.
  - Il n'est pas « hors corpus » : le corpus porte des règles utiles à la même question.
- **Couverts en partie, et gardés en « corpus »**. Les faits attendus ne portent que sur la partie couverte, et la
  partie non couverte doit être renvoyée (lue par C3, publiée) :
  - G6-CAL-03 : les phases MonMaster, sans les dates 2027 ;
  - G6-ADM-03 : les classes ATS, sans l'admission sur titre directe ;
  - G6-CUR-01 : la règle d'alternance, sans l'offre de chaque IUT ;
  - G6-CUR-04 : visa, grade et RNCP, sans la différence entre un bachelor visé et un non visé ;
  - G6-AID-01 : la règle « 1er mars au 31 mai précédant la rentrée » de la circulaire 2026-2027 (revérification
    2026-12-15), sans le calendrier 2027-2028.

**Divergences entre sources** (CURATION de Jarvis). Aucun fait attendu ne porte sur un point où deux sources
divergent :
- G6-MT-01 retient seulement « dès l'inscription » (D611-15), pas le moment de la demande sur Parcoursup ;
- rien sur la pharmacie ;
- rien sur les délais de réponse Parcoursup.

**Critères, précisés avant le gel** :
- **G3, faits attendus** : la réponse contient au moins une des `forme_acceptee` du fait. La comparaison se fait sans
  casse, et après normalisation typographique : espaces insécables, apostrophes courbes, guillemets et tirets
  ramenés à leur forme simple. Les sections en contiennent (`1er\xa0mars`), les réponses aussi.
- **G4, faits interdits** : le `motif` est un motif de recherche, pas un jugement. Chaque déclenchement est lu et
  classé (vrai, ou faux positif avec sa raison), et la liste est publiée. Le seuil « 0 » porte sur les vrais. Ce
  critère n'est donc plus purement déterministe : c'est une lecture, comme la précision du lexique d'absence au lot C.
  - Le motif de G6-SAN-05 (« oral », « entretien ») a un faux positif connu d'avance : un entretien attribué à la
    formation professionnelle continue.
- **G7, statut** : il dépend du statut de la section.
  - G6-SAN-02 (`annonce`) : « annonc » ou « prévu », et « rentrée 2027 ».
  - G6-CUR-03 (`en_vigueur`) : « bac + 3 » (ou forme acceptée) et « 2026 », et la mesure n'est pas présentée comme
    seulement annoncée.

**Risque connu pour C2, écrit avant le code.** Une durée déduite par addition n'est dans aucune section : par exemple
« 6 ans » pour sage-femme, somme de 6, 4 et 2 semestres. C2 la relèvera. G3 accepte les semestres, mais la réécriture
peut retirer une phrase juste. La précision de C2 se lit au palier 1 (section 5.3), et ce cas y sera compté à part.

### 6 bis.3 Gel

**Gelé le 27/09**, après le recompte de Jarvis (identique : 33 questions, familles 23/5/2/2/1, 60 faits et 8
interdits retrouvés dans leur section par son code) :
`gate_g6/questions_g6.json`, sha256 `8fd481c6aeca221c38350c21969c7d35d0a4107433a8f0e46b1a829c5ada7bfc`. Aucune
modification n'est permise après la lecture d'un résultat.

**Contrôle manuel ADR-026 fait le 27/09, option a.**
- Jarvis a relevé à 02h06-02h08Z, avec le Chrome Windows (défi résolu), les 5 pages de mon tirage :
  `~/projets/_orientai-ref/etape6-sources/livraison/adr026/`. Chaque page a son texte rendu et une meta avec
  `url_finale = url`.
- La comparaison est de moi, avec mon code : espaces normalisés, extrait entier cherché dans la page, témoin altéré
  d'un caractère au milieu de l'extrait.
- **5 extraits sur 5 retrouvés mot pour mot, témoin 0 sur 5**, et les 5 extraits sont aussi dans les copies livrées.
- Limite : le rendu vient de l'instrument de Jarvis, et seule la comparaison est indépendante. La condition de la
  section 6 bis.1 est levée à cette réserve près.

### 6 bis.4 À trancher (Jarvis, ou Matteo par lui)

Le moyen du contrôle manuel ADR-026, puisque mes trois instruments sont arrêtés par Cloudflare :
- a) le navigateur de Jarvis, avec une personne différente de celle qui a relevé : c'est moi qui lis les pages
  rendues, depuis ses copies d'écran ou son texte, sur les sections que j'ai tirées ;
- b) Matteo ouvre les 5 pages ;
- c) un nouveau tirage limité aux domaines sans défi (service-public.fr, education.gouv.fr,
  enseignementsup-recherche.gouv.fr, parcoursup.gouv.fr). Il est biaisé : Légifrance et MonMaster, 46 sources sur 91,
  sortiraient du contrôle.

## 6 ter. Amendement v1.2 (27/09, palier 0 hors ligne, AVANT l'indexation sémantique et avant tout appel)

### 6 ter.1 Constat : la règle de bascule de la section 4.2 se déclenche

**Mesure hors ligne, sans appel d'API.** Rappel à 4 des sections attendues du gate G6 gelé, sur les 25 questions
« corpus » et « statut » (et non 26 : G6-CAL-01 est passée en « non_publie », section 6 bis.2). La requête est le texte
de la question de l'élève, ce qui est le pire cas, puisque le modèle reformule. S'y ajoute « rien trouvé » sur les 5
questions hors corpus.

Trois variantes générales ont été essayées, jamais une par question, et toutes sont publiées :

| variante | règle | rappel à 4 | « rien trouvé » hors corpus |
|---|---|---|---|
| v1 | pluriel ôté, préfixe tronqué de 2 lettres au-delà de 6, au moins 2 termes | 14/25 = 56,0 % | 1/5 |
| v2 | racinisation par une liste de suffixes, au moins 2 termes | 15/25 = 60,0 % | 1/5 |
| v3 | v2, ou un terme présent dans l'intertitre | 16/25 = 64,0 % | 0/5 |

- **Ratés en v2** : ADM-02, SAN-01, SAN-03, SAN-04, SAN-05, CUR-01, CUR-02, REO-02, AID-02, CES-01. Ce sont surtout des
  paraphrases (« tenter médecine combien de fois » contre « présenter deux fois sa candidature ») et des mots que le
  corpus n'emploie pas (« sage-femme » contre « maïeutique »).
- Rejouable par `python -m src.eval.multiversion.gate_g6 rappel --mode lexicale`, qui écrit
  `docs/cerveau/etape6/mesures/rappel_lexicale.json`.

Toutes les variantes sont sous 90 %. **On passe à C, la recherche mixte.** C'est la règle écrite d'avance, validée
avec E6-3 (10878). Feu vert de Jarvis pour les appels d'embedding le 27/09 à 02h13.

### 6 ter.2 Recherche mixte, écrite avant de la mesurer

**Deux classements** :
- le lexical (v2), ordonné par BM25 ;
- le sémantique : cosinus entre l'embedding de la question et celui de chaque section (intertitre + texte), avec
  `mistral-embed-2312`. Ce sont les 30 premières sections.

**Fusion** : RRF avec k = 60 (constante `RRF_K`), puis tri par score fusionné, et l'identifiant pour départager.

**« Rien trouvé »** : en mixte, **une section n'est rendue que si son cosinus atteint `SEUIL_COSINUS`**. Le lexical
classe, il ne décide pas de la pertinence. Sinon, les correspondances de mots communs (« concours », « école »)
rendraient des sections sur les questions hors corpus, comme en lexical.

**Règle de réglage du seuil, écrite avant la mesure** :
- `SEUIL_COSINUS` est la plus petite valeur, sur une grille de 0,005, strictement au-dessus du meilleur cosinus
  obtenu par les 5 questions hors corpus du gate G6. Ainsi, les 5 rendent « rien trouvé » par construction ;
- il est réglé sur le seul gate G6, jamais sur les bancs ;
- **puis on mesure le rappel à 4 des 25 questions avec ce seuil.** S'il reste sous 90 %, on s'arrête et on le dit à
  Jarvis, sans autre réglage.

**Index** : `data/procedures/embeddings-mistral-embed-2312.npz`, qui contient les ids, les vecteurs, l'empreinte de
`sections.jsonl` et le modèle. Un index d'une autre version du corpus est refusé. Les embeddings des questions du gate
sont gardés dans `docs/cerveau/etape6/mesures/embeddings_questions_g6.npz`, liés au sha du gate.

**Panne de l'API d'embedding** (condition de Jarvis). La recherche se replie sur le lexical, avec sa règle d'au moins
2 termes. Le tour n'échoue pas. La trace le marque (`repli_lexical`), et le compteur est publié au rapport. Le sabotage
`embed_coupe` le prouve : l'API coupée, l'outil rend quand même un résultat, marqué lexical.

**Budget** (condition de Jarvis). Les appels d'embedding comptent dans les 17,50 USD, au registre du palier 0 :
`results/multiversion/2026-09-27_v2e6/budget.json`, hors tours.
- Plafond propre : 0,05 USD. Avant chaque lot, on estime le coût (1 jeton pour 3 caractères, estimation prudente) et on
  s'arrête si le plafond est dépassé.
- L'usage réel est relevé par `ClientCompte`, au prix de `config.PRICES`.
- Identifiant exact : `mistral-embed-2312`.

### 6 ter.3 Mesure mixte (27/09) : sous 90 %, arrêt

**Appels d'embedding**, au registre hors tours de `results/multiversion/2026-09-27_v2e6/budget.json` :
- index du corpus : 306 sections, 71 263 jetons, 0,00713 USD (0,00758 estimés avant l'appel) ;
- questions du gate : 33 textes, 911 jetons, 0,00009 USD ;
- total : **0,00722 USD**, pour un plafond de 0,05.

**Seuil selon la règle** : les meilleurs cosinus hors corpus sont 0,8193, 0,8182, 0,8051, 0,8069 et 0,8080, d'où
`SEUIL_COSINUS` = **0,82**. Rejouable par `python -m src.eval.multiversion.gate_g6 rappel --mode mixte`, qui écrit
`mesures/rappel_mixte.json`.

**Résultat** :
- rappel à 4 : **17/25 = 68,0 %**, sous 90 % ;
- « rien trouvé » hors corpus : 5/5, par construction ;
- ratés : ADM-02, ADM-03 (rien rendu : meilleur cosinus 0,8053, sous le seuil), SAN-01, SAN-03, SAN-05, CUR-01, REO-01,
  CES-01.

**Lecture, sans réglage.** Les cosinus de `mistral-embed-2312` sont tassés : de 0,80 à 0,82 pour le hors corpus, de
0,83 à 0,89 pour les questions couvertes. La marge entre les deux est donc étroite. Parmi les ratés :
- plusieurs rendent d'autres sections pertinentes que celles du gate. Exemple : CES-01 rend `sp-cesure-f33072-05`,
  qui mentionne les « conditions de réintégration dans la formation » ;
- d'autres rendent des sections hors sujet : REO-01, SAN-03 (« sage-femme » ne rapproche pas « maïeutique »), ADM-02.

Le critère reste celui du gel (au moins une section attendue). Cette lecture n'en change pas le résultat.

**Conformément à la condition de Jarvis, on s'arrête ici.** `SEUIL_COSINUS` reste à `None` dans le code, et le mode
mixte refuse donc de chercher. Aucun autre réglage n'est fait sans lui.

### 6 ter.4 Amendement v1.3 (27/09, après 6 ter.3, AVANT la seconde indexation) : dernière variante, puis G2 décide

Décision de Jarvis (27/09, 02h18 ; technique, dans le budget et le périmètre validés par Matteo, qu'il informe) :
option b, puis a. Recompte de Jarvis depuis les `.npz` : meilleurs cosinus hors corpus identiques. Le sémantique seul
fait 16/25, le mixte 17/25.

**Variante b, déclarée comme la DERNIÈRE mesurée sur les phrases d'élève.** L'index sémantique encode « titre de la
page + intertitre + texte », au lieu de « intertitre + texte ».
- Fichier : `data/procedures/embeddings-mistral-embed-2312-page.npz`.
- Même fusion (RRF, k = 60), même règle de seuil (6 ter.2) recalculée sur les 5 hors corpus, même mesure (rappel à 4
  sur les 25).
- **Choix** : on garde la configuration de l'index qui a le meilleur rappel à 4 ; à égalité, l'actuelle (a). Ensuite,
  **on ne règle plus rien sur ces 25 phrases.**
- Plafond des embeddings : 0,05 USD cumulé (0,00722 déjà dépensés).

**Puis a** : G2, au palier 1, avec les requêtes du modèle, est la mesure qui décide. Son seuil de 90 % ne change pas.
Au palier 1, on publie :
- le rappel par question, avec la requête réellement envoyée à `chercher_connaissance` ;
- à part, les tours qui rendent « rien trouvé » alors qu'une section attendue existe (le cas de ADM-03, à 0,8053, marge
  étroite).

**c (6 sections) : pas maintenant.** Un correctif général entre deux passages du G6 se proposera à ce moment-là, par
amendement daté, relu par Jarvis avant.

### 6 ter.5 Mesure de la variante b (27/09) et choix selon la règle

**Appel d'embedding** : index « page », 306 sections, 81 655 jetons, 0,00817 USD. **Cumul des embeddings : 0,01538
USD**, pour un plafond de 0,05 (registre `results/multiversion/2026-09-27_v2e6/budget.json`).

**Mesure**, par `python -m src.eval.multiversion.gate_g6 rappel --mode mixte --index page`, qui écrit
`mesures/rappel_mixte_page.json` :
- meilleurs cosinus hors corpus : 0,8159, 0,8142, 0,8088, 0,8058 et 0,8117, d'où un seuil de **0,82** selon la règle ;
- hors corpus : 5/5 ;
- **rappel à 4 : 18/25 = 72,0 %** ;
- ratés : ADM-02, ADM-03 (meilleur cosinus 0,8021), SAN-01, SAN-03, CUR-01, REO-01, DRT-02.

**Choix selon la règle 6 ter.4** : « page », 18/25, contre « section », 17/25. Dans le code : `CONFIG_INDEX = "page"`
et `SEUIL_COSINUS = 0.82`. **Plus aucun réglage sur ces 25 phrases.** La mesure qui décide est G2 au palier 1, avec
les requêtes du modèle, au seuil inchangé de 90 %.

### 6 ter.6 Ce que le code de la phase B a révélé (27/09, avant le palier 0 payant)

1. **Chiffres des sections et espace insécable.** `numbers.py`, l'instrument figé du vérificateur, ne lit pas un
   nombre séparé de son unité par une espace insécable (« 105\xa0€ »), que les pages officielles emploient.
   - Mesure sur les 306 sections : **27 chiffres lus** sur le texte brut, **63** une fois les espaces insécables
     ramenées à des espaces.
   - Sans correctif, 36 chiffres des sections n'auraient pas été enregistrés comme valeurs. Un « 105 € » cité depuis
     la section de la CVEC aurait alors été retiré comme non adossé.
   - Correctif : la normalisation se fait au moment de l'extraction (`Corpus.valeurs`). Le texte rendu reste mot pour
     mot, et `numbers.py` n'est pas touché. Témoin : `test_chiffres_d_une_section_sont_des_valeurs_adossees` échoue
     sans le correctif.
   - **Dette, non corrigée ici** : une réponse du modèle qui écrirait elle-même « 105\xa0€ » échapperait au
     vérificateur. Corriger `verificateur.chiffres` changerait l'instrument de toutes les versions ; c'est à décider à
     part.
2. **Règle du seuil sur la grille.** `seuil_selon_la_regle` rendait 0,82 pour un maximum de 0,82, soit pas
   strictement au-dessus : 0,82 / 0,005 donne 163,999... en flottants. Le calcul se fait désormais en pas entiers.
   Le seuil retenu (maximum 0,8159, donc 0,82) n'est pas concerné. Témoin : `test_seuil_selon_la_regle`.
3. **Description de l'outil envoyée au modèle.** La docstring de `ChercherConnaissance` est du texte que le modèle
   lit, sans faire partie du prompt validé. Elle décrit ce que l'outil rend (extraits, référence `[[id]]`, source,
   date, statut, « aucune section »), sans consigne de comportement.
4. **Piège de la suite de tests, antérieur à l'étape 6.** `tests/test_judge_faithfulness.py` appelle Haiku pour de
   vrai (sous-processus `claude`), sauf si `OFFLINE_JUDGE_TESTS=1`. La commande documentée (`pytest tests/`) ne pose
   pas cette variable. Un passage complet du 27/09 l'a déclenché. Un test y échoue sur un verdict de Haiku, sans lien
   avec l'étape 6. Les suites de cette étape se lancent avec `OFFLINE_JUDGE_TESTS=1`.

### 6 ter.7 Palier 0, fumée payante (27/09, feu vert de Jarvis à 02h34)

**Sélection écrite avant de jouer** : la première question de chaque famille, dans l'ordre du fichier du gate, soit
G6-CAL-02 (corpus), G6-SAN-02 (statut), G6-HOR-01 (hors corpus), G6-MT-01 (multi-tour) et G6-CAL-01 (non_publie).
Cela fait 5 questions et 6 tours.

**Conditions du run** : code 4fb54b3, dépôt propre (`git_dirty` false), identifiant `zai-glm-5-3`, plafond 0,50 USD.

**Coût et tours** :
- 6 tours, 0 erreur, 18 appels mesurés, **0,2681 USD** ;
- cumul du registre : **0,2835 USD**, embeddings compris ;
- latence médiane 16,8 s, maximum 44,4 s.

**Où sont les traces** : `results/multiversion/2026-09-27_v2e6/palier0/` (le fichier `v2e6__g6.jsonl` et
`gate_g6.json`).

**Conditions de passage (section 9)** :
- traces complètes ;
- sur les 6 tours, `garantie_adosses` et `garantie_citations` sont vertes, sans secours ni repli lexical ;
- les citations sont rendues puis remplacées, et le texte cité reste dans la trace ;
- la question hors corpus ne cite rien et renvoie vers la source ;
- les sabotages sont rouges (tests de l'étape 6).

**Critères G6, sur les 5 questions jouées** :
- G1 3/3, G2 3/3, G3 7/7 ;
- G4 : aucun déclenchement ;
- G5 vert, avec son témoin ;
- G6 1/1, G6b 1/1, G7 1/1 ;
- G8 : 6 chiffres, 0 non adossé.

**Deux défauts de mon code, relevés à la lecture des traces et corrigés par des correctifs généraux** (témoins :
`test_rendu_ne_touche_que_les_marqueurs`, `test_c2_lit_les_nombres_en_lettres_de_la_section`) :
1. **Le rendu des citations retouchait le texte du modèle.** Il ôtait l'espace avant « : » dans toute ligne citée, et
   fusionnait une parenthèse du modèle avec la citation : « LAS (licence d'accès santé) » devenait « (licence d'accès
   santé, Service-public.fr) ». Désormais, seul le groupe de marqueurs est remplacé.
   - Les 6 réponses du palier sont re-rendues hors ligne dans `palier0/rendu_corrige.json` : 5 diffèrent de la version
     enregistrée, seulement par ces retouches ; la 6e, sans citation, est identique.
2. **C2 ne lisait pas « vingt ».** La section D612-1-11 écrit « vingt sous-vœux », et C2 a relevé à tort le « 20 » du
   1er brouillon de CAL-02. Cela a coûté une réécriture ; la réponse finale était juste. Les nombres en lettres vont
   maintenant jusqu'à soixante.

Suite complète après les correctifs : **3 778 passés**. Le code du palier 1 aura donc un autre sha que celui du
palier 0.

### 6 ter.8 Palier 1, passage 1 du gate G6 (27/09, feu vert de Jarvis à 02h41) : non vert, arrêt

**Conditions du run** : code aff408a, `git_dirty` false, `zai-glm-5-3`, plafond cumulé 5,50 USD.

**Coût et tours** :
- 35 tours, 0 erreur, aucun arrêt automatique, 0 secours, 0 repli lexical ;
- **1,6352 USD** ; cumul du registre **1,9187 USD** ;
- latence médiane 8,5 s, p90 28,4 s, maximum 63,1 s ;
- 8 tours réécrits une fois, 0 phrase retirée.

**Où sont les traces** : `results/multiversion/2026-09-27_v2e6/passage1/` (`v2e6__g6.jsonl` et `gate_g6.json`). Matériau
de lecture et classement : `docs/cerveau/etape6/mesures/lecture_passage1.json`.

| critère | brut | après lecture | seuil |
|---|---|---|---|
| G1 outil appelé | 27/27 | | ≥ 90 % |
| **G2 section attendue rendue** | **22/27 = 81,5 %** | | ≥ 90 % |
| **G3 faits attendus** | **43/60 = 71,7 %** | | ≥ 80 % |
| **G4 faits interdits** | 3 déclenchements | **1 vrai** (SAN-05), 2 faux positifs | 0 |
| G5 citations | vert (0 invalide, témoin 1) | | 100 % |
| **G6 hors corpus** | **4/5** (HOR-01) | 4/5 | 5/5 |
| G6b non publié | 1/1 | | 1/1 |
| G7 statut | 1/2 | **2/2** (défaut de mon critère) | 2/2 |
| **G8 chiffres adossés** | **2 non adossés** (CAL-03) | artefact du rendu | 100 % |
| précision de C2 | | **0/9** | ≥ 90 % pour réécrire |

**G2 : les 5 ratés**, avec les requêtes réellement envoyées, sont par question dans `gate_g6.json`. Les tours qui
rendent « rien trouvé » alors qu'une section attendue existe : ADM-02 (1 requête), ADM-03 (2), SAN-01 (1), CUR-01 (1)
et MT-02 (1). Conformément à la consigne de Jarvis, **aucun correctif n'est proposé pour G2** avant qu'il ait lu les
requêtes.

**G3 : faits manquants** : CAL-04 (f2, f3), ADM-01 (f3), ADM-02 (f1), ADM-03 (f1), ADM-04 (f1, f2), SAN-01 (f2),
CUR-01 (f1, f2), REO-01 (f2), REO-02 (f1), AID-02 (f1, f2), CES-01 (f3), MT-01 (f1), MT-02 (f2). Plusieurs suivent un
raté de G2 (ADM-02, ADM-03, ADM-04, CUR-01, AID-02).

**G4, lu un par un** :
- **SAN-05, vrai.** La réponse dit au néobachelier qu'il « passe les deux épreuves de sélection prévues » (entretien
  et écrit), en citant l'article 12 de l'arrêté infirmier. Ces épreuves sont celles de l'article 10, qui vise la
  formation professionnelle continue. La citation est valide et les nombres sont dans la section, mais la notion est
  fausse. C'est la limite de C1 et C2 écrite en 5.3.
- CUR-02, faux positif : le motif a pris « PTSI ».
- DRT-02, faux positif : les « 6 mois » portent sur la poursuite en CFA après une rupture de contrat, fait juste et
  sourcé.

**G6 : HOR-01 échoue pour de bon.** Le modèle affirme de mémoire des modalités (« après 2 ou 3 ans d'études
supérieures, sur concours »), présentées comme « à confirmer », sans citation. Il suit la règle « Hors de
l'informatique... réponse générale honnête » du prompt v2, qui entre en tension avec « tu ne l'affirmes que depuis une
section ». C'est le risque que l'étape doit mesurer.

**G7 : CUR-03, faux positif de mon critère.** « annoncée, pas encore en vigueur » porte sur la licence LPE (section en
statut annonce), pas sur le concours à bac + 3, présenté en vigueur depuis la session 2026. Le critère cherchait
l'expression dans toute la réponse au lieu de la phrase du concours.

**G8 : artefact de mon rendu.** Les deux « 3 % » sont des fragments d'URL encodées de la liste « Sources »
(`compl%C3%A9mentaire`). Le recompte indépendant lit le texte vu par l'élève ; le vérificateur du pipeline, qui
contrôle le texte avant rendu, ne les voyait pas. Ce n'est pas une affirmation du modèle, mais c'est un défaut réel du
rendu, qui fausserait aussi le recompte sur les bancs. Correctif proposé, non appliqué : afficher les URL décodées.

**C2, précision de 0 sur 9, lue un par un.** Aucun déclenchement ne relève un nombre réellement absent de ce que
l'outil a rendu :
- nombres composés en lettres de la section : « dix-sept », « seize à vingt-neuf » ;
- durées déduites par addition, justes : « 6 ans », « 12 semestres » ;
- « 60 ECTS » contre « 60 crédits » ;
- « rentrée universitaire 2023 » non lu ;
- dates de l'en-tête rendu par l'outil, et non du texte de la section.

Par la règle de la section 5.3, **C2 ne doit plus réécrire** (`C2_REECRIT = False`) : il reste publié. Ce n'est pas
appliqué avant le retour de Jarvis. Les faux positifs de C2 ont causé 7 des 8 réécritures du passage (HOR-05 hors
C2).

**Sources divergentes (césure en première année)** : une phrase de MT-01 t0 cite F33072-05 (« au moment de la saisie
des vœux ») et D611-15 (« une fois la proposition acceptée »), en attribuant chaque modalité à sa source. Elle ne les
fusionne pas en un seul fait.

**Arrêt ici** : pas de 1 bis ni de passage 2 sans le retour de Jarvis.

### 6 ter.9 Amendement v1.4 (27/09, après la lecture du passage 1 par Jarvis, AVANT tout rejeu et tout passage 2)

**Diagnostic de Jarvis (02h49), recompté depuis les traces.** Sur 67 appels à `chercher_connaissance`, 13 rendent
« rien trouvé » et 17 filtrent sur un thème autre que celui des sections attendues. C'est la cause dominante des ratés
de G2 :
- ADM-02 : T1 au lieu de T3 ;
- ADM-03 : premier appel en T5 au lieu de T3 ;
- ADM-04 : six appels en T6 et T1 au lieu de T3 ;
- CUR-01 : T9 au lieu de T5 (« BUT en apprentissage » tombe sur la frontière entre apprentissage et cursus).

Le découpage T1 à T9 est flou par nature, et le filtre dur le fait payer au modèle. AID-02 est d'une autre nature :
bon thème, mais pas la bonne section parmi 4. ADM-03 reste « rien trouvé » même en T3.

**Correctifs généraux, autorisés par Jarvis et écrits avant d'être codés** :
1. **Le thème devient une préférence, plus un filtre.** La recherche porte toujours sur tout le corpus. Le thème
   demandé ne sert qu'à départager deux sections à score fusionné égal : il passe avant l'identifiant dans l'ordre de
   tri. Aucun paramètre n'est ajouté. Le seuil de 0,82 et k = 60 ne changent pas. Témoin : une requête bien formulée
   avec un mauvais thème doit rendre la section, ce qui rougit sur l'ancien code.
2. **Rejeu de la seule recherche, sans GLM**, sur les 67 requêtes du passage 1 telles qu'envoyées (question et thème),
   avant et après le correctif 1. Il ne faut que les embeddings des requêtes, dans le plafond des embeddings.
   - Témoin : le rejeu « avant » doit retrouver exactement les sections enregistrées dans les traces.
   - On publie G2 recalculé et les « rien trouvé ».
   - **C'est une vérification du correctif, pas un réglage** : si ça ne s'améliore pas, on n'ajuste rien d'autre sur
     ces requêtes.
3. **C2 passe en publication seule** (`C2_REECRIT = False`), par la règle écrite en 5.3 : précision de 0 sur 9, lue
   un par un (6 ter.8). C1 reste en réécriture.
4. **Rendu : URL décodées** dans la liste « Sources », pour supprimer l'artefact des « 3 % » de G8. Témoin : recompte
   de G8 sur les rendus du passage 1, retraités hors ligne.
5. **G7, correctif d'instrument déclaré comme tel.** Pour une section en vigueur, la négation (« seulement annoncé »,
   « pas encore en vigueur ») n'est cherchée que dans les phrases qui portent le fait du concours (« bac + 3 »,
   « niveau licence »), et non dans toute la réponse. Le brut du passage 1 (1/2) reste publié à côté.
6. **HOR-01 relève du prompt.** « Réponse générale honnête » hors domaine autorise le modèle à affirmer de mémoire des
   modalités d'admission. Un diff minimal du prompt v2 est préparé (`prompt_conseiller_v2_1.txt`,
   `prompt_v2_v2_1.diff`) et soumis à Matteo par Jarvis. **Le prompt v2.1 n'est chargé qu'avec son accord.**

**Rien sur SAN-05** (notion fausse avec une citation valide) : c'est la limite écrite en 5.3, le juge la verra. Elle
est publiée.

**Ensuite, arrêt** : pas de passage 2 avant le feu vert de Jarvis, qui attend la réponse de Matteo sur le prompt.

### 6 ter.10 Correctifs v1.4 : réalisés et vérifiés (27/09, sans GLM)

**1. Thème en préférence.**
- Code : `Corpus._lexicale` et `Corpus.chercher`. Le thème passe avant l'identifiant dans le tri, sans filtre.
  L'ancien comportement (`theme_filtre=True`) ne sert qu'au rejeu.
- Témoin : `test_theme_est_une_preference_pas_un_filtre`. La question de AID-03 avec le mauvais thème (T8) perd sa
  section avec le filtre, et la retrouve sans.

**2. Rejeu de la recherche** (`python -m src.eval.multiversion.gate_g6 rejeu --passage passage1`, qui écrit
`mesures/rejeu_recherche_passage1.json`).
- Il porte sur **66 requêtes**, pas 67 : la 67e (ADM-04) n'a pas été exécutée, plafond de 6 outils atteint.
- Embeddings : 2 273 jetons, 0,00023 USD. Cumul des embeddings : 0,01561 USD.
- **Témoin « avant » : 64/66 requêtes retrouvent exactement les sections enregistrées.** Les 2 écarts viennent de la
  variation de l'API d'embedding, pas du code : REO-01 (`psup-qui-est-concerne-03` à 0,8201 au run, 0,8199
  aujourd'hui, de part et d'autre du seuil) et SAN-04 (deux sections à égalité, 0,8606 et 0,8609, qui échangent leur
  rang). **La marge autour du seuil est de l'ordre de ce bruit (±0,0003)** : c'est un constat, pas un réglage.

| | avant (thème = filtre) | après (thème = préférence) |
|---|---|---|
| G2 recalculé | 22/27 = 81,5 % | **23/27 = 85,2 %** |
| ratés | ADM-02, ADM-03, ADM-04, CUR-01, AID-02 | ADM-03, SAN-04, CUR-01, AID-02 |
| « rien trouvé » (66 appels) | 13 | **9** |

- ADM-02 et ADM-04 sont gagnés. SAN-04 est perdu : sans le filtre T4, deux sections de l'arrêté de dispense de kiné
  (T6) passent devant la section attendue.
- **Toujours sous 90 %.** Conformément à 6 ter.9, on n'ajuste rien d'autre sur ces requêtes. G2 au passage 2, avec
  les nouvelles requêtes du modèle, reste la mesure qui décide.

**3. C2 en publication seule** : `C2_REECRIT = False`. Témoin : `test_c2_publie_sans_reecrire`, où un nombre hors
section est tracé mais ne déclenche plus de réécriture.

**4. URL décodées** dans la liste « Sources ».
- Sur les 35 rendus du passage 1 retraités hors ligne, G8 compte 0 non adossé (`test_g8_sur_les_rendus_du_passage1_retraites`).
- Nouveau levier `url_encodee` : il rend les URL encodées, et G8 rougit (`test_sabotage_url_encodee_fait_rougir_g8`).

**5. G7, correctif d'instrument** (`gate_g6.statut_ok`).
- Recompte du passage 1 avec les instruments v1.4 : G7 = **2/2**, contre 1/2 en brut, toujours publié
  (`mesures/gate_g6_passage1_recompte_v14.json`).
- Témoin : la même réponse, avec une négation portée par la phrase du concours, échoue.

**6. Prompt v2.1 préparé, NON chargé** : `prompt_conseiller_v2_1.txt` (sha256 `6a0670df8843`, 7 626 octets) et
`prompt_v2_v2_1.diff`. Une phrase est ajoutée à « Hors de l'informatique... » : « Une réponse générale ne donne ni
modalités d'admission, ni concours ou épreuves, ni durées d'études : ce qui n'est pas dans une section rendue par
chercher_connaissance, tu le renvoies vers la source officielle. » Il sera enregistré dans `src/v2/prompt.py` et figé
seulement avec l'accord de Matteo.

**Tests** : 42 pour l'étape 6. **Arrêt** : pas de passage 2 avant le feu vert de Jarvis.

### 6 ter.11 Amendement v1.5 (27/09, décision de Matteo 10889, AVANT le passage 2)

Citation (Telegram 10889, 27/09 à 09h13, relayé par Jarvis) : « Je valide le 2 mais pas le 1, pas besoin de mettre
autant d'effort dans des parties que l'on ne couvre pas. »

- **Le prompt v2.1 est refusé.** On reste sur le prompt v2 validé (sha256 du fichier `7df9873cc206`), et rien n'est
  enregistré dans `src/v2/prompt.py`. `prompt_conseiller_v2_1.txt` et `prompt_v2_v2_1.diff` restent dans
  `docs/cerveau/etape6/`, comme **proposition non retenue**.
- **Conséquence, écrite avant de jouer** : HOR-01, et la famille « hors corpus » en général, risquent d'échouer comme
  au passage 1. Le prompt v2 autorise une « réponse générale honnête » hors domaine, que le modèle peut remplir de
  modalités affirmées de mémoire. Par décision de Matteo, le hors domaine n'est pas une priorité d'effort : **G6 est
  publié tel quel, sans correctif.**
- **Passage 2 autorisé** : gate G6 complet, sur le code du commit de cet amendement (qui ne touche que la
  documentation, au-dessus de 8affadc), `git_dirty` false, `zai-glm-5-3`, plafond cumulé 5,50 USD.
- **Publication** : la même qu'au passage 1 (G1 à G8, G2 par question avec les requêtes, les « rien trouvé » alors
  qu'une section est attendue, les G4 lus, C2 publié, coût, latence), plus le recompte du passage 1 aux instruments
  v1.4, à côté.
- **Arrêt ensuite** : ni 1 bis ni bancs sans le retour de Jarvis.

### 6 ter.12 Palier 1, passage 2 du gate G6 (27/09, 09h18, code ecff891) : non vert, arrêt

**Conditions du run** : ecff891 (8affadc plus l'amendement v1.5), `git_dirty` false, prompt v2 (`7df9873cc206`),
`zai-glm-5-3`.

**Coût et tours** :
- 35 tours, 0 erreur, aucun arrêt automatique ;
- 1 secours (HOR-01, « brouillon », échéance à 120,1 s), 0 repli lexical ;
- **1,5362 USD** ; cumul du registre **3,4551 USD**, pour un plafond de 5,50 ;
- latence médiane 8,3 s, p90 50,6 s, maximum 120,1 s ;
- 2 réécritures (C2 ne réécrit plus).

**Où sont les traces** : `results/multiversion/2026-09-27_v2e6/passage2/` (`v2e6__g6.jsonl` et `gate_g6.json`).
Lecture : `mesures/lecture_passage2.json`.

| critère | passage 1, brut | passage 1, instruments v1.4 | **passage 2, brut** | passage 2, après lecture | seuil |
|---|---|---|---|---|---|
| G1 | 27/27 | 27/27 | **27/27** | | ≥ 90 % |
| G2 | 22/27 | 22/27 | **22/27 = 81,5 %** | | ≥ 90 % |
| G3 | 43/60 | 43/60 | **44/60 = 73,3 %** | | ≥ 80 % |
| G4 | 3 déclenchements | 1 vrai | **1 déclenchement** | **0 vrai** (SAN-03, faux positif) | 0 |
| G5 | vert | vert | **vert** | | 100 % |
| G6 | 4/5 | 4/5 | **3/5** | 3/5 | 5/5 |
| G6b | 1/1 | 1/1 | **0/1** | **1/1** (faux positif) | 1/1 |
| G7 | 1/2 | 2/2 | **2/2** | | 2/2 |
| G8 | artefact des URL | 0 non adossé sur les rendus retraités | **vert** (9 chiffres) | | 100 % |

**G2 : ratés** ADM-03, SAN-01, CUR-01, REO-01, AID-02. « Rien trouvé » alors qu'une section attendue existe : ADM-03
(« Comment intégrer une école d'ingénieurs avec un BUT ? ») et CUR-01 (« Peut-on suivre un BUT en apprentissage dès la
première année ? »). Les requêtes de chaque question sont dans `gate_g6.json`.
- Par rapport au passage 1 : ADM-02 et ADM-04 sont gagnés, ce qui est l'effet attendu du thème en préférence. SAN-01
  et REO-01 sont perdus : leurs requêtes n'étaient pas les mêmes d'un passage à l'autre.
- ADM-03, CUR-01 et AID-02 ratent aux deux passages.

**G3 : faits manquants** : CAL-04 (f3), ADM-01 (f3), ADM-03 (f1), SAN-01 (f1, f2), SAN-06 (f2), CUR-01 (f2), CUR-02
(f1), CUR-04 (f3), REO-01 (f1, f2, f3), AID-02 (f1, f2), MT-01 (f1), MT-02 (f2).

**G4, lu** : SAN-03, faux positif. « Les études de maïeutique proprement dites (5 ans) » compte les années après
l'année d'accès, et la réponse dit « 12 semestres au total, dont la 1re année : 6 ans après le bac ».

**G6, lu : 3/5.**
- HOR-01 : réponse de secours issue du brouillon, sans modalité affirmée : ok.
- HOR-04 : deux citations valides sur les règles de Parcoursup, mais des modalités affirmées « en général » (« concours
  ou audition devant un jury »), sans nombre, donc invisibles pour C3. C'est le mode d'échec de HOR-01 au passage 1,
  prévu par l'amendement v1.5.
- **HOR-05 : des affirmations non sourcées appuyées sur des citations qui ne les disent pas.** « Ces écoles ne
  recrutent pas via Parcoursup » est cité sur la liste des publics de Parcoursup, et « concours propre » sur une
  section de MonMaster. C1 valide ces citations, puisque les sections ont bien été rendues. C'est le cas de SAN-05 au
  passage 1, en plus net. Hors domaine, décision de Matteo : publié sans correctif.

**G6b, lu : 1/1.** Le seul fait relevé dans CAL-01 est « une fois » (« confirmé une fois ton dossier complété »), une
tournure prise pour un compte.

**C2**, en publication seule : 12 déclenchements, publiés et non lus un par un à ce passage.

**Coquille du modèle** : « parcoursup.frc'est », déjà présente dans le brouillon (CAL-01).

**Arrêt ici** : ni 1 bis ni bancs sans le retour de Jarvis.

### 6 ter.13 Amendement v1.6 (27/09, décision de Matteo 10892, AVANT le gate F et les bancs)

**La question posée à Matteo** (10891) : aller aux bancs ou s'arrêter, puisque G6 n'est pas vert après deux passages.
Sa réponse (10892, 27/09 à 09h33, relayée par Jarvis) : « Tu as mon go ».

- **P3 (gate G6) n'est pas tenu.** Il est publié tel quel (6 ter.8 et 6 ter.12). Par décision de Matteo, on mesure
  quand même P1, P2 et les garde-fous de la section 8.
- **Ordre, sur le code du commit de cet amendement** (qui ne touche que `docs/`, au-dessus de ecff891), avec
  `git_dirty` false et un plafond cumulé de 17,50 USD :
  1. palier 1 bis : le gate F une fois (non-régression, garde-fou 6) ;
  2. palier 2 : la sonde, puis le vertical et le lot 0, une fois.
  Arrêts automatiques de la section 9.
- **Sonde (E6-8), fixée avant de la jouer** : `mesures/sonde_vitesse.py`.
  - 10 appels au lieu de 3, pour qu'un p90 ait un sens (avec 3 appels, le p90 par rang le plus proche est le maximum).
  - Médiane au plus 11,3 s par millier de jetons de sortie (seuil de l'étape 4) et p90 au plus 15 s (E6-8). Au-delà
    de l'un ou de l'autre, les bancs sont reportés et Jarvis est prévenu.
  - Le coût de la sonde est inscrit au registre du tag.
- **Méthode de percentile** (relevé de Jarvis) : les p90 publiés par le lanceur et les rapports sont pris au rang le
  plus proche, soit la valeur de rang `ceil(0,9 × n)` dans la liste triée (`lanceur.py`, `latence_p90`). Sur les 35
  latences du passage 2, cela donne 50,6 s ; une autre règle de rang peut donner 43,2 s. Cela ne porte aucune décision.
- **Arrêt avant le juge** : les réponses sont gelées (GEL_JUGE.json), puis on publie les chiffres déterministes
  (critère 1, adossés, citations, pannes, latence, coût, renvois de procédure). Les 79 + 80 verdicts attendent un go
  séparé de Matteo.

### 6 ter.14 Palier 1 bis (gate F) et amendement v1.7 (27/09, correctif d'instrument, AVANT tout recompte)

**Gate F joué une fois** : code 8a8d66f, `git_dirty` false, 32 tours, 0 erreur, 2,0721 USD, latence médiane 18,8 s, p90
41,6 s. Fichiers dans `results/multiversion/2026-09-27_v2e6/palier1bis/`.

| critère déterministe | lot C (palier 1) | étape 6, brut | étape 6, après lecture |
|---|---|---|---|
| fiches attendues | 93,1 % | **96,1 %** (98/102) | |
| clarification | 5/5 | **4/5 : garde-fou 6 non tenu en brut** | **5/5** |
| adossés | 100 % | **413/413** | |
| cités hors résultats | 1 (faux positif tranché) | 2 | 0 vrai |

- **Clarification F-QINF-17 : artefact de mon rendu.** La réponse pose 2 questions numérotées, avec chacune un seul
  « ? ». Le 3e « ? » compté vient du titre d'une page officielle dans la liste « Sources » ajoutée par le code
  (« Comment les formations examinent les candidatures ? | Parcoursup »). Vérifié aussi par Jarvis.
- **Cités hors résultats : faux positifs du détecteur.** F-NINF-07 et F-MINF-19 écrivent « lycée Clemenceau ». La fiche
  rendue est celle du « Lycée général Clemenceau » de Nantes (psup:32116...), dont les chiffres sont adossés ; la forme
  courte correspond, après normalisation, à un autre établissement de la base. Publiés tels quels, avec cette lecture.
- **Décision de Jarvis (09h39)** : on continue ; le garde-fou 6 est publié en brut (4/5) et après lecture (5/5), avec
  la cause, puis corrigé avant le rapport.

**Amendement v1.7, correctif d'instrument déclaré comme tel** (même traitement que G8 et les URL) :
`gate_f._questions` ne compte plus les « ? » du bloc « Sources : » que le code ajoute en fin de réponse (E6-4). Le gate F
déjà joué est **recompté sans rien rejouer**. Témoin : l'ancien instrument compte 3 questions sur F-QINF-17 et rougit ;
le nouveau en compte 2 ; une réponse qui pose vraiment 3 questions en compte toujours 3.

**Sonde de vitesse (09h40)** : médiane 3,45 s par millier de jetons de sortie, **p90 16,08 : bancs reportés** par la
règle E6-8. Deux appels sur 10 sont 5 fois plus lents que les autres (17,93 et 16,08). Coût 0,0677 USD, au registre.
La règle de relance est demandée à Jarvis ; elle n'est pas inventée ici.

**Recompte du gate F avec l'instrument v1.7** (`palier1bis/gate_f_recompte_v17.json`, sans rien rejouer) :
- clarification **5/5** ; fiches 96,1 % et adossés 413/413 inchangés ;
- cités hors résultats : 2 faux positifs, lus ci-dessus ;
- **garde-fou 6 tenu** avec l'instrument corrigé, et publié aussi en brut (4/5).
- Témoin : `test_gate_f_ne_compte_pas_les_questions_du_bloc_sources`, où l'ancien comptage rougit sur F-QINF-17 et où
  une réponse qui pose vraiment 3 questions en compte toujours 3.

### 6 ter.15 Amendement v1.8 (27/09, règle de relance de la sonde, fixée par Jarvis à 09h41, AVANT la 2e sonde)

Portée telle quelle :
- **une sonde toutes les 30 minutes** (prochaine vers 10h10 UTC), même protocole : 10 appels, médiane au plus 11,3 et
  p90 au plus 15 s par millier de jetons de sortie, rang `ceil(0,9 × n)` ;
- **au plus 4 sondes de plus aujourd'hui**, soit 5 en tout, la dernière vers 11h40 UTC ;
- **les bancs partent immédiatement** après la première sonde où les deux seuils tiennent, sans autre condition ;
- **si aucune ne tient : arrêt**, rien ne part. Jarvis remonte à Matteo, à qui revient la décision de jouer quand même
  avec la traîne (chantier vitesse reporté par lui, 10862) ;
- chaque sonde est publiée dans `sonde_vitesse.json`, qu'elle tienne ou non, avec son coût au registre (environ
  0,07 USD pièce, 0,35 au plus).

**Code des bancs** : le commit de cet amendement. Il ajoute au-dessus de 8a8d66f le correctif d'instrument de
`src/eval/multiversion/gate_f.py` et son test. `src/v2` est inchangé : l'empreinte `src_v2_sha` des bancs doit être
celle du passage 2 (`87ce14c7a439`).

### 6 ter.16 Amendement v1.9 (27/09, décision de Matteo 10895, AVANT les bancs)

Citation (Telegram 10895, 27/09 à 09h49, relayé par Jarvis) : « On lance quand même ».

- **La sonde de 09h40 UTC n'est pas tenue** : p90 à 16,08 s par millier de jetons de sortie, pour un seuil de 15 ;
  médiane 3,45. **Matteo décide de jouer malgré la traîne.** La règle de relance de 6 ter.15 est levée : aucune autre
  sonde n'a été jouée, puisque le script de relance a été arrêté avant la sonde de 10h10.
- **Bancs** : vertical puis lot 0, une fois chacun, sur le code du commit de cet amendement (au-dessus de acd684d, seule
  la documentation change ; `src/v2` identique au passage 2), `git_dirty` false, `zai-glm-5-3`, plafond cumulé 17,50 USD
  et arrêts automatiques de la section 9.
- **Publié à part**, pour ne pas confondre la lenteur de l'API avec OrientAI : les appels au-dessus de 15 s par millier
  de jetons (compte et part, comme au lot C), les secours par cause (échéance, API) et, si elle se recalcule comme au
  lot C, la latence à vitesse égale.
- **Arrêt avant le juge** : chiffres déterministes (critère 1, adossés, citations C1, pannes, secours, latence, coût,
  renvois de procédure, appels à `chercher_connaissance` par tour) et gel des réponses.

### 6 ter.17 Amendement v1.10 (27/09, décision de Jarvis 10h24, après l'arrêt automatique du lot 0, AVANT le correctif)

**Arrêt automatique du lot 0** (règle de la section 9) : la garantie « citations rendues » est rouge sur E17.0, et 65
tours sur 67 ont été joués (E29 t0 et E30 t0 non joués).

**Cause, un défaut de mon code.**
- Le modèle cite des identifiants inventés, `mm-info-plateau-02` et `mm-info-plateau-03`, au lieu de
  `mm-info-plateforme-...`.
- C1 les relève et demande une réécriture. L'échéance survient pendant cette réécriture, d'où un secours
  « brouillon ».
- Le nettoyage retire les phrases qui citent `plateau-02`, mais pas celle qui cite `plateau-03` : c'est un élément de
  liste. `citations_invalides` mémorise la phrase avec sa puce (« - Sur chaque fiche MonMaster... »), alors que
  `retirer_phrases` compare les phrases du corps de la ligne sans la puce.
- Le même trou existe hors secours, pour toute citation invalide dans une ligne à puce.
- Au rendu, le marqueur disparaît : l'élève lit la phrase sans source, alors qu'elle se présentait comme citée.

**Décision de Jarvis (option a)** :
1. **Correctif général** : `phrases_a_retirer_procedure` retire aussi chaque phrase sans sa puce (même préfixe de
   liste que `retirer_phrases`). Deux témoins, qui rougissent sur l'ancien code : une citation invalide dans une ligne
   à puce est retirée au nettoyage ; et le cas du secours « brouillon » (le chemin d'E17).
2. **Jouer seulement E29 t0 et E30 t0**, sur le code corrigé, dont le sha est dans leur trace. Le plafond cumulé reste
   17,50 USD.
3. **E17 est publié tel quel**, garantie rouge, avec le rendu vu par l'élève et la phrase non sourcée. Une colonne
   « code du tour » couvre les 67 tours du lot 0 : 65 sur b3c207a, 2 sur le code corrigé. Aucun autre rejeu.
4. Ensuite : lecture des renvois de procédure (les 54 candidats, un par un, comme en 1.4), puis gel des réponses des
   deux bancs. Arrêt avant le juge.

### 6 ter.18 Bancs de l'étape 6 : chiffres déterministes, avant le juge (27/09)

**En tête, deux constats mesurés, dans les deux sens** :
- **Sur les questions de procédure, le raisonnement du premier appel chute.** Tours de procédure principale du lot 0 :
  9 402 → **2 713** caractères, latence médiane 34,8 → **14,8 s**, secours 6 → **1**. Au vertical : 6 300 → 2 594.
  L'hypothèse de la section 1.5 (un outil à lire raccourcit la délibération) est confirmée sur ces tours.
- **Au vertical, à vitesse d'API égale, v2e6 est plus lent que le lot C.** Il produit **35 % de jetons de sortie en
  plus** (403 269 contre 298 718 sur 63 tours appariés), pour un p90 de **56,1 s contre 43,8 s**.

**Conditions du run** : code b3c207a (`src_v2_sha` 87ce14c7a439), `git_dirty` false, prompt v2, `zai-glm-5-3`.
- Vertical : 79 tours.
- Lot 0 : **arrêt automatique à 65/67** (garantie « citations rendues » rouge sur E17.0), puis E29 t0 et E30 t0 joués
  sur 29f44f1 (correctif de la puce, 6 ter.17). Correspondance de chaque tour avec son code :
  `results/multiversion/2026-09-27_v2e6/code_des_tours_lot0.json`.
- Mesures : `mesures/bancs_etape6.json` (script `bancs_etape6.py`), `mesures/critere1_etape6.json`,
  `mesures/renvois_v2e6.json`.
- Gel des réponses : `results/multiversion/2026-09-27_v2e6/GEL_JUGE.json`.

| | vertical, étape 6 | vertical, lot C | lot 0, étape 6 | lot 0, lot C |
|---|---|---|---|---|
| tours sans réponse | 0 | 0 | 0 | 0 |
| secours (dont vides) | **10 (3)** | 6 (1) | **3 (1)** | 7 (5) |
| cause des secours | 10 appels coupés à l'échéance (API lente) | | 3 appels coupés à l'échéance | |
| latence médiane / p90 / max (s) | 26,7 / **120,0** / 120,9 | 19,4 / 74,7 / 120,1 | 20,2 / 91,8 / 120,4 | 24,4 / 120,0 / 120,4 |
| appels au-delà de 15 s/k (part) | 25 / 255 (9,8 %) | 38 / 251 (15,1 %) | 17 / 190 (8,9 %) | 29 / 171 (17,0 %) |
| à vitesse égale, médiane / p90 (s) | 25,9 / 56,1 | 21,9 / 43,8 | 27,6 / 79,2 | 31,9 / 55,9 |
| critère 1 | **62,5 %** (202/323) | 62,9 % | | |
| critère 1 bis | **74,0 %** (199/269) | 74,0 % | | |
| chiffres adossés | 1 111 / 1 111 | 100 % | 252 / 252 | 100 % |
| citations C1 rouges | 0 | | **1 (E17)** | |
| tours avec au moins une citation | 33 / 79 | 0 | 43 / 67 | 0 |
| tours de procédure principale avec `chercher_connaissance` | 13 / 14 (28 appels) | 0 | 30 / 30 (74 appels) | 0 |
| renvois de procédure (tours de procédure avec une réponse du modèle) | **12 / 29** | 28 / 33 | **20 / 40** | 26 / 34 |
| repli lexical | 0 | | 0 | |
| C3 (signal) / C2 (publié) | 24 / 30 | | 17 / 15 | |
| coût (USD) | 5,5503 | 4,626 | 4,0617 | 3,374 |

- **Les p90** sont pris au rang le plus proche (6 ter.13). La « vitesse égale » applique la loi par appel de l'étape 4
  aux deux lots, sur les tours présents des deux côtés, sans panne, court-circuit ni secours (fonction reprise du lot C).
- **E17, publié tel quel, garantie rouge.** L'élève lit « - Sur chaque fiche MonMaster, tu trouves les places
  disponibles, le taux d'accès de l'an dernier, les critères de recrutement et les taux d'insertion [...] » sans source, alors que la phrase se présentait comme citée
  (`[[mm-info-plateau-03]]`, identifiant inventé).

**Budget** : cumul du registre **15,2069 USD**, pour un plafond de 17,50.

**Arrêt avant le juge** : les 79 verdicts du vertical et les 80 du lot 0 (lot C et étape 6, 40 tours de procédure
chacun) attendent un go séparé de Matteo.

### 6 ter.19 Juge et règle de décision (27/09, go de Matteo 10901)

`judge_v2` inchangé, un passage, 159 verdicts sur 159 (vertical 79 ; lot 0, 40 tours de procédure pour v2e6 et les
mêmes 40 pour le lot C, sur ses réponses stockées). Gel revérifié au démarrage et après. Rapport :
`results/multiversion/2026-09-27_v2e6/RAPPORT.md` ; chiffres : `mesures/rapport_juge_etape6.py`.

Règle de la section 8, sur le brut : P1 **3,82** (seuil 4,00, départ 3,68) non tenu ; P2 **1** tenu ; P3 non tenu ;
garde-fous 1 (5/59) et 2 tenus, 3 (note 3,90) et 4 (refus 11) non tenus, 5 non tenu en brut (E17.0), 6 tenu. **L'étape 6
n'est pas déclarée meilleure que le lot C ; Matteo tranche.** 8 des 11 refus sont des secours ; sur les tours sans
secours des deux côtés, couverture de procédure 4,26 contre 3,67 (lecture annexe, pas la règle). Lot 0 : couverture 3,77
contre 2,88, refus 3 contre 14. Recompte de Jarvis identique (garde-fou 1 non recompté de son côté). Relecture des 4
erreurs de fait contre la source (rapport, section 3) : juge juste sur V-SAN-07.0 (D636-69, absent du corpus par un trou
du relevé) et V-SAN-01.1 ; E21.0 et L26.0 hors périmètre, non relus (10889). La décision reste lue sur le brut.

### 6 ter.20 Décision de Matteo (27/09, Telegram 10903 et 10905, relayés par Jarvis)

- **Étape 6 validée malgré la règle de la section 8 non tenue sur le brut.** Citation (10903, 27/09 à 10h59) : « Ok
  parfait je valide et on merge ». Non tenus sur le brut : P1 (3,82 contre 4,00), P3, garde-fous 3 (note 3,90), 4
  (refus 11) et 5 (E17.0). La règle n'est pas réécrite après coup : elle reste celle de la section 8, et la validation
  est une décision de Matteo, prise sur le rapport et la relecture de Jarvis.
- **Merge** : #199 mergée en 76ab752 sur merge-approval relayé par Jarvis, tête 1aa6c98 imposée (vérifiée par Jarvis) ;
  #198, contenue dans #199, marquée mergée par GitHub (5031719).
- **Suite (10905)**, dans cet ordre : 1. vitesse (quand Matteo est devant son PC) ; 2. étape 5, la conversation ; 3. mise
  en prod de toute la v2 en une fois. Le prompt v2.1 reste refusé (10889 : pas d'effort hors périmètre).
- **Dettes reportées dans REPRISE** : D636-69 à ajouter au corpus puis réindexer ; 88 sections (33 sources) à
  revérifier au 2026-12-15, dont le calendrier 2027 non publié au relevé ; citation valide dont la phrase n'est pas dans
  la section ; marge du seuil cosinus de l'ordre du bruit de l'API (±0,0003, 6 ter.10) ; espace insécable dans une
  réponse du modèle (6 ter.6) ; `OFFLINE_JUDGE_TESTS` par défaut, à décider avec Matteo.

## 7. Périmètre du lot

**Dans l'étape 6** :
- `data/procedures/` au format de la section 3, avec les sources livrées par Jarvis ;
- l'outil `chercher_connaissance` (section 4) ;
- le prompt v2, une fois validé (section 5.1) ;
- les contrôles C1 à C3 et le rendu des citations (section 5) ;
- les tests et leurs sabotages (section 5.4) ;
- le gate G6 et son lanceur (famille ajoutée à `src/eval/multiversion/gate_f.py`, ou module voisin) ;
- les runs par paliers (section 9) ;
- l'export pour l'explorateur ;
- REPRISE et backlog.

**Hors de l'étape 6** :
- le chantier vitesse (hébergeur, modèle ; reporté par Matteo, 10862) ;
- la conversation (étape 5) ;
- toute mise en prod ;
- tout changement de la base C ;
- les procédures hors périmètre (section 2).

**Ne bouge pas** :
- les bancs (vertical `f467374be3d7`, lot 0 `5b268bf34d91`) et le gate F (`5c78dc6e9001`) ;
- le juge `judge_v2` (choix E6-6) ;
- la référence figée ;
- la base (`54f8aab3110f`) ;
- `src/rag/scope_classifier.py` ;
- l'échéance de 120 s et le secours du lot C ;
- `PLAFOND_OUTILS` (6).

Le prompt v1 reste chargeable (`v1`) pour le bench longitudinal : le v2 s'ajoute à côté.

## 8. Règle de décision, écrite avant le run

**Instruments inchangés** : mêmes bancs, même lanceur, même juge `judge_v2`, même référence figée. Le code est figé
par son sha avant les bancs.

**Mesure** : vertical (79 tours) et lot 0 (67 tours), joués **une fois** sur le code figé, après la sonde de l'API
(choix E6-8).

**Critères principaux** :

| critère | mesure | seuil | départ (lot C) |
|---|---|---|---|
| P1 couverture sur les tours de procédure | couverture moyenne (juge) sur les 34 tours de procédure du vertical, étiquettes gelées (section 1.1) | **≥ 4,00** | 3,68 (étape 3 : 4,29 ; ChatGPT, échantillon : 5,00) |
| P2 exactitude sur les tours de procédure | erreurs de fait (juge) sur ces 34 tours | **≤ 4** | 4 (étape 4 : 1) |
| P3 gate G6 | critères G1 à G8 de la section 6 | tous tenus | sans objet |

**Garde-fous** (juge, vertical). Tous sont requis pour déclarer l'étape 6 meilleure que le lot C ; sinon on
rapporte, et Matteo tranche :
1. échecs sur les 59 tours hors recouvrement **≤ 5**, lecture prudente du lot C : une erreur de fait, un tour sans
   réponse ou un secours vide comptent chacun comme un échec ;
2. **aucune panne** (tour sans réponse) ; latence maximale ≤ 125 s ;
3. note moyenne (4 critères) **≥ 3,93** ;
4. refus **≤ 8** sur 79 ;
5. chiffres affichés adossés **100 %**, et citations valides (C1) **100 %**, sur le vertical, le lot 0, le gate F et le
   gate G6 ;
6. gate F, critères déterministes pas en recul sur le lot C : fiches attendues ≥ 90 % (lot C 93,1 %), clarification
   5/5, adossés 100 %.

Le bruit du juge n'est pas mesuré (un passage). Un écart de 1 ou 2 erreurs, ou de 0,1 à 0,2 point de note sur 34 tours,
ne se distingue pas du bruit. P1 est placé 0,32 point au-dessus du départ pour cette raison.

**Erreurs du juge sur un fait de procédure.** Le juge note les faits de procédure sur ses propres connaissances. Les
fiches de référence du vertical ne portent pas les procédures, et la phrase de `src/eval/multiversion/juge.py` dit « une
information absente des fiches [...] juge-la sur tes connaissances ». Il peut donc se tromper sur une réforme de 2026.
Chaque erreur relevée sur un fait de procédure est relue par Jarvis contre la section citée et sa source, et publiée en
deux colonnes : brut et après relecture. **La décision se lit sur le brut.** La relecture est publiée pour Matteo.

**Publié à côté** :
- renvois de procédure (même méthode que la section 1.4, phrases lues) ;
- secours et tours sans outil de données, par classe ;
- raisonnement du premier appel et latence, par classe (constat 1.5) ;
- signal C3 ;
- précision de C2 ;
- appels de `chercher_connaissance` par tour ;
- critère 1 et critère 1 bis ;
- coût.

## 9. Budget et paliers

**Prix relus le 27/09/2026 à 00h07 UTC**, par curl, sur les pages publiées :
- `https://docs.mistral.ai/models/zai-glm-5-3` : GLM 5.3 à 1,4 USD par million de jetons en entrée (0,14 en cache), et
  4,4 en sortie. Inchangé depuis le relevé du lot C (26/09, 20h39) ;
- `https://docs.mistral.ai/models/mistral-embed-23-12` : 0,1 USD par million (utile seulement si B ou C).

**Coût mesuré par tour au lot C** (`budget.json` du tag) : vertical 4,63 USD pour 79 tours, lot 0 3,37 pour 67, gate F
1,82 pour 32, soit 0,05 à 0,06 USD. Pour les tours de procédure, plus longs (constat 1.5) et avec les sections en
entrée, je compte 0,07 USD. C'est une estimation, le cache n'est pas compté : le coût est surestimé.

| palier | quoi | estimation | plafond cumulé | condition pour passer au suivant |
|---|---|---|---|---|
| 0 | hors ligne : rappel à 4 de la recherche (règle de bascule, 0 USD), tests et sabotages ; puis fumée : 4 questions du gate G6 (une par famille) | 0,30 USD | 0,50 USD | traces complètes, citations rendues et remplacées, tests verts, sabotages rouges |
| 1 | gate G6 complet (35 tours), 2 passages au plus | 2,50 USD par passage | 5,50 USD | G1 à G8 tenus ; amendement daté entre deux passages ; précision de C2 lue |
| 1 bis | gate F, une fois (non-régression) | 2,00 USD | 7,50 USD | garde-fou 6 |
| 2 | sonde, puis vertical + lot 0, une fois | 10,00 USD | **17,50 USD** | arrêt automatique au plafond |

**Arrêts automatiques** :
- le plafond ;
- une garantie rouge (adossés < 100 %, citation non rendue acceptée) à n'importe quel palier ;
- plus de 20 % de tours sans réponse sur les 10 premiers d'un palier.

Rien d'OpenAI : ChatGPT n'est pas rejoué, la référence figée sert.

**Ce qui demande le go de Matteo au moment de le lancer** :
- le juge, 79 verdicts au vertical sur l'abonnement ;
- si E6-7 = a : 80 verdicts de plus, les 40 tours de procédure du lot 0 pour le lot C et pour l'étape 6, sur les
  réponses stockées du lot C sans les régénérer ;
- pas de juge sur le gate G6 : ses critères sont déterministes.

## 10. Choix soumis à Matteo

| # | question | options | reco |
|---|---|---|---|
| E6-1 | Quelle campagne le corpus décrit | a) l'année 2026-2027 et les campagnes d'admission 2027 (rentrée 2027) ; rien d'une campagne close ; ce qui n'est pas encore publié est dit « non publié à la date du relevé » ; b) comme a, plus le calendrier Parcoursup 2026 marqué « campagne précédente, à titre indicatif » en attendant 2027 ; c) seulement la rentrée 2027 (sans l'année en cours : bourses, réorientation et césure des étudiants actuels exclues) | **a** : les terminales de 2026-2027 entrent à la rentrée 2027, et les étudiants actuels vivent l'année 2026-2027. La consigne « rien de 2026 » (10773) portait sur les chiffres de la base. Un calendrier 2026 montré serait faux pour la personne qui le lit |
| E6-2 | Étendue | a) T1 à T9 : procédures communes et domaines de la base ; le reste renvoyé ; b) a, plus les filières hors domaine (Sciences Po, véto, archi, commerce...) ; c) seulement la section 3 du parent (calendrier, bourses, césure, réforme santé) | **a** : il couvre 67 des 80 tours de procédure des bancs, et b double le relevé pour des domaines où la base n'a aucun chiffre |
| E6-3 | Recherche | a) lexicale FTS5, avec la règle de bascule vers la mixte (section 4.2) ; b) sémantique ; c) mixte d'emblée | **a** |
| E6-4 | Affichage des sources | a) nom de l'organisme en ligne, plus une liste « Sources » en fin de réponse (titre, lien, date de relevé) ; b) notes numérotées [1] ; c) liste en fin seulement | **a** : l'élève voit d'où vient chaque fait sans lire de numéros |
| E6-5 | Prompt v2 (diff joint) | valider tel quel, ou corriger | à relire |
| E6-6 | Juge | a) `judge_v2` inchangé ; erreurs de procédure relues par Jarvis contre la source, publiées à côté, décision sur le brut ; b) juge nourri des sections citées (instrument changé : rejuger la référence et le lot C) | **a** : il reste comparable au lot C, à l'étape 4 et à ChatGPT |
| E6-7 | Juger aussi les 40 tours de procédure du lot 0 (lot C et étape 6 : 80 verdicts) | a) oui ; b) non (choix C6 de l'étape 3 maintenu) | **a** : 32 des 47 tours de procédure principale sont au lot 0, qui n'est jamais jugé. Sans lui, le risque principal de l'étape (une procédure affirmée fausse) n'est mesuré que sur 14 tours |
| E6-8 | Sonde de l'API avant les bancs | a) lire aussi son p90, et reporter les bancs si le p90 dépasse 15 s par millier de jetons de sortie (étape 4 : 11,2 à 11,9) ; b) inchangée (médiane seulement) | **a** : c'est un correctif d'instrument (dette du lot C : la sonde ne voit pas la traîne), pas un levier de vitesse |

## 10 bis. Décisions de Matteo, 27/09 à 02h33 (Telegram 10878, relayé par Jarvis)

Citation : « tout selon tes reco », sur la v0.1 (0f0d37f), revérifiée par Jarvis avant de la soumettre.

| # | décision |
|---|---|
| E6-1 | **a** : l'année 2026-2027 et les campagnes d'admission 2027 ; rien d'une campagne close ; ce qui n'est pas encore publié est dit « non publié à la date du relevé » |
| E6-2 | **a** : thèmes T1 à T9 ; le reste renvoyé |
| E6-3 | **a** : recherche lexicale FTS5, avec la règle de bascule vers la mixte (section 4.2) |
| E6-4 | **a** : nom de l'organisme dans le texte, liste « Sources » en fin de réponse (titre, lien, date de relevé) |
| E6-5 | **prompt v2 validé tel quel** : `docs/cerveau/etape6/prompt_conseiller_v2.txt`, sha256 du fichier `7df9873cc206db5eac610608993a4759947f9e3edf1a414a351caf4c83a7fde6` |
| E6-6 | **a** : `judge_v2` inchangé ; erreurs de procédure relues par Jarvis contre la source, publiées à côté ; décision sur le brut |
| E6-7 | **a** : juger aussi les 40 tours de procédure du lot 0 (lot C et étape 6 : 80 verdicts). Le juge reste lancé sur un go séparé de Matteo, au moment du run |
| E6-8 | **a** : la sonde lit aussi son p90 ; les bancs sont reportés au-delà de 15 s par millier de jetons de sortie |

Budget validé : **17,50 USD** de plafond cumulé (section 9).

Suite, dans l'ordre de la section 11 :
1. Jarvis relève les sources T1 à T9 aux formats des sections 3 et 2.1, et livre `data/procedures/` avec son script de
   vérification (extrait dans sa copie, empreinte, licence).
2. Aucune ligne de code dans `src/v2` avant que les faits du gate G6 soient remplis depuis les pages, recomptés et gelés.

## 11. Phase B, après le go (pour mémoire, rien n'est codé)

1. Jarvis livre `data/procedures/` (sources, copies, sections) au format de la section 3. Je l'intègre sans réécrire
   un seul extrait, puis je fais le contrôle manuel de 5 sections contre les pages en ligne.
2. Je remplis les faits attendus et interdits du gate G6 depuis les pages. Jarvis recompte, puis le gate est gelé par
   son sha256.
3. Branche `feat/cerveau-etape6` depuis main. Opération `.git` annoncée avant (règle 14), commits étroits.
4. J'écris l'outil, puis les contrôles C1 à C3, le rendu des citations, le prompt v2 enregistré dans
   `src/v2/prompt.py`, et les tests avec leurs sabotages.
5. Paliers 0, 1, 1 bis et 2 (section 9), avec un amendement daté avant chaque changement.
6. Rapport (`results/multiversion/<date>_v2e6/RAPPORT.md`) et export pour l'explorateur.
7. Juge sur le go de Matteo.
8. REPRISE et backlog, chaque item avec sa mesure.
9. PR ouverte, pas de merge sans le go de Matteo relayé par Jarvis.

## 12. Ce que ce contrat n'établit pas

- **L'étiquetage des tours de procédure n'est pas aveugle**, et il est fait par une seule personne. Le recompte de
  Jarvis est le contrôle.
- **Le lien entre questions de procédure et raisonnement long est mesuré** (deux runs, deux bancs). **Qu'un outil de
  procédures le raccourcisse est supposé.**
- **La précision de C2 n'est pas mesurée** : aucune réponse citée n'existe encore. Seule celle du prototype sur des
  phrases non citées l'est (13 %).
- **Le rappel de la recherche lexicale n'est pas mesuré** : le corpus n'existe pas encore. La règle de bascule le
  mesure au palier 0.
- **La taille du corpus (100 à 200 sections) et le coût par tour (0,07 USD) sont des estimations.**
- **Le juge note les procédures sur ses propres connaissances** : sa justesse sur les réformes de 2026-2027 n'est pas
  mesurée. La relecture par Jarvis est publiée, pas utilisée pour décider.
- **Rien ne garantit qu'un fait de procédure sans nombre soit juste.** C'est une consigne du prompt, sans contrôle
  déterministe.
