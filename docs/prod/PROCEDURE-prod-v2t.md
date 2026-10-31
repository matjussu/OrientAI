# Mise en prod de la v2t (lot Dauphine et F1) : procédure (écrite et EXÉCUTÉE le 30/10/2026)

> **Exécutée le 30/10/2026** (ordre 2026-10-30-1840). §1 relevé conforme à 17:37Z ; §3.2 rejeu court chez Scaleway
> 0,786381 USD (Q8 rouge au 1er tirage sur la désignation, rejoué juste ; `results/demo/2026-10-30-v2t-rejeu-scaleway/`) ;
> §4 base dans `base_c_20261030_v2t/` à 17:46Z, empreinte relue sur le volume ; §5 par Jarvis (Matteo 13912, après le
> refus du classifieur côté Claudette 1) : variable à 19h05:2x, fusion de #303 à 19h05:36, **merge 2a48941f**,
> déploiement Railway **e244b5f1** SUCCESS à 18:11:42Z ; §6 tous VERTS, 0,360282 USD
> (`results/demo/2026-10-30-v2t-prod-temoins/RAPPORT.md`). Rouge vu ensuite par Jarvis dans le front (ids `[univ:...]`
> au texte, B336) : pas de retour arrière, correctif front OrientAI_Platform #120. Retour arrière, si besoin : §7 avec
> le sha de fusion 2a48941f.

Ordre 2026-10-30-0840 et avenant F1 (Matteo 13851) ; recette du 30/10 (`results/multiversion/2026-10-30_recette_v2t/
RAPPORT.md`), verdict non concluant sur D1b seul (-0,089 après rejeu), présenté par Jarvis à Matteo : « go A, et mise en
prod aussi ce soir » (13908). Écrite par Claudette 1, déclinée de `docs/prod/PROCEDURE-prod-v2s.md` (exécutée le 29/10).
**Aucun geste Railway ni sur `main` avant l'ordre de prod** (consigne de Jarvis, 30/10). Chaque étape porte son témoin ;
une étape dont le témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu lieu). **STOP avant la
section 5** : variable et fusion s'enchaînent sans pause sur le go de Jarvis, avec le merge-approval dans le même message.

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de #303 exige la base
> v2t (`ATTENDU_V2T`, base 2e86c1b31161) ; le code en prod (v2s) exige la base P2 a54f69f9a042. Le refus est MESURÉ dans
> les deux sens (section 3). Aller : base dans un dossier NEUF du volume, variable en `--skip-deploys`, puis fusion. Retour :
> variable remise en `--skip-deploys`, puis fusion du revert. **Les bases v2s, v2r, v2p et v2j ne sont jamais écrasées ni
> déplacées** (`base_c_20261029_v2s/`, `base_c_20261028_v2r/`, `base_c_20261026_v2p/`, `base_c_20261013_v2j/`).
> **Fenêtre v2s sur base v2t** : la variable posée seule ne déploie rien (`--skip-deploys`) ; le conteneur v2s en service
> garde la base qu'il a ouverte au démarrage. Un redémarrage entre la variable et la fusion ferait démarrer la v2s sur la
> base v2t, qu'elle refuse (`ATTENDU_V2S`) : v2 indisponible. D'où variable puis fusion AUSSITÔT (le 29/10 : 6 s), et en
> cas d'arrêt entre les deux, variable remise sur `base_c_20261029_v2s/` avant toute autre chose.

## 0. Ce que la PR embarque

PR #303, de `feat/dauphine-lot`, base `main` (fd45fc21, ancêtre de la tête, relevé du 30/10), brouillon. `src/**` est
surveillé par Railway : **la fusion déploie**. Le front F1 est DÉJÀ en prod (#119, fusionné 890553bf, vérifié par Jarvis le
30/10) : il lit les champs `universite` facultatifs et sert aussi la v2s ; rien à déployer côté front.

- **Version servie : v2t** (`ATTENDU = ATTENDU_V2T`, `VERSION` par défaut « v2t » dans `src/api/v2.py`). Empreintes
  (`docs/prod/empreintes_attendues.json` de la branche, relevées par `relever_empreintes_v2t.py` sur la base de la recette,
  `src_v2_sha` identique sur `git archive`, commit d94d9ffb) : `src_v2_sha` **f9853139b994**, prompt v10
  **8c50fd5d2442** (validé par Matteo, 13863), corpus **feb4fb4806ed**, base **2e86c1b31161** / canonique
  **47892be34907**. Avant (prod v2s) : 6bc4f7b1fc4a, 6cc3df7891b4, a553acf4db99, a54f69f9a042 / 2384ae0c4182.
