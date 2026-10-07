# Mise en prod de la v0.6 (v2i) : procédure préparée, puis exécutée le 07/10/2026 (go de Matteo 11753)

**Exécutée** : #237 `e02ee893` (déploiement `3990783a` SKIPPED) ; #238 `e22929fc` ; déploiement Railway `f5a6a405`
SUCCESS ; `/health` public sans écart ; canary run 37633041068 vert ; 3 tours réels verts. Écart à la procédure : le
retour Railway au déploiement précédent (section 6.1) n'est plus disponible, Railway a retiré `8e7d565c` ; le retour
arrière est le revert seul (6.2). Détail : REPRISE, entrée du 07/10 à 15h59.

Demandée par Jarvis (07/10, après sa relecture du rebanc) : préparer sans rien exécuter, en attendant le go de Matteo.
Chaque geste se fait sur go nommé ; aucun ne se fait parce que ce document existe. Procédure F4 des lots précédents
(`docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md` section 4, entrée REPRISE du 05/10 20h52).

## 0. État relevé le 07/10 (lecture seule)

| Fait | Valeur | Mesure |
|---|---|---|
| Prod | v2h, `src_v2_sha 1bcaad534375`, prompt `380505e5c9ff`, base `c44cb994d85e` | `GET /health` |
| Variable `ORIENTIA_V2_VERSION` | **absente** (la version vient du code : v2i par défaut après le merge) | `railway variables --json`, noms seulement |
| `ORIENTIA_BASE_C_PATH` | `data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite` : la base de la v0.6, inchangée | idem, et `/health` |
| Chemins surveillés par Railway | `/Dockerfile`, `/.dockerignore`, `/requirements.lock`, `/src/**`, `/data/procedures/**`, ... ; ni `CLAUDE.md`, ni `results/`, ni `docs/cerveau/metiers/` | `railway status --json`, `watchPatterns` |
| #237 | `docs/metiers-prod-temoins`, tête `705cd708`, MERGEABLE ; touche `CLAUDE.md`, `results/` : **aucun déploiement** attendu | `gh pr view 237` |
| #238 | tête `94935e78` (avant résolution), brouillon, MERGEABLE seule ; touche `src/**` : **déploiement** au merge | `gh pr view 238` |
| Conflit | après #237, #238 conflicte sur `results/jarvis_analyse_2026-09-05/REPRISE.md` seulement | `git merge-tree` simulé, aucune référence écrite |

Pas de base ni de variable à changer : **le merge de #238 est la mise en prod**, et le seul geste qui déploie.

## 1. Merge de #237 (aucun déploiement)

1. Annonce au peer (règle 12 : opération sur l'historique de main).
2. `gh pr merge 237 --merge --match-head-commit 705cd708ed79bdb46fdfa39297b4db6ed8b4bd1a`.
3. Témoins : `railway deployment list` ne montre aucun déploiement neuf (ou SKIPPED) ; `/health` inchangé (v2h).

## 2. Mise à jour de #238 sur main, conflit de REPRISE

1. Annonce au peer (merge de main dans la branche, dans le worktree `OrientIA-wt-metiers`).
2. `git fetch origin && git merge origin/main` ; conflit de REPRISE : **garder les deux entrées** (celle de #237 sur le
   05/10 et celles de la branche du 07/10, dans l'ordre chronologique inverse), aucune autre ligne touchée ;
   `git add results/jarvis_analyse_2026-09-05/REPRISE.md` (étroit), commit de merge, push.
3. Témoins : `src_v2_sha` recalculé inchangé (REPRISE n'est pas dans `src/v2`) ; CI de #238 verte sur la nouvelle tête ;
   `gh pr ready 238` (sortie du brouillon) seulement après le go.

## 3. Témoin d'image (gratuit, avant le merge)

Sur la tête finale de #238, clone propre dans l'espace de travail jetable, réseau coupé pour le conteneur :
1. `git clone --branch feat/metiers-v06-sources-par-lien <dépôt> <jetable>` ; `docker build -t orientia-v06:<tête> .`
2. Conteneur `--network none`, clé factice, base `c44cb994d85e` montée au chemin de `ORIENTIA_BASE_C_PATH` :
   `/health` v2 doit dire `ok: true`, `version v2i`, `src_v2_sha 7f241fce98a1`, `prompt_fichier_sha 733f41e451a5`,
   `base_sha_fichier c44cb994d85e`, `base_empreinte 4d0624541bda` ; 0 écart avec `docs/prod/empreintes_attendues.json`.
   Le prompt v6 et `src/v2/metiers_fiches.json` sont lus au démarrage : l'image qui démarre est le témoin (incident du
   01/10).
3. Témoin B1 : le même conteneur avec `-e ORIENTIA_V2_VERSION=v2h` doit refuser le v2 (`V2_INDISPONIBLE`, message
   nommant `1bcaad534375`).

## 4. Merge de #238 = mise en prod

1. Hors des minutes :15 à :35 (le canary tourne à :23 ; entre le merge et la fin du déploiement, `empreintes_attendues`
   de main dit v2i quand la prod sert encore la v2h).
2. `gh pr merge 238 --merge --match-head-commit <tête finale>` (CI verte vérifiée sur cette tête).
3. Suivre `railway deployment list` jusqu'à SUCCESS (le statut GitHub de Railway peut tromper : la liste fait foi).

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` (v2i, `7f241fce98a1`, `733f41e451a5`,
   `c44cb994d85e`, `4d0624541bda`, `fd3d2ac321f1`) ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, puis run vert.
3. 3 tours réels sur la prod (L1 maths vers métiers, data scientist après MIASHS, prof de maths), comme le 05/10
   (`results/demo/2026-10-05-metiers-prod-temoins/jouer.py`) : environ 0,08 USD, **sur go de coût** ; lus sur la
   réponse rendue (sources, limite, voie, aucun identifiant visible).
4. REPRISE, QG (Jarvis) et `docs/prod/empreintes_attendues.json` déjà à jour dans le merge.

## 6. Retour arrière (aucun repli par variable : la v2h refuse de démarrer sur ce code, B1)

1. Immédiat : retour Railway au déploiement précédent (celui qui sert `1bcaad534375`, 8e7d565c du 05/10 ou son
   successeur actif au moment du merge, relevé avant le merge), par le tableau de bord (la commande CLI équivalente n'est
   pas vérifiée). `main` dit alors v2i : canary rouge jusqu'au point 2.
2. Puis revert du merge de #238 sur une branche (`git revert -m 1 <merge>`), PR, CI, merge sur go : redéploie l'image de
   main sans la v0.6 (code `1bcaad534375`, prompt v4, `empreintes_attendues` en v2h) ; `/health` et canary verts.
3. Aucune base, aucune variable à toucher dans les deux sens.

## 7. Dettes relevées en préparant

- Les prompts v4, v5 et v6 ne sont pas dans les chemins surveillés (v0 à v3 y sont). Sans effet ici (`src/**` change
  avec eux), à ajouter au prochain réglage du service, sur go.
