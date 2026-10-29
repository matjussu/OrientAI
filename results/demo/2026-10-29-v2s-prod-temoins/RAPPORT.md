# v2s en prod : témoins après déploiement, 29/10/2026

Ordre 2026-10-29-1707 (Jarvis), go de Matteo 13803, merge-approval relayé par Jarvis (13803, tête
4cdf78e495c74b0a6d04adc8ff8dd92dd151b836). Procédure : `docs/prod/PROCEDURE-prod-v2s.md`. Retour arrière non joué :
aucun témoin n'a rougi.

## Geste (section 5)

| Étape | Heure (UTC) | Témoin |
|---|---|---|
| Relectures §1 (tour en cours, tête, PR, CI) | 16:31:35 | aucun `POST /v2/answer/stream` dans les 200 dernières lignes, 0 conversation active ; tête 4cdf78e4 ; MERGEABLE, CLEAN ; CI verte |
| Variable `ORIENTIA_BASE_C_PATH` sur `base_c_20261029_v2s/`, `--skip-deploys` | 16:35:18 à 16:35:20 | relue : nouvelle valeur ; aucun déploiement |
| `gh pr merge 297 --merge --match-head-commit 4cdf78e4…` | 16:35:23 à 16:35:28 | fusion **32abb9bb964ea2f2c64ce0bfa4459b5176765b6a**, `mergedAt` 16:35:26 |
| Déploiement `2021cee0` | WAITING 16:35:42, INITIALIZING 16:37:46, BUILDING 16:37:58, DEPLOYING 16:39:17, SUCCESS relevé 16:39:39 | un seul déploiement ; `commitHash` = sha de la fusion |

Entre la variable et la fusion : 6 s. Pendant les 4 min 13 s de construction, l'ancien déploiement `78416130` servait,
avec la variable figée au moment de son démarrage.

## Témoins (section 6) : TOUS VERTS

1. **`/health`** à 16:39:47 (`health_apres_deploiement.json`) : 9 clés sur 9 contre
   `docs/prod/empreintes_attendues.json` de `main` (v2s, 6bc4f7b1fc4a, 6cc3df7891b4, a54f69f9a042 / 2384ae0c4182,
   a553acf4db99). Cerveau Scaleway, secours Mistral, `silence_s` 15.0, `anomalie` et `sabotage` null ; `mistral_cle`
   actif et ok.
2. **Filets** : `temoins_filets.py sante` VERT (`temoin_filets_sante.txt`).
3. **Canary** : run 40913810492 « success » sur 32abb9bb.
4. **Trois vraies questions** (`tours.json`, 0,301594 USD sur 0,75) :

   | Témoin | Latence | Coût USD | Verdict | Chaîne attendue |
   |---|---|---|---|---|
   | S1, éducateur spécialisé (chaîne, B278) | 13,7 s | 0,070279 | VERT | « DEES » présent |
   | T9, BTS électrotechnique à Marseille | 35,5 s | 0,087559 | VERT | « Jean Perrin » présent |
   | E12, Dauphine (campus à l'étranger, B240) | 28,9 s | 0,143756 | VERT | « Londres » présent |

5. **Lignes de journal** (`logs.jsonl`, `temoin_lignes.txt`, `temoin_lignes_filets.txt`) : VERTES. Version v2s, secours
   « aucun », 12 appels au cerveau sur 12 chez Scaleway, 1er appel de 8 450 à 8 459 jetons (seuil 8 600),
   `garde_rendu` null, premiers octets de 0,45 à 1,50 s.
6. **Réponses relues en entier** contre la recette et le rejeu court : mêmes chiffres. S1 donne 169 formations, 6
   semestres et 180 crédits. T9 donne les mêmes places (24, 30, 30, 15 ; 18, 12, 15), la même insertion (72/67, 52/67,
   54/58, 73/73) et les mêmes poursuites (37, 16, 24, 24, 56 %). E12 donne les mêmes 6 parcours (15, 12, 16, 20, 20,
   12 %, 600 à 30 places, 3 380 candidats), et 15, 16, 18 % de 2025 à 2023. `/health` après les tours
   (`health_apres_tours.json`) : conforme, 3 conversations actives.

## Mémoire du service : à relire

303 Mo à 16:14Z avant tout geste. 747 Mo à 16:27Z, pendant les sessions SFTP du transfert de la base, ouvertes dans le
conteneur. **800 Mo à 16:41Z** après le déploiement et les 3 tours (max sur 15 min ; limite 24 576 Mo, 3,3 %).
L'extrapolation de la procédure disait environ 600 Mo au pic. Non établi : la métrique de Railway additionne-t-elle
l'ancien et le nouveau conteneur pendant la bascule ? La base P2 est-elle en cause (405 Mo contre 364) ? Aucun risque à
ce niveau ; relire `railway metrics --memory` une heure après, et la comparer au pic de la v2r (561 Mo sur 7 jours).
