# Mise en prod des lots 1 et 2 (couverture info et santé) : procédure préparée, RIEN d'exécuté

Ordre 2026-10-07-1611. Préparée le 07/10 sans aucun geste de prod : chaque étape se fait sur go nommé de Matteo, relayé
par Jarvis ; aucune ne se fait parce que ce document existe. Forme reprise de `docs/metiers/PROCEDURE-prod-v06.md` et de
la procédure de changement de base du 02/10 (`docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md`, section 4).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code du lot exige le sha
> de la nouvelle base et l'ancien code celui de l'ancienne : une variable seule ou un revert seul ferait refuser le v2
> (`V2_INDISPONIBLE`) jusqu'au déploiement suivant. Aller : variable en `--skip-deploys`, puis merge (section 4).
> Retour : PR de revert prête, variable remise en `--skip-deploys`, puis merge du revert (section 6).

## 0. Ce qui change, et ce qui n'est pas prêt

- **Code** : `src/v2/metiers.py` (diplômes de santé dans l'outil `metiers`, correctifs C2, C3, C5 du rebanc),
  `src/v2/verificateur.py` (C1), `src/v2/outils.py` (message de `suites`), `src/collect/*` (construction) ;
  `src_v2_sha 2c02078a5e79` relevé sur `git archive` de 40a1ada6 (avant `7f241fce98a1` en prod, `6feb16e2f28d` au
  rebanc). `src/**` est surveillé par Railway : le merge déploie.
- **Ce qui sera servi n'a pas été mesuré tel quel par un banc payant** : le rebanc du 07/10 a tourné sur `6feb16e2f28d` ;
  les correctifs C1 à C5 sont vérifiés hors ligne par rejeu des tours réels (option B, Matteo 11791). Effet mesuré du
  code seul sur les 274 appels et 108 réponses archivés (bancs maths du 06/10, témoins prod, rebanc du 07/10) : 1 seul
  rendu change (P1 Q3.1, le défaut visé) ; lignes d'outil changées toutes classées (C2 20, C3 678, C5 310), 0 non expliquée.
- **Base** : nouvelle base à envoyer sur le volume, dans un dossier NEUF, avec sa variable. Le code exige son sha
  (`ATTENDU["base_sha256"]`) : **code et base vont ensemble, dans un seul déploiement**, dans les deux sens.
  Base de référence : `fd46fb1a0ff4` (canonique `77ab04b31eb8`), copie
  `~/projets/_orientai-ref/couverture-lots12/bases/base_lots12_77ab04b31eb8_relue.sqlite`.
- **Prérequis (état au 07/10 soir, revérifié après /clear)** :
  1. FAIT : relecture de Matteo (11782, 11784) recopiée par `docs/couverture/relecture_11784.py`.
  2. FAIT par le code : le lot n'ajoute aucune étape (étapes restreintes aux mentions rangées maths,
     `graphe_metiers.Metiers.construire` ; témoin dans `tests/test_couverture_lots12.py`). Correction du 07/10, 20h :
     la licence Informatique et la double Informatique-Mathématiques, rangées maths depuis le fil, portaient DÉJÀ
     l'étape CAPES de mathématiques dans la base de prod `c44cb994d85e` (mesuré) ; « aucune étape depuis un noeud
     info » était trop large. Backlog B15.
  3. TRANCHÉ (07/10 soir, Jarvis, go de Matteo 11795) : **c'est `fd46fb1a0ff4` qui part**, la base du rebanc. Elle
     embarque le chemin ABSOLU du worktree dans `meta.entrees.corpus.chemin` (la base de prod `c44cb994d85e` porte
     `data/processed/...` en relatif) : son sha fichier n'est reproductible que dans ce worktree ; la canonique
     `77ab04b31eb8` l'est. Aucun code d'exécution ne lit ce champ (grep de `entrees` dans `src/api`, `src/v2`,
     `src/base_c` : 0). Une base construite avec `--corpus` relatif existe (`743d36dac816`, même canonique,
     déterministe sur deux constructions, copie `_orientai-ref/couverture-lots12/bases/`) ; la basculer a été refusé
     deux fois par le garde-fou de l'agent, non contourné. À reprendre au prochain changement de base, avec `--corpus`
     relatif dès la construction.
  4. FAIT sur 58b67bea : suite complète réseau coupé verte, `couverture.py --verifier`, `metiers_fiches --verifier`,
     `correspondance_sante --verifier` (code 0 chacun). Reste : PR ouverte, CI verte.

## 1. État à relever avant le go (lecture seule)

