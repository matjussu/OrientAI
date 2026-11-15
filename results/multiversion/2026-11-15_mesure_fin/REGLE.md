# Règle du banc : mesure de fin de la mémoire de l'élève (écrite avant le premier tour, 15/11/2026)

Protocole : `docs/memoire/PROTOCOLE-mesure-fin.md` ; critères et seuils : PLAN-MOTEUR v1.1, 8.2 (sélection du 14/11) ;
go de dépense de Jarvis sur la délégation de nuit de Matteo (15430), ordre 2026-11-14-1900.

- **Banc** : `docs/memoire/bancs/mesure_fin.json`, sha 2a0b2f59daca (`BANCS_SHA` du lanceur), 40 conversations, 43 tours
  (20 questions en A sans mémoire, en B avec la mémoire écrite à l'avance ; G3 sur deux tours en B).
- **Version** : v2w du lanceur (`src/eval/multiversion/versions/v2w.py`), `demarrer()` exige `ATTENDU_V2W` ; commit e32f3efa
  (`src/` figé, `src_v2_sha` 2c3495cddeab). Base servie v2t liée (2e86c1b31161), corpus du lot M4 (0638f3ff19b4).
- **Cerveau** : `ORIENTIA_CERVEAU` non posée, donc Mistral `zai-glm-5-3` (même modèle que la prod, servie par Scaleway) ;
  comme le scénario réel du 14/11.
- **Variables du processus de banc seulement** (jamais en prod) : `ORIENTIA_V2_VERSION=v2w`, `ORIENTIA_MEMOIRE=on`,
  `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation` et `ORIENTIA_ECHEANCE_S=210` (le mode et la limite de
  la prod, `/health` du 15/11), `ORIENTIA_DATE_FIGEE=2026-11-15` (mêmes dates pour A et B ; les mémoires B ont `maj_le`
  2026-11-10, aucun bloc `echeances`).
- **Garde** : plafond dur 7 USD (`--plafond-mistral 7`), réserve 0,5 USD par conversation ; un fil à la fois (`fils = 1`) ;
  garde sur le coût facturé (`GARDE_FACTUREE`) : un tour sans coût facturé compte « non mesuré » et arrête le lanceur
  avant la conversation suivante. Arrêt aussi par le contrôle d'artefacts après la 1re conversation (13779) et par
  `V2W.arret` dès un tour avec mémoire sans `trace.memoire` ou `trace.profil_avant` (la 1re conversation avec mémoire
  est la 2e jouée, MF-01-B).
- **Un seul passage**, pas de rejeu sans l'accord de Jarvis.
- **Ce que le banc ne joue pas** (protocole, section 3) : le classement santé de l'avis (un tour non sensible compté sûr) ;
  l'envoi au site (`trace.memoire.done` dit ce que le site recevrait) ; aucun juge payant.
- **Lecture** : chaque critère dans la trace, par motif puis relecture de Jarvis ; le rapport dit ce qui n'a pas pu être
  lu. Réponses mot pour mot dans `REPONSES.md`.

**Validée le 15/11 à 10h36 par Matteo** (Telegram 15443, D1 A, relayé par Jarvis), avec la lecture de Jarvis
(`LECTURE-JARVIS-mesure-fin.md` du dossier de référence ; `results/memoire/2026-11-15_mesure_fin/RAPPORT.md`, section
« Lecture de Jarvis »). Ajout après coup : la règle ci-dessus n'a pas changé.
