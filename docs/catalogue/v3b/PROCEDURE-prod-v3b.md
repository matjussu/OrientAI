# Mise en prod du train V3b (relecture de la prod, PR B, et écoles privées, couche 1) : procédure

Écrite le 18/11/2026 au soir, mise à jour le 19/11 (empreintes finales), **NON jouée**. Ordre 2026-11-16-1340 (couche 1) et 2026-11-17-2011 (PR B de Claudette 1),
demande de Jarvis du 18/11. Déclinée de `docs/prod/PROCEDURE-prod-v2t.md` (base neuve sur le volume, variable) et de
`docs/catalogue/revue/PROCEDURE-prod-moteur-relecture.md` (`railway up`, ancre de retour, phrase unique).
**Rien ne part sans la phrase unique de Matteo (section 8).** Chaque étape porte son témoin ; un témoin rouge arrête la
procédure (section 7 si un geste de prod a déjà eu lieu).

> **Principe : une base, un moteur, un front, dans cet ordre.** La base reconstruite (PR B + couche 1) et le code qui
> l'attend partent ENSEMBLE : le code refuse toute autre base (`verifier_empreintes`), et l'ancien code refuse la
> nouvelle. Le front part AVANT, seul : il accepte la plateforme « ecole » sans jamais la recevoir tant que le back
> n'est pas déployé (`src/lib/clairiere/ecole.test.ts`, « avant le déploiement du back »). La fusion d'une PR du back
> ne déploie pas (CI GitHub qui ne démarre pas, 12/11, 15/11, 17/11 ; **supposé** encore vrai, relu au geste, §1) : le
> back se déploie par `railway up` depuis le commit de fusion.

`P="-p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api"`

## 0. Préalables (aucun geste de prod) : état au 19/11, fin d'après-midi

| Préalable | État le 19/11 | Témoin |
|---|---|---|
| Fusion de la branche de Claudette 1 (sept constats) dans `feat/v3b-couche1-c3` | faite, 27cdc32d (`git merge`, aucun rejeu) | suites hors base vertes |
| Reconstruction (`construire.sh`) | quatre passages, le dernier retenu : code 7ff1057d, **base `6c6761484548` / `32ea3ed05ef4`** dans `~/projets/_orientai-ref/v3b-construction-2026-11-19d/` | contrôles, canonique (ctrl contre blanc : P1, P4, P6, M19r, R4, tout expliqué) et témoins verts ; dérive identique à l'octet |
| Fiche « Comment je fonctionne » (texte de Matteo, 15782) | compte de la base finale **35 000** ; index « page » recalculé (0,00877 USD) | `verifier_empreintes` vert sur la base finale |
| C6 | `src_v2_sha` **`d496e341b0b5`** (git archive de 7ff1057d ; aucun fichier de `src/v2` changé depuis), corpus **`1c66a8112920`**, prompt `b76f2e49189e`, dans `ATTENDU_V2W` et `docs/prod/empreintes_attendues.json` | `tests/api` verts (549) ; 977 tests sur la base finale |
| Rendu des fiches d'école sous l'empreinte (B585) | fait, 04040c59 | un caractère changé dans `src/v2/rendu_v3b.py` change `src_v2_sha` |
| Contre-relecture de l'affichage | dossiers 2 et 3 relus, retouches A1 à A4 lues par Jarvis | aucun bloquant |
| Test d'accès après, base finale | **46 sur 54**, identique case pour case | `docs/catalogue/v3b/acces/apres_base_finale/` |
| Banc « après » | joué, 0,506 USD facturés ; verdicts partagés par Jarvis | **`results/multiversion/2026-11-19_v3b_apres/entree_max.json`** (9 441) |
| Front, PR `OrientAI_Platform` #191 (`feat/v3b-ecoles`, tête 14ff236) | fixtures de la base finale ; kit web joué le 19/11 : gate (lint KO sur une erreur antérieure de `main`), `verify/ecole.verif.mjs` vert avec levier, oracle vision ; régression visuelle non concluante (baselines du 17/10 antérieures à `main`), compensée par le témoin 6.3 (captures en prod relues) et par la recette de Matteo sur son iPhone (demandée par Jarvis) | corps de #191 |
| Ménage du disque par Matteo, au clavier, AVANT sa phrase : bases périmées de `-18`, `-19b`, `-19c`, copies pytest d'hier sous `/tmp` | à faire | relevé de C: après le ménage ; le seuil du §1 (11,5 Go) reste |

