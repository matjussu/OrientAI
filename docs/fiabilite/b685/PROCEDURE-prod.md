# B685 : procédure de mise en prod et de retour arrière (ordre 2026-11-24-1805)

**Jouée le 25/11 : en prod à 08h38 (fusion `21a18aa8`, déploiement `ec99a5ef`), témoins verts**
(`results/demo/2026-11-25-b685-prod-temoins/RAPPORT.md`). Le check GitHub rouge (job non démarré, facturation) a été
soumis à Matteo, qui a répondu « Fusionner ».

Tout geste de prod se fait sur la phrase de Matteo (section 6), tapée dans le terminal de Claudette 2. Mesure et
conception : `MESURE.md` (ce dossier).

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Ce que le lot change

- **Code seul, hors de `src/v2`** : `src/api/flux_mistral.py` (nouveau), `src/api/flux_scaleway.py` (points
  d'accroche, comportement de Scaleway inchangé), `src/api/cerveau.py` (bascule collante, leviers, journal, `/health`),
  `src/api/v2.py` (transport posé sous le SDK de Mistral). `src_v2_sha` inchangé, celui de la prod : **ce6cfdaf490a**
  (B589, #355, en prod depuis le 25/11 à 00h00, déploiement c51888e4 ; avant : 6a1d911a1be7) ; aucune base, aucune
  variable, aucun prompt, rien côté site.
- Effet en prod, sous `ORIENTIA_CERVEAU=mistral` et `ORIENTIA_CERVEAU_SECOURS=scaleway` (les variables du 24/11) :
  chaque appel au cerveau chez Mistral passe en flux ; muet 15 s, sous 1 548 caractères sur 20 s de temps actif ou sous
  2 322 sur 60 s réelles, il bascule chez Scaleway, et le reste du tour y va directement.
- **Changement observable chez Scaleway aussi** (relecture du 24/11, point 4) : un morceau de flux illisible (JSON
  invalide, valeur qui n'est pas un objet) fait maintenant basculer chez Mistral, au lieu de couper le tour par une
  erreur ; une ligne `data:` vide est ignorée. Après la raison de fin, plus aucun contrôle ne juge la réponse.

## 1. Avant (lecture seule et gratuit, sauf l'éclaireur)

1. Suite locale complète verte sur la tête finale, par paquets sous `/tmp/clairiere-lourd.lock` et sous garde à
   10 240 Mo (traces : `~/projets/_orientai-ref/suite685-b685-2026-11-24/`). Verte sur a4234a20 le 24/11 ; après la
   fusion de `main` (B589, 005b667e) dans la branche, C6 rejoué sur git archive de 64554de8 : ce6cfdaf490a, égal au
   même calcul sur main (témoin), à `ATTENDU_V2W` et à `docs/prod/empreintes_attendues.json` ; suite rejouée sur
   64554de8 (passe 3).
2. Relecture indépendante du diff (lancée par Jarvis), points traités.
3. Éclaireur : 3 tours réels en local sur le nouveau chemin (go de Jarvis, plafond 0,30 USD). Témoin attendu : chaque
   appel à Mistral porte `premier_octet_s` et, s'il dure plus de 20 s, `fenetre_min_car` ; aucune bascule si Mistral
   répond normalement ; réponses lisibles.
4. État relevé au geste : `/health` (`src_v2_sha` ce6cfdaf490a, cerveau actif mistral, secours scaleway), déploiement
   actif (`railway deployment list $P --json`, noté comme ancre), PR MERGEABLE, dépôt PRIVATE, aucun tour en cours,
   hors des minutes :15 à :35 (canary à :23), `df /mnt/c` au-dessus de 10 Go.

## 2. Le geste

1. `gh pr ready <PR>` puis `gh pr checks <PR>` lu (CI arrêtée jusqu'au 01/12 : un job non démarré est noté tel quel,
   la suite locale du §1 en tient lieu sur décision de Jarvis), puis
   `gh pr merge <PR> --merge --match-head-commit <sha COMPLET de la tête>`. Si le garde-fou refuse : `order-blocked`.
2. `railway deployment list $P --json` : SKIPPED attendu ; sinon attendre SUCCESS et passer au 3.
3. `railway up` depuis le commit de fusion, par `git archive` dans un dossier jetable (même commande que
   `docs/couverture/fiches_justes/PROCEDURE-prod.md`, section 3.3 ; témoin avant envoi : `sha_src_v2($D/src/v2)` =
   ce6cfdaf490a, et `$D/src/api/flux_mistral.py` présent), chemin ABSOLU.
4. `railway deployment list $P --json` jusqu'à SUCCESS. Un build en échec laisse l'ancre servir.

## 3. Témoins après déploiement

1. `/health` : `cerveau.actif` mistral, `silence_s` 15, `debit` = `{"jetons_s": 20.0, "fenetre_s": 20.0,
   "caracteres_min": 1548, "reel": {"jetons_s": 10.0, "fenetre_s": 60.0, "caracteres_min": 2322}}`, `secours` scaleway avec `silence_s` 15, `anomalie` et `sabotage` nuls ; `src_v2_sha`
   ce6cfdaf490a.
2. Canary local (`scripts/prod/canary_health.py`) : vert.
3. Un tour réel (plafond 0,10 USD, sur go de Jarvis) : ligne de journal (`railway logs $P --json -n 200`), `appels[]`
   chez Mistral avec `premier_octet_s` renseigné : c'est le témoin que le chemin en flux sert vraiment, la variable seule
   ne prouve rien. Réponse affichée sur le site.
4. Rien ne témoigne de la bascule en prod sans un Mistral lent : elle est prouvée par les tests
   (`tests/api/test_flux_mistral.py`, leviers `silence_mistral_ignore`, `lenteur_ignoree`, `bascule_non_collante`).

## 4. Surveillance

Elle continue dans `docs/prod/PROCEDURE-cerveau-mistral.md`, section 6, avec en plus le comptage à part des bascules
pour lenteur et pour silence (B706).

## 5. Retour arrière (NON joué)

- **Sans code, un déploiement** : retirer `ORIENTIA_CERVEAU_SECOURS` (variable posée à vide avec `--skip-deploys`, comme
  au 5 de `docs/prod/PROCEDURE-cerveau-mistral.md` ; commande exacte non jouée, à relever au moment, puis « Redeploy »
  du déploiement actif par Matteo) rend le client d'avant, sans flux chez Mistral, MAIS aussi sans secours
  Scaleway (garantie B4) : le canary rougit (`exige_secours`). Levier d'urgence seulement.
- **Voie propre** : sur `main` à jour, `git revert -m 1 <fusion>`, PR annoncée au peer, fusion sur go, puis `railway up`
  du commit de revert. Témoins : SUCCESS ; `/health` redonne `silence_s` null sans bloc `debit` ; le secours Scaleway sur
  les 429 et 5xx reste en place.

## 6. La phrase de Matteo

Une seule phrase, tapée dans le terminal de Claudette 2, après le §1 vert ; elle tient lieu de merge-approval :

« J'autorise Claudette 2 à mettre en prod B685 : passer la PR #356 en prête et la fusionner à sa tête vérifiée, déployer
le commit de la fusion avec la commande railway up de la procédure si Railway saute le déploiement, et jouer les témoins
jusqu'à 0,10 USD. »

## 7. Non établi

- Que Railway saute le déploiement de la fusion : supposé d'après les déploiements du 24/11 (SKIPPED sur 005b667e,
  0e86132e, 839ad821) ; relu au geste.
- La bascule réelle en prod : elle n'a lieu que si Mistral est lent ou muet au moment d'un tour ; prouvée par les tests.
