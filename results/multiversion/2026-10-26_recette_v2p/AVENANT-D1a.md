# Avenant à la REGLE du banc v2p : rejeu symétrique des erreurs de D1a, écrit AVANT tout appel

**Origine.** Règle de Matteo pour les bancs (13542) : « on rejoue les questions qui posent problème ». Après le juge et
les deux rejeux (D8, E12), D1a est le seul point dur manqué : 3 erreurs comptées pour la v2p contre 1 pour la v2l, sur les
59 tours hors recouvrement ; relu sans les tours en échéance, sur les mêmes tours des deux côtés (amendement de Jarvis),
2 contre 1 sur 57 tours. Question de Jarvis à Matteo (13576), version **symétrique** proposée par Jarvis : rejouer aussi
l'erreur de la v2l, sans quoi le rejeu favoriserait la v2p (retour vers la moyenne). Ce rejeu ne se joue que sur la
réponse de Matteo.

**Lecture d'origine, publiée à côté.** D1a manqué (`rapport_recette_v2p.json`, `classement_p2.json`) : V-INF-11.0 et
V-INF-12.0 (v2p), V-SAN-19.1 (v2l, le cas de B93).

**Ce qui est joué.** Les 3 conversations des tours en erreur, en entier (un tour .1 exige son tour .0) : V-INF-11 (1 tour),
V-INF-12 (1 tour), V-SAN-19 (2 tours), soit 4 tours par version et par passe. **3 passes**, v2l et v2p alternées
conversation par conversation, l'ordre inversé d'une passe à l'autre ; même environnement que le banc et le rejeu D8
(Mistral, date figée 2026-10-13 ; v2l en archive de main b6e512e1 sur la base de prod 8f1827b322de, v2p sur 2389eda134b9) ;
un tag par passe. Lanceur : `../2026-10-26_rejeu_v2p_d1a/jouer_rejeu_d1a.sh`.

**Coût et garde.** Estimation sur les coûts mesurés de ces 4 tours (banc v2p du 26/10 : 0,214241 par passe ; v2l du 13/10 :
0,243443) : ~1,37 USD pour les 3 passes. Plafond **1,00 USD par passe**, 3,00 au total, réserve 0,42 (décision 13521) ;
budget du lot : 18,17165 dépensés sur 22.

**Jugement.** Les réponses rejouées des 3 tours visés sont jugées à l'aveugle comme au banc : agent `juge-aveugle`, Sonnet
5.5 medium, cartes S figées, consigne de nommage, graine `rejeu-d1a-v2p-<passe>`, une passe de juge par tag. Chaque erreur
relevée est relue et classée à la main avant le décompte (« erreur », « carte périmée », « juge en tort »).

**Lecture, écrite avant.** Sur les 3 tours visés, pour chaque version, le nombre de réponses en erreur sur les 4 passes
(banc et 3 rejeux), divisé par 4 : c'est la contribution de ces tours à D1a ; les autres tours des 57 n'ont d'erreur dans
aucune des deux versions. **D1a relu tenu** si la contribution de la v2p est au plus celle de la v2l ; sinon **échec
confirmé**. Publiés à côté : le détail tour par tour et passe par passe, et la lecture d'origine.
Limite, dite avant : 4 passes sur 3 tours ; une erreur de plus ou de moins pèse 0,25 sur la contribution.
