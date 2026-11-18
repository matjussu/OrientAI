# Mise en prod du train V3b (relecture de la prod, PR B, et écoles privées, couche 1) : procédure

Écrite le 18/11/2026 au soir, **NON jouée**. Ordre 2026-11-16-1340 (couche 1) et 2026-11-17-2011 (PR B de Claudette 1),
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

## 0. Préalables (aucun geste de prod)

| Préalable | État le 18/11, 22h40 | Témoin |
|---|---|---|
| Corrections de la relecture d'affichage, côté Claudette 2 | poussées, `feat/v3b-couche1-c3` | suites hors base vertes |
| Corrections de Claudette 1 (sept constats) | en cours sur `feat/relecture-affichage-prod-base` | sa suite verte |
| Fusion de sa branche dans `feat/v3b-couche1-c3` (`git merge`, jamais de rejeu ni de force push) | sur signal de Jarvis | conflits résolus, suites vertes |
| Reconstruction UNIQUE (`docs/catalogue/v3b/construction/construire.sh`, six étapes et témoins) | après la fusion | contrôles et témoins verts, canonique contre la base à blanc du même code |
| Fiche « Comment je fonctionne » au compte de la base FINALE (texte validé par Matteo, 15782 : « Je connais 35 000 formations, tirées de Parcoursup, de MonMaster, des sites d'universités, des données d'inscription du ministère de l'Enseignement supérieur et, pour des écoles privées hors Parcoursup, de l'Onisep et du RNCP, … ») ; index « page » recalculé (mistral-embed, plafond 0,05 USD, go de Jarvis 15782) | après la reconstruction ; **si le compte diffère de 35 000, arrêt et retour à Jarvis avant de toucher au texte** | `verifier_empreintes` vert sur la base finale (démarrage à blanc) |
| C6 sur la tête finale : `src_v2_sha` (git archive), base fichier et canonique, `corpus_sha` dans `ATTENDU_V2W` et `docs/prod/empreintes_attendues.json` | après l'index | `tests/api` verts hors base locale |
| Contre-relecture ciblée de l'affichage (nouveau tirage forçant R2, « en tout », un « par an » publié) | après la reconstruction | rendue par Jarvis |
| Test d'accès après, rejoué sur la base finale | après la reconstruction | au moins 46 sur 54, case pour case relue |
| Banc « après » (10 questions, `docs/catalogue/v3b/lanceurs/`), joué AVANT la prod (décision de Jarvis du 18/11 ; go de Matteo déjà donné, plafond restant 2,95 USD) | après le test d'accès | `entree_max.json` écrit (le lanceur des témoins de prod en a besoin, §6 ; aucun seuil fixé à la main) |
| Front, PR `OrientAI_Platform` `feat/v3b-ecoles` (0b3827f) | poussée, vérification du kit web à faire | `/verify-web` vert, baselines inchangées |

Base candidate : **à relever après la reconstruction** (le 18/11 : 27360f1a9cf6 / 79210ffe1ff4, AVANT les corrections de
la relecture : elle ne part pas).

## 1. État à relever au moment du geste (lecture seule)

| Fait | Attendu |
|---|---|
| Prod (`/health`) | empreintes de `docs/prod/empreintes_attendues.json` de `origin/main` au moment du geste, `ok` true ; cerveau Scaleway, secours Mistral ; `memoire` on ; `mistral_cle` actif |
| Déploiement actif | `railway deployment list $P --json` : id COMPLET du déploiement SUCCESS servi, noté ici : c'est l'**ancre de retour** (section 7) |
| Variables (noms seulement) | `ORIENTIA_BASE_C_PATH` (valeur notée : c'est la valeur de retour) ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_SABOTAGE_*` |
| Volume | au moins 500 Mo libres ; dossier `base_c_<date>_v3b/` absent avant la section 4 |
| PR du back | la PR de `feat/v3b-couche1-c3` MERGEABLE, CI « pytest deterministe » verte sur sa tête ; `origin/main` ancêtre ; tête de #343 ancêtre de la tête V3b (`git merge-base --is-ancestor`) ; dépôt PRIVATE |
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

C'est LA base reconstruite (fichier et manifeste de `~/projets/_orientai-ref/v3b-construction-2026-11-18/out/`), jamais
une autre.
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
2. Canary : `gh workflow run canary-answer.yml` sur le sha de la fusion (sinon `python scripts/prod/canary_health.py`).
3. Panneau en prod : une fiche neuve d'école (bouton « Voir sur l'Onisep », section « L'école et son diplôme »), une
   fiche Parcoursup enrichie (section présente, Parcoursup gardé), une fiche d'apprentissage gratuite (« gratuit pour
   l'apprenti » d'abord), une fiche de Dauphine (inchangée). Captures relues avant d'écrire « fait ».