| Fait | Commande | Attendu au 07/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `7f241fce98a1`, prompt `733f41e451a5`, base `c44cb994d85e` / `4d0624541bda` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (noms et ce chemin seulement) | `data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `f5a6a405` (v0.6, merge `e22929fc`) ou son successeur |
| Volume | `railway volume files --volume orientia-api-volume list /` | le dossier neuf n'existe pas encore |

## 2. Témoin d'image (gratuit, avant tout geste)

Sur la tête finale de la PR, clone propre dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-lots12:<tête> .`
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, nouvelle base montée en `-v <dossier>:/app/data/embeddings:ro`
   au chemin de la future variable : `/health` v2 `ok: true`, `version v2i`, `src_v2_sha` et base égaux à
   `docs/prod/empreintes_attendues.json` de la branche.
3. Témoin négatif : même image, ANCIENNE base (`c44cb994d85e`) : le v2 doit refuser (`V2_INDISPONIBLE`, message qui
   nomme le sha attendu). C'est ce refus qui impose le déploiement unique de la section 4.
4. Un appel hors ligne de l'outil `metiers` sur la nouvelle base, dans le conteneur : « diplôme d'État d'infirmier »
   rend infirmier/ère (si relu), « licence Informatique » inchangé hors les ajouts expliqués.

## 3. Base sur le volume (aucun déploiement)

1. `railway volume files --volume orientia-api-volume upload data/processed/base_etape_c.sqlite
   /base_c_20261007_couverture/base_etape_c.sqlite` (fichier `fd46fb1a0ff4`, relu par `sha256sum` juste avant), puis
   `data/processed/base_etape_c.manifest.json` à côté (nom fixe `base_etape_c.manifest.json` ; l'API ne le lit pas).
   Ne PAS envoyer le dossier local `data/embeddings/base_c_20261007_couverture/` : il porte `743d36dac816`.
2. Témoin : `list` du dossier ; taille égale au fichier local. L'ancienne base (`base_c_20261005_metiers/`) reste.

## 4. Variable et merge = mise en prod, en UN déploiement

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261007_couverture/base_etape_c.sqlite
   --skip-deploys` : la variable est posée, rien ne se déploie (le conteneur actif garde l'ancienne).
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <tête>` (CI verte sur cette tête). Le merge déploie le code
   ET applique la variable.
4. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement (mesure du 07/10) : il n'y a pas de retour au déploiement précédent.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod, après le go de Matteo (4 tours ; 3 tours ont coûté 0,1515 USD au tarif plein le 07/10,
   REPRISE, entrée de 15h59). Chaque question, ce qu'elle témoigne, et ce qui la ferait rougir :
   - **santé** « Comment devenir infirmier ? » : outil `metiers` sur infirmier/ère, D.E d'infirmier et IFSI cités avec
     leur source ; le niveau bac + 3 dit comme celui du MÉTIER, jamais comme condition d'entrée en IFSI (C3, P1 Q9.1) ;
   - **santé** « Quels métiers avec un BTS diététique et nutrition ? » : diététicien/ne (lot 2, diplôme de santé
     demandé par son libellé exact) ;
   - **info** « Quels métiers après une licence informatique ? » : métiers par les masters compatibles, et le total
     dit juste (41 masters compatibles dans la base, C2) ; aucune étape CAPES pour l'info ;
   - **maths, non-régression et désignation** « Quels masters d'actuariat à Lyon ? » : les masters désignés restent
     (blocs de formation du front, `designees` non vide dans la trace) ; c'est le chemin que la première version de C1
     cassait (`[[mm:...]]` retirés avant `_designer`), invisible au rebanc. « Après une licence de maths ? » en
     complément si le budget le permet (25 masters compatibles, C2).

## 6. Retour arrière (UN déploiement aussi)

Le code du lot refuse l'ancienne base, l'ancien code refuse la nouvelle : remettre la variable seule, ou revert seul,
ferait refuser le v2 pendant le déploiement suivant.
1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261005_metiers/base_etape_c.sqlite
   --skip-deploys`.
3. Aussitôt : merge du revert ; il redéploie l'ancien code avec l'ancienne base. Témoins : `/health` égal aux empreintes
   de la v0.6 (`7f241fce98a1`, `c44cb994d85e`), canary vert.
4. Le dossier `base_c_20261007_couverture/` reste sur le volume.

## 7. Ce qui n'est pas établi

- Que l'upload SFTP d'une base de 64 Mo passe en une fois : le geste a été éprouvé le 02/10 (mémoire
  `reference_orientia_changer_base_c_en_prod`), sur une base dont la taille n'est pas relevée ici.
- Que `railway variables --set ... --skip-deploys` n'applique pas la variable au conteneur actif : établi le 28/09 pour
  ce service (mémoire `reference_railway_variable_deploie_le_dernier_commit`), non rejoué depuis.
