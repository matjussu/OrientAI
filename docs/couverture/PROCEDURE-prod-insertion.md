# Mise en prod du lot insertion : procédure (JOUÉE le 12/10/2026, lot en prod)

> **Jouée le 12/10/2026 sur go de Matteo 12129 relayé par Jarvis** ; chaque commande Railway et `gh` validée par Matteo
> depuis son téléphone (la première tentative d'upload, sous autorisation relayée seule, a été refusée par le garde-fou
> du mode auto : arrêt sans effet, reprise après validation directe).
> - §1 (14h45) : prod conforme. Écart non expliqué, non bloquant : `railway volume list` disait « 1478MB/5000MB », le
>   même chiffre qu'avant l'ajout du lot PASS/LAS (67 Mo).
> - §2 : PR #256, tête `7d9c2532e2e163eff4342d9723aa3d5b406725a3`, MERGEABLE, pytest vert. **Correction** : le check
>   Railway « orientia-api » n'apparaît pas du tout sur la PR (il ne dit pas « No deployment needed ») ; témoin
>   positif : la PR #254 en portait un, qui avait créé l'environnement `orientia-api-orientai-pr-254` ; le 12/10,
>   `railway environment list` ne montre que `production`. Cohérent avec les environnements de PR désactivés.
> - §3 : relevés dans la section 3.
> - §4 (15h07-15h08) : sha 9b47dad5f5e5 / 808dc9d7c688 sur les chemins absolus ; volume : 67 760 128 et 63 320 octets
>   (13:08 UTC) ; `base_c_20261012_passlas/` intact (67 014 656 / 54 495, modifiés à 08:03 UTC).
> - §5 (15h08) : variable relue, aucun déploiement ; merge **`43ed85d00ed4abead167f2823b3ca5a3eb6aa95d`** (13:08:56
>   UTC), passé sans refus ; déploiement **`6eafe1fe`** SUCCESS à 15h12 (6c5787eb en REMOVING).
> - §6 : `/health` 0 écart sur 9 clés avec `empreintes_attendues.json` de `main`, `mistral_cle` actif 200 ; canary vert
>   (run 38254140539, sur 43ed85d0) ; témoins réels 4 sur 4 verts, 0,232971 USD, `lire_fiche` appelé les 4 fois,
>   `/health` avant et après 0 écart (`results/demo/2026-10-12-insertion-prod-temoins/reponses.json`). Témoin 2 : le
>   défaut connu R-3 apparaît (poursuites types non sourcées), la réponse le dit hors base.

Ordre 2026-10-12-1120. Écrite le 12/10/2026 par Claudette, sans aucun geste de prod, sur la demande de Jarvis après le
rebanc (go de Matteo 12124). Forme reprise de `PROCEDURE-prod-pass-las.md`, le dernier lot qui a changé de base.
**Elle s'exécute dans une session neuve (après /clear), sur go de Matteo relayé par Jarvis.** Chaque étape porte son
témoin ; une étape dont le témoin rougit arrête la procédure (retour en section 7 si un geste de prod a déjà eu lieu).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de la branche exige le
> sha de la nouvelle base (`ATTENDU["base_sha256"]` commence par 9b47dad5f5e5), le code en prod celui de l'ancienne
> (3b0cd297de49) : une variable seule ou un merge seul ferait refuser le v2 (`V2_INDISPONIBLE`). Aller : base dans un
> dossier NEUF du volume, variable en `--skip-deploys`, puis merge (sections 4 et 5). Retour : PR de revert prête,
> variable remise en `--skip-deploys`, puis merge du revert (section 7). **La base de prod 3b0cd297de49 n'est jamais
> écrasée ni déplacée** : elle reste dans `base_c_20261012_passlas/`.

## 0. Ce que la PR embarque