4. Trois vraies questions : `docs/catalogue/v3b/lanceurs/temoins_prod_v3b.py tours --entree-max <entree_max.json>`
   (`railway run $P -- ...`). Le lanceur refuse de partir sans `VERSION` nommée (v2w, posée dans le lanceur à C6) et
   sans `entree_max.json` du banc « après », joué avant la prod (§0).
5. Lignes de journal (`railway logs $P --json -n 500`), puis `temoins_prod_v3b.py lignes` ; `/health` après les tours :
   0 écart.

## 7. Retour arrière (UN déploiement), NON joué

Hors des minutes :15 à :35. Base et code reviennent ENSEMBLE, ou le v2 tombe.
1. Variable remise à la valeur notée au §1 : `railway variables $P --set ORIENTIA_BASE_C_PATH=<valeur du §1> --skip-deploys`.
2. **« Redeploy » de l'ancre notée au §1**, au tableau de bord Railway, par Matteo (même image, variables du moment ;
   voie jouée le 15/11). Ni `railway redeploy` en CLI, ni l'API. Témoins : SUCCESS ; `/health` = les empreintes du §1 ;
   canary vert avec celles-ci (il rougira tant que `main` n'est pas revenu : attendu).
3. Ensuite, sans urgence : branches de revert des deux fusions (`git revert -m 1`), PR vers `main`, annoncées au peer
   avant. Le dossier `base_c_<date>_v3b/` reste sur le volume. Le front reste : il sert l'ancien back sans changement
   (test « avant le déploiement du back »).

## 8. La phrase exacte de Matteo

UNE phrase, tapée dans le terminal de Claudette 2 (le classifieur refuse ces gestes sur le seul accord de Jarvis), qui
tient lieu de merge-approval pour les trois PR :

« J'autorise Claudette 2 à mettre en prod le train V3b : fusionner la PR du front feat/v3b-ecoles à sa tête vérifiée,
puis envoyer la base reconstruite sur le volume Railway, poser ORIENTIA_BASE_C_PATH, fusionner la PR V3b (qui porte
#343) à sa tête vérifiée, déployer le commit de fusion avec la commande railway up préparée, et jouer les témoins jusqu'à
0,40 USD. »

Retour arrière (section 7), s'il le faut : Matteo clique lui-même « Redeploy » sur l'ancre.

## 9. Ce qui n'est pas établi

- Que la fusion de la PR du back ne déploie pas : **supposé** d'après les 12/11, 15/11 et 17/11 ; relu au geste (§5.2).
  Avec une seule fusion (décision de Jarvis du 18/11), un déploiement parti seul servirait déjà le bon code sur la bonne
  base : il n'y a plus de fenêtre dangereuse, seulement un `railway up` devenu inutile.
- Le pic de mémoire en prod avec la base V3b (441 Mo contre 440 pour la PR B) : supposé égal, pas mesuré.
- La marge du 1er appel au cerveau : la couche 1 n'ajoute aucun caractère au catalogue d'outils (18 204, mesuré le
  18/11) ; les corrections de Claudette 1 et les miennes ne le touchent pas (à remesurer à C6 sur la tête finale).
- Le front sur un vrai iPhone (Safari) : non vérifié (pas de WebKit sous WSL) ; recette téléphone de Matteo si Jarvis
  la demande.
