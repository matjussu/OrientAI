# Inversion du cerveau en prod : Mistral gardé (décision de Matteo 15986) : Mistral principal, Scaleway en secours (24/11/2026)

Ordre 2026-11-24-0720 (avenant de Jarvis) ; phrase de Matteo dans la session de Claudette 2, 24/11 à 12h01 Paris ;
procédure `docs/prod/PROCEDURE-cerveau-mistral.md`. Mise en prod depuis le terminal de Claudette 2.

## Journal du geste (heures de Paris)

| Heure | Geste | Témoin |
|---|---|---|
| 12h01:58 | Relevés d'avant | /health v2w, 48e853905c25, cerveau scaleway, anomalie nulle ; aucun tour en cours (0 ligne `/v2/answer/stream` dans les 300 dernières du journal de d8f208f8) ; ancre de retour **d8f208f8-94a2-478e-81af-7ce316aa6d6e** ; `gh pr checks` #350 et #351 : rouges = jobs non démarrés (0 étape, annotation de facturation GitHub) |
| 12h02:45 | Fusion de #350 à la tête 8fb39064 | commit de fusion **0289e080** |
| 12h03:13 | Base de #351 vers `main` par `gh api -X PATCH` (relue : main, tête 0b4a17aa, MERGEABLE), fusion à la tête 0b4a17aa | commit de fusion **1b9f37f4** ; **`git diff --quiet 0b4a17aa origin/main` : vide** (main = la tête de la suite complète) |
| 12h03 | `ORIENTIA_CERVEAU_SECOURS=scaleway`, puis `ORIENTIA_CERVEAU=mistral`, `--skip-deploys` | relues ; fusions SKIPPED chez Railway (bca782a2, 260c0e56, « CI check suite failed ») |
| 12h03 | Contexte `git archive` de 1b9f37f4, chemins COPY du Dockerfile, 16 Mo | `sha_src_v2` du contexte = **48e853905c25** avant l'envoi |
| 12h03:57 à 12h05:16 | `railway up` | déploiement **68cdc6c8-ecd9-4d86-8918-ea842fccd1bb** SUCCESS, serveur démarré à 11h05:16Z |
| 12h05:33 | /health | v2w, 48e853905c25, b76f2e49189e, 6c6761484548 ; **cerveau actif mistral (zai-glm-5-3), secours {scaleway, glm-5.3, api.scaleway.ai, silence_s 15}, silence_s null, anomalie et sabotage nuls** ; vérificateur observation, échéance 210 s ; mistral_cle ok. Une lecture pendant le démarrage n'avait pas de bloc v2, la suivante était conforme |
| 12h05 | Canary local `scripts/prod/canary_health.py` | VERT (exige un secours) |
| 12h06 à 12h12 | 3 tours témoins | ci-dessous, 0,0991 USD |
| 12h13:34 | Fusion de OrientAI_Platform #195 (Confidentialité) | commit de fusion 5045ae81 |

## Les trois tours (`temoins_prod_cerveau.py`, à côté)

| Tour | Durée | Coût (tarif plein) | Verdict | Appels au cerveau |
|---|---|---|---|---|
| bts_info (recherche) | **199,67 s** | 0,0199 | **ROUGE : secours de l'échéance** (« Je n'ai pas pu terminer ma réponse à temps ») | Mistral 171,03 s (entrée 9 300, cache 0, sortie 1 486, tool_calls) ; Mistral 36,77 s **ReadTimeout** |
| licence_droit (recherche) | 71,21 s | 0,0487 | VERT | Mistral 5,85 s (cache 9 152) ; 21,89 s (cache 9 216) ; 45,44 s (sortie 710, cache 0, stop) |
| sans_recherche | 6,60 s | 0,0305 | VERT | Mistral 0,92 s (cache 9 152) ; 4,86 s (sortie 629, stop) |
| bts_info, 4e témoin lourd (oui de Matteo 15979, 12h41) | **132,64 s** | 0,1304 | VERT au script, **au-delà de 120 s** | Mistral 70,41 s (entrée 9 300, cache 0, sortie 13 466 dont 13 111 de raisonnement) ; 66,82 s (entrée 7 527, cache 0, sortie 10 730 dont 9 937 de raisonnement) |

Lecture :
- Tour 1 : environ 8,7 jetons par seconde au 1er appel, contre 183 pour GLM chez Mistral à l'analyse du 05/11.
  Aucune bascule, conforme à P1 : une lenteur n'est ni un refus ni un silence (B685, le cas s'est produit en vrai).
- Tour 2 : environ 16 jetons par seconde au dernier appel, encore lent. Tour 3 : environ 130, normal, mais un tour sans
  recherche ne mesure pas un tour lourd.
- **Décision de Jarvis** (règle posée avant les tours 2 et 3, complétée avant le 3) : Mistral gardé, sous la
  surveillance de la semaine (procédure, section 6), **état de départ : 1 échéance sur 3 tours**. Un 4e témoin lourd
  (bts_info, environ 0,05 USD) est prévu vers 15h, sur un oui de Matteo : la phrase de Matteo couvrait trois tours.

## Retour arrière (inchangé, procédure section 5)

`ORIENTIA_CERVEAU=scaleway --skip-deploys`, retrait de `ORIENTIA_CERVEAU_SECOURS` (sous Scaleway, la valeur `scaleway`
lève une anomalie), puis « Redeploy » de 68cdc6c8 par Matteo ; revert de #195 le même jour.

## Après le 4e témoin (12h41 à 12h45)

- 132,6 s : au-delà de la règle de 120 s alors posée. Mistral n'était **pas** lent (environ 190 jetons par seconde) : GLM a
  raisonné 23 000 jetons, contre 1 380 au 1er appel du tour 1 pour la même question ; cache nul sur les deux appels.
- Retour préparé sans redéploiement à 12h44 (`ORIENTIA_CERVEAU=scaleway`, `ORIENTIA_CERVEAU_SECOURS` vide), puis
  **suspendu par Jarvis** : le seuil de 120 s sur un seul tour était mal calibré (p90 de la prod Scaleway : 130,4 s).
  Décision posée à Matteo. **Les variables ne disent pas ce qui est servi** : procédure, section 5 bis.
- Total des 4 témoins : 0,2294 USD (plafond 0,30). Réponses intégrales : `REPONSES.md` (moteur appelé en direct, rendu
  du site non vu).
- Cache : le 1er appel d'un tour n'a son cache que si le tour précédent date de quelques minutes (B683) ; prix réaliste
  avec un trafic clairsemé, 0,074 USD par question. Défauts de fond relevés par Jarvis dans la réponse du tour 4 : B703
  (source fidèle, « grade de licence » perdu) et B704 (l'outil oublie 35 BTS SIO publics sans coût).

## Décision (12h58)

**Matteo (15986) : on reste sur Mistral.** Aucun Redeploy. Variables remises à l'état servi à 12h58 (`ORIENTIA_CERVEAU=mistral`,
`ORIENTIA_CERVEAU_SECOURS=scaleway`, `--skip-deploys`), relues ; /health : actif mistral, secours scaleway, anomalie nulle,
48e853905c25 ; canary VERT. Le 4e témoin sort de la règle : le seuil de 120 s sur un seul tour était mal calibré (Jarvis),
la décision est revenue à Matteo. Surveillance de la semaine : **1 échéance sur 4**, plus le coût réel par tour (cache).
