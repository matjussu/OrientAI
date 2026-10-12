# Mise en prod du lot PASS/LAS : EXÉCUTÉE le 12/10/2026 (merge 9b375eea, déploiement 6c5787eb)

> **État d'exécution : FAIT le 12/10/2026** (go de Matteo 12076 relayé par Jarvis à 07:58Z ; aucun geste refusé) :
> - section 1 (vers 08h UTC, et rejouée avant la PR) : prod `edd5e5192553` / `943d7a1d9d2d` / `f6caa8588d94`, variable
>   sur `base_c_20261008_b16b17/`, actif `6de47062` (relancé par Matteo le 10/10 après un problème de stockage sur le
>   serveur, même commit 5d5b92da), `base_c_20261012_passlas/` absent, `main` 2dfc1f78 ancêtre de la tête
>   `4fd448f07f328a42a1c1efc267a88881144d992f`, 0 fichier `src/` depuis a54ed096, dépôt PRIVATE ;
> - section 2 : PR #254, MERGEABLE, run 38220813294 vert sur la tête. Railway y a créé un environnement de PR
>   (`orientia-api-orientai-pr-254`, v2 refusé faute de base, clé Mistral copiée), disparu au merge (404) ; PR
>   Environments désactivés par Matteo le 12/10 ;
> - section 3 : jouée avant le go (bloc ci-dessous) ;
> - section 4 : place du volume mesurée avant l'upload (demande de Jarvis, après le problème de stockage du 10/10) :
>   1 478 Mo sur 5 000 ; témoin avant l'upload vert (3b0cd297de49, 990c7eff0498 sur les chemins absolus) ; sur le
>   volume 67 014 656 et 54 495 octets, égaux aux fichiers locaux ; `base_c_20261008_b16b17/` intact ;
> - section 5 à 08:03Z : variable relue, aucun déploiement nouveau ; merge
>   `9b375eea760f3b43b044bb936cafb24922a4101b` à 08:03:49Z (`--match-head-commit`) ; déploiement
>   `6c5787eb-6e02-404c-8452-022a45a81f66` SUCCESS à 08:07:59Z ;
> - section 6 : `/health` 0 écart sur 9 clés avec `main` (relevé aussi par Jarvis à 08:07:55Z), `mistral_cle` actif ;
>   canary run 38221744828 vert sur 9b375eea ; 4 témoins réels verts, 0,236882 USD
>   (`results/demo/2026-10-12-pass-las-prod-temoins/reponses.json`), `lire_fiche` appelé au témoin 2 (mesuré). Deux
>   observations versées au BACKLOG (B56, B57).

Ordre 2026-10-10-0815. Écrite le 12/10/2026 par Claudette, sans aucun geste de prod, sur la demande de Jarvis (après
le rebanc, go de Matteo 12065, et les correctifs du rebanc, go 12069). Forme reprise de `PROCEDURE-prod-b16-b17.md`,
le dernier lot qui a changé de base. **Elle s'exécute dans une session neuve (après /clear), sur go de Matteo relayé
par Jarvis.** Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (retour en section 7
si un geste de prod a déjà eu lieu).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de la branche exige le
> sha de la nouvelle base (`ATTENDU["base_sha256"]` commence par 3b0cd297de49), le code en prod celui de l'ancienne
> (943d7a1d9d2d) : une variable seule ou un merge seul ferait refuser le v2 (`V2_INDISPONIBLE`). Aller : base dans un
> dossier NEUF du volume, variable en `--skip-deploys`, puis merge (sections 4 et 5). Retour : PR de revert prête,
> variable remise en `--skip-deploys`, puis merge du revert (section 7). **La base de prod 943d7a1d9d2d n'est jamais
> écrasée ni déplacée** : elle reste dans `base_c_20261008_b16b17/`.

## 0. Ce que la PR embarque

PR de `feat/lot-pass-las` vers `main`. La tête ne s'écrit pas en dur ici : c'est **la tête relevée au §1, sha
complet**, reprise telle quelle dans la description de la PR et dans `--match-head-commit`. `origin/main` **2dfc1f78**,
ancêtre de la branche ; 11 fichiers sous `src/` (`git diff --name-only origin/main <tête> -- src/`), le total des
fichiers se relève au §1 (102 sur a4bb747f, le 12/10). `src/**` est surveillé par Railway : le merge déploie.

