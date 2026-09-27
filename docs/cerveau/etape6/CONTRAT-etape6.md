# Contrat de l'étape 6 : les procédures sourcées

Version v0, 27/09/2026, Claudette. Ordre `2026-09-27-0201-claudette-orientai-etape6-procedures` (go de Matteo le 27/09
à 02h00, Telegram 10872, relayé par Jarvis). Écrit AVANT toute ligne de code et tout appel payant (section 14.1 du
contrat du cerveau). Statut : soumis à Jarvis (relecture et recompte), puis à Matteo (choix de la section 10 et
prompt v2).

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

Le script a quatre témoins, qui le font échouer. Une étiquette sur un tour inexistant. Deux questions identiques
étiquetées différemment. Un extrait de renvoi introuvable dans sa réponse. Enfin, la note et les refus du lot C doivent
retomber sur ceux de son RAPPORT (3,93 et 8) : ils y retombent.

Fichiers joints :
- `prompt_conseiller_v2.txt` : proposition de prompt, et son diff avec le v1 (`prompt_v1_v2.diff`) ;
- `gate_g6/questions_g6.json` : les 33 questions du gate de l'étape.

## 0. En bref

- **Les questions de procédure sont nombreuses** : 75 tours sur 178. Il y en a 33 sur 79 au vertical, 36 sur 67 au
  lot 0 et 6 sur 32 au gate F. Le lot 0 porte à lui seul 30 des 44 tours où la procédure est l'objet principal de
  la question (section 1.2).
- **La règle D1 a fait ce qu'on attendait d'elle** : elle a supprimé des erreurs, et elle a coûté de la couverture.
  Voici les tours où la procédure est l'objet principal, au vertical (13 tours) :

  | version | erreurs de fait | couverture |
  |---|---|---|
  | étape 3 | 6 | 3,69 |
  | étape 4 | 0 | 3,62 |
  | lot C | 1 | 3,31 |

  Sur l'échantillon que ChatGPT a joué (14 tours de procédure), le lot C a une note de 3,84 et ChatGPT de 4,80. La
  couverture est de 3,71 contre 5,00 (section 1.3).
- **Le lot C renvoie vers la source sur 58 des 68 tours de procédure qui ont reçu une vraie réponse** (section 1.4).
- **Constat nouveau : les questions de procédure sont aussi les plus longues**. Sans outil à appeler, le modèle
  raisonne deux fois plus longtemps avant de répondre. Au lot 0 de l'étape 4, le premier appel produit en médiane
  13 444 caractères de raisonnement, contre 6 326 sur les autres tours. Au lot C, **les 5 secours vides du lot 0 sont
  tous des questions de procédure** : 6 secours sur 30 tours de procédure principale, contre 0 sur 31 pour les autres
  tours (section 1.5).
- **Un contrôle déterministe des faits de procédure est possible, mais seulement sur les phrases citées.** Un
  prototype relève les dates, durées et nombres qui ne viennent ni d'un repère, ni d'un outil, ni de l'élève. Sur les
  9 erreurs de connaissance propre de l'étape 3, il relève le fait fautif dans 6 cas. Mais sur toutes les réponses du
  lot C, seules 9 de ses 55 alertes sont de vrais faits de procédure (16 %, section 1.6). D'où la conception : le
  modèle cite la section, et le vérificateur contrôle la citation et les nombres de la phrase citée (section 5).
- **Recommandation** (section 10) :
  - corpus : l'année 2026-2027 et les campagnes d'admission 2027, rien d'une campagne close ;
  - format : un extrait mot pour mot de la page officielle par section, avec une copie de la page pour la
    revérification ;
  - recherche : lexicale (SQLite FTS5, déjà dans Python), avec une règle de bascule écrite d'avance vers une
    recherche mixte ;
  - prompt v2 : procédures seulement depuis `chercher_connaissance`, avec citation ;
  - juge : inchangé.

## 1. Point de départ mesuré

### 1.1 Définition et méthode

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

**Méthode.** Les tours ont été étiquetés à la main, sur le texte de la question et de l'historique. L'étiquetage
**n'est pas aveugle** : j'ai lu les réponses du lot C dans la même session. Le recompte indépendant de Jarvis sert de
contrôle. Un exemple de frontière : « quelles études après le bac ? » n'est pas un tour de procédure, parce que les
repères du prompt suffisent à y répondre. En revanche, « c'est quoi mes options dans la santé hors médecine ? »
(V-SAN-17) en est un : les diplômes paramédicaux ne sont pas dans les repères.

### 1.2 Combien, et sur quels thèmes

