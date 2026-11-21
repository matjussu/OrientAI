# Lot A après prépa : état (21/11/2026, reprise après la coupure de quota)

Ordre 2026-11-21-1235 (Jarvis). Fichier tenu par Claudette 1 pour qu'une session suivante reparte sans contexte.

## Reprise de la mise en prod (prévue le 22/11 au matin, Matteo 15900) : ce qu'une session neuve doit faire

- Branche `docs/apres-prepa-lot-a`, worktree `~/projets/OrientIA-wt-apres-prepa`, **PR #347** (brouillon, MERGEABLE au
  21/11 selon Jarvis). Tête finale : voir le dernier commit de la branche (`git log -1 origin/docs/apres-prepa-lot-a`) ;
  **rien sous `src/` ni `tests/` n'a changé depuis 701aa07e**, où la suite locale complète est verte (335 fichiers,
  6 695 verts, 0 échec) : à revérifier par `git diff --stat 701aa07e <tête> -- src tests` (vide attendu ; sinon la suite
  se rejoue).
- Empreinte : **`src_v2_sha` 48e853905c25** (git archive de 5236f4c6), dans `ATTENDU_V2W` (`src/api/v2.py`) et
  `docs/prod/empreintes_attendues.json` ; base 6c6761484548 / 32ea3ed05ef4, prompt b76f2e49189e, corpus 1c66a8112920,
  inchangés. Code seul : aucune base, aucune variable.
- Procédure : **`docs/catalogue/apres-prepa/PROCEDURE-prod-lot-a.md`**, à suivre section par section, chaque témoin
  avant le geste suivant. Ancre de retour : déploiement **0688b624-f8e4-4565-9e2e-84d7c088baa5** (à relire au geste).
- Phrase de Matteo (section 8), à taper par lui dans le terminal de Claudette 1 : « J'autorise Claudette 1 à mettre en
  prod le lot A après prépa : passer la PR #347 en prête et la fusionner à sa tête vérifiée, puis, si Railway saute le
  déploiement, déployer le commit de la fusion avec la commande railway up qu'elle a préparée, et jouer les témoins
  jusqu'à 0,40 USD ».
- Témoins (section 6.3) : `docs/catalogue/apres-prepa/lanceurs/temoins_prod_lot_a.py` (écrit, non joué), VERSION v2w,
  ENTREE_MAX 9 501 (`results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json`), plafond 0,40 USD, arrêt au
  premier rouge ; discriminance : `lanceurs/TEMOINS-discriminance.md`.
- À relire au geste (section 1 de la procédure) : `/health` de la prod (v2w, d496e341b0b5) ; le déploiement actif ; les
  noms des variables (`ORIENTIA_BASE_C_PATH` sur `base_c_20261119_v3b/`) ; `main` ancêtre de la tête ; la PR MERGEABLE
  et le dépôt PRIVATE ; aucun tour en cours ; l'heure hors de :15 à :35 ; `df -m /mnt/c` au-dessus de 10 Go.
- Après : rapport de témoins dans `results/demo/<date>-lot-a-prod-temoins/`, ping à Jarvis ; `main` mis à jour
  (le canary lit `docs/prod/empreintes_attendues.json` de `main`).

## Où en est le lot

- Branche `docs/apres-prepa-lot-a`, worktree `~/projets/OrientIA-wt-apres-prepa`, PR brouillon #347 vers `main`.
- Conception validée (`CONCEPTION-lot-a.md`), construction faite, trois tours de relecture indépendante soldés
  (`lot-a/relecture/` à `relecture-4/`, constats dans `~/projets/_orientai-ref/apres-prepa-lot-a-2026-11-21/constats/`),
  tête validée par Jarvis.
- Tête du banc : `5e0053a8` (recalage d'un test périmé, `test_r7_dauphine_et_prepa_d1`) ; `src_v2_sha` **88c1654a0a71**
  (C6, `git archive` de 997241a4, `src/v2` inchangé depuis), posé dans `ATTENDU_V2W` et `docs/prod/empreintes_attendues.json`.
- Suite locale complète : 1re passe sur 5bf72d33 rouge au 215e fichier (test périmé, recalé) ; 2e passe lancée le 21/11
  vers 16h20 sur 5e0053a8. Avant elle, les 9 fichiers qui touchent aux prépas, joués seuls : 487 verts.

## Banc éclaireur : joué le 21/11 (18h07 à 18h30), lu

- `results/multiversion/2026-11-21_apres_prepa_lot_a/LECTURE.md` : 7 conformes, 5 partiels (erreurs du modèle sur des
  sorties justes), 0 échec ; 0,4192 USD facturés sur 1,50 ; ENTREE_MAX du lot 9 501.
- Suite locale complète verte sur 5e0053a8 (335 fichiers, 6 691 verts, 0 échec).
- Retouches après le banc (Q04 à Q07, commit 5236f4c6), C6 `src_v2_sha` **48e853905c25** ; suite complète verte sur
  701aa07e (335 fichiers, 6 695 verts) ; rejeu de Q04 à Q07 lu (LECTURE.md, section finale) : Q04, Q05, Q07 corrigés,
  Q06 non (modèle) ; 0,6003 USD facturés au total sur 1,50.
- Reste : la décision de Jarvis et Matteo sur la mise en prod (code seul, `PROCEDURE-prod-lot-a.md`).

## Ce qui restait avant le banc, dans l'ordre (fait)

1. Résultat de la suite complète sur 5e0053a8 (journal : scratchpad de la session, `suite_finale2/suite_locale.log`) ;
   ping à Jarvis. Rouge ou coupée : ping, pas de banc.
2. Verte : inscrire le banc `apres_prepa_lot_a` dans `src/eval/multiversion/lanceur.py` (`BANCS`, `BANCS_SHA` :
   `docs/catalogue/apres-prepa/banc/banc_lot_a.json`, sha **c1f5da68e6d3**) et `__main__.py` (`choices`) ; rejouer
   `tests/eval_multiversion/` ; commit étroit.
3. Écrire `results/multiversion/<date>_apres_prepa_lot_a/REGLE.md` avant le 1er tour, puis
   `docs/catalogue/apres-prepa/banc/jouer_banc_lot_a.sh <base servie> <tag>` : 12 questions, plafond dur 1,50 USD (go de
   Jarvis du 21/11, enveloppe vue par Matteo 15876), arrêt après APL-Q01 si la chaîne du lot manque dans `suites`,
   code et base en local, aucune requête vers la prod. Base servie : `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite`
   (`6c6761484548`, en lecture seule, `chmod a-w`).
4. `entree_max.py` sur le `.jsonl` ; `LECTURE.md` : par question, conforme ou non (chaîne citée, places avec leur
   source, aucune somme entre regroupements, aucun taux ; H1 et H2 sans détail inventé), phrase de Claire citée, coût
   réel, coût moyen d'un tour comparé au banc de la couche 1 (0,506 USD facturés pour 10, conversation la plus chère
   0,103), et ce que Claire reprend mal quand l'outil dit juste. Ping `banc-lu`.
5. Mise en prod, code seul, sur go de Matteo seulement : `PROCEDURE-prod-lot-a.md`.

## À ne pas oublier

- `wt-vitesse2` et ses fichiers non suivis sont à Claudette 2 : n'y rien toucher.
- Machine partagée : verrou `/tmp/clairiere-lourd.lock`, garde disque de la suite à 10 240 Mo ; ne rien supprimer
  hors du scratchpad.
- Backlog du lot : B600 à B629 (`docs/couverture/BACKLOG.md`).