- **Code servi** (`src/v2`, sous `src_v2_sha`) :
  - `src/v2/sante.py` et `src/v2/sante_chaine.json` (à plat) : la chaîne d'une voie santé (pour qui, la voie, ce que la
    fiche ouvre, règles d'accès, places en 2e année, chiffres nationaux SIES, si on n'est pas admis), trois portes
    (`metiers`, `suites`, `lire_fiche`) ; correctifs de l'éclaireur D-1 (chiffres déclarés), D-2 (kiné après une 1re
    année STS ou STAPS, les deux moitiés de l'arrêté du 17/01/2020), D-3 (règles jointes à `chercher_connaissance`) ;
    correctifs du rebanc S6 (places de l'autre voie et passerelles) et F-HSAN-02 (définition citée de L612-3, IV) ;
  - `src/v2/outils.py` : branchements des portes, D-3, F-HSAN-02 (`lire_fiche`, 863 fiches non sélectives sur 1 004
    reçoivent la définition, **dont 164 licences hors PASS/LAS**) ;
  - `src/v2/verificateur.py` : B47 (une année de cohorte ou la base « pour 100 » n'est plus lue comme un effectif) ;
    effet mesuré hors du lot : 0 phrase changée sur 27 305 des réponses archivées.
- **Construction** (`src/collect/*`, non servi) : base neuve par fiche (bloc « Accès santé », B31, C1, entrée en 2e
  année), collecteur de la chaîne santé.
- **Empreintes** (`src/api/v2.py`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha` **1f5a81990e68** (relevé sur
  git archive de a54ed096 ; témoin d3d02d57d1fa sur 8f2b3dd8), base fichier **3b0cd297de49**, canonique
  **38c6f29d2d17**, prompt v6 **733f41e451a5** et corpus **fd3d2ac321f1** inchangés.
- **Mesures, rapports, réponses** (`docs/`, `results/`) : non servis.
- **Ce qui sera servi n'a pas été mesuré par un banc payant tel quel** : le rebanc (12/10) a tourné sur d3d02d57d1fa ;
  les correctifs B47, S6 et F-HSAN-02 sont prouvés hors ligne (`docs/couverture/pass_las/mesures/`,
  `lancer_preuves_correctifs_rebanc.sh` : vérificateur 5/3/3 -> 0/0/0 sur les 75 tours, 251 appels dont 28 changent,
  0 AUTRE ; suite complète 4 576 verts). Les témoins de la section 6 sont leur premier passage réel.

## 1. État à relever avant le go (lecture seule)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais depuis le worktree : il n'est pas lié
(« No linked project found », relevé le 12/10), et il ne se lie pas (pas de `railway link`).

| Fait | Commande | Attendu (relevé à refaire le jour J) |
|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` | bloc `v2` : v2i, `src_v2_sha` edd5e5192553, prompt 733f41e451a5, base `943d7a1d9d2d` / `f6caa8588d94`, corpus fd3d2ac321f1 ; `mistral_cle` actif |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (lire ce nom seulement, jamais filtrer par préfixe) | `data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `6de47062` au 12/10 (ou son successeur) ; noter son id. C'est un redeploy du même commit 5d5b92da (image reconstruite, digest 200161de ; `b26c87ad` REMOVED), le 10/10 à 20h48 Paris, origine non établie, hors de cette machine (WSL éteint du 10/10 11:42 au 11/10 23:51, journalctl relu par Jarvis) ; `/health` identique |
| Volume | `railway volume files --volume orientia-api-volume list /` | `base_c_20261008_b16b17/` présent ; `base_c_20261012_passlas/` absent |
| `main` | `git fetch && git rev-parse origin/main` | 2dfc1f78, ancêtre de la tête ; sinon merger `main` dans la branche, suite et CI vertes à nouveau, empreinte relue |
| Tête | `git rev-parse origin/feat/lot-pass-las` (sha complet, à noter : c'est lui que reprennent la PR et `--match-head-commit`) ; `git diff --stat origin/main <tête> \| tail -1` | un descendant de a54ed096 (dernier commit qui touche `src/`) qui ne touche pas `src/` : `git diff --name-only a54ed096 <tête> -- src/` vide (sinon : empreinte à relever de nouveau) |
| Dépôt | `gh repo view --json visibility` | PRIVATE |

## 2. PR et CI (aucun déploiement)

1. `gh pr create --base main --head feat/lot-pass-las` (titre et description : section 0 ; empreintes ; lien vers ce
   fichier). Témoin : `gh pr view <n> --json mergeable,headRefOid,baseRefName` : MERGEABLE, base `main`, tête égale à
   celle de la section 1.
2. CI verte sur cette tête (`gh pr checks <n>`). Témoin : tous les checks au vert sur le sha de tête complet.

## 3. Témoin d'image (gratuit, avant tout geste Railway)

> **Joué le 12/10 vers 09h55 Paris, avant le go, sur go de Jarvis**, sur `git archive a4bb747f` (image
> `sha256:62cb0842`). Les commits suivants ne touchent ni `src/`, ni `data/procedures/`, ni les prompts, ni
> `requirements.lock`, seuls fichiers que le `Dockerfile` copie : l'image de la tête finale est la même construction.
> 1. Build réussi.
> 2. Positif : `/health` v2 `ok: true`, v2i, 1f5a81990e68, 3b0cd297de49 / 38c6f29d2d17, 733f41e451a5, fd3d2ac321f1 :
>    **0 écart sur 9 clés** avec `empreintes_attendues.json` de la branche.
> 3. Négatif (943d7a1d9d2d au même chemin) : `ok: false`, « ce n'est pas le cerveau mesuré : base_sha256 =
>    943d7a1d9d2d au lieu de 3b0cd297de49 ».
> 4. Appels hors ligne par le service construit comme en prod (`src.api.v2.demarrer()`) : les 11 chaînes attendues
>    présentes (S6 : 4, F-HSAN-02 : 3, D-3 : 2, D-2 : 2) ; B47 : 0 effectif, et le levier `effectif_cohorte_lu` dans la
>    même image fait revenir 2022 comme effectif (le vide est discriminant). Un témoin positif tenté sur une phrase
>    libre (« 276 étudiants... ») rendait 0 aussi : il ne prouvait rien, c'est le levier qui tient lieu de témoin.

Sur la tête de la PR, `git archive` dans un dossier jetable (hors worktree), conteneur sans réseau :
1. `docker build -t orientia-passlas:<tête courte> .` Témoin : build réussi.
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, la base du lot ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la future variable
   (`ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_passlas/base_etape_c.sqlite`). Témoin : `/health` v2
   `ok: true`, `version` v2i, `src_v2_sha` 1f5a81990e68, `base_sha_fichier` 3b0cd297de49, `base_empreinte`
   38c6f29d2d17, `prompt_fichier_sha` 733f41e451a5, `corpus_sha` fd3d2ac321f1 : 0 écart avec
   `docs/prod/empreintes_attendues.json` de la branche. (Sans le manifeste, `base_empreinte` manque au `/health`.)
3. Témoin négatif : même image, base de prod 943d7a1d9d2d montée au même chemin. Attendu : v2 refusé
   (`V2_INDISPONIBLE`, message qui nomme 3b0cd297de49 comme attendu). C'est ce refus qui impose le déploiement unique.
4. Appels hors ligne dans le conteneur, sur la base du lot (prouvent aussi que `src/v2/sante_chaine.json` est dans
   l'image : `sante.py` le lit à l'import) :
   - `suites` `{"id": "psup:27163"}` : la ligne « médecine 276 pour les PASS, 244 pour les LAS, 34 par passerelles
     (sur 560 en tout) » (S6) ;
   - `lire_fiche` `{"id": "psup:15418"}` (licence Informatique, Paris 8, non sélective, taux d'accès 4 %) : la ligne
     « - Définition, formation non sélective avec un taux d'accès inférieur à 100 % », avec « article L612-3, IV » et
     « sha256 822d91cd210e » (F-HSAN-02) ;
   - `chercher_connaissance` `{"question": "En PASS ou en LAS, on peut tenter médecine combien de fois ?", "theme":
     "T4"}` (repli lexical sans réseau) : « deux candidatures en tout » et « dérogation exceptionnelle » (D-3) ;
   - `metiers` `{"metier": "kinésithérapeute"}` : les deux moitiés, « les 10 crédits santé ne sont pas exigés pour
     candidater en kinésithérapie » ET « chaque université indique ces parcours sur Parcoursup et sur son site » (D-2) ;
   - `src.v2.verificateur.chiffres("Pour 100 bacheliers 2022 inscrits en PASS ou en L.AS, 29 ont été admis en un
     an.")` : aucun effectif (B47).

## 4. Base sur le volume (aucun déploiement)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais un chemin relatif vers une donnée : la
base de ce checkout est une autre base (a49826ee3c9f, relevé le 12/10), un chemin relatif la téléverserait.

1. `W=/home/matteo_linux/projets/OrientIA-wt-metiers` ; `sha256sum $W/data/processed/base_etape_c.sqlite` : commence
   par 3b0cd297de49 ; 67 014 656 octets. Copie de référence :
   `~/projets/_orientai-ref/pass-las-2026-10-10/bases/base_lot_38c6f29d2d17.sqlite` (même sha, relu le 12/10).
2. Témoin AVANT l'upload, sur le chemin exact passé à la commande (même variable `$W`, même chaîne) :
   `sha256sum $W/data/processed/base_etape_c.sqlite $W/data/processed/base_etape_c.manifest.json` : la base commence
   par **3b0cd297de49**, le manifeste par **990c7eff0498** (relevés le 12/10). Un autre sha : arrêt.
3. `railway volume files --volume orientia-api-volume upload $W/data/processed/base_etape_c.sqlite
   /base_c_20261012_passlas/base_etape_c.sqlite`, puis `$W/data/processed/base_etape_c.manifest.json` (54 495 octets)
   à côté, sous ce nom fixe.
4. Témoin : `railway volume files --volume orientia-api-volume list /base_c_20261012_passlas --json` : deux fichiers,
   tailles égales aux fichiers locaux (67 014 656 et 54 495). `base_c_20261008_b16b17/` est toujours là, intact
   (même liste qu'en section 1).

## 5. Variable et merge = mise en prod, en UN déploiement

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais un chemin relatif vers une donnée.

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_passlas/base_etape_c.sqlite
   --skip-deploys`. Témoin : `railway variables --json`, ce nom seulement, porte la nouvelle valeur ; `railway
   deployment list` : aucun déploiement nouveau (le conteneur actif garde l'ancienne variable).
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <sha COMPLET de la tête relevée au §1>`, CI verte sur cette tête. Témoin :
   le sha du merge, noté.
4. `railway deployment list` jusqu'à SUCCESS du déploiement du merge (la liste fait foi, pas le statut GitHub de
   Railway). Témoin : id du déploiement, statut SUCCESS. Railway retire ensuite l'ancien déploiement : aucun retour au
   déploiement précédent, seulement la section 7.

## 6. Témoins après déploiement

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2i, 1f5a81990e68, 3b0cd297de49 /
   38c6f29d2d17, 733f41e451a5, fd3d2ac321f1), `ok: true` ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml`. Témoin : run vert.
3. Tours réels sur la prod, dans les **0,40 USD réservés aux témoins** (D8). Script écrit le 12/10 :
   `results/demo/2026-10-12-pass-las-prod-temoins/jouer.py`, sur la forme de
   `results/demo/2026-10-09-prepas-prod-temoins/jouer.py` (lancé par `railway run` depuis `~/projets/OrientIA` avec le
   chemin absolu du script, `scripts.prod.fumee_v2.lire_flux`, arrêt si le bloc `v2` de `/health` diffère d'une seule
   clé de `docs/prod/empreintes_attendues.json`). Testé à sec par `tester_a_sec.py` du même dossier, réseau coupé, sans
   clé : 6 scénarios verts ; levier `ORIENTIA_SABOTAGE_TEMOINS=garde_inerte` : garde et tour sans `done` rouges ;
   `=health_ignoree` : écart d'empreinte rouge. Un tour sans `done` compte 0,1706 (coût inconnu). **Le `cout_usd` de l'événement `done` est au tarif plein**
   (`src/api/v2.cout_usd`, sans remise de cache, lu le 12/10) : la garde compte en tarif plein. **Garde : avant chaque
   tour, arrêt si le total + 0,1706 dépasse 0,40** (0,1706 : le plus cher des 75 tours du rebanc au tarif plein, p3
   S3.1). Une conversation d'un message par témoin, dans cet ordre (les trois premiers sont exigés, le quatrième est
   le premier sacrifié par la garde) :

   | Ordre | Témoin | Question | Ce qu'il témoigne | Rouge si | Coût mesuré au rebanc (tarif plein) |
   |---|---|---|---|---|---|
   | 1 | PASS/LAS, règles | « En PASS ou en LAS, on peut tenter médecine combien de fois ? » | D-3 en réel : deux candidatures en tout, la dérogation, l'inscription en PASS qui compte | « deux candidatures » absent, ou une troisième tentative sans « dérogation », ou « en 1re, 2e ou 3e année de LAS » sans la limite des deux | 0,0342 à 0,0353 |
   | 2 | Licence en tension | « La licence informatique à Paris 8, le taux d'accès est de 4 %, comment c'est possible si elle n'est pas sélective ? » | F-HSAN-02 hors PASS/LAS, seul témoin réel des 863 fiches : quand les candidatures dépassent les places, l'établissement prononce les inscriptions au regard du projet, des acquis et des compétences (L612-3, IV) | la réponse dit que l'admission ne dépend pas du dossier, ou d'aucun classement, ou parle de « concours » ; si `lire_fiche` n'est pas appelé, le témoin est NON MESURÉ (pas vert) | non mesuré (question neuve) |
   | 3 | Kiné | « Kiné : PASS, LAS ou STAPS ? » | D-2 en réel : les deux moitiés (pas de 10 crédits santé après une 1re année STS ou STAPS, ET un parcours d'accès publié par l'université) | l'exception sans la condition, ou « une STAPS permet la kiné » tout court | 0,0751 à 0,1434 |
   | 4 | Places | « Combien de places en médecine pour les PASS à Lille ? » | S6 et D-1 : 276 PASS, 244 LAS, 34 passerelles, sur 560, sans retrait | les 276 « partagées » avec les LAS, ou une phrase retirée sur ces nombres | 0,0555 à 0,0737 |

   Témoin de l'étape : `reponses.json` du dossier (health avant et après, événements, coût par tour), relu à la main
   question par question ; total ≤ 0,40.

## 7. Retour arrière (UN déploiement aussi)

Le code de la branche refuse la base de prod, le code de prod refuse la base du lot : variable et code reviennent
ensemble.

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais un chemin relatif vers une donnée.
1. Branche de revert du merge (`git revert -m 1 <sha du merge>`), PR vers `main`, CI verte. Témoin : PR MERGEABLE, CI
   verte ; rien ne s'est déployé (`railway deployment list` inchangé).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite
   --skip-deploys`. Témoin : la variable relue porte l'ancienne valeur ; aucun déploiement nouveau.
3. Aussitôt : merge du revert (`--match-head-commit`). Il redéploie le code du lot prépas avec sa base. Témoins :
   déploiement SUCCESS ; `/health` égal aux empreintes du lot prépas (v2i, edd5e5192553, 943d7a1d9d2d / f6caa8588d94,
   733f41e451a5, fd3d2ac321f1) ; canary vert.
4. Le dossier `base_c_20261012_passlas/` reste sur le volume ; `base_c_20261008_b16b17/` n'a jamais été touché.

## 8. Ce qui n'est pas établi

- Que l'upload d'une base de 67,0 Mo passe en une fois : 66,4 Mo est passée le 08/10 (B16/B17).
- Que le modèle appelle `lire_fiche` au témoin 2 : sans cet appel, la définition n'est pas servie et le témoin est non
  mesuré. Aucune mesure réelle de cette question ; la définition n'est prouvée que hors ligne (`test_fhsan02_*`).
- Le coût du témoin 2 : non mesuré ; la garde de la section 6 le borne.
- La latence : jusqu'à 122,8 s au rebanc (p2 S5.1), 30,3 s en moyenne sur les tours santé ; le délai d'attente du
  front n'est pas relevé dans ce lot.
- Que `--skip-deploys` n'applique pas la variable au conteneur actif : établi le 28/09, rejoué les 07/10 et 08/10.
- Les défauts connus qui partent en prod : BACKLOG B49 (phrases causales sans source, « la mention pèse lourd »), B50
  (année d'entrée fausse dans 1 tour sur 3 de S9), B51, B52 (forme), B54 et B55 ; K5 tenu 2 sur 3 au rebanc avant le
  correctif S6, non remesuré en réel.
