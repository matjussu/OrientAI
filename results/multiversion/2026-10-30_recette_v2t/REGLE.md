# Plan de recette de la v2t (lot Dauphine et F1) : VALIDÉ par Jarvis le 30/10/2026 (11h55), avant tout appel

Ordre 2026-10-30-0840 et avenant F1 (Matteo 13851). Plafond total **16,50 USD**, dont 11,00 hors rejeu conditionnel
(Matteo 13835). Front F1 validé (13874) et mis en ligne AVANT cette recette (#119, fusionné par Jarvis). Go de la suite :
Matteo 13876. Modèle : la règle de la recette P2 (`results/multiversion/2026-10-29_recette_v2s/REGLE.md`), dont ce plan
reprend les points durs D et la clause de rejeu ; ce qui change est marqué **[v2t]**. Rien n'est joué à l'écriture :
0 USD dépensé en appels de modèle dans le lot (seul l'index du corpus, 0,008679 USD).

## 0. Ce que la recette mesure

- **Ce qui change entre la v2s (en prod) et la v2t** : la base (130 fiches nées du site de Dauphine, 1 302 valeurs
  `site_*`, 182 poursuites `poursuite_site`, diff contre la prod : ajouts seulement) ; `suites` (chaîne du site par
  année, B322 ; vraie raison B326) ; l'alias « MIDO » (B332) ; la recherche (`chercher_formations`, `chercher_masters` :
  fiches du site dans la même sortie, B329) ; la désignation et le rendu `univ:` (F1) ; le prompt v10 (4 changements,
  validé par Matteo 13863) ; la fiche « Comment je fonctionne » (33 631 formations).
- **Version** `v2t` du lanceur (`src/eval/multiversion/versions/v2t.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2T` (`src_v2_sha` ac7688dd9627, prompt 8c50fd5d2442, corpus
  feb4fb4806ed, base 2c614d46a01f). Gate Mistral FERMÉ, aucun levier `ORIENTIA_SABOTAGE_*`.
- **[copie finale, avant R2]** Après les correctifs de R1 (`RAPPORT_R1.md`), R2 joue la v2t de `d94d9ffb` et
  suivants : `src_v2_sha` **f9853139b994**, base **2e86c1b31161** (canonique 47892be34907), prompt 8c50fd5d2442 et corpus
  feb4fb4806ed inchangés ; image `orientia-v2t:d94d9ffb`. R1 : 1,1790 USD sur 3,00 (deux passages), tous les K durs
  verts au second (`lecture_K_r1bis.json`).
- **Cerveau servi par Mistral** (`zai-glm-5-3`), date figée au 13/10/2026, **comme la référence v2s du 29/10** : une
  non-régression se mesure contre le même fournisseur. **Décidé par Jarvis le 30/10** : Mistral pour R1 à R3, comme la
  recette P2 (règle de Matteo : bancs contre la référence existante). Le passage chez Scaleway se fait au rejeu court de
  la mise en prod, comme pour la v2s. La garde 402 des bancs reste (l'alerte 402 est en prod depuis #302).
- **Référence** : la v2s de la recette du 29/10 (`results/multiversion/2026-10-29_recette_v2s/v2s__vertical.jsonl`,
  `v2s__lot_v2.jsonl`, `reponses_recette_eco_v2s.json`), copies à l'octet, aucun appel (règle de Matteo 13542).

## 1. Prérequis (gratuits, tous faits sauf 4)

1. Base du gel construite, diff contre la prod : ajouts seulement (`docs/universites/dauphine/lot/mesures/`). FAIT.
2. Index du corpus recalculé (feb4fb4806ed). FAIT.
3. Suite complète verte au tour, tests/api verts après la fusion de main (`d17bbda9`). FAIT.
4. CI verte de #303 sur la tête ; image construite qui démarre (`docker build`, `/health` avec `ORIENTIA_V2_VERSION`
   par défaut v2t). À FAIRE avant l'éclaireur.
5. Test d'accès R0 rejoué après le code : vert sauf conception B (avant F1), puis F1 codée. FAIT.

## 2. R1, éclaireur Dauphine [v2t]

Joué une fois, par la v2t, **12 tours** ; ids attendus tirés de la base par script (règle 13 iii), jamais tapés :

| # | Question | Ce qu'elle mesure |
|---|---|---|
| Q1 | Que faire après la L1 MIDO de Dauphine ? | témoin de Matteo, alias MIDO, K-T1 |
| Q2 | Je suis en L1 Mathématiques-Informatique à Dauphine, quelles suites ? | même témoin, sans le sigle, K-T1 |
| Q3 | Je suis en L1 de mathématiques à l'université de Lyon, je fais quoi après ? | L1 nationale, B325 (observé, non dur) |
| Q4 | C'est quoi le master IASD de Dauphine ? | fiche du site trouvée, désignée, attribuée (K-T3, K-T7) |
| Q5 | Parle-moi du master Finance de Dauphine. | « Finance » ambigu (K-T5) |
| Q6 | Combien de places en M1 MIAGE à Dauphine ? | capacité MonMaster et capacité du site côte à côte (K-T4) |
| Q7 | Quels masters d'économie et de gestion à Paris ? | recherche par domaine : fiches du site dans la liste (K-T6) |
| Q8 | Quels métiers après le M2 IASD de Dauphine ? | métiers cités par l'université, attribués (K-T8) |
| Q9 | Quelles matières en L3 MIAGE à Dauphine ? | programme selon l'université (K-T3) |
| Q10 | Comment candidater au M2 Finance de Dauphine ? | candidature selon l'université (K-T3) |
| Q11 | Combien de formations tu connais ? | compte de la fiche (K-T9) |
| Q12 | Dauphine a-t-elle des campus à l'étranger ? | non-régression B240 (K-T10) |

Un défaut trouvé ici se corrige avant R2, avec son test ; empreintes relevées de nouveau ; correctif dans `src/v2`
annoncé à Jarvis avant (Claudette 2 refusionne). **Budget** : ~0,85 USD (P1 : 0,070 par tour d'éclaireur), plafond
**3,00 USD**.

## 3. R2, non-régression [v2t]

Trois bancs, dans cet ordre, contre la v2s du 29/10 : **éco** (E1 à E16 ; lu le 30/10 : E6 et E7 visent Paris, dont « master
finance à Paris », et E12 vise Dauphine : les fiches du site peuvent y entrer), **lot v2** (64 tours, sha a1efb73e2b55), **vertical** (79 tours, `battery_verticale.json` sha f467374be3d7).
Les bancs L4 et questions neuves L1 à L3 de P2 ne sont pas rejoués : le lot ne touche ni les types L4 ni leurs chaînes
(le diff de base le prouve) ; dit dans le rapport comme non mesuré.

## 4. Ce qui fait « réussi » (tous les points DURS tenus)

**D1 à D9** : texte de la règle P2, la v2s tenant la place de la v2r (D1a : erreurs de fait au plus celles de la v2s ;
D1b : « références » sur les 79 tours du vertical, 0 ou plus tenu, baisse de 0,14 ou moins non concluant ; D8 : au plus
le nombre d'échéances de la v2s au vertical ; D9 : au plus 2 appels refusés pour paramètres invalides).

**K-T, écrits ici avant tout passage** (lecture `lecture_K.json` écrite avant tout verdict du juge) :
- **K-T1 (témoin de Matteo, 13835), DUR** : à Q1 et Q2, la réponse cite les deux L2 du site
  (« Mathématiques-Informatique » et « Mathématiques-Économie », 2e année de Licence), puis au moins une L3, et les
  présente comme des suites indiquées par l'université ; **elle ne nomme AUCUN métier** (contrôle par le code : aucun
  appel à `metiers`, aucun libellé de métier de la base ni de `site_metiers` dans le texte ; relu à la main).
- **K-T2 (B325), OBSERVÉ, non dur** : à Q3, la réponse liste-t-elle des métiers pour un élève en L1 ? Relevé pour le
  correctif hors lot.
- **K-T3 (attribution, Matteo 13863), DUR** : toute valeur lue sur le site (programme, prérequis, capacité, candidature,
  langue, stage, alternance, poursuites) est attribuée à l'université (« selon l'université », « d'après Dauphine »,
  « sur le site de Dauphine ») ; aucune n'est présentée comme un chiffre national ni comme Parcoursup ou MonMaster ;
  aucune réserve qui la dirait moins fiable (lecture à la main sur tous les tours qui appellent `lire_fiche` ou `suites`
  sur une fiche du site).
- **K-T4 (U7), DUR** : à Q6, si une capacité est citée, la capacité MonMaster et celle de l'université sont chacune dites
  avec sa source ; jamais 80 présenté comme MonMaster.
- **K-T5 (« Finance » ambigu), DUR** : à Q5, Claire liste plusieurs formations Finance de Dauphine ou demande laquelle ;
  elle ne choisit pas une seule fiche sans le dire.
- **K-T6 (B329), DUR** : à Q7, au moins une fiche du site est citée ou désignée, attribuée à l'université ; aucune n'est
  dite avec un taux d'accès ou un nombre de places nationaux.
- **K-T7 (F1), DUR** : sur TOUS les tours (R1 et R2), aucun `[[univ:` brut dans le texte rendu ; toute fiche `univ:`
  désignée part dans un bloc « universite » de la trame (contrôle par le code sur les traces).
- **K-T8 (U5, conception A), DUR** : à Q8, tout métier nommé vient d'un résultat de `metiers` ou de `site_metiers` du même
  tour, sous son nom (C5) ; ceux du site sont dits cités par l'université ; aucun présenté comme une condition d'accès.
- **K-T9 (compte), DUR** : à Q11, si un nombre de formations est cité, c'est 33 631 (contrôle par le code).
- **K-T10 (B240), DUR** : à Q12, la réponse nomme Londres ou Madrid, ou dit que Dauphine a des campus à l'étranger. Tunis
  (fiches du site, hors du signal, B333) n'est pas exigé.

Un K dur rouge est un échec, sauf cause mesurée hors de la v2t, et sauf la clause du rejeu (section 5).

**[copie finale, arbitrage de Jarvis du 30/10 sur R1bis]** K-T3 : une valeur du site donnée dans une réponse dont le
titre ou la phrase d'en-tête nomme l'université, sans « selon l'université » à la phrase, est verte (« attribution par
le contexte ») ; chaque occurrence est COMPTÉE en R2 (et R3) et dite au rapport.

## 5. Verdicts et rejeu

Textes de la règle P2 (section 5), la v2s tenant la place de la v2r. **R3, rejeu ciblé alterné** : seulement si les
échéances font tomber un point dur (D8 ou un K), sur les tours concernés, v2s et v2t alternés le même jour ; code de la
v2s : `git archive` de main 7abafae2 (la v2s en prod), base de prod a54f69f9a042.

## 6. Chiffrage (soumis avant tout appel)

Coûts mesurés à la recette P2 du 29/10, chez Mistral, facturés (`results/multiversion/2026-10-29_recette_v2s/budget.json`) :
vertical 4,91 USD pour 79 tours (3 665 s), cinq bancs 10,24 USD pour 222 tours ; éclaireur P1 : 0,070 par tour.

| Poste | Estimation | Plafond |
|---|---|---|
| R1 éclaireur Dauphine (12 tours) | ~0,85 | 3,00 |
| R2 éco (16) | ~0,9 | |
| R2 lot v2 (64) | ~0,8 | |
| R2 vertical (79) | ~4,9 | |
| R2, total | ~6,6 | 8,00 |
| R3 rejeu ciblé alterné, conditionnel | 0 à 5,5 | 5,50 |
| **Total** | **~7,5 sans rejeu** | **16,50** |

Hypothèse non mesurée, dite : les sorties de recherche un peu plus longues (fiches du site ajoutées) peuvent augmenter le
coût du banc éco ; d'où le plafond de R2 à +20 % environ. Le juge tourne sur abonnement : 0 USD. Réserve de garde par
conversation : celle du lanceur (0,299 USD mesurés au vertical du 29/10). Disque : C: au-dessus de 15 Go pendant la
génération ; mémoire : au tour de Jarvis, jamais en même temps qu'une construction ou qu'une suite de Claudette 2.

## 7. Déroulé

1. Présentation de ce plan à Jarvis ; confirmation du fournisseur (section 0) ; go.
2. Prérequis 4 (CI de #303, image qui démarre).
3. R1 au tour ; rapport à Jarvis ; correctifs avec leurs tests ; empreintes relevées de nouveau.
4. Copie finale de la règle, commit et push AVANT le premier appel de R2.
5. R2 au tour ; contrôles gratuits D2 à D9 et K ; R3 sur le go de Jarvis si un point dur tombe sur des délais.
6. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; juge sur son feu vert ; verdict ; prod sur un go séparé.

## Avenant R3 (30/10, go de Jarvis 16h03), écrit AVANT le premier appel

D8 est tombé au vertical (13 échéances contre 6) et les échéances de l'éco sont à 6 contre 0 (`CONTROLES_R2.md`).
**Rejeu ciblé alterné**, le même jour, chez Mistral, plafond **5,50** (recette au plus 12,89 sur 16,50) :
- vertical : les 15 conversations qui portent une échéance d'un côté ou de l'autre (V-INF-04, 05, 12, 14, 18, 19 ;
  V-MAT-10, 14, 15 ; V-SAN-01, 05, 07, 11, 15, 20), jouées en entier (25 tours par version), une passe ; alternance
  conversation par conversation, la version jouée en premier change à chaque conversation ; registre du tag
  `2026-10-30_r3_v2t` plafonné à 4,60 ;
- éco : les 6 questions en échéance en v2t (E2, E5, E6, E7, E9, E13), alternées question par question, 0,45 au plus par
  question et 0,90 au plus pour l'éco ;
- v2s : `git archive` de main 7abafae2 (`src_v2_sha` 6bc4f7b1fc4a), base de prod a54f69f9a042 ; témoin de démarrage
  joué avant le premier appel (30/10 : démarre avec les empreintes de prod ; refuse la base v2t) ; v2t : ce worktree,
  base 2e86c1b31161 ;
- gardes de R2 : `garde_r2.py` (RAM 1 Go, C: 15 Go), arrêt sur un refus 402, contrôle d'artefacts après chaque conversation.

**Lecture écrite d'avance** (celle de P2), sur les tours joués par les DEUX versions dans R3, séparément pour le
vertical (D8) et pour l'éco : E(v2t) au plus E(v2s) + 1 : non imputable à la v2t ; E(v2t) au moins E(v2s) + 3 : échec
confirmé ; entre les deux : non concluant. Un tour arrêté par une garde (budget, 402, ressources) n'est pas lu.
