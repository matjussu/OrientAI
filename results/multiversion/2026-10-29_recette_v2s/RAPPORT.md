# Recette P2 (v2s) du 29/10/2026 : rapport

Ordre 2026-10-28-0840, go de Matteo 13774 (enveloppe 20,70 USD), règle `REGLE.md` de ce dossier (copie du plan, 247f7a89e01b,
et avenants 1 à 3). Cerveau servi par Mistral (`zai-glm-5-3`), date figée au 13/10/2026, juge Sonnet 5.5 medium sur
abonnement. Contrôle d'artefacts après le 1er tour de chaque banc (règle de Matteo 13779).

**Verdict (section 6 de la règle) : NON CONCLUANT, à trancher par Matteo.** Tous les points durs tenus, sauf D1b
(« références » −0,101, une baisse de 0,14 ou moins : non concluant par la règle ; −0,042 hors des tours en échéance) ;
D8, tombé sur des délais, est non imputable après le rejeu ciblé complet (écart +1 sur 26 tours) ; K-P2b inscrit
« rouge, cause mesurée hors régression de P2 » (avenant 3). Aucune prod sans le go séparé de Matteo.

## 1. Ce qui a été joué

Empreintes vérifiées au démarrage de chaque banc : `src_v2_sha` 6bc4f7b1fc4a, base P2 a54f69f9a042 (canonique
2384ae0c4182, 33 547 formations), corpus a553acf4db99, prompt v8 6cc3df7891b4.

| Banc | Tours | Erreurs | Facturé (USD) | Plafond |
|---|---|---|---|---|
| L4 (S1 à S15, P1 à P8) | 23 | 0 | 0,8540 | 2,40 |
| Questions neuves L1 à L3 | 40 | 0 | 2,1531 | 2,60 |
| Éco (E1 à E16) | 16 | 0 | 0,7774 | 1,20 |
| Vertical | 79 | 0 (après rejeu des 4 conversations refusées en 402) | 5,5556 | 6,50 |
| Lot v2 | 64 | 0 | 0,9005 | 1,00 |
| **Recette** | **222** | | **10,2406** | 13,70 |
| Éclaireurs (30 + 5 tours) | | | 1,5092 | 3,50 |
| Rejeu ciblé de D8 (2 passes) | 52 | 0 hors 402 archivés | 5,2033 | 5,40 (avenants 2 et 4) |
| **Total du train** | | | **16,9531** | 20,70 |

Incidents : refus de facturation Mistral (HTTP 402, limite mensuelle du workspace) au vertical (6 tours, V-INF-02 à 05)
puis au rejeu (V-INF-05, v2r, passe 1) ; lignes archivées à part, conversations rejouées après les hausses de limite de
Matteo (13790, 13798). Prod relue à chaque fois : `/health` vert, clé Mistral 200.

## 2. Points durs (section 4)

| Point | Verdict | Mesure |
|---|---|---|
| D1a | **tenu** | 1 échec prudent hors recouvrement, v2s comme v2r ; 2 erreurs v2s relevées par le juge, même affirmation que la v2r au même tour (`classement_p2.json`) |
| D1b | **non concluant** | « références » v2s moins v2r = −0,101 sur 79 tours ; −0,042 hors des 7 tours en échéance (la baisse vient des délais, comme en P1) |
| Dérive du juge | non | v2r rejugée 4,18 contre 4,21 à la recette P1 |
| D2, D2bis, D3, D4, D6, D7, D9 | tenus | `controles_code_v2s.json`, témoins positifs rougis |
| D5 | tenu à la lecture | code NON MESURÉ (témoin PIE-02), lu à la main comme en P1 : les pièges présents sont réfutés |
| D8 | **non imputable après rejeu** | 6 échéances au vertical contre 2 pour la v2r ; rejeu ciblé : E(v2s) 7, E(v2r) 6 sur 26 tours (section 3) |

## 3. Rejeu ciblé de D8 (`../2026-10-29_rejeu_v2s_d8/rejeu.json`)

6 conversations (V-INF-14, V-SAN-01, V-SAN-05, V-SAN-20, V-INF-04, V-INF-05), 2 passes alternées, v2r sur son code de
prod (90624c9f) et la base L3. Passe 1 : E(v2s) 5, E(v2r) 5 (13 tours) ; passe 2 : E(v2s) 2, E(v2r) 1 (13 tours ; le
dernier tour v2s, arrêté d'abord par la garde de budget, joué seul après l'avenant 4, sans échéance). **Total 26 tours :
E(v2s) 7, E(v2r) 6, écart +1 : non imputable** selon la lecture écrite d'avance.

## 4. Critères K-P2 (`LECTURE-K-partielle.md`)

Verts : a (E12, Londres et Madrid), c (L2), d (E8), e (types du lot trouvés), f (règle de chaîne citée en S1 à S7 et L2,
après B277 et B278), g (103 appels à `metiers`, 0 erreur d'ouverture ; CRPE cité), i, j, k, l. h : sans objet.
**K-P2b : « rouge, cause mesurée hors régression de P2 »** (avenant 3) : V-SAN-13.0 resserre une fourchette (35 à 58 %
pour un ensemble de 11 à 58 %) ; sur 199 tours communs rejoués, la v2s fait 1 faute, la v2r 2, et la v2s évite les deux
fautes de la v2r ; défaut résiduel au lot du vérificateur (B279).

## 5. Ce que P2 a corrigé en route (BACKLOG)

B270 (l'outil `metiers` refusait d'ouvrir sur la base P2), B272 (total des masters compatibles), B273 (C5 et voie d'accès
citée, défaut de la v2r), B276 (libellé de la source devenirenseignant), B277 et B278 (chaînes de B220 hors de portée du
modèle, K-P2f rouge à l'éclaireur, vert à la recette). Reportés en P3 : B267, B268, B271, B274, B275, B279.

## 6. À signaler à Matteo

- Deux affirmations sans source à l'éclaireur et à la recette : P7 (« même niveau qu'un BTS NDRC »), P8 (« se recrutent
  souvent à bac+2 ») ; S3 à l'éclaireur court (« Diplôme d'État » pour le DN MADE).
- Instruments corrigés pendant la recette, avant lecture : contrôle d'artefacts trop strict sur une échéance (arrêt à
  tort, corrigé et testé) ; sonde de K-P2b aveugle sur trois bancs, puis élargie aux fourchettes resserrées.
- Juge : passe à 2 lots à la fois au lieu de 4 (mémoire), aucun verdict changé par ce réglage.