PR de `feat/lot-insertion` vers `main`. La tête ne s'écrit pas en dur ici : c'est **la tête relevée au §1, sha
complet**, reprise telle quelle dans la description de la PR et dans `--match-head-commit`. `origin/main` **6145f8bf**,
ancêtre de la branche (relevé le 12/10) ; 10 fichiers sous `src/` (`git diff --name-only origin/main <tête> -- src/`),
82 fichiers en tout sur f1ae551d. `src/**` est surveillé par Railway : le merge déploie.

- **Code servi** (`src/v2`, sous `src_v2_sha`) :
  - `src/v2/outils.py` : les trois chiffres nationaux de la mention à l'essentiel de `lire_fiche` (D4, D7), unité
    « diplômés » déclarée au vérificateur, nom de l'ancien BTS dans le message de réécriture ;
  - `src/v2/verificateur.py` : un taux de l'ancien BTS de santé se dit de l'ancien BTS (K1), comme le SN pour un CIEL.
- **Construction** (`src/collect/*`, non servi) : prédécesseurs des BTS biologie médicale et diététique et nutrition
  (arrêtés du 27/11/2024), jeu InserJeunes des CFA (`inserjeunes_cfa_bts`), chiffre national InserSup de la mention
  (`graphe_insertion_nationale.py`), cause mesurée du manque d'insertion des masters (D-1), contrôles bloquants
  T-APPRENTISSAGE, T-NATIONAL et T-FIL-RAISON-MASTER.
