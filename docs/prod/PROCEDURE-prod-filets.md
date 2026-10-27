# Filets de fiabilité B172 et B174 : procédure de mise en prod (écrite le 27/10/2026, NON exécutée)

Ordre 2026-10-27-1515 (Jarvis), décision de Matteo 13649-13651 (chantier vitesse clos, B172 et B174 gardés). Écrite
par Claudette 2, sans aucun geste de prod. **Aucun geste sans le go de Matteo relayé par Jarvis.** Chaque étape porte
son témoin ; un témoin rouge arrête la procédure (section 5 si un geste de prod a déjà eu lieu).

> **Principe : code seul, un seul déploiement, aucune variable.** `src/v2` ne change pas (`src_v2_sha` **1fdc4860dbb1**,
> la v2p en prod), ni le prompt, ni la base, ni le corpus : ni version neuve, ni recette. Les deux filets vivent dans
> `src/api`. Retour arrière : le revert de la fusion, rien d'autre.

## 0. Ce que la PR embarque

PR de `fix/filets-fiabilite` vers `main`, tête relevée au §1 (sha complet, repris dans `--match-head-commit`).

- **B174, garde de rendu** (`src/api/garde_rendu.py`, appelée dans `flux` de `src/api/v2.py`) : un texte qui porte
  `<think>` ou `</think>`, ou plus d'un en-tête « Sources : », est remplacé par le secours du code (fiches lues, sinon
  phrase fixe). Sur 2 336 réponses des bancs d'octobre, arrête les 3 cas du banc v2q et G5-09 de la v2f, aucune
  réponse de la v2p (`docs/fiabilite/b174/MESURE.md`). **Pour l'élève** : rien, tant que le modèle n'écrit ni balise
  ni second bloc « Sources ».
- **B172, Scaleway muet** (`src/api/flux_scaleway.py`, `src/api/cerveau.py`) : l'appel au cerveau chez Scaleway passe en
  flux ; aucun octet pendant 15 s bascule chez Mistral, un flux qui écrit reste sous l'échéance (P1 amendé,
  `docs/fiabilite/b172/CONTRAT-P1-amendement.md`, mesure `docs/fiabilite/b172/MESURE.md`). **Pour l'élève** : rien
  tant que Scaleway répond ; en panne muette, la réponse vient de Mistral après environ 15 s au lieu d'un secours vide
  après 120 s.
- **Ce qui change, visible** : `/health`, `v2.cerveau.silence_s = 15.0` (clé ajoutée en fin du bloc `cerveau`, mots-clés
  des moniteurs inchangés : `tests/api/test_lot3_retrait_v1.py`) ; journal du tour : clé `garde_rendu` (null) ; chaque
  entrée Scaleway de `appels` : `premier_octet_s`, `silence_max_s`. `empreintes_attendues.json` inchangé.
- `src/**` est surveillé par Railway : **la fusion déploie**.
- Tests : suite hors ligne du 27/10, 5 027 réussis, 51 ignorés, 0 échec ; témoins rouges de chaque garde
  (`tests/api/test_garde_rendu.py`, `tests/api/test_flux_scaleway.py`).

## 1. Avant (lecture seule)

