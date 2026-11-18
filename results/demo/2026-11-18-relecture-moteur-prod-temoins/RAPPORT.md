# Moteur de la relecture de la prod en prod (18/11/2026) : témoins

Ordre 2026-11-17-2011. Procédure : `docs/catalogue/revue/PROCEDURE-prod-moteur-relecture.md`. Autorisation de Matteo
(Telegram 15724, 18/11 11h05, « go prod moteur je te donne l'autorisation total »), phrase unique relayée par Jarvis et
tapée dans le terminal de Claudette 1. Gestes joués par Claudette 1.

## Gestes

| Heure (Paris) | Geste | Témoin |
|---|---|---|
| 11h05 | État du §1 relevé | prod v2w 370fa0340033, base 0cf2d76283bc / 03cf2b976d58, corpus 7f55d16cf496, mémoire on ; ancre **25d78a57** SUCCESS ; `ORIENTIA_BASE_C_PATH` sur `base_c_20261117_train1/`, aucun levier ; `main` ancêtre de 720be42e ; PR MERGEABLE ; dépôt PRIVATE ; aucun tour en cours (journal des 10 dernières minutes) |
| 11h06 | `gh pr ready 341`, `gh pr merge 341 --merge --match-head-commit 720be42e722401fb9cf5a64564af25abdf21dcc6` | fusion **2848e7b77d99ecc3b6872bc167c71de7a19e4146** |
| 11h06 | Déploiement de la fusion par Railway | 03d4428d **SKIPPED** (attendu) |
| 11h08 | `railway up` depuis `git archive` de la fusion (chemins du Dockerfile) | copie : src_v2_sha 1764dbaf231a ; déploiement **7ef728e7-4cf5-42ff-b2ae-aac995eafdbe** SUCCESS à 11h09 |

## Témoins (section 6)

1. `/health` (11h09) : v2w, src_v2_sha **1764dbaf231a**, prompt b76f2e49189e, base 0cf2d76283bc / 03cf2b976d58, corpus
   7f55d16cf496, `ok` true ; cerveau Scaleway, secours Mistral, anomalie et sabotage null ; vérificateur observation,
   échéance 210 s ; mémoire on, effective, secret ; `mistral_cle` actif. **Conforme.**
2. Canary : le run GitHub n'a pas démarré (« recent account payments have failed », comme les 12/11, 15/11 et le run de
   04h29 ce matin) ; contrôle local `scripts/prod/canary_health.py` : **VERT**, empreintes conformes.
3. Trois tours réels (`tours.json`) : **VERTS**, 0,327604 USD au total (plafond 0,40), `/health` conforme après.

   | Tour | Latence | Coût | Ce que la réponse dit |
   |---|---|---|---|
   | alternance (psup:9555, INFN Paris) | 17,2 s | 0,0737 USD | aucune entrée en apprentissage rattachée à l'INFN, « ne prouve pas qu'il n'en propose pas », le même BTS en apprentissage dans d'autres établissements de Paris (5 listés). Avant : « oui » par la commune (B467) |
   | comparer_prix | 30,9 s | 0,1038 USD | « gratuit pour l'apprenti », article L6211-1 ; coût de la voie scolaire de la Croix-Rouge « non publié dans mes sources » |
   | las (Lorient) | 63,9 s | 0,1502 USD | la LAS distinguée de la licence de même nom (places, taux, volet santé), réforme 2027 citée comme annoncée sans texte publié |

4. Lignes de journal (`lignes_temoins.jsonl`, les 3 conversations) : **VERTES**. v2w, secours « aucun », tous les appels
   chez Scaleway (3, 4, 4), 1er appel à **9 292, 9 308 et 9 303 jetons** (train 1 : 9 240 à 9 247).
5. Réponses relues en entier (ci-dessous).

## Ce que la relecture des réponses montre

- **comparer_prix** : ma question nommait la Croix-Rouge de Limoges sans dire « apprentissage » ; le modèle a comparé
  la version en apprentissage de la même école (psup_app:44255, gratuite) et dit que le coût de la voie scolaire
  (psup:25090, coût non disponible en base) n'est pas publié. Réponse juste. Le témoin « gratuit » est honnête, mais il
  n'a pas mis face à face une formation gratuite et une formation payante.
- **Définition du taux d'accès** : tours 1 et 3, « part des candidats qui ont reçu une proposition » (39 %, 99 %). C'est
  M9, connu : la définition fausse est dans la base servie (corrigée par la PR B, non servie) et dans la consigne v11
  (ligne 24, lot de consigne). Ce n'est pas un effet de ce déploiement.
- Tiret long dans les réponses 1 et 3 : B474, point de forme du modèle, connu.
- **Marge du 1er appel** : +55 jetons environ par rapport au train 1, cohérent avec les 151 caractères ajoutés au
  catalogue d'outils (procédure, section 9). Plus haut mesuré : 9 308, seuil du témoin 9 400 : **92 jetons de marge**
  (B473).

## Retour arrière (non joué)

« Redeploy » de 25d78a57 par Matteo au tableau de bord Railway (aucune variable à remettre), puis revert de 2848e7b7 sur
`main` par une PR annoncée au peer.
