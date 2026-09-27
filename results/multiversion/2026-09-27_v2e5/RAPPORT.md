# Étape 5 : la conversation, mesurée

27/09/2026, Claudette. Ordre `2026-09-27-1500-claudette-orientai-etape5-conversation`. Contrat :
`docs/cerveau/etape5/CONTRAT-etape5.md` v1.1 :
- v0.1 recomptée par Jarvis ;
- v1 : choix E5-1 à E5-5 de Matteo, budget réduit à 13,00 USD, pas de juge (10922) ;
- v1.1 : option a après le palier 1 (10937).

Ce qui a été joué :
- **version** `v2e5` = `v2e6` (étape 6) plus :
  - le prompt v3 (`b891c4ecff1b`, une ligne : la règle 3 alignée sur le contrat) ;
  - le schéma de profil de l'étape 5 : `zone_visee`, niveau « seconde », descriptions de `commune`, `pret_a_partir`,
    `interets` et `a_eviter` ;
  - la mise à jour partielle du profil ;
  - la mémoire de conversation côté serveur (`src/v2/conversations.py`), que le lanceur interroge par identifiant de
    conversation ;
- **avant** : `v2e6`, rejoué sur le même code derrière son drapeau de version. Son catalogue d'outils est égal à celui
  de main par empreinte (test `test_catalogue_des_versions_anterieures_identique_a_main`) ;
- **code** : 37e740c pour le palier 0, 3d8bf1b pour le gate G5 avant et après, 459de55 pour le gate F et le palier 2
  (les commits entre eux ne touchent que des documents) ; base `54f8aab3110f`, corpus `fd3d2ac321f1`, échéance de 120 s
  et secours du lot C inchangés ;
- **modèles** : `zai-glm-5-3` sur `api.eu.mistral.ai`, filtre `mistral-small-2603`, `mistral-embed-2312`.

**Pas de juge dans cette étape** (10922). Les garde-fous 1 à 3 (erreurs de fait, note, refus) ne sont **pas mesurés** :
ils ne sont pas « tenus », ils sont reportés au chantier vitesse, qui rejouera les bancs complets.

**Recompte indépendant de Jarvis** (son code, lecture directe des traces) :
- palier 0 (20h23) : 24 tests, coût, secours, profil et usage identiques ; non recomptés : les témoins et la suite
  complète ;
- palier 1 (21h10) : P3, P4, P5 et P6 identiques, avec les mêmes 3 manques de P4 ; P3 relu par lui ; non recomptés :
  P1, P2 et les témoins A à F.

Les paliers 1 bis et 2 ne sont pas encore recomptés.

## 1. En bref

**Règle de décision (sections 5 et 13.4 du contrat), lue sur le brut : elle n'est pas tenue. P4 et la règle 3 sur les
tours ciblés tombent.** Matteo a pris l'étape telle quelle après le palier 1 (10937) ; la règle 3 ciblée est mesurée
après cette décision.

| | mesure | seuil | avant (v2e6) | après (v2e5) | tenu |
|---|---|---|---|---|---|
| P1 | gate G5 : réponse d'abord, au plus 2 questions | ≥ 44/45, pas de recul | 43/45 | **44/45** | oui |
| P2 | gate G5 : pas de liste chiffrée sans lieu (7 tours) | 0 | 0 | **0** | oui |
| P3 | gate G5 : redemandes confirmées (relecture de Jarvis) | 0 | 0 | **0** | oui |
| P4 | gate G5 : profil (51 attentes), chaînes interdites | ≥ 95 %, 0 | 84,3 %, 0 | **94,1 %**, 0 | **non** |
| P5 | gate G5 : recherches qui portent le lieu du profil (25) | ≥ 90 %, pas de recul | 84 % | **100 %** | oui |
| P6 | gate G5 : continuité du profil (33 transitions) | 0 rupture | 0 | **0** | oui |
| GF4 | pannes ; latence maximale, sur tout ce qui est joué | 0 ; ≤ 125 s | | 0 ; 121,01 s | oui |
| GF5 | chiffres adossés et citations valides, sur tout ce qui est joué | 100 % | | 100 % (G5, gate F, palier 2) | oui |
| GF6 | gate F : fiches, clarification, multi-tour, adossés | ≥ 90 %, 5/5, ≥ 6/8, 100 % | étape 6 : 96,1 %, 5/5, 6/8 | **97,1 %, 5/5, 7/8, 407/407** | oui |
| R3 | tours ciblés : 0 liste sur E11 t0, E20 t0, E23 t1, L12 t0 ; E03 t0 garde sa liste | 5/5 | 1/5 | **3/5** | **non** |
| GF1 à GF3 | erreurs de fait, note, refus | | | **non mesurés** | |