| banc | tours | principale | mêlée | thèmes (tours, un tour peut en avoir deux) |
|---|---|---|---|---|
| vertical | 79 | 13 | 20 | CUR 12, SAN 10, ADM 8, REO 5, AID 2, RECO 1 |
| lot 0 | 67 | 30 | 6 | ADM 15, REO 6, DRT 5, CUR 4, CAL 4, AID 4, SAN 2, RECO 2, CES 1 |
| gate F | 32 | 1 | 5 | SAN 3, ADM 2, CUR 2 |

Le vertical porte surtout sur les cursus et la santé, le lot 0 sur l'admission et les démarches. **10 des 36 tours de
procédure du lot 0 portent sur des filières hors des trois domaines de la base** : L17 (Sciences Po), L18
(vétérinaire), L20 (architecture), L26 (cinéma), E12 (école de commerce), E13 (doctorat), E15 (expertise comptable),
E21 (fonction publique), E25 (paysage) et E30 (diplôme belge). Le périmètre recommandé les exclut (section 2).

### 1.3 Ce que le juge en dit (vertical, `judge_v2`, un passage par version)

| version | classe | tours | note | couverture | erreurs de fait | refus |
|---|---|---|---|---|---|---|
| étape 3 | procédure, principale | 13 | 3,77 | 3,69 | 6 | 1 |
| étape 3 | procédure, toutes | 33 | 4,20 | 4,27 | 8 | 1 |
| étape 3 | autres | 46 | 4,31 | 4,28 | 7 | 1 |
| étape 4 | procédure, principale | 13 | 3,83 | 3,62 | 0 | 1 |
| étape 4 | procédure, toutes | 33 | 4,09 | 3,94 | 1 | 1 |
| étape 4 | autres | 45 | 4,16 | 4,07 | 2 | 2 |
| **lot C** | procédure, principale | 13 | **3,48** | **3,31** | 1 | 2 |
| **lot C** | procédure, toutes | 33 | **3,84** | **3,67** | 4 | 2 |
| **lot C** | autres | 46 | 4,00 | 3,87 | 0 | 6 |
| prod | procédure, toutes | 33 | 2,30 | 2,03 | 10 | 10 |

Voici la même lecture, restreinte aux 34 tours de l'échantillon joué par ChatGPT avec recherche, dont 14 sont des
tours de procédure :

| version | procédure : note / couverture / erreurs | autres : note / couverture / erreurs |
|---|---|---|
| ChatGPT avec recherche | 4,80 / 5,00 / 0 | 4,58 / 4,90 / 0 |
| étape 3 | 4,39 / 4,64 / 3 | 4,21 / 4,15 / 2 |
| étape 4 | 4,16 / 4,00 / 0 | 4,18 / 4,11 / 1 |
| lot C | 3,84 / 3,71 / 3 | 3,94 / 3,80 / 0 |

Ce que montrent ces tableaux :
- l'étape 3 affirmait de mémoire : 8 erreurs sur 33 tours de procédure ;
- la règle D1 (étape 4) a ramené ces erreurs à 1, au prix de 0,33 point de couverture ;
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
| vertical | 10/13 | 17/20 | 11/46 |
| lot 0 | 21/30 | 4/6 | 5/31 |
| gate F | 1/1 | 5/5 | 5/26 |

Sur les 75 tours de procédure :
- **58 contiennent un renvoi** ;
- 7 ont fini en secours ;
- 10 ont répondu sans renvoi, depuis les repères ou de mémoire (E03, E17, L07, L22, L29, V-MAT-03, V-MAT-07, V-SAN-13,
  V-SAN-19, V-SAN-20).

Sur les 68 tours qui ont reçu une vraie réponse, 58 renvoient donc vers la source : c'est ce que l'étape 6 veut faire
baisser.