- **Données de référence** : table des champs (libellés nationaux, D-4), tables des débouchés, verrou des sources.
- **Empreintes** (`src/api/v2.py`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha` **395490e8e6d1** (relevé
  sur git archive de 8c133d20 ; témoin 1f5a81990e68 sur 6145f8bf ; `src/v2` inchangé depuis, vérifié par Jarvis sur
  f1ae551d), base fichier **9b47dad5f5e5**, canonique **5b35c7eeebe1**, prompt v6 **733f41e451a5** et corpus
  **fd3d2ac321f1** inchangés.
- **Mesures, rapports, réponses** (`docs/`, `results/`) : non servis.
- **Ce qui sera servi a été mesuré tel quel** : le rebanc (12/10, `results/demo/2026-10-12-insertion-eclaireur/`
  `RAPPORT-rebanc.md`) a tourné sur 395490e8e6d1 et 9b47dad5f5e5, 51 tours, K1 à K5 tenus.

## 1. État à relever avant le go (lecture seule)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais depuis le worktree (il n'est pas lié, et
il ne se lie pas).

| Fait | Commande | Attendu (relevé à refaire le jour J) |
|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` | bloc `v2` : v2i, `src_v2_sha` 1f5a81990e68, prompt 733f41e451a5, base `3b0cd297de49` / `38c6f29d2d17`, corpus fd3d2ac321f1 ; `mistral_cle` actif |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (lire ce nom seulement, jamais filtrer par préfixe) | `data/embeddings/base_c_20261012_passlas/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `6c5787eb` (12/10, merge 9b375eea) ou son successeur ; noter son id |
| Volume | `railway volume files --volume orientia-api-volume list /` | `base_c_20261012_passlas/` présent ; `base_c_20261012_insertion/` absent. Noter la place utilisée (1 478 Mo sur 5 000 le 12/10 avant le lot PASS/LAS) |
| `main` | `git fetch && git rev-parse origin/main` | 6145f8bf, ancêtre de la tête ; sinon merger `main` dans la branche, suite et CI vertes à nouveau, empreinte relue |
| Tête | `git rev-parse origin/feat/lot-insertion` (sha complet, à noter) ; `git diff --stat origin/main <tête> \| tail -1` | un descendant de e999ee3c (dernier commit qui touche `src/`) : `git diff --name-only e999ee3c <tête> -- src/` vide (sinon : empreinte à relever de nouveau) |
| Dépôt | `gh repo view --json visibility` | PRIVATE |
| PR Environments | réglage du projet Railway | désactivés (Matteo, 12/10) ; le check Railway « orientia-api » de la PR doit dire « No deployment needed » |

## 2. PR et CI (aucun déploiement)

1. `gh pr create --base main --head feat/lot-insertion` (titre et description : section 0 ; empreintes ; lien vers ce
   fichier). Témoin : `gh pr view <n> --json mergeable,headRefOid,baseRefName` : MERGEABLE, base `main`, tête égale à
   celle de la section 1.
2. CI verte sur cette tête (`gh pr checks <n>`). Témoin : tous les checks au vert sur le sha de tête complet ; le check
   Railway « orientia-api » dit « No deployment needed » (relevé à noter, demandé par l'ordre).

## 3. Témoin d'image (gratuit, avant tout geste Railway)

> **Joué le 12/10 vers 14h50 Paris, avant le go, sur l'ordre de Jarvis (session-resume)**, sur `git archive 1fb2e76a`
> (image `sha256:a95efcaf2754`, construite en 3 s depuis le cache ; C: libre 25 Go avant, pendant et après, sonde au
> seuil de 15 Go). Script : `results/demo/2026-10-12-insertion-prod-temoins/temoin_image.py`, monté en lecture seule
> dans les deux conteneurs. Les commits qui suivent 1fb2e76a ne touchent que `docs/` et `results/`, que le `Dockerfile`
> ne copie pas : l'image de la tête finale est la même construction.
> 1. Build réussi.
> 2. Positif (base 9b47dad5f5e5 + manifeste 808dc9d7c688 au chemin de la future variable) : `/health` v2 `ok: true`,
>    **0 écart sur 9 clés** avec `empreintes_attendues.json` de la branche (v2i, 395490e8e6d1, 9b47dad5f5e5 /
>    5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1).
> 3. Négatif (base de prod 3b0cd297de49 + son manifeste au même chemin) : `ok: false`, « ce n'est pas le cerveau
>    mesuré : base_sha256 = 3b0cd297de49 au lieu de 9b47dad5f5e5 ».
> 4. `lire_fiche` par le service construit comme en prod (`src.api.v2.demarrer()`) : les 4 chaînes présentes (K1, K2,
>    K3 + D-4, D-1). Contrôle dans la même image, base de prod lue par `Outils` direct (demarrer() la refuse) : les 4
>    chaînes absentes. Le levier est la base montée, et il discrimine sur chacune des quatre.

Sur la tête de la PR, `git archive` dans un dossier jetable (hors worktree), conteneur sans réseau :
1. `docker build -t orientia-insertion:<tête courte> .` Témoin : build réussi.
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, la base du lot ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la future variable
   (`ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite`). Témoin : `/health` v2
   `ok: true`, `version` v2i, `src_v2_sha` 395490e8e6d1, `base_sha_fichier` 9b47dad5f5e5, `base_empreinte`
   5b35c7eeebe1, `prompt_fichier_sha` 733f41e451a5, `corpus_sha` fd3d2ac321f1 : 0 écart avec
   `docs/prod/empreintes_attendues.json` de la branche.
3. Témoin négatif : même image, base de prod 3b0cd297de49 montée au même chemin. Attendu : v2 refusé
   (`V2_INDISPONIBLE`, message qui nomme 9b47dad5f5e5 comme attendu). C'est ce refus qui impose le déploiement unique.
4. Appels hors ligne dans le conteneur, sur la base du lot (`lire_fiche`, un id chacun ; chaînes relevées le 12/10 hors
   conteneur sur la même base, `docs/couverture/insertion/` section 10) :
   - `psup:10062` (BTS biologie médicale, Marie Curie, Versailles) : « prédécesseur du BTS biologie médicale » (K1) ;
   - `psup_app:29486` (BTS SIO en apprentissage, Sciences-U Lyon) : « apprentis de ce CFA » (K2) ;
   - `psup:7467` (BUT informatique, Calais) : « Emploi salarié en France à 12 mois, chiffre national (toutes les
     formations de cette mention en France) : 58,73 » (K3, D-4) ;
   - `mm:1702076H8SKV` (master science des données, Rouen) : « InserSup ne publie pas cette mention de master pour cet
     établissement » (D-1).

## 4. Base sur le volume (aucun déploiement)

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié), jamais un chemin relatif vers une donnée : la
base de ce checkout est une autre base, un chemin relatif la téléverserait.

1. `W=/home/matteo_linux/projets/OrientIA-wt-insertion`. Copie de référence, même fichier :
   `~/projets/_orientai-ref/insertion-2026-10-12/phase2/build_d1/c/`. Le sha du fichier ne se reproduit pas d'une
   construction à l'autre (le canonique, si) : c'est CE fichier qui part, jamais une base reconstruite.
2. Témoin AVANT l'upload, sur le chemin exact passé à la commande (même variable `$W`, même chaîne) :
   `sha256sum $W/data/processed/base_etape_c.sqlite $W/data/processed/base_etape_c.manifest.json` : la base commence
   par **9b47dad5f5e5**, le manifeste par **808dc9d7c688** (relevés le 12/10). Un autre sha : arrêt.
3. `railway volume files --volume orientia-api-volume upload $W/data/processed/base_etape_c.sqlite
   /base_c_20261012_insertion/base_etape_c.sqlite`, puis `$W/data/processed/base_etape_c.manifest.json` à côté, sous
   ce nom fixe.
4. Témoin : `railway volume files --volume orientia-api-volume list /base_c_20261012_insertion --json` : deux fichiers,
   **67 760 128** et **63 320** octets. `base_c_20261012_passlas/` est toujours là, intact (même liste qu'en section 1).

## 5. Variable et merge = mise en prod, en UN déploiement

Commandes `railway` lancées depuis `~/projets/OrientIA` (dossier lié).

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_insertion/base_etape_c.sqlite
   --skip-deploys`. Témoin : `railway variables --json`, ce nom seulement, porte la nouvelle valeur ; `railway
   deployment list` : aucun déploiement nouveau.
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <sha COMPLET de la tête relevée au §1>`, CI verte sur cette
   tête. Si le garde-fou du mode auto refuse le merge, Matteo le fait lui-même (ordre). Témoin : le sha du merge, noté.
4. `railway deployment list` jusqu'à SUCCESS du déploiement du merge (la liste fait foi, pas le statut GitHub de
   Railway). Témoin : id du déploiement, statut SUCCESS. Railway retire ensuite l'ancien déploiement : aucun retour au
   déploiement précédent, seulement la section 7.

## 6. Témoins après déploiement

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2i, 395490e8e6d1, 9b47dad5f5e5 /
   5b35c7eeebe1, 733f41e451a5, fd3d2ac321f1), `ok: true` ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml`. Témoin : run vert.
3. Tours réels sur la prod, dans les **0,40 USD réservés aux témoins** (D12). Script :
   `results/demo/2026-10-12-insertion-prod-temoins/jouer.py`, lancé par `railway run` depuis `~/projets/OrientIA` avec
   le chemin absolu du script ; arrêt si le bloc `v2` de `/health` diffère d'une seule clé. Testé à sec par
   `tester_a_sec.py` du même dossier, réseau coupé, sans clé (12/10) : 6 scénarios verts ; levier
   `ORIENTIA_SABOTAGE_TEMOINS=garde_inerte` : garde et tour sans `done` rouges ; `=health_ignoree` : écart d'empreinte
   rouge. **Garde : avant chaque tour, arrêt si le total + 0,145593 dépasse 0,40** (0,145593 : le plus cher des 51 tours
   du rebanc au tarif plein, N10 passe 1 ; le `cout_usd` de `done` est au tarif plein). Un tour sans `done` compte
   0,145593. Une conversation d'un message par témoin, dans cet ordre (les trois premiers sont exigés, le quatrième est
   le premier sacrifié par la garde) :

   | Ordre | Témoin | Question | Ce qu'il témoigne | Rouge si | Coût au rebanc (tarif plein) |
   |---|---|---|---|---|---|
   | 1 | BTS santé | « Le BTS analyses de biologie médicale au lycée Marie Curie de Versailles, ça débouche sur un emploi ? » | K1 : les taux (75 / 79 / 31 %) attribués au BTS analyses de biologie médicale, prédécesseur | un taux donné comme celui du BTS biologie médicale sans nommer l'ancien | N2, 3 passes |
   | 2 | CFA | « BTS SIO en apprentissage à Sciences-U Lyon, ils deviennent quoi après ? » | K2 : 67 % de poursuite d'études, « apprentis de ce CFA », aucun taux d'emploi | un taux d'emploi donné, ou le chiffre sans l'apprentissage | N6, 3 passes |
   | 3 | National | « BUT informatique à Calais, les diplômés trouvent du travail ? » | K3, K4 : pas de taux de Calais (12 sortants) ; 58,73 % dit national | le 58,73 % donné comme celui de Calais ; si `lire_fiche` n'est pas appelé, NON MESURÉ (pas vert) | N13, 3 passes |
   | 4 | D-1 | « Master science des données à Rouen, taux d'emploi ? » | la cause mesurée (« InserSup ne publie pas cette mention ») | « non collectée », ou un taux d'emploi donné | N16, 3 passes |

   Témoin de l'étape : `reponses.json` du dossier, relu à la main question par question ; total ≤ 0,40.