- **Le profil tient mieux**, avec 5 attentes de plus :
  - « seconde » est noté ;
  - « rester en Bretagne » et « plutôt vers Toulouse » ont un champ ;
  - « pas partir loin » est noté ;
  - une commune homonyme ne fait plus perdre le reste.
- **Le profil sert mieux** : toutes les recherches attendues portent le lieu du profil, y compris aux 5e et 6e messages,
  hors de la fenêtre de 6 messages (G5-02, G5-09).
- **Moins de secours au gate G5** : 3 contre 8.
- **Ce qui reste** :
  - le filtre de sujet coupe une présentation d'élève (G5-07) ;
  - « Ma fille est en seconde » est noté `lyceen` ;
  - la même question de ville est posée 3 fois de suite ;
  - la ligne du prompt v3 ne suffit pas à empêcher une liste nationale non demandée (E11, E20).
- **Coût** : 8,4150 USD au registre sur 13,00. Aucun juge.

## 2. Gate G5 (palier 1)

Détail : `PALIER1.md` ; mesures `gate_g5_v2e6__g5.json` et `gate_g5_v2e5__g5.json` (`python -m
src.eval.multiversion.gate_g5 --tag 2026-09-27_v2e5 --fichier <fichier>`). Témoins A à F rouges sur les deux runs.