Les bases intermédiaires du 19/11 (`-19b`, `-19c`) et la candidate du 18/11 (`-18`) ne partent pas.

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | empreintes de `docs/prod/empreintes_attendues.json` de `origin/main` au moment du geste, `ok` true ; cerveau Scaleway, secours Mistral ; `memoire` on ; `mistral_cle` actif |
| Déploiement actif | `railway deployment list $P --json` : id COMPLET du déploiement SUCCESS servi, noté ici : c'est l'**ancre de retour** (section 7) |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` (valeur notée : c'est la valeur de retour) ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_SABOTAGE_*` |
| Volume | au moins 500 Mo libres ; dossier `base_c_<date>_v3b/` absent avant la section 4 |
| PR du back | la PR #344 MERGEABLE ; si une exécution de la CI « pytest deterministe » existe sur sa tête, elle est verte ; sinon (Actions GitHub bloquées par la facturation du compte, non réglé au 19/11), la suite locale complète sur la tête, relevée au geste (commande, compte, date), tient lieu de témoin, comme le 18/11 pour #341 : `V3B_SUITE_SORTIE=<dossier jetable> docs/catalogue/v3b/construction/suite_locale.sh` (base finale et `ORIENTIA_CATALOGUE_DIR` posés par le script ; UN fichier par processus, l'un après l'autre, garde mémoire 1 Go et garde disque, arrêt au premier coupe-circuit, décision de Jarvis du 20/11), code de sortie 0, 0 échec, compte total relevé dans `suite_locale.log`. `tests/test_eco_gestion_lot1.py` reconstruit une base du lot (pic d'environ 3,1 Go, coupé par la garde à 1 Go le 20/11 à 19:25) : forme et seuil à décider (test par test comme Claudette 1 le 18/11, garde à 300 Mo sur dérogation de Matteo) ; `origin/main` ancêtre ; tête de #343 ancêtre de la tête V3b (`git merge-base --is-ancestor`) ; dépôt PRIVATE |
| Tête | sha COMPLET noté ; `src_v2_sha` de `git archive <tête V3b>` = celui de C6 |
| PR du front | `feat/v3b-ecoles` MERGEABLE, vérification du kit web jointe |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |
| Disque local | `df /mnt/c` au moins 11,5 Go (copie de secours de la base, section 4) |

## 2. Front d'abord (sur la phrase de Matteo, avant tout geste du back)

1. PR `OrientAI_Platform` `feat/v3b-ecoles` prête, fusionnée à sa tête vérifiée (`gh pr merge <n> --merge
   --match-head-commit <sha>`) ; déploiement Vercel de `main` jusqu'à READY.
2. Témoins : le front de prod sert la conversation et le panneau comme avant (une fiche Parcoursup, une fiche de
   Dauphine ouvertes, aucune erreur de console) ; aucun changement visible attendu, le back n'envoyant pas encore
   « ecole ». Un témoin rouge : retour par « Promote » du déploiement Vercel précédent, et arrêt.

## 3. PR du back (aucun déploiement)

**Une seule fusion côté back : la PR V3b** (décision de Jarvis du 18/11). Elle contient #343 (fusion de sa branche, §0),
qui n'est pas fusionnée à part : aucune fenêtre où le code de #343 servirait seul sur une autre base. Sa base est
`main`. Description pour la prod par l'API (`gh api -X PATCH repos/matjussu/OrientAI/pulls/<n> -F body=@<f>`), avec le
paragraphe sur #343 relu par Claudette 1 (`docs/catalogue/v3b/PR-couche1.md`).

