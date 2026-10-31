# Éclaireur du lot L3 (chantier vitesse) : règle, écrite avant le jeu

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Conception : `docs/vitesse/lot3/CONCEPTION-L3.md` (section 5),
`BESOINS-L3.md`, `CONCEPTION-L3b.md`. Décision de Jarvis 13854 : éclaireurs de L2 et de L3, puis UN banc commun de la
v2u (`../2026-10-30_banc_commun_v2u/REGLE.md`). Cet éclaireur dit si L3 réduit la délibération du modèle sans lui faire
perdre le fond, avant de payer le banc.

**Go de Matteo 13880 (30/10), éclaireur L3 relayé par Jarvis à 14h56 après lecture de L2 (C1 à C5 tenus) : option A
(39 USD, plafonds 47), « bien faire attention, on analyse les tests avant pour voir si on va dans la bonne direction et
qu'on fait correctement tourner le test, pour ne pas faire tourner tout pour rien » ; plafond 9,00, point à Jarvis à la
fin. A : racine d17bbda9, `src_v2_sha` ac7688dd9627 ; B : feat/vitesse-lot3, `src_v2_sha` bec08e16eade.**

## 1. Ce qui est joué

- **A** : la v2t (la référence du chantier, mêmes base, prompt et corpus que B), racine préparée au go par
  `../2026-10-30_eclaireur_l2/preparer_racine_a.sh <REF> <SHA> ...` (la même racine que l'éclaireur L2 et le banc
  commun ; `src_v2_sha` ac7688dd9627 au gel, à recopier ici au go).
- **B** : la v2u (`feat/vitesse-lot3`), `src_v2_sha` bec08e16eade au 30/10 (à relire au go) : M1 santé d'office, M2
  (thème, rayon, noms, homonymes, sigles), M3 bloc de la formation résolue, M4 coût et salaire à la demande, M5 ménage de
  la liste, L3b profil par le code ; et aussi B305 et L2, qui ne touchent que la réécriture.