1. CI verte sur la tête de la PR ; tête notée (sha complet). PR passée de brouillon à prête par Jarvis.
2. `/health` de la prod : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` ; `cerveau.actif = scaleway`.
3. `temoins_filets.py sante` : **ROUGE attendu** avant la fusion (`silence_s` absent ; relevé le 27/10 au soir,
   `results/demo/2026-10-28-filets-prod-temoins/controle_a_sec.txt`). Un VERT ici veut dire qu'on ne regarde pas la
   bonne prod.
4. Noms des variables Railway, sans les valeurs : aucune `ORIENTIA_SABOTAGE_*`.

## 2. Fusion (go de Matteo) : la mise en prod

Hors des minutes :15 à :35 (canary à :23), hors de toute démo.

1. `gh pr merge <n> --merge --match-head-commit <sha du §1>`.
2. `railway deployment list` jusqu'à SUCCESS du déploiement du commit de fusion (la liste fait foi, pas le statut
   GitHub).

## 3. Témoins après déploiement (budget 0,50 USD)

1. `/health` : bloc `v2` égal à `empreintes_attendues.json` (v2p, 1fdc4860dbb1) ; puis
   `.venv/bin/python results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py sante` : **VERT** (`silence_s` 15.0,
   Scaleway actif, aucun levier).
2. Canary : `gh workflow run canary-answer.yml`, run vert sur le sha de la fusion.
3. Trois vraies questions, les mêmes qu'au passage de la v2p (`results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py
   tours`, gardes et plafond de 0,50 USD inchangés), sortie dans `results/demo/2026-10-28-filets-prod-temoins/tours.json`.
   Vert : chaque tour abouti, aucun secours, chaque appel servi par Scaleway.
4. Journal : `railway logs ... --json -n 500 > results/demo/2026-10-28-filets-prod-temoins/logs.jsonl`, puis
   - `temoins_prod.py lignes <tours.json> <logs.jsonl>` (v2p) : VERT ;
   - `temoins_filets.py lignes <tours.json> <logs.jsonl>` : **VERT** = `garde_rendu` présent et null, et chaque appel
     Scaleway porte `premier_octet_s` et `silence_max_s` sous 15 s (le flux sert vraiment). Contrôle du contrôle joué
     à sec le 27/10 : la vraie ligne v2p du 26/10 rougit, la même complétée passe, un silence de 15,2 s rougit.
5. Latence : durée de chaque tour, contre les témoins v2p du 26/10 (`results/demo/2026-10-26-v2p-prod-temoins/
   tours.json`). Un écart net (plus de 30 % sur les trois) se signale à Jarvis avant de conclure : le passage au flux
   n'a pas été mesuré sur de vrais tours (`docs/fiabilite/b172/MESURE.md`, limite 2).
6. Réponses relues en entier dans `tours.json`.

## 4. Ce que les témoins ne montrent pas

- **Une bascule réelle sur silence** : impossible à provoquer en prod sans panne. Établie sur un vrai serveur local
  (`test_f2_serveur_muet_bascule_vite`) et contre la version fautive (copie jetable de main, MESURE B172 section 5).
  Le levier `silence_ignoree` ne se pose JAMAIS en prod.
- **La garde déclenchée** : la v2p n'a jamais servi de balise ; seule la présence de la clé `garde_rendu` est témoin.

## 5. Retour arrière (un déploiement)

Hors des minutes :15 à :35. Si un témoin de la section 3 rougit : retour arrière, puis Jarvis prévenu.

1. **Le plus rapide, B172 seul** : `ORIENTIA_CERVEAU=mistral` (un déploiement) met tout le cerveau chez Mistral, sans
   flux ; la garde B174 reste. À n'utiliser que si Scaleway lui-même est en cause : c'est le retour arrière du
   20/10 (`docs/prod/PROCEDURE-cerveau-scaleway.md`, section 5.1), pas celui de ce lot.
2. **Le retour arrière du lot** : branche de revert (`git revert -m 1 <sha de la fusion>`), annoncée au peer avant
   (opération git sur `main` partagé), PR vers `main`, CI verte, fusion. Aucune variable ni base à toucher.
   Témoins : déploiement SUCCESS ; `/health` égal aux empreintes ; `temoins_filets.py sante` ROUGE de nouveau
   (`silence_s` absent) ; canary vert.

Pendant un build, l'ancien déploiement sert jusqu'au SUCCESS du nouveau (lots précédents).

## 6. Ce qui n'est pas établi

- La latence d'un vrai tour en flux contre sans flux (section 3.5).
- Qu'une panne comme celle du 27/10 ne rende aucun octet en flux (supposé ; la panne n'est pas rejouable).
- `prompt_tokens_details` : Scaleway l'omet parfois dans l'usage du flux (1 cas sur 2 à la sonde du 27/10), le champ
  `cache` du journal vaut alors None ; coût inchangé (pas de tarif cache pour `glm-5.3`).
- Rien sur la formulation : décidée par Matteo (13669), « Désolée, je n'ai pas réussi à finaliser ma réponse. Tu peux
  reposer ta question ? ».