## 4. Base sur le volume (aucun déploiement)

C'est LA base reconstruite (fichier et manifeste de `~/projets/_orientai-ref/v3b-construction-2026-11-19d/`, fichier
`6c6761484548`, canonique `32ea3ed05ef4`), jamais une autre ; `<date>` vaut `20261119`.
0. Copie de secours hors du worktree, avant l'upload : `~/projets/.orientia-bases-ref/v3b_<sha12>.sqlite` et son
   manifeste ; `sha256sum` relu sur la copie.
1. `sha256sum` des deux fichiers (valeurs de C6).
2. Upload, deux commandes seules et littérales :
   ```
   railway volume $P files --volume orientia-api-volume upload <out>/base_etape_c.sqlite /base_c_<date>_v3b/base_etape_c.sqlite
   railway volume $P files --volume orientia-api-volume upload <out>/base_etape_c.manifest.json /base_c_<date>_v3b/base_etape_c.manifest.json
   ```
3. Témoins : `list /base_c_<date>_v3b --json` (tailles) ; les autres dossiers inchangés ; empreinte sur le volume
   (fichiers retéléchargés, `sha256sum` égal) ; aucun déploiement nouveau.

**STOP ICI** : rapport à Jarvis (sections 1 à 4 et leurs témoins).

## 5. Variable, fusions, déploiement = mise en prod

Hors des minutes :15 à :35. Relire juste avant « Tour en cours », « Têtes », « Déploiement actif » et « PR » du §1.

