# Journal du banc de recette v2i (à côté de REGLE.md, ordre 2026-10-12-1748)

- 12/10 16:02:02Z : règle commitée (0446dfd5, branche docs/recette-v2i-2026-10-12), avant tout appel payant.
- 12/10 16:02:35Z : génération lancée, plafond 6,00 USD facturés, réserve 0,26 (code 51ef72a3).
- 12/10 16:13:58Z : alerte budget envoyée à Jarvis (projection 5,75 après 14 tours).
- 12/10 16:22:26Z : go de Matteo 12185, relayé par Jarvis : plafond relevé de 6,00 à 7,00, réserve inchangée.
  **Non appliqué au processus en cours** : le plafond est lu au lancement, et le message n'a été lu qu'après la fin du
  banc (16:52:05Z). À 16:22:26Z, **26 tours** étaient finis : latences cumulées depuis le lancement (16:02:35Z,
  1 191 s), la somme des 79 latences (2 968 s) égalant la durée du run (2 968 s, `budget.json`). **Sans effet** : dépense finale 4,18228 USD facturés, sous 6,00 ; la garde ne s'est jamais
  déclenchée (`arret` null, `restantes` 0). Le seuil de décision ne change pas.
- 12/10 16:52:05Z : génération terminée, 79 tours sur 79, 0 erreur technique, 4,18228 USD facturés (7,4118 au tarif plein).
- 12/10 16:53:15Z : gel des fichiers jugés (`GEL_JUGE.json`), puis préparation et passe du juge (`judge_v2/passe.sh`,
  4 lots à la fois, 46 lots de 6, 271 tâches).
- 12/10 16:58:42Z : **juge coupé, arrêt P6** (`judge_v2/lancement.log`). Les lots 034 à 037 sortent en code 1 avec
  `api_error_status` 429 « session limit » ; `STOP` posé, les lots 038 à 046 sautés. 222 verdicts écrits.
- 13/10 05:37Z (07:37 Paris), session neuve après le redémarrage Windows de 02:00 ; reprise demandée par Jarvis
  (session-resume, ordre 2026-10-12-1748), **aucun appel au juge** dans ce qui suit :
  - Relecture hors ligne (script d'audit dans le scratchpad de la session, validateur du dépôt
    `src.eval.battery.judge.parse_verdict` / `valid_scores` plus contrôle des 9 clés, des booléens et de
    `cause_echec`) : les 46 lots partitionnent exactement les 271 oid de `label_mapping.json` (aucun doublon, aucun
    oid hors mapping) ; 222 verdicts présents, **222 valides**, 0 illisible, 0 hors mapping. Témoin du validateur :
    un verdict réel passe, le même tronqué de moitié et le même avec une note à 0 sont rejetés.
  - **49 tâches restantes confirmées**, exactement celles des lots 038 à 046 (8 lots de 6 et 1 de 1) : v2i 14, v2c 11,
    chatgpt_web 8, v2iA 16. Aucune autre tâche ne manque.
  - Empreintes de `GEL_JUGE.json` relues : les 5 fichiers gelés sont identiques à l'octet.
  - **Lots 034 à 037 : comptés.** Raison : dans chaque sortie, `num_turns` vaut 7, comme le lot 033 réussi ; les
    6 verdicts de chaque lot sont écrits entre 18:58:17 et 18:58:41 (heure de Paris), tous avant la fin du processus
    correspondant (18:58:27 à 18:58:42, `lancement.log`), et tous valides au complet. Le 429 est tombé sur le dernier
    tour, la ligne de compte rendu (« N verdicts écrits »), pas sur un jugement. Les rejuger coûterait 24 tâches de
    quota sans rien mesurer de plus, et un rejugement n'est pas prévu par REGLE.md pour cette passe. Limite dite : on
    ne dispose pas de la ligne de compte rendu du juge pour ces 4 lots ; la complétude est établie par les fichiers.
  - Reprise préparée : `judge_v2/reprise.sh`. Lots 038 à 046 seulement, 2 en parallèle, même juge (`juge_stdin.sh`
    inchangé), même contrôle P6 que `passe.sh` mais sur `STOP_REPRISE` (le `STOP` du 12/10 reste comme trace). Gardes
    avant tout appel : refus avant le 13/10 08:00 Paris, refus si `STOP_REPRISE` existe, refus si un seul des 49
    verdicts visés existe déjà (pas de rejeu). Témoins, joués sur une copie jetable avec un juge factice : le vrai
    script refuse à 07:38 ; la copie appelle exactement les 9 lots 038 à 046, parallélisme maximal mesuré 2, 271
    verdicts après ; un verdict planté dans 040 la fait refuser sans aucun appel ; un juge factice en erreur pose
    `STOP_REPRISE` après 2 lots, saute les 7 suivants, et la relance est refusée.
  - **Juge non lancé.** Attente du feu vert de Jarvis après 08:00 (limite hebdomadaire à 83 %, remise à zéro à 8h).
    C: à 16 Go libres (seuil 15).
- 13/10 07:45 Paris : feu vert immédiat de Jarvis (Matteo 12214) : **garde horaire levée sur décision de Matteo 12214,
  07h45**, pour utiliser le reste de la limite hebdomadaire avant sa remise à zéro de 8h. Seule cette garde est retirée
  de `reprise.sh` ; STOP_REPRISE, le refus de rejeu et le parallélisme de 2 restent. Si la limite coupe : arrêt P6,
  liste des lots faits et restants à Jarvis, relance après 8h sur son go.
- 13/10 05:45:14Z à 05:47:12Z : reprise `judge_v2/reprise.sh` (`judge_v2/reprise.log`) : lots 038 à 046, tous en code 0,
  aucun `is_error`, aucun 429, `STOP_REPRISE` non posé ; chaque compte rendu du juge annonce tous ses verdicts écrits.
- 13/10 05:48Z : audit hors ligne refait : 271 verdicts présents, 271 valides, 0 hors mapping, 0 manquant. Empreintes
  de `GEL_JUGE.json` identiques après le juge. Collecte (`juger collecter --tag 2026-10-12_recette_v2i --dossier
  judge_v2`) : 271 lignes dans `judge_v2/verdicts.jsonl` (v2i 79, v2iA 79, v2c 79, chatgpt_web 34), 0 illisible.
- 13/10 : `rapport_recette.py` sans classement : « incomplet », 1 erreur de fait v2i à classer (V-SAN-06.0). Relue à
  la main contre la base 9b47dad5f5e5 (lecture seule) : la fiche psup:28053 que le juge oppose existe avec les mêmes
  valeurs que la carte du 26/09 ; classée « erreur » (`classement_p2.json`). Rapport rejoué : **gelable**, G1 1/59,
  G2 4,21, P1 lot C rejugé 4/59 et 3,98, pas de dérive. Recompte indépendant depuis `verdicts.jsonl` concordant.
  Rapport : `RAPPORT.md`. BACKLOG : B71 (court-circuit V-MAT-07.0), B72 (V-SAN-06.0), décisions E2/E4 de 12174.
