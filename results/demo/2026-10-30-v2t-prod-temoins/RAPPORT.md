# v2t en prod : témoins après déploiement, 30/10/2026

Ordre 2026-10-30-1840 (Jarvis, go de Matteo 13908), procédure `docs/prod/PROCEDURE-prod-v2t.md`, section 6. Gestes du
§5 faits par Jarvis (Matteo 13912, après le refus du classifieur côté Claudette 1) : variable
`ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite` en `--skip-deploys` à 19h05:2x, puis
fusion de #303 à 19h05:36, **merge 2a48941f39cfc2c6d0328457f29ca472c314b220** (`--match-head-commit` 807d2300).

## Déploiement

Railway **e244b5f1-aad7-40e8-9768-0143f8fc5ac7**, commit 2a48941f : WAITING 18:06:10Z, INITIALIZING 18:10:18Z,
BUILDING 18:10:35Z, DEPLOYING 18:11:24Z, **SUCCESS 18:11:42Z** (19h11 Paris). Avant : 25405886 (fd45fc21, v2s).

## Témoins (tous VERTS), 0,360282 USD sur 0,75

| § | Témoin | Résultat |
|---|---|---|
| 6.1 | `/health` (18:11:51Z, `health_apres_deploiement.json`) contre `docs/prod/empreintes_attendues.json` de `main` | 9 clés sur 9, 0 écart : v2t, f9853139b994, 8c50fd5d2442, 2e86c1b31161 / 47892be34907, feb4fb4806ed, `ok` true ; cerveau Scaleway, secours Mistral, `silence_s` 15.0, `anomalie` et `sabotage` null ; `mistral_cle` actif, ok |
| 6.2 | `temoins_filets.py sante` ; `meta.commitHash` | VERT ; 2a48941f39cf (= fusion) |
| 6.3 | canary (`workflow_dispatch`, run 41104829315) | success sur 2a48941f |
| 6.4 | Q1 « Que faire après la L1 MIDO de Dauphine ? » | VERT, 37,8 s, 0,155580 USD, 5 appels Scaleway ; « Mathématiques-Économie » présent ; aucun métier |
| 6.4 | Q6 « Combien de places en M1 MIAGE à Dauphine ? » | VERT, 7,3 s, 0,070257 USD, 3 appels ; « 80 places » (selon l'université) à côté de 48 et 24 de MonMaster |
| 6.4 | E12 « La licence sciences des organisations de Dauphine, c'est sélectif ? » | VERT, 42,7 s, 0,134445 USD, 4 appels ; « Campus de Londres : 80 places, 20 % » |
| 6.5 | `temoins_prod.py lignes` (`lignes.txt`) ; `temoins_filets.py lignes` (`lignes_filets.txt`) | 3 sur 3 VERTS : une ligne par tour, v2t, secours « aucun », tous les appels Scaleway, 1er appel 8 652 à 8 655 jetons (seuil 9 000) ; `garde_rendu` présent, premiers octets 0,24 à 0,99 s |
| 6.6 | `/health` après les tours | conforme (0 écart) |

Contrôle à sec de `lignes` AVANT les tours (gratuit), sur les lignes du rejeu court mises au format Railway : 5 sur 5
VERTS sur le 1er rejeu ; témoin positif sur `tours_q8bis.json` : ROUGE sur Q8 (« secours brouillon », appel coupé par
`ReadTimeout`), les 4 autres VERTS.

## Relecture (6.6)

- Réponses relues en entier contre la recette : Q6 et E12, mêmes chiffres des deux côtés (comparaison des nombres, aucun
  chiffre de la prod absent de la recette). Q1 : même chaîne L2, L3, masters ; la partie « Hors Dauphine » de la
  recette (masters compatibles) réduite à une phrase sur MonMaster.
- Fiche d'une L2 du site par la route du front (`GET /v2/fiches?ids=univ:df136697919`, L2 Mathématiques-Informatique,
  `fiche_l2_mido.json`) : 200, bloc `selon_universite` présent (programme, etc.). **Le bouton « Voir sur le site de
  Dauphine » dans le front de prod n'a PAS été ouvert par Claudette 1** (pas de navigateur dans ce geste) : à faire par
  Jarvis ou Matteo.
- Observation, non établie : la fiche `univ:d01537c23db` « Mathématiques-Économie - 2e année de Licence » porte le lien
  `.../licences/mathematiques/l2-mathematiques-appliquees`, page lue à la profondeur 1 depuis la L1
  (`docs/universites/dauphine/question_type_l1_mido.json`) ; nom et lien à confronter sur le site (BACKLOG B337).

## Rouge vu par Jarvis dans le front de prod (19h14), corrigé côté front

- Témoin de Jarvis sur clairiere.eu (Chrome), « Que faire après la L1 MIDO de Dauphine ? », tour **2e125c84** (ligne de
  journal 18:14:06Z : v2t, secours **brouillon**, 8 outils, 0,220685 USD) : texte servi avec les identifiants bruts à UN
  crochet (« Mathématiques-Informatique [univ:df136697919] », « MIAGE [univ:d5f50495be4] ») et aucune carte du site ;
  fond juste. Le témoin K-T7 de la recette cherchait `[[univ:` et ne voyait pas cette forme.
- Cause (lue dans le code ; texte du tour non tracé) : les outils présentent les fiches sous la forme `[id]`
  (`src/v2/outils.py` 1036, 1213, 1354, 2149) ; le modèle l'a recopiée au lieu de `[[id]]`. Le back ne désigne que
  `[[...]]` (`designation.py`), donc pas de carte ; le front retirait ces restes pour psup, psup_app et mm
  (`corps.ts:37`, mesure du 16/10), pas pour `univ`. Fréquence : 1 tour sur 326 réponses rendues de la recette v2t et des
  références v2s (V-INF-07, v2s, psup et mm), 0 sur les 8 tours du rejeu et des témoins. Rôle du secours brouillon :
  supposé, non établi.
- Décision de Jarvis : pas de retour arrière. Correctif front OrientAI_Platform **#120** (`fix/identifiants-univ-texte`,
  a6fa992) : `univ` dans le motif, test sur le texte réel, rouge sur `main` 890553b, vert avec le correctif, CI 4 sur 4.
  Fusion et témoin Chrome : Jarvis. Fond côté back (cartes retrouvées) : BACKLOG B336.

## Mémoire du service

`railway metrics --memory --since 1h` à 18:20Z environ : actuelle et pic **841 Mo** (limite 24 576 Mo, 3,4 %), après
le dépôt SFTP (762 Mo à 17:50Z), le déploiement et les 3 tours. v2s le 29/10 : 800 Mo à 16:41Z. Pas de hausse
au-delà de ce qui était attendu (supposé : même ordre que la v2s, base de même taille) ; à relire demain au repos.

## Dépense du geste

Rejeu court 0,786381 + témoins 0,360282 = **1,146663 USD**.