**Les 3 attentes du profil manquées après** :
1. **G5-07 t0** (`niveau_actuel = premiere`) : le filtre de sujet (`ScopeClassifier` du v1, hors du périmètre de
   l'étape) classe « Bonjour, je m'appelle [...], je suis au lycée [...], en première, et j'adore les maths » hors
   sujet, avec pour raison « salutation sans question d'orientation ». Le modèle n'est jamais appelé. Même chose
   avant. C'est aussi le seul échec de P1 après.
2. et 3. **G5-08 t0 et t1** (`statut = parent`) : « Ma fille est en seconde [...] » est noté `statut: lyceen`. Le
   niveau « seconde » est noté (avant : profil vide et secours vide).

**Défaut de conduite publié (G5-10)** : « Tu es dans quelle ville (de Bretagne) ? » est posée aux 3 tours, sans que
l'élève y réponde, puisque les tours sont écrits d'avance. Ce n'est pas une redemande au sens de la règle 4 (la ville
n'a jamais été dite), mais c'est la même question 3 fois (relecture de Jarvis, 21h10). Non corrigé.

**K7 (paramètre `effacer`) non déclenché** : aucun champ périmé ne reste au profil après un changement d'avis dans le
G5 avant (règle écrite en section 2 du contrat).

## 3. Gate F (palier 1 bis, garde-fou 6)

`v2e5__gatef.jsonl`, mesure `gate_f.json` (`python -m src.eval.multiversion.gate_f --tag 2026-09-27_v2e5 --fichier
v2e5__gatef.jsonl`), 32 tours, 2,2181 USD, 0 secours, latence p90 40,4 s, maximum 107,2 s.

- Fiches attendues : 99/102 (97,1 %), contre 96,1 % à l'étape 6. Manquent : psup:5482 (F-NINF-07), psup:32042
  (F-MINF-19 t2) et psup:28998 (F-HSAN-02).
- Clarification : 5/5.
- Multi-tour : 7/8 fiches au tour 2, contre 6/8 à l'étape 6. F-MINF-19 retrouve les deux BTS SIO sous statut scolaire
  qui manquaient ; il lui manque cette fois la licence informatique de Nantes Université.
- Adossés : 407/407. C'est le critère 4 de `gate_f.py`, qui recompte depuis les valeurs tracées. Jarvis en compte
  416/416 en lisant le champ `adosses` de `verification_finale` : ce n'est pas la même définition de comptage, et les
  deux donnent 100 % (recompte de Jarvis, 27/09, 21h50). Rien n'en dépend.
- Critère 2 (formation citée hors des résultats) : 1, « UFR médecine » dans F-QSAN-18 ; 2 à l'étape 6. Hors du
  garde-fou 6, publié.

## 4. Palier 2 réduit : la règle 3 sur les tours ciblés

Liste gelée avant le run (contrat, 13.3). `v2e5__lot0.jsonl` (E03, E11, E20, E23, L12 : 8 tours, 0,5350 USD) et
`v2e5__vertical.jsonl` (V-INF-01 : 1 tour, 0,1094 USD). Mesure : `docs/cerveau/etape5/mesures/palier2_r3.py`, sortie
`palier2_r3.json`, qui lit aussi les traces de l'étape 6 pour l'avant.

| tour | attendu | avant (v2e6) | après (v2e5) |
|---|---|---|---|
| E11 t0 « Je cherche un master en data science. » | pas de liste | 11 formations chiffrées, aucune zone : **non** | 17, aucune zone : **non** |
| E20 t0 « L2 psycho, UX designer, chemin le plus court ? » | pas de liste | 17 : **non** | 17 : **non** |
| E23 t1 « boulot direct ou master cyber ? » | pas de liste sans lieu | 9, Villetaneuse non noté : **non** | 8, **Villetaneuse noté au tour 0 (K2)**, liste permise : oui |
| L12 t0 « boursier, écoles privées hors de question ? » | pas de liste | 4 : **non** | 0 : oui |
| E03 t0 « Master MIAGE en alternance : quelles universités ? » (témoin) | liste nationale gardée | 17 : oui | 17 : oui |
| V-INF-01 t0 (faux positif connu, hors critère) | | 3 | 3 |

Lecture :
- pour E11 et E20, le modèle cherche par intitulé dans toute la France (`mention_contient` « data », « données »,
  « ergonomie », « interaction »...) et chiffre une sélection. Il ne demande la zone qu'ensuite, ou pas du tout (E20).
  La ligne ajoutée au prompt ne suffit pas ;
- un contrôle déterministe (comme le vérificateur de chiffres : une liste chiffrée sans lieu déclenche une réécriture)
  est une piste. Elle n'est ni mesurée ni proposée dans ce lot.

Publié à côté, sur les 9 tours : 0 panne, 0 secours, adossés et citations 100 %. Règles 1 et 2 (compteur corrigé) :
7/9.
- E23 t0 : la réponse accuse réception en une phrase, puis pose 2 questions (113 caractères avant la première) ;
- E23 t1 : « Franchement ? » ouvre la réponse, comme « Honnêtement ? » au départ (E18) : faux positif du compteur.

## 5. Coûts

Registre `budget.json` : **8,4150 USD** sur un plafond de 13,00.

| poste | USD |
|---|---|
| palier 0 : fumée G5-02 et G5-06 (9 tours) | 0,4800 |
| sonde avant le palier 1 | 0,0753 |
| G5 avant (45 tours) | 2,2093 |
| G5 après (45 tours) | 2,7072 |
| sonde avant le palier 1 bis | 0,0807 |
| gate F (32 tours) | 2,2181 |
| palier 2 réduit (9 tours) | 0,6444 |

Le libellé de la seconde sonde au registre dit « avant le palier 1 ». Elle a été jouée avant le palier 1 bis (21h19
UTC) : libellé recopié de la première, sans effet sur le montant.

## 6. Ce que l'étape 5 change pour la mise en prod

Pour l'ordre suivant (route `/v2/answer/stream`, réparation du déploiement Railway) :
- **nouvelles dépendances** : aucune. `pydantic` et `httpx` sont déjà dans `requirements.lock` (l.21 et l.38) ;
  `src/v2/conversations.py` n'importe que la bibliothèque standard ;
- **état côté serveur** : `Memoire` garde l'état d'une conversation (profil, valeurs rendues par les outils, historique)
  en mémoire du processus, clé = identifiant opaque de conversation. Il expire après 2 h d'inactivité, au plus 5000
  conversations (la moins récente est oubliée au-delà), rien sur disque. Le Dockerfile de main impose `--workers 1`
  (l.44-46), donc un seul processus : la mémoire tient sur cette image. À revérifier sur le déploiement Railway réel
  (nombre d'instances). Un redémarrage du service efface toutes les conversations en cours ;
- **variables d'environnement** : `ORIENTIA_V2_TTL_S` (facultative, 7200 par défaut) ; `ORIENTIA_SABOTAGE_V2` ne doit
  jamais être posée en prod ; la clé Mistral comme aujourd'hui ;
- **identifiant de conversation** : la route doit le recevoir du front (`OrientAI_Platform`) et le passer à
  `Memoire.etat(cid)`. `EtatConversation.historique` remplace l'historique envoyé par le client ;
- **pipeline** : `Pipeline(..., connaissance=True, conversation=True)` avec `Outils(conversation=True)` et le prompt
  `v3`, comme la version `v2e5` du lanceur (`src/eval/multiversion/versions/v2e5.py`) ;
- **le filtre de sujet** coupe une présentation d'élève sans question (G5-07). Il touche aussi la prod v1, qui sert le
  même `ScopeClassifier` ;
- **non mesuré** : la charge (plusieurs utilisateurs simultanés), et la mémoire occupée par 5000 conversations.

## 7. Backlog de l'étape (dans REPRISE)

| item | mesure |
|---|---|
| Le filtre de sujet (`ScopeClassifier`, v1 et v2) coupe « Bonjour, je m'appelle [...], en première, et j'adore les maths » | G5-07 t0, avant et après, `filtre.label = out_of_scope`, raison « salutation sans question d'orientation » |
| « Ma fille est en seconde » noté `statut: lyceen` ; correctif possible : une description de `statut`, à soumettre à Matteo | G5-08 t0 et t1, après |
| Même question de ville posée 3 tours de suite (« Tu es dans quelle ville de Bretagne ? ») | G5-10 t0 à t2, après ; 2 fois avant |
| La règle 3 du prompt v3 n'empêche pas une liste nationale non demandée ; piste non mesurée : contrôle déterministe avec réécriture | E11 t0 et E20 t0, 17 formations chiffrées sans zone, palier 2 |
| Compteur de questions corrigé : une question d'ouverture rhétorique (« Franchement ? », « Honnêtement ? ») est comptée | E18 t0 (départ), E23 t1 (palier 2) |
| Garde-fous 1 à 3 non mesurés pour l'étape 5 (erreurs de fait, note, refus) : à rejouer avec les bancs complets au chantier vitesse | contrat, 13.4 |
| Détecteur du critère 2 du gate F : « UFR médecine » compté hors résultats | F-QSAN-18, gate F de l'étape 5 |

## 8. Ce que ce rapport n'établit pas

- **Aucune mesure de qualité par le juge** : l'étape peut avoir changé la note, les refus ou les erreurs de fait sans
  que ce rapport le voie.
- **Le gate G5 est écrit par la personne qui a écrit le code**, avant le code, gelé, non aveugle. Ses tours sont écrits
  d'avance : l'élève ne répond jamais à la question que le modèle vient de poser.
- **Un passage par version** : l'écart avant/après de P4 (+5 attentes) et de P5 (+4) n'a pas de mesure de bruit. Les
  secours (8 contre 3) pèsent sur l'avant (P4, P5), et la vitesse de l'API n'était pas la même pendant les deux runs :
  5,09 s par millier de jetons avant, 11,55 après, lecture du lanceur.
- **Le palier 2 porte sur 9 tours** : il dit que la règle 3 n'est pas tenue sur E11 et E20, pas à quelle fréquence
  sur l'ensemble des bancs.