- **Ce qui change pour l'élève** : 130 fiches nées du site de Dauphine (`univ:`, 33 631 formations dans la fiche « Comment
  je fonctionne »), valeurs « selon l'université » (capacité, programme, prérequis, candidature, langue, stage,
  alternance), poursuites du site par année (`suites`), alias MIDO, fiches du site dans la recherche, métiers cités par
  l'université (`metiers` sur une fiche du site), capacité du site à côté de MonMaster, `types=licence` qui accepte les
  fiches au grade de licence (+27, toutes de Dauphine), prompt v10.
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral (`ORIENTIA_CERVEAU=scaleway`, `SCALEWAY_API_KEY`).
- **Mesuré** : recette du 30/10 chez Mistral (K durs verts ; D1a tenu et D1b -0,089 non concluant après le rejeu R3 ; D8
  non imputable après rejeu) ; témoin d'image sur d94d9ffb (section 3). **Le premier appel au cerveau fait 8 649 à 8 858
  jetons d'entrée** sur les premiers tours de la recette (vertical et lot v2), environ 200 de plus que la v2s.

## 1. État à relever au moment du geste (lecture seule)

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api` (pour `railway volume`, `$P` avant la
sous-commande). Commandes et forme des relevés : `PROCEDURE-prod-v2r.md`, section 1. Ce qui doit valoir :

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2s, 6bc4f7b1fc4a, 6cc3df7891b4, a54f69f9a042 / 2384ae0c4182, a553acf4db99 ; cerveau Scaleway, secours Mistral, `silence_s` 15.0 ; `mistral_cle` ok (alerte 402 en prod depuis #302) |
| Mémoire du service | limite 24 576 Mo ; v2s en prod : 800 Mo à 16:41Z le 29/10 (cause non établie) ; base v2t de 406 Mo contre 405 : pas de hausse attendue (supposé) |
| Variables | `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261029_v2s/base_etape_c.sqlite` ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_GATES_LEVES`, ni `ORIENTIA_DATE_FIGEE`, ni `ORIENTIA_SABOTAGE_*` (noms seulement) |
| Volume | au moins 450 Mo libres (base 406 392 832 octets, manifeste 1 153 345) ; `base_c_20261030_v2t/` absent avant la section 4 |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor`) ; sinon fusion de `main` dans la branche, annoncée au peer, et section 3 rejouée |
| Tête | sha COMPLET noté ; `git diff --name-only d94d9ffb <tête> -- src/ data/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` vide (sinon section 3 rejouée) ; le 30/10 à 18h30, tête a84957e9 (commits de recette et de docs seulement) |
| PR | MERGEABLE, CI « pytest deterministe (bloquant) » verte sur la tête ; dépôt PRIVATE (`gh repo view --json visibility`) |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |
| Disque local | C: au moins 15 Go libres avant la copie de secours de la section 4 (16,4 Go le 30/10 à 18h) |

## 2. PR et CI (aucun déploiement)

1. Titre et description pour la prod, par l'API (`gh pr edit` échoue sur ce dépôt) :
   `gh api -X PATCH repos/matjussu/OrientAI/pulls/303 -f title="v2t en prod : lot Dauphine (fiches du site de l'université) et F1" -F body=@<description>`,
   puis `gh pr ready 303`. Témoin : `gh pr view 303 --json baseRefName,title,headRefOid,isDraft` (base `main`, tête
   inchangée, plus brouillon).
2. CI verte sur la tête (`gh pr checks 303`), MERGEABLE.

## 3. Témoin d'image et rejeu court chez Scaleway

1. **Image** (JOUÉ le 30/10, `orientia-v2t:d94d9ffb`, `git archive` de d94d9ffb, `--network none`,
   `MISTRAL_API_KEY=factice`, base montée en lecture seule au chemin du témoin, `results/demo/2026-10-13-v2l-prod-temoins/
   temoin_image.py health`) :
   - **positif**, base v2t 2e86c1b31161 et son manifeste : **9 clés sur 9**, 300 Mo ; journal « v2 prêt » avec les
     empreintes de la section 0 ;
   - **négatif**, base du gel 2c614d46a01f au même chemin : `ok: false`, « base_sha256 = 2c614d46a01f au lieu de
     2e86c1b31161 ». Le refus inverse (code v2s, base v2t) : mesuré le 30/10 sur `git archive` de 7abafae2 (R3) :
     « base_sha256 = 2e86c1b31161 au lieu de a54f69f9a042 ».
   Si la tête diffère de d94d9ffb sur les chemins du §1, image et témoins rejoués sur la tête. Au moment du geste, monter
   la base au chemin FUTUR (`/app/data/embeddings/base_c_20261030_v2t/`) et recopier la trace dans le dossier des témoins.
2. **Rejeu court chez Scaleway** : la recette a mesuré la v2t chez Mistral ; la combinaison servie (v2t, filets,
   Scaleway) n'a pas encore de tour. Lanceur ÉCRIT, non joué : `results/demo/2026-10-30-v2t-rejeu-scaleway/rejeu.py`
   (5 premiers tours de la recette : Q1, Q6, Q8 de R1bis, E12 de l'éco, V-SAN-13.0 ; lecture des tours de référence
   vérifiée à sec le 30/10), même image, réseau ouvert, cerveau Scaleway ; plafond **1,00 USD**. Vert si chaque tour
   aboutit, sans secours, chaque appel chez Scaleway, au moins une fiche commune avec la recette quand la recette en a,
   `garde_rendu` présent. Témoin du contrôle d'artefacts (`rejeu.py temoin`) joué avant le premier appel. Moyen de passer
   `SCALEWAY_API_KEY` au conteneur local : décision de Jarvis (le 29/10, `railway run`). **Payant : sur go de Jarvis.**

## 4. Base sur le volume (aucun déploiement)

C'est CE fichier qui part (recette R1bis, R2, R3, témoin d'image) : `data/processed/base_etape_c.sqlite` du worktree
`~/projets/OrientIA-wt-dauphine`, **2e86c1b311619db8da68b20e069a27663c4d3cdadb12bcc4e93e0bd3976300b8** (406 392 832 octets),
et son manifeste **b4d0499d93554417a718626ce3aa380083661f75d011de9a45b2825047e2bcee** (1 153 345 octets). Jamais une
base reconstruite.

0. Copie de secours hors du worktree, AVANT l'upload (C: au moins 15 Go après) :
   `~/projets/.orientia-bases-ref/v2t_finale_2e86c1b31161.sqlite` et `.manifest.json` ; `sha256sum` relu sur la copie.
1. Témoin avant l'upload : `sha256sum` des deux fichiers (valeurs ci-dessus).
2. Upload, deux commandes seules et littérales :
   ```
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-dauphine/data/processed/base_etape_c.sqlite /base_c_20261030_v2t/base_etape_c.sqlite
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-dauphine/data/processed/base_etape_c.manifest.json /base_c_20261030_v2t/base_etape_c.manifest.json
   ```
3. Témoins : `list /base_c_20261030_v2t --json` (406 392 832 et 1 153 345 octets) ; `base_c_20261029_v2s/` et les
   autres dossiers inchangés ; **empreinte sur le volume** (fichiers retéléchargés puis `sha256sum`, égaux aux valeurs
   ci-dessus) ; aucun déploiement nouveau ; mémoire du service relevée (le 29/10, +444 Mo pendant les sessions SFTP).

**STOP ICI** : rapport à Jarvis (sections 1 à 4, témoins) ; la section 5 attend son go et le merge-approval.

## 5. Variable et fusion = mise en prod, en UN déploiement

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête » et « PR » du §1.

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue (ce nom seulement) ; aucun déploiement nouveau ; `/health` toujours v2s.
2. Aussitôt : `gh pr merge 303 --merge --match-head-commit <sha COMPLET de la tête du §1>` (merge-approval relayé par
   Jarvis ; si le garde-fou refuse, `order-blocked`, pas de contournement ; si la fusion n'a pas lieu, variable remise
   sur `base_c_20261029_v2s/` en `--skip-deploys` avant toute autre chose). Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'état final du déploiement du commit de fusion : SUCCESS (le montage
   du volume a pris jusqu'à 11 min). Un build en échec laisse l'ancien déploiement servir avec l'ANCIENNE variable
   lue au démarrage : `/health` resterait v2s, section 6.1 rouge, puis section 7.

## 6. Témoins après déploiement (budget 0,75 USD)

Dossier : `results/demo/2026-10-30-v2t-prod-temoins/` (lanceur `temoins_prod.py`, ÉCRIT, non joué : version v2t exigée,
seuil d'entrée du 1er appel 9 000 relevé sur la recette ; contrôle à sec de `lignes` sur les lignes du rejeu court avant
le geste).

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2t, f9853139b994, 8c50fd5d2442,
   2e86c1b31161 / 47892be34907, feb4fb4806ed), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage`
   null ; `mistral_cle` actif. Rouge : un seul écart.
