# Pré-vol du banc vertical v2q (27/10), avant tout appel payant

Règle : `REGLE.md` de ce dossier (copie à l'octet de `docs/vitesse/lot2/REGLE-banc-v2q.md`), validée par Jarvis le 27/10
avec ses deux ajouts ; go de dépense de Matteo 13622. Aucun appel de modèle dans tout ce qui suit.

| étape (REGLE §7.2) | état | trace |
|---|---|---|
| B153 codé avec son témoin | fait, `ef4408ae` | `docs/vitesse/lot2/temoins_b153.txt` |
| contrôles par le code, chaque contrôle avec son témoin positif | écrits, essayés deux fois | `controles_code_v2q.py` |
| essai 1, traces de l'éclaireur (24 tours) | témoins tous verts ; D12 rouge pour la v2q, D11 relève les 4 pertes de profil, D2 NON MESURÉ (V-MAT-07.0 absent) | `controles_code_v2q_essai_2026-10-27_eclaireur_v2q.json` |
| essai 2, les 79 tours du banc v2p du 26/10 sous les deux noms | témoins tous verts, D2 exercé et tenu (aide « complet, fin » sur V-MAT-07.0) ; D7 rouge (79 tours servis par Mistral) et D10 rouge (écart nul) : les deux contrôles voient ce qu'ils doivent voir ; D11 compte 21 conversations à plusieurs tours | `controles_code_v2q_essai_recette_v2p_79.json` |
| rapport et décision (D1 depuis le juge, §5) | écrits ; la décision est une fonction pure | `rapport_banc_v2q.py` |
| règle exécutable | 15 tests verts : chaque branche de la §5 (rejeu de D1a à +1, échec franc à +2, seuils de 0,14 de D1b et D1c, le temps ne compense pas la justesse, D10a, points durs du code, NON MESURÉ) et l'essai 1 | `tests/test_banc_v2q_regle.py` |
| lanceur alterné des 57 conversations | écrit, syntaxe vérifiée ; liste lue dans le banc (57 conversations, 79 tours) ; garde C: à 14 Go avant chaque conversation | `jouer_banc.sh` |
| témoins de démarrage, sous `railway run` | v2p : `src_v2_sha 1fdc4860dbb1` (archive de main `3e751517`, `src/` identique à `origin/main`) ; v2q : `b330b527aef3` ; les deux : cerveau actif Scaleway sans anomalie, prompt `6cc3df7891b4`, base `2389eda134b9` / `1fe4c7040102`, corpus `d23a444806cd`, date figée 2026-10-27, aucun levier | `temoins_demarrage.jsonl` |
| suite complète | non rejouée depuis B153 : `src/` n'a pas changé depuis la suite de `ef4408ae` (4 984 réussis, 0 échec) ; seuls des scripts de ce dossier et un fichier de test se sont ajoutés (15 verts) | `docs/vitesse/lot2/temoins_b153.txt` |
| C: | 21 Go libres au relevé de 09h19 | |

Commande, sur le go de Jarvis :

    sh results/multiversion/2026-10-27_banc_v2q/jouer_banc.sh <archive v2p> 25.00 0.80 2026-10-27

Puis : `controles_code_v2q.py` ; gel des réponses (`GEL_JUGE.json`) ; `juger preparer --tag 2026-10-27_banc_v2q --graine
banc-v2q-2026-10-27 --bancs vertical --consigne-nommage --cartes-figees <cartes S du 26/09>` ; `juger lanceur` ; passe par
lots (4 à la fois, garde C:, arrêt au premier lot en échec) ; `juger collecter` ; lecture et classement des erreurs de la
v2q ; `rapport_banc_v2q.py` ; rapport.