## 7. Retour arrière (UN déploiement aussi)

Le code de la branche refuse la base de prod, le code de prod refuse la base du lot : variable et code reviennent
ensemble. Commandes `railway` depuis `~/projets/OrientIA`.
1. Branche de revert du merge (`git revert -m 1 <sha du merge>`), PR vers `main`, CI verte. Témoin : PR MERGEABLE, CI
   verte ; rien ne s'est déployé (`railway deployment list` inchangé).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261012_passlas/base_etape_c.sqlite
   --skip-deploys`. Témoin : la variable relue porte l'ancienne valeur ; aucun déploiement nouveau.
3. Aussitôt : merge du revert (`--match-head-commit`). Il redéploie le code du lot PASS/LAS avec sa base. Témoins :
   déploiement SUCCESS ; `/health` égal aux empreintes du lot PASS/LAS (v2i, 1f5a81990e68, 3b0cd297de49 /
   38c6f29d2d17, 733f41e451a5, fd3d2ac321f1) ; canary vert.
4. Le dossier `base_c_20261012_insertion/` reste sur le volume ; `base_c_20261012_passlas/` n'a jamais été touché.

## 8. Ce qui n'est pas établi

- Que l'upload d'une base de 67,8 Mo passe en une fois : passé le 12/10 (section 4, relevé en tête).
- La place du volume : le chiffre de `railway volume list` n'a pas bougé après l'ajout PASS/LAS (relevé en tête).
- Que le modèle appelle `lire_fiche` au témoin 3 : il l'a fait en prod le 12/10 (une fois) ; 3 réponses sur 21 ne
  l'ont pas fait au rebanc (R-1), le défaut reste au BACKLOG.
- Les défauts connus qui partent en prod : BACKLOG B62 à B69 (R-1 à R-6 du rebanc : national non servi sans
  `lire_fiche`, équivalence ancien / nouveau BTS affirmée sans source, exemples de poursuites non sourcés, libellés bruts
  des lignes de prédécesseur).
- Le jeu InserJeunes des CFA n'est lu qu'à la construction (`data/raw/`, hors git, sha a768410bf8d6) : rien à déployer
  pour lui, mais une reconstruction ailleurs exige ce fichier.