Il y a aussi 21 renvois sur des tours « autres » :
- 9 sont la phrase du repère 7 (réforme santé, « pour les modalités, vérifie sur Parcoursup et l'Onisep »), ajoutée à
  une réponse chiffrée ;
- 12 portent sur une poursuite d'études, un contenu de formation, une alternance en cours de cursus ou des critères
  de sélection.

Ces 12 montrent la limite d'un étiquetage fait sur la question seule : la réponse va chercher des procédures que la
question ne demandait pas explicitement. Le corpus les servira aussi.

### 1.5 Constat nouveau : sans outil à appeler, le modèle raisonne plus longtemps

Médiane des caractères de raisonnement au premier appel du modèle, et latence médiane du tour :

| version | banc | principale | mêlée | autres |
|---|---|---|---|---|
| étape 4 | vertical | 5 570 car., 27,8 s | 4 167 car., 24,6 s | 2 737 car., 15,8 s |
| étape 4 | lot 0 | 13 444 car., 35,2 s | 6 402 car., 38,1 s | 6 326 car., 22,4 s |
| lot C | vertical | 7 583 car., 30,1 s | 3 113 car., 18,0 s | 2 561 car., 17,2 s |
| lot C | lot 0 | 9 306 car., 34,8 s | 7 788 car., 22,3 s | 4 129 car., 20,2 s |

Au lot C, sur les tours de procédure principale du lot 0 :
- 19 des 30 tours n'appellent aucun outil de données ;
- **6 finissent en secours, dont 5 vides**. Ce sont les 5 secours vides du lot 0 (E05, E08, E12, E29, L30), plus L03 ;
- sur les 31 autres tours du lot 0, il n'y a aucun secours.

Le RAPPORT du lot C (section 4.2) attribue ces secours à une traîne de lenteur de l'API ce soir-là. C'est exact, et ce
contrat ne le contredit pas. Il ajoute que la traîne a frappé les tours qui étaient déjà les plus longs : ceux où le
modèle n'a rien à chercher. Avec un outil de procédures, le modèle aurait quelque chose à lire au lieu de délibérer.
**Que cela raccourcisse le raisonnement est supposé, pas mesuré** : on le lira au banc (section 8, publié à côté).
Ce n'est pas le chantier vitesse, que Matteo a reporté (10862).

### 1.6 Faits de procédure contrôlables : ce qu'un contrôle déterministe peut voir

**Le prototype.** Il est dans le script de mesure, pas dans `src/v2`. Il relève trois sortes de faits :
- les durées (« 3 ans », « deux semestres ») ;
- les dates (« 15 janvier », « avril 2026 », « depuis la session 2025 », « rentrée 2027 ») ;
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

**Précision sur les réponses du lot C (178 tours).** Il y a 55 alertes, lues une à une. **9 sont de vrais faits de
procédure hors repères** :
- V-SAN-10 t0 et t1 : l'état du Journal officiel en septembre 2026 ;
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

**Précision : 9/55 = 16 %.** Un tel contrôle ne peut pas déclencher de réécriture sur toute la réponse. Il le peut sur
une phrase qui cite une section : la question n'est alors plus « ce nombre est-il un fait de procédure ? », mais « ce
nombre est-il dans la section que la phrase cite ? » (section 5.3).

## 2. Périmètre du corpus : la commande à Jarvis

**D'où vient le périmètre.** Il est dérivé de trois choses : les catégories « renvoyées » de la règle D1, les thèmes
de la section 3 du parent, et les trois domaines de la base (informatique, santé, maths). S'y ajoutent les procédures
communes à toutes les filières. **Il n'est pas dérivé des réponses des bancs.**

**Ce qu'on a vérifié après coup.** Les 65 tours de procédure qui tombent dans ce périmètre sont 33 sur 33 au vertical,
6 sur 6 au gate F et 26 sur 36 au lot 0.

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
  commerce, de cinéma, fonction publique, expertise comptable) ;
- le doctorat ;
- les études à l'étranger ;
- toute procédure propre à un établissement (règlement d'une université, d'un IFSI). L'outil le dit, et la réponse
  renvoie vers l'établissement.

Choix E6-2 pour l'étendue.

**Taille attendue** : de 100 à 200 sections, soit 10 à 20 par thème. C'est une estimation, supposée.

**Points que Jarvis vérifie au relevé** :
- **la licence de réutilisation de chaque source** (colonne `licence` du format). Les pages de service-public.fr sont
  sous Licence Ouverte (supposé, à confirmer) ; celles de l'Onisep, du Crous et des universités, à vérifier ;
- **les pages qui ne sont pas encore à jour de la campagne 2027**. Le calendrier Parcoursup 2027 n'est probablement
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
| `licence` | licence de réutilisation, ou « à vérifier » |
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
la section 1.6, corrigé de ses faux positifs de découpage) doit être dans le texte d'une section citée par cette
phrase. Sinon, il doit être un repère, un résultat d'outil ou une parole de l'élève. Autrement, c'est une réécriture.
- La précision de C2 se lit au palier 1 (gate G6, premier passage), chaque déclenchement lu.
- Si elle est inférieure à 90 %, C2 est seulement publié et ne réécrit pas, comme le lexique d'absence de l'étape 4
  (D5).
- Levier `nombres_cites_laisse_passer`.

