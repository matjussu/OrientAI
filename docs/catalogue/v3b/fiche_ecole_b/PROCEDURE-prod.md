# Fiche d'école, variante B : procédure de mise en prod et de retour arrière (ordre 2026-11-21-1625)

Relue le 22/11 contre l'état de la prod après le lot « après prépa » (#347). Tout geste de prod se fait sur go de Matteo
relayé par Jarvis.

## 0. État de départ et ce que le lot change

**Prod au départ**, relevé par Jarvis le 22/11 après la mise en ligne de #347 :
- fusion `c5ddba51`, déploiement Railway `bc1b1774` ;
- `/health` : version v2w, `src_v2_sha` `48e853905c25`, base `6c6761484548`.

**Moteur** (#348, tête fusionnée avec main) : code de la route seulement.
- Modules : `src/api/fiche_ecole.py` et `src/api/fiche_ecole_ref.json` sont neufs ; `fiches.py`, `server.py` et
  `schemas.py` sont modifiés.
- `/health` gagne le bloc `fiche_ecole`, en dernier.
- Aucune base, aucune variable, aucun prompt.
- `src/v2` : 0 ligne de diff contre main. `src_v2_sha` mesuré après fusion : `48e853905c25`, égal à l'attendu et à
  `docs/prod/empreintes_attendues.json`. Le canary ne bouge pas.
- Le fichier de référence est tiré de la base `6c6761484548`, celle que sert la prod. Si la prod servait une autre
  base, le bloc passerait en mode `base_seule`, sans erreur (155 titres typés au lieu de 217). Il faudrait alors le
  régénérer avant de déployer : `python -m src.collect.fiche_ecole_ref <base servie>`.

**Site** (#194) : la fiche dessine la variante B quand la route porte le bloc `ecole`. Sans ce bloc, elle reste celle
d'avant. Le `main` du site (`1ccd3a2d`) est ancêtre de la branche : rien à intégrer.

## 1. Avant

1. Suite locale complète d'un seul tenant, verte, sur la tête du moteur
   (`docs/catalogue/v3b/construction/suite_locale.sh`), et suite du site (tsc, vitest) sur sa tête.
2. Les deux PR sont prêtes et fusionnables ; la tête de chacune est vérifiée au moment du geste.
3. `/health` de la prod : `v2.base_sha_fichier` = `6c6761484548` et `src_v2_sha` = `48e853905c25`.

## 2. Site d'abord (aucun effet visible tant que le moteur n'envoie pas `ecole`)

1. Fusion de #194 à sa tête vérifiée : `gh pr merge 194 --merge --match-head-commit <sha>`.
2. Attendre que le déploiement Vercel de `main` soit READY. Noter son identifiant et celui du déploiement de production
   précédent.
3. Témoin du site seul, avec `verify/fiche-ecole-prod.verif.mjs` (#193) sur https://clairiere.eu. Le moteur est encore
   l'ancien, donc les fiches d'école restent celles d'avant : section en phrases, ni bandeau ni étiquette de grade.
   Critère : `[data-section="ecole-bandeau"]` absent, et la section `selon-ecole` présente sur psup:26156.

## 3. Moteur

1. Fusion de #348 à sa tête vérifiée, puis déploiement Railway jusqu'à SUCCESS. Noter l'identifiant du déploiement.
2. Témoin du moteur, sur la réponse entière :
   `docs/catalogue/v3b/fiche_ecole_b/temoin_prod.py <fiches.json> <health.json> <empreinte>`, où :
   - `fiches.json` est le corps de `GET /v2/fiches?ids=psup:26156,psup:25821` (bearer, aucun modèle) ;
   - `health.json` est le corps de `/health` ;
   - l'empreinte est celle de `src/api/fiche_ecole_ref.json` dans le commit déployé
     (`python -c "from src.api import fiche_ecole as F; print(F.sha_fichier(F.REF))"`).

   Le témoin est prouvé discriminant, le 22/11, sur les corps calculés par le code de `origin/main` `c5ddba51` (le
   moteur d'avant) et de la branche, sur la base servie, sans réseau ni modèle :
   - moteur d'avant : ROUGE, avec 9 critères rouges sur 12 ;
   - branche : VERT, avec l'empreinte de base servie. Hors ligne, le critère `actif` est rouge, car le cerveau n'est
     pas chargé.

   Il parcourt tout le corps : une clé nommée exactement `ecole`, et non une sous-chaîne (`selon_ecole` la contient).
   Les 3 critères verts des deux côtés (psup:25821 sans `ecole`, `src_v2_sha`, ordre de `v2` et `mistral_cle`) gardent
   ce qui ne doit pas changer ; les 9 autres discriminent.
3. Canary vert ; `/health` : `v2` et `mistral_cle` inchangés.
4. Témoin du site avec le nouveau moteur, sur https://clairiere.eu à 390 px. Seul le flux de conversation est simulé
   dans la page, donc aucun tour payant ; les fiches viennent de la vraie route.
   - Critère : sur psup:26156, les tuiles du bandeau égalent `vecteurs.json` (affichage) ; psup:25821 reste inchangée ;
     0 erreur console.
   - Avant la mise en ligne du moteur, ce critère était rouge : le bandeau était absent.

## 4. Retour arrière

Railway retire l'ancien déploiement dès le succès du nouveau (constaté le 22/11 au matin) : un « Redeploy » de l'ancre
`bc1b1774` n'est donc pas garanti. La voie sûre :

- **Moteur** :
  1. sur `main` à jour, `git revert -m 1 <fusion de #348>` ;
  2. PR, puis fusion ;
  3. `railway up` depuis cette tête, ou le déploiement automatique de `main`, jusqu'à SUCCESS ;
  4. témoin : `temoin_prod.py` doit redevenir ROUGE sur les critères `ecole` et `fiche_ecole` ; `src_v2_sha` reste
     `48e853905c25`.

  Le site tolère l'absence du bloc : les fiches redeviennent celles d'avant.
- **Site** : « Promote » du déploiement Vercel noté à la section 2. S'il n'est plus disponible, revert de la fusion de
  #194, puis déploiement de `main`.
- Les deux retours sont indépendants. Aucun ne touche la base ni une variable.