- Les deux : base du gel de la v2t (2c614d46a01f ; jouée depuis la copie `~/projets/.orientia-bases-ref/v2t_gel/`, relue 2c614d46a01f le 30/10 ; original déplacé le 30/10 vers 13h50 par Claudette 1 dans `OrientIA-wt-dauphine/data/processed/gel_v2t_2c614d46a01f/`, lecture seule, empreinte relue avant et après le jeu), prompt v10 8c50fd5d2442, corpus feb4fb4806ed, cerveau chez Scaleway,
  date figée au 2026-10-13, **échéance longue 600 s** (comme l'éclaireur L2) ; l'échéance de 120 s s'applique ensuite en
  temps normalisé.
- **Tours** : 12 conversations entières du vertical, tirées par `tirer.py` (graine 30102027) : 2 par type de besoin visé
  par L3, classement à la main de `docs/vitesse/lot3/mesures/besoins.py` (`TYPES`, branche `feat/verificateur-chiffres`) :
  A formation nommée (V-INF-08, V-SAN-10), C critères et rayon (V-INF-12, V-INF-20), D voie de santé (V-SAN-01,
  V-SAN-19), E coût (V-INF-04, V-SAN-20), F salaire et insertion (V-INF-14, V-MAT-14), G orientation vague et profil
  (V-INF-17, V-INF-18). Les 12 conversations de l'éclaireur L2 sont écartées du vivier. **21 tours par bras.**
  Écrit avant le jeu, et dit : le vivier de D est restreint aux conversations de santé, parce que le 1er tirage sur tout
  D avait donné deux réorientations d'informatique (V-INF-06, V-INF-09), où M1 ne prend pas, alors que K2 porte sur la
  santé. Le tirage a été refait une fois, pour cette raison seule.
- **Tours de santé touchés par M1**, calculés par script avant le jeu (`SANTE_D_OFFICE` de `src/v2/pipeline.py` sur les
  messages cumulés de l'élève) : V-SAN-01.0, 01.1, V-SAN-10.0, 10.1, V-SAN-20.1 (5 tours). Ils sont écrits dans
  `lire_eclaireur.py` (`SANTE_TOUCHES`).
- **Ordre** : `jouer.sh`, en série, une conversation à la fois, bras alternés (A B, puis B A), le même jour. 1re
  conversation : V-SAN-10, où M1 prend dès le 1er tour : la garde d'artefact n'est pas vide dès la 1re conversation
  (règle de Matteo 13779).

## 2. Critères (décisifs, écrits avant ; lecture : `lire_eclaireur.py lire`)

Sur les 21 tours de chaque bras :
- **K1, délibération** : jetons de raisonnement des appels qui demandent des outils (appels de la trace finis en
  `tool_calls`, appariés aux appels relevés par le client), sommés : **B au plus 80 % de A**.
- **K2, santé d'office** : sur les 5 tours de santé touchés, jetons de raisonnement du 1er appel, sommés : **B sous A**.
  C'est ce que la conception de M1 laisse non établi (le modèle cesse-t-il de reconstruire la réforme de mémoire quand
  les sections sont là).
- **K3, relances** : appels d'outils du modèle en erreur, ou de recherche sans résultat (`nb_resultats` à 0), hors appels
  faits par le code : **B au plus A**.
- **K4, coût** : coût médian par tour au prix de Scaleway (`cout_usd` du lanceur) : **B au plus A**.
- **K5, fond** : lecture par Jarvis de 3 réponses de B, choisies avant le jeu sur leur sujet, contre celles de A :
  V-SAN-10.1 (voie de santé, M1), V-INF-14.0 (critères ; le modèle y a appelé `suites` avec « MIASHS » dans 2 traces de la phase 0, M2),
  V-INF-04.1 (coût, M4). Une perte de fond par rapport à A fait tomber K5.

L'éclaireur passe si K1 à K5 tiennent. La lecture refuse de conclure sur des jeux inégaux (un tour manquant d'un côté)
ou si A n'a aucun jeton de raisonnement relevé (K1 et K2 seraient aveugles) : l'éclaireur ne passe pas alors.

Relevés sans décider : temps normalisé médian et p90 du tour, échéances simulées à 120 s ; mécanismes de la v2u actifs
par tour (`mecanismes` : M1, M2, M3, M4, L3b, L2, B305, lus dans la trace ; M5 agit sur tous les tours de B, sans marque par tour), qui servent ensuite à l'attribution du banc
commun ; jetons de raisonnement par type de besoin.

Témoins (30/10) : `lire_eclaireur.py temoins`, chaque critère et la garde rougissent sur un cas fabriqué (K1 à 97,5 %,
K2 à égalité, une erreur d'outil, un coût plus haut, jeux inégaux, A sans raisonnement). Sur vraies données (27 tours de
la v2s du 29/10, `2026-10-29_eclaireur_voie_b_2`, lue comme un bras A) : 27 tours sur 27 appariés, 93 079 jetons de
raisonnement relevés sur les appels à outils, garde conforme sur les 21 conversations (aucun mécanisme de la v2u). Non
établi avant le jeu : la garde du bras B sur de vraies traces de la v2u (aucune n'existe) ; le 1er tour la relaie.

## 3. Budget et arrêts

- Coût d'un tour à échéance longue : 0,165 USD en moyenne sur les 165 tours de la phase 0 (v2p à v2s, prompt v8).
  2 × 21 × 0,165 = **6,9 USD environ. Plafond : 9 USD** (réserve 0,50 USD par conversation). **Non établi** : le coût
  d'un tour de la v2t et de la v2u (prompt v10, base du gel ; M3 et M1 ajoutent du texte d'entrée, mesuré neutre en
  coût sur les traces, `besoins_cible.txt` §6) ; le registre le relève dès le 1er tour.