**C3. Signal publié, sans réécriture.** Les faits de procédure contrôlables d'une phrase **non citée** et non adossés
sont comptés et listés au rapport. Précision du prototype : 16 % (section 1.6), trop bas pour agir.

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
| P1 couverture sur les tours de procédure | couverture moyenne (juge) sur les 33 tours de procédure du vertical | **≥ 4,00** | 3,67 (étape 3 : 4,27 ; ChatGPT, échantillon : 5,00) |
| P2 exactitude sur les tours de procédure | erreurs de fait (juge) sur ces 33 tours | **≤ 4** | 4 (étape 4 : 1) |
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

Le bruit du juge n'est pas mesuré (un passage). Un écart de 1 ou 2 erreurs, ou de 0,1 à 0,2 point de note sur 33 tours,
ne se distingue pas du bruit. P1 est placé 0,33 point au-dessus du départ pour cette raison.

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
- si E6-7 = a : 72 verdicts de plus, les 36 tours de procédure du lot 0 pour le lot C et pour l'étape 6, sur les
  réponses stockées du lot C sans les régénérer ;
- pas de juge sur le gate G6 : ses critères sont déterministes.

## 10. Choix soumis à Matteo

| # | question | options | reco |
|---|---|---|---|
| E6-1 | Quelle campagne le corpus décrit | a) l'année 2026-2027 et les campagnes d'admission 2027 (rentrée 2027) ; rien d'une campagne close ; ce qui n'est pas encore publié est dit « non publié à la date du relevé » ; b) comme a, plus le calendrier Parcoursup 2026 marqué « campagne précédente, à titre indicatif » en attendant 2027 ; c) seulement la rentrée 2027 (sans l'année en cours : bourses, réorientation et césure des étudiants actuels exclues) | **a** : les terminales de 2026-2027 entrent à la rentrée 2027, et les étudiants actuels vivent l'année 2026-2027. La consigne « rien de 2026 » (10773) portait sur les chiffres de la base. Un calendrier 2026 montré serait faux pour la personne qui le lit |
| E6-2 | Étendue | a) T1 à T9 : procédures communes et domaines de la base ; le reste renvoyé ; b) a, plus les filières hors domaine (Sciences Po, véto, archi, commerce...) ; c) seulement la section 3 du parent (calendrier, bourses, césure, réforme santé) | **a** : il couvre 65 des 75 tours de procédure des bancs, et b double le relevé pour des domaines où la base n'a aucun chiffre |
| E6-3 | Recherche | a) lexicale FTS5, avec la règle de bascule vers la mixte (section 4.2) ; b) sémantique ; c) mixte d'emblée | **a** |
| E6-4 | Affichage des sources | a) nom de l'organisme en ligne, plus une liste « Sources » en fin de réponse (titre, lien, date de relevé) ; b) notes numérotées [1] ; c) liste en fin seulement | **a** : l'élève voit d'où vient chaque fait sans lire de numéros |
| E6-5 | Prompt v2 (diff joint) | valider tel quel, ou corriger | à relire |
| E6-6 | Juge | a) `judge_v2` inchangé ; erreurs de procédure relues par Jarvis contre la source, publiées à côté, décision sur le brut ; b) juge nourri des sections citées (instrument changé : rejuger la référence et le lot C) | **a** : il reste comparable au lot C, à l'étape 4 et à ChatGPT |
| E6-7 | Juger aussi les 36 tours de procédure du lot 0 (lot C et étape 6 : 72 verdicts) | a) oui ; b) non (choix C6 de l'étape 3 maintenu) | **a** : 30 des 44 tours de procédure principale sont au lot 0, qui n'est jamais jugé. Sans lui, le risque principal de l'étape (une procédure affirmée fausse) n'est mesuré que sur 13 tours |
| E6-8 | Sonde de l'API avant les bancs | a) lire aussi son p90, et reporter les bancs si le p90 dépasse 15 s par millier de jetons de sortie (étape 4 : 11,2 à 11,9) ; b) inchangée (médiane seulement) | **a** : c'est un correctif d'instrument (dette du lot C : la sonde ne voit pas la traîne), pas un levier de vitesse |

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
  phrases non citées l'est (16 %).
- **Le rappel de la recherche lexicale n'est pas mesuré** : le corpus n'existe pas encore. La règle de bascule le
  mesure au palier 0.
- **La taille du corpus (100 à 200 sections) et le coût par tour (0,07 USD) sont des estimations.**
- **Le juge note les procédures sur ses propres connaissances** : sa justesse sur les réformes de 2026-2027 n'est pas
  mesurée. La relecture par Jarvis est publiée, pas utilisée pour décider.
- **Rien ne garantit qu'un fait de procédure sans nombre soit juste.** C'est une consigne du prompt, sans contrôle
  déterministe.
