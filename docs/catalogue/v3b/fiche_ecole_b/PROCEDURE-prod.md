# Fiche d'école, variante B : procédure de mise en prod et de retour arrière (ordre 2026-11-21-1625)

Tout geste de prod se fait sur go de Matteo relayé par Jarvis. Ce lot passe **après** le lot « après prépa » (#347).

## 0. Ce que le lot change en prod

- **Moteur** (`feat/fiche-ecole-b`) : code de la route seulement.
  - `src/api/fiche_ecole.py` et `src/api/fiche_ecole_ref.json` sont neufs ; `fiches.py`, `server.py` et `schemas.py`
    sont modifiés.
  - Aucune base, aucune variable, aucun prompt.
  - `src/v2` est intact (0 ligne de diff contre `main`) : `src_v2_sha` et `docs/prod/empreintes_attendues.json` ne
    bougent pas.
- **Site** (`feat/fiche-ecole-b` du front) : la fiche dessine la variante B quand la route porte le bloc `ecole`. Sans
  ce bloc, elle reste celle d'avant.
- Le fichier de référence est tiré de la base servie `6c6761484548`. Si la prod sert une autre base au moment de la mise
  en prod, le bloc passe en mode « base seule » : pas d'erreur, mais 155 titres typés au lieu de 217. Il faut alors
  régénérer le fichier avant de déployer :
  ```
  python -m src.collect.fiche_ecole_ref <base servie>
  ```

## 1. Avant

1. #347 est en prod et témoigné.
2. Les deux PR sont re-ciblées sur `main` si besoin, et leur tête est vérifiée.
3. Suites complètes vertes sur ces têtes (moteur et site).
4. Relecture indépendante de l'affichage rendue (`relecture/DOSSIER.md`, 20 fiches) et ses défauts traités ou versés
   au backlog.
5. `/health` de la prod : `v2.base_sha_fichier` = `6c6761484548`, la base du fichier de référence.

## 2. Site d'abord (sans effet visible tant que le moteur n'envoie pas `ecole`)

1. Fusion de la PR du front à sa tête vérifiée :
   ```
   gh pr merge <n> --merge --match-head-commit <sha>
   ```
2. Déploiement Vercel de `main` jusqu'à READY. Noter son identifiant et celui du déploiement précédent (retour arrière).
3. Témoin : `verify/fiche-ecole-prod.verif.mjs` (branche `chore/temoin-prod-b592`, #193) sur https://clairiere.eu.
   Tant que le moteur n'envoie pas `ecole`, les fiches d'école s'affichent comme avant.

## 3. Moteur

1. Fusion de la PR du moteur à sa tête vérifiée ; déploiement Railway jusqu'à SUCCESS.
2. Témoins :
   - `/health` : bloc `fiche_ecole` avec `actif: true`, et `fichier` égal à l'empreinte de `src/api/fiche_ecole_ref.json`
     dans le commit déployé. C'est la preuve que l'image porte le bon fichier ;
   - `/health` : `v2` et `mistral_cle` inchangés ; canary vert ;
   - `GET /v2/fiches?ids=psup:26156,psup:25821` (bearer, aucun modèle) : `psup:26156` porte `ecole.mode = "reference"`,
     avec le titre « Bachelor, ESSEC Business School » ; `psup:25821` ne porte pas `ecole` ;
   - site, à 390 px, sur clairiere.eu : la fiche ESSEC (psup:26156) affiche le titre et les quatre chiffres de
     l'oracle (`vecteurs.json`, `affichage`) ; psup:25821 est inchangée ; 0 erreur console. Aucun tour payant : le flux
     de conversation est simulé dans la page, comme pour le témoin de B592.

## 4. Retour arrière

- **Moteur** : revert de la fusion (`git revert -m 1 <fusion>`), puis déploiement. Le site tolère l'absence du bloc :
  les fiches redeviennent celles d'avant.
- **Site** : « Promote » du déploiement Vercel précédent, noté à l'étape 2.
- Les deux retours sont indépendants. Aucun ne touche la base ni une variable.