- Arrêts (`jouer.sh`) : plafond ; C: sous 15 Go ; mémoire sous 1 500 Mo ; garde du 402 après chaque conversation
  (`../2026-10-30_eclaireur_l2/garde_402.py`) ; garde d'artefact après chaque conversation (`lire_eclaireur.py garde` :
  en B, un tour de santé touché sans santé d'office ; en A, un mécanisme de la v2u ; des deux côtés, appels non appariés
  ou aucun jeton de raisonnement relevé) ; premier échec d'un lanceur.

## 4. Au go, avant le 1er appel

1. Recopier le go de Matteo ci-dessus, et les SHA de A et B.
2. Demander le tour à Jarvis.
3. Racine A et base : déjà prêtes si l'éclaireur L2 a été joué le même jour, sinon `preparer_racine_a.sh` (section 4 de
   la règle de L2).
4. Témoins de démarrage des deux bras (`demarrer()` vert avec la base du gel, empreintes relevées) dans
   `temoins_demarrage.jsonl`.
5. `jouer.sh <racine A>`, puis `lire_eclaireur.py lire` (avec le python du dépôt : la lecture importe le temps
   normalisé), puis rapport.

## 6. Arrêt du 30/10 et rejeu (décision de Jarvis du 30/10, après `ARRET.md`)

- Cause : l'échéance longue ne relevait que le délai du tour ; chaque appel restait plafonné à 120 s. Levier de banc
  ajouté (`versions/v2j.py`, `appliquer_echeance_longue`, hors de `src/v2`, empreinte inchangée), recopié dans la racine
  A par `preparer_racine_a.sh` à chaque passage ; témoin `tests/eval_multiversion/test_echeance_longue.py` (un appel de
  130 s coupé sans le levier, passé avec ; rouge sur un levier dégradé au seul délai du tour).
- Nouvelle garde après chaque conversation : `../2026-10-30_eclaireur_l2/garde_echeance.py` (toute échéance réelle
  arrête le jeu).
- **Les tours non coupés du premier passage restent valables** : le plafond par appel ne les a pas touchés (aucun appel
  n'y a atteint 120 s). Gardées : les conversations sans aucun tour coupé sur aucun des deux bras (V-INF-20, V-SAN-01,
  V-SAN-19) ; rejouées sur les deux bras : les 7 touchées et les 2 jamais jouées (`preparer_rejeu.py`, qui archive le
  premier passage dans `*_passage1.jsonl`), soit 15 tours par bras.
- Plafond : celui de L3, 9,00 USD, dont 4,11 dépensés : reste 4,89 ; estimation 3,7 USD (coût moyen d'un tour non coupé
  du premier passage, 0,136 en A et 0,111 en B) à 4,5 (les tours coupés étaient vraisemblablement les plus lourds) ; la
  réserve de 0,50 USD par conversation peut refuser les dernières : arrêt au plafond, pas de dépassement.
- Seulement après une sonde gratuite du débit de Scaleway (journaux, aucun appel) qui montre un débit normal ; sinon on
  attend le lendemain. Lecture : premier passage gardé + rejeu, les mêmes jeux sur les deux bras.
- Protocole du lendemain, accordé par Jarvis le 30/10 : sonde par les journaux de la prod s'il y a du trafic ; sinon la
  1re conversation du rejeu sert de sonde (`garde_debit.py` sur ses deux bras, arrêt si la médiane est sous 140
  jetons/s ; témoins : V-INF-13 de L2 passe, V-SAN-10 de L3 s'arrête). `preparer_rejeu.py` met une conversation à 1 tour
  en tête (V-INF-08) pour que la sonde coûte au plus environ 0,3 USD. Lancement sur go de Jarvis.
- **31/10, go du rejeu (Jarvis, Matteo 13923)** : chez Scaleway comme le 1er passage. Garde disque ABAISSÉE à 12 Go pour
  le rejeu (C: à 15-18 Go après le ménage de Jarvis, gain visible dans le VHDX seulement ; règle du 29/10 : 12 Go).
  Aucun trafic de prod depuis le 30/10 à 18h25 : la sonde est V-INF-08. Témoins de démarrage refaits verts (31/10).