1. ```
   railway variables $P --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_<date>_v3b/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue (ce nom) ; aucun déploiement nouveau ; `/health` inchangé (la variable n'est lue qu'au
   démarrage).
2. PR V3b : `gh pr ready <n>` puis `gh pr merge <n> --merge --match-head-commit <sha COMPLET V3b>`. Témoins : sha de la
   fusion ; #343 marquée fusionnée par GitHub ; `railway deployment list $P --json` : aucun déploiement parti seul (s'il
   en part un, il sert la base V3b avec le bon code : on le laisse aller à son terme et on passe au §6, sans `railway up`).
3. (sans objet : une seule fusion)
4. `railway up` depuis le commit de fusion (voie du 15/11) :
   ```
   D=<dossier jetable> ; rm -rf "${D:?}" ; mkdir -p "$D"
   CHEMINS=$(git show <fusion>:Dockerfile | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
   git archive <fusion> Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
   # témoin avant envoi : sha_src_v2($D/src/v2) == src_v2_sha de C6
   cd "$D" && railway up "$D" $P --ci      # chemin ABSOLU
   ```
5. `railway deployment list $P --json` jusqu'à l'état final : SUCCESS (le montage du volume a pris jusqu'à 11 min). Un
   build en échec laisse l'ancre servir avec l'ANCIENNE variable lue à son démarrage : `/health` inchangé, §6.1 rouge,
   puis §7.

## 6. Témoins après déploiement (budget 0,40 USD)

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2w, `src_v2_sha` de C6, prompt
   b76f2e49189e, base fichier et canonique de C6, `corpus_sha` de C6), `ok` true ; cerveau Scaleway, secours Mistral ;
   `memoire` on ; `mistral_cle` actif. Un seul écart : §7.
2. Canary : `python scripts/prod/canary_health.py`, en local (voie attendue : Actions GitHub bloquées par la facturation au
   19/11) ; `gh workflow run canary-answer.yml` seulement si les Actions sont rétablies.
3. Panneau en prod : une fiche neuve d'école (bouton « Voir sur l'Onisep », section « L'école et son diplôme »), une
   fiche Parcoursup enrichie (section présente, Parcoursup gardé), une fiche d'apprentissage gratuite (« gratuit pour
   l'apprenti » d'abord), une fiche de Dauphine (inchangée). Captures relues avant d'écrire « fait ».
4. Trois vraies questions : `docs/catalogue/v3b/lanceurs/temoins_prod_v3b.py tours --entree-max <entree_max.json>`
   (`railway run $P -- ...`), avec `--entree-max results/multiversion/2026-11-19_v3b_apres/entree_max.json` (9 441).
   Le lanceur refuse de partir sans `VERSION` nommée (v2w, posée dans le lanceur à C6) et sans ce fichier.
5. Lignes de journal (`railway logs $P --json -n 500`), puis `temoins_prod_v3b.py lignes` ; `/health` après les tours :
   0 écart.

## 7. Retour arrière (UN déploiement), NON joué

Hors des minutes :15 à :35. Base et code reviennent ENSEMBLE, ou le v2 tombe.
1. Variable remise à la valeur notée au §1 : `railway variables $P --set ORIENTIA_BASE_C_PATH=<valeur du §1> --skip-deploys`.
2. **« Redeploy » de l'ancre notée au §1**, au tableau de bord Railway, par Matteo (même image, variables du moment ;
   voie jouée le 15/11). Ni `railway redeploy` en CLI, ni l'API. Témoins : SUCCESS ; `/health` = les empreintes du §1 ;
   canary vert avec celles-ci (il rougira tant que `main` n'est pas revenu : attendu).
3. Ensuite, sans urgence : branche de revert de la fusion du back (#344, `git revert -m 1`), PR vers `main`, annoncée
   au peer avant. Le dossier `base_c_<date>_v3b/` reste sur le volume. Le front reste : il sert l'ancien back sans changement
   (test « avant le déploiement du back »).

## 8. La phrase exacte de Matteo

UNE phrase, tapée dans le terminal de Claudette 2 (le classifieur refuse ces gestes sur le seul accord de Jarvis), qui
tient lieu de merge-approval pour les deux PR (#191 côté front, #344 côté back, qui porte #343) :

« J'autorise Claudette 2 à mettre en prod le train V3b : fusionner la PR du front feat/v3b-ecoles à sa tête vérifiée,
puis envoyer la base reconstruite sur le volume Railway, poser ORIENTIA_BASE_C_PATH, fusionner la PR V3b (qui porte
#343) à sa tête vérifiée, déployer le commit de fusion avec la commande railway up préparée, et jouer les témoins jusqu'à
0,40 USD. »

Retour arrière (section 7), s'il le faut : Matteo clique lui-même « Redeploy » sur l'ancre.

## 9. Ce qui n'est pas établi

- Non couvert, entre 5.1 et la fin du `railway up` (5.4) : un redémarrage de l'ancienne instance lirait la nouvelle base
  (`ORIENTIA_BASE_C_PATH`) avec l'ancien code, et `verifier_empreintes` refuserait de démarrer le v2. Fenêtre courte,
  même risque que les procédures précédentes. Conduite : enchaîner 5.1 à 5.4 sans pause ; si `/health` tombe dans cette
  fenêtre, FINIR le `railway up` (le nouveau code sert la nouvelle base) plutôt que revenir.
- Que la fusion de la PR du back ne déploie pas : **supposé** d'après les 12/11, 15/11 et 17/11 ; relu au geste (§5.2).
  Avec une seule fusion (décision de Jarvis du 18/11), un déploiement parti seul servirait déjà le bon code sur la bonne
  base : il n'y a plus de fenêtre dangereuse, seulement un `railway up` devenu inutile.
- Le pic de mémoire en prod avec la base V3b (441 Mo contre 440 pour la PR B) : supposé égal, pas mesuré.
- La marge du 1er appel au cerveau : MESURÉE au banc « après » (19/11) : +43 jetons sur chaque question (9 276 à
  9 291), venus de la description de `suites` allongée par 4d5d45c9 (M11 de la PR B), pas de la couche 1 ; ENTREE_MAX
  9 441.
- Le front sur un vrai iPhone (Safari) : non vérifié (pas de WebKit sous WSL) ; recette téléphone de Matteo si Jarvis
  la demande.
