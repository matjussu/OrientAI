# B589, part réservée : procédure de mise en prod et de retour arrière (ordre 2026-11-24-1805, option A)

Écrite le 24/11, avant tout geste, sur le modèle de `docs/couverture/fiches_justes/PROCEDURE-prod.md` (moteur seul : le
site ne change pas). Tout geste de prod se fait sur la phrase de Matteo (section 5), tapée dans le terminal de
Claudette 1.

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"` (recopié de la procédure du lot fiches
justes ; à relire au geste).

## 0. Ce que le lot change

Moteur seul, code seul : `src/v2/ecoles.py` et `src/v2/outils.py` (part réservée sous `chercher_formations` tronquée),
`src/api/v2.py` (`ATTENDU_V2W`), `docs/prod/empreintes_attendues.json`. `src_v2_sha` **ce6cfdaf490a** (C6 sur git
archive de 41614cb4 ; avant 6a1d911a1be7 en prod). Aucune base, aucune variable, aucun prompt ; catalogue d'outils
identique à l'octet (`test_catalogue_inchange_a_l_octet`) ; sortie de `chercher_connaissance` identique à main à l'octet
(RENDUS-3.md).

## 1. Avant (lecture seule et gratuit)

1. Suite complète verte (`SUITE.md`) et banc de Q08 lu (`banc/REGLE-banc.md`, go de Matteo 16018).
2. `main` ancêtre de la tête de la PR ; sinon fusion de `main` dans la branche, annoncée au peer avant, et si
   `git diff <ancienne tête>..<nouvelle> -- src/v2` n'est pas vide, C6 rejoué.
3. Témoin hors ligne prouvé discriminant : `temoin_prod.py` ROUGE sur les corps calculés par le code de main 0e86132e
   (5 critères sur 8), VERT sur la branche (`sondes/temoin_main.txt`, `sondes/temoin_branche.txt`).
4. État relevé au geste : `/health` (`v2.src_v2_sha` 6a1d911a1be7, `base_sha_fichier` 6c6761484548, cerveau),
   déploiement actif (`railway deployment list $P --json`, noté comme ancre), PR MERGEABLE, dépôt PRIVATE, aucun tour en
   cours, hors des minutes :15 à :35 (canary à :23), `df /mnt/c` au-dessus de 10 Go.

## 2. Moteur

1. `gh pr ready 355` puis `gh pr merge 355 --merge --match-head-commit <sha COMPLET de la tête>`. Si le garde-fou refuse :
   `order-blocked`, pas de contournement.
2. `railway deployment list $P --json` : SKIPPED attendu (constaté du 12/11 au 24/11) ; sinon attendre SUCCESS et passer
   au 4.
3. `railway up` depuis le commit de fusion, commande du §3.3 de la procédure du lot fiches justes (dossier jetable
   `git archive` des chemins COPY du Dockerfile ; témoin avant envoi : `sha_src_v2($D/src/v2)` == ce6cfdaf490a ; chemin
   ABSOLU).
4. `railway deployment list $P --json` jusqu'à SUCCESS. Un build en échec laisse l'ancre servir : rien à défaire.

## 3. Témoins après déploiement

1. `/health` et `GET /v2/recherche?domaines=arts&types=dn_made,dna,ecole_art,titre_pro&limite=10` (bearer, aucun modèle),
   corps enregistrés, puis `python docs/couverture/fiches_recherche/temoin_prod.py <recherche.json> <health.json>` : VERT.
2. Canary local (`scripts/prod/canary_health.py`) : vert.
3. Un tour réel, V3B-Q08 (« Une école de design avec un diplôme reconnu par l'État, ça existe ? »), plafond 0,10 USD,
   sur go de Jarvis : réponse lue en entier, présence du bloc dans la trace si le modèle fait une recherche tronquée ;
   ligne de journal du tour (`railway logs $P --json -n 200`).

## 4. Retour arrière (NON joué)

Hors des minutes :15 à :35. Railway retire l'ancien déploiement dès le succès du nouveau : la voie sûre est le revert.
Sur `main` à jour, `git revert -m 1 <fusion>`, PR annoncée au peer, fusion sur go, puis `railway up` du commit de
revert (témoin avant envoi : `sha_src_v2` = 6a1d911a1be7). Témoins : SUCCESS ; `temoin_prod.py` redevient ROUGE ;
`/health` redonne 6a1d911a1be7. Aucune base ni variable à toucher.

## 5. La phrase de Matteo

« J'autorise Claudette 1 à mettre en prod B589 (part réservée) : passer la PR #355 en prête et la fusionner à sa tête
vérifiée, déployer le commit de la fusion avec la commande railway up de la procédure si Railway saute le déploiement,
et jouer les témoins jusqu'à 0,10 USD. »

## 6. Non établi

- Que Railway saute le déploiement de la fusion : supposé d'après les 12/11 à 24/11 ; relu au geste.
- L'effet sur Claire : mesuré seulement par le banc de Q08 (2 passages) et le tour réel du §3.3.
- `P` : recopié de la procédure du lot fiches justes, non relu dans Railway pour ce lot.