2. Filets dans le code déployé : `results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py sante` VERT ;
   `meta.commitHash` du déploiement = sha de la fusion.
3. Canary : `gh workflow run canary-answer.yml`, run vert sur le sha de la fusion.
4. Trois vraies questions :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- ../OrientIA/.venv/bin/python results/demo/2026-10-30-v2t-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-10-30-v2t-prod-temoins/tours.json
   ```

   | Ordre | Témoin | Question (recette v2t) | Vert si |
   |---|---|---|---|
   | 1 | suites du site (K-T1) | « Que faire après la L1 MIDO de Dauphine ? » (Q1) | tour abouti, `done.version` v2t, aucun secours, chaque appel chez Scaleway, « Mathématiques-Économie » dans la réponse, aucun métier |
   | 2 | capacité du site (K-T4) | « Combien de places en M1 MIAGE à Dauphine ? » (Q6) | idem, « 80 places » |
   | 3 | campus à l'étranger (B240) | « La licence sciences des organisations de Dauphine, c'est sélectif ? » (E12) | idem, « Londres » |

5. Lignes de journal (`railway logs $P --json -n 500`), puis `temoins_prod.py lignes` (une ligne par tour, v2t, secours
   « aucun », appels tous Scaleway, 1er appel au plus 9 000 jetons) et `temoins_filets.py lignes` (`garde_rendu` présent,
   premiers octets sous 15 s).
6. Réponses relues en entier contre celles de la recette ; la fiche d'une L2 du site ouverte dans le front de prod
   (bouton « Voir sur le site de Dauphine », section « SELON L'UNIVERSITÉ ») ; `/health` après les tours : 0 écart.

## 7. Retour arrière (UN déploiement), joué à sec le 30/10, non joué en prod

0. **À sec** (30/10, clone `git clone --shared` jetable dans le scratchpad, rien poussé) : fusion `--no-ff` de la tête
   a84957e9 dans `main` fd45fc21 (`src_v2_sha` f9853139b994, base attendue 2e86c1b31161), puis `git revert -m 1` : arbre
   **identique à `main` fd45fc21** (`git diff --quiet`), `src_v2_sha` revenu à **6bc4f7b1fc4a**, `ATTENDU` revenu à la
   base **a54f69f9a042**, `VERSION` v2s. Revert et variable reviennent ensemble, ou le v2 tombe.

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu.
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte, annoncée au peer avant.
2. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261029_v2s/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue ; aucun déploiement nouveau.
3. Aussitôt : fusion du revert (`--match-head-commit`). Témoins : déploiement SUCCESS ; `/health` = v2s, 6bc4f7b1fc4a,
   6cc3df7891b4, a54f69f9a042 / 2384ae0c4182, a553acf4db99, cerveau Scaleway, `silence_s` 15.0 ; canary vert.
4. `base_c_20261030_v2t/` reste sur le volume ; `base_c_20261029_v2s/` n'a jamais été touché. Le front F1 reste : il sert
   la v2s (champs `universite` facultatifs, vérifié au déploiement de #119).

## 8. Ce qui n'est pas établi

- Le pic de mémoire en prod avec la base v2t : supposé égal à celui de la v2s (base de même taille), pas mesuré.
- La combinaison servie (v2t, filets, Scaleway) : 5 tours au rejeu court (section 3.2), pas une mesure de qualité.
- Le verdict de la recette est non concluant (D1b -0,089) ; la décision de prod est celle de Matteo (13908, « go A »).
- Suite locale complète verte sur d94d9ffb (30/10 : 5 213 réussis, 0 rouge, dix tranches) ; la CI « pytest
  deterministe » fait foi sur la tête.
