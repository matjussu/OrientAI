# Correctif métiers en prod, 30/11/2026 (ordre 2026-11-30-1855)

Go de Matteo (Telegram 16141), merge-approval de Jarvis sur la tête d6f225d6 (20h20). Procédure :
`docs/prod/2026-11-30-metiers-image/PROCEDURE.md`, section 5.

## 1. Gestes (heure de Paris)

| Heure | Geste | Témoin |
|---|---|---|
| 19h21:08 | `/health` avant (`health_avant.json`) | `src_v2_sha` 5948278ef695, base 9956b97769a3, `ok` vrai |
| 19h21:32 | Tour « avant » n° 1 (question du banc) | NON DISCRIMINANT, voir section 2 |
| 19h22:26 | Tour « avant » n° 2 (question qui nomme la fiche) | ROUGE sur le défaut (section 2) |
| 19h22:55 | Fusion de #368, `--match-head-commit d6f225d6` : **71c8bdff603b78ad7de0cd0a40701be8320cb500** | arbre identique à d6f225d6 ; déploiement GitHub e569b25e SKIPPED (CI arrêtée par la facturation : « The job was not started because recent account payments have failed », job sans étape, comme au train du midi) |
| 19h23:11 | `railway up` de l'export de 71c8bdff (`ref/metiers-image-2026-11-30/export_71c8bdff`, 480 fichiers) | `sha_src_v2` de l'export avant envoi : cc1b698171e1 |
| 19h24:07 | Déploiement **3d937b1a-1580-40e5-ad34-645eebb6a31b** SUCCESS | 64c51df1 passé REMOVED |
| 19h24:46 | Tour « après » | VERT (section 2) |

Coupure : `/health` a rendu 502 à 19h24:1x (conteneur en démarrage), 200 à 19h24:20.

## 2. Témoins

**`/health`** (`health_apres.json`) : v2w, `src_v2_sha` cc1b698171e1, `base_sha_fichier` 9956b97769a3, `base_empreinte`
fa27712ecab1, `prompt_fichier_sha` b76f2e49189e, `corpus_sha` 1c66a8112920, `ok` vrai ; `fiche_ecole` actif, base attendue
9956b97769a3 ; clé Mistral valide ; cerveau Mistral sans anomalie ; vérificateur en observation ; échéance 210 s.
**Canary local** (`scripts/prod/canary_health.py`) : VERT. **Démarrage** (`logs_deploiement_3d937b1a.txt`) : « v2 prêt »,
aucune ligne `Traceback` ni `inclusion`.

**Tour discriminant** (`tour_metiers.py`, plafond 0,30 USD pour l'ensemble) :
- avant n° 1, « Le BTS cybersécurité, ça mène à quels métiers ? » (`avant_tour_metiers_q1_mention.json`) : `done`, 0
  erreur, `metiers` appelé seulement par mention (`{"mention": "BTS Cybersécurité"}` refusé en `filtre_invalide`, puis
  deux appels par mention qui répondent). Le chemin en défaut (appel par identifiant) n'a pas été pris : tour non
  discriminant. Le critère d'abord écrit (un `m-…` dans le texte ou les sources) était aussi faux des deux côtés : le
  rendu ne garde pas ces identifiants. **Erreur de ma main, vue sur ce tour avant tout geste** ; critère réécrit sur
  `done.metiers.appels` (VERT : `done`, aucune `error`, au moins un appel `metiers` avec `id` ; NON MESURÉ sans appel par
  `id`), et question qui nomme la fiche. 0,051527 USD.
- avant n° 2, « Le BTS CIEL option A informatique et réseaux en distanciel (psup:20780), ça mène à quels métiers ? Prends
  cette fiche précise. » (`avant_tour_metiers.json`) : **ROUGE**, statut 200, 2,2 s, pas de `done`, événement `error`
  INTERNAL « [Errno 2] No such file or directory: '/app/data/reference/domaines/inclusion.csv' ». Coût non rendu, majorant
  0,12 compté.
- après, même question (`apres_tour_metiers.json`) : **VERT**, statut 200, 10,6 s, `done`, 0 erreur, `metiers` appelé avec
  `{"id": "psup:20780"}`, 5 métiers rendus, 0,034061 USD.

Total compté : 0,205588 USD (dont 0,12 de majorant pour le tour sans `done`).

**Témoins du train** (`temoins_recherche_train.py apres`, `/v2/recherche`, aucun modèle) : `liste_b722_b733` (en-tête
B722, liste coupée annoncée, ligne « sur Parcoursup » B733) et `trouver_b763` (une ligne emlyon + Global BBA) : tous
vrais, longueurs de texte identiques à celles du train du midi (9 033 et 3 191).

**`moteur/`** : `git pull --ff-only` sur 71c8bdff ; `run_api.sh --comme-prod` (`run_api_comme_prod.log`) : commit
71c8bdff, branche main, base 9956b97769a3, « empreintes identiques à la prod », réglages de prod chargés ; serveur
arrêté par son PID.

## 3. Retour arrière

`railway up` depuis `ref/train-2026-12-01-prod/retour/export_ca577030/` (479 fichiers, 5948278ef695), puis revert de
71c8bdff. Il remet le plantage de `metiers` ; à ne jouer que si le démarrage ou un autre outil casse.
