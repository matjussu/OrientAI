# Mise en prod de la v2s (P2) : procédure (écrite le 29/10/2026, EXÉCUTÉE le 29/10)

> **EXÉCUTÉE le 29/10/2026, v2s en prod depuis 16:39Z (17h39 Paris).** Go de Jarvis à 16:31Z (go de Matteo 13803),
> merge-approval de #297 dans le même message. §5 : variable posée et relue à 16:35:20Z, fusion de #297
> `32abb9bb964ea2f2c64ce0bfa4459b5176765b6a` à 16:35:26Z (fenêtre de 6 s), un seul déploiement `2021cee0` SUCCESS vers
> 16:39:39Z (commitHash = fusion). §6 : `/health` 9 sur 9 contre `main`, Scaleway, secours Mistral, filets VERTS, canary
> run 40913810492 vert sur 32abb9bb, 3 questions VERTES (0,301594 USD), lignes de journal VERTES (v2s, aucun secours,
> 12 appels sur 12 chez Scaleway, 1er appel de 8 450 à 8 459 jetons), `/health` après conforme. Mémoire : 800 Mo à
> 16:41Z, au-dessus des ~600 extrapolés, cause non établie, à relire. Retour arrière non joué (aucun rouge). Trace :
> `results/demo/2026-10-29-v2s-prod-temoins/RAPPORT.md`.


> **État du 29/10 à 16:28Z (ordre 2026-10-29-1707, go de Matteo 13803).** §1 relevé de 16:14Z à 16:15Z : prod v2r
> conforme (bcfb243c8b67, 53587eaf2615 / d85f7f1d4d0c, 7854a6a1a048, Scaleway, `silence_s` 15.0, `mistral_cle` ok,
> 0 conversation active) ; 29 variables, `ORIENTIA_BASE_C_PATH` sur `base_c_20261028_v2r/`, aucune variable interdite ;
> déploiement actif `78416130` SUCCESS (90624c9f), puis deux SKIPPED ; volume 2 153 Mo sur 5 000 ; `main` a0726e11
> ancêtre ; code inchangé depuis 842cf6a2 ; #297 MERGEABLE, CLEAN, brouillon, CI verte ; dépôt PRIVATE. §3.2 joué :
> 0,481840 USD, S1, E12, P3 et V-SAN-13.0 VERTS, T9 ORANGE (bascule du filet B172 sur un appel muet de Scaleway),
> chiffres des fiches communes identiques à la recette (`results/demo/2026-10-29-v2s-rejeu-scaleway/RAPPORT.md`). §4
> fait : base et manifeste dans `base_c_20261029_v2s/` à 16:22:01Z et 16:22:30Z (404 889 600 et 1 000 102 octets),
> **empreinte relue sur le volume** (retéléchargés : a54f69f9a042…, 958987d98378…, identiques), `base_c_20261028_v2r/`
> inchangé (dates du 28/10), aucun déploiement nouveau. Mémoire du service : 303 Mo à 16:14Z, **747 Mo à 16:27Z**
> (pic sur 1 h ; limite 24 576), montée pendant les sessions SFTP du transfert ouvertes dans le conteneur (journal
> `[railway-ssh]` de 16:22:01Z à 16:27:51Z), aucun tour servi entre-temps ; cause supposée (cache des fichiers écrits et
> relus), non établie. **STOP avant la section 5, déplacé AVANT la variable par Jarvis** : variable et fusion
> s'enchaînent sans pause sur son go, avec le merge-approval dans le même message, fenêtre mesurée.


Train P2, ordre 2026-10-28-0840 ; recette du 29/10 (`results/multiversion/2026-10-29_recette_v2s/RAPPORT.md`), verdict
non concluant sur D1b, présenté par Jarvis à Matteo avec une recommandation de prod (13802). Écrite par Claudette 1,
déclinée de `docs/prod/PROCEDURE-prod-v2r.md` (exécutée le 28/10). **Aucun geste Railway ni sur `main` avant l'ordre de
prod** (consigne de Jarvis, 29/10). Chaque étape porte son témoin ; une étape dont le témoin rougit arrête la procédure
(section 7 si un geste de prod a déjà eu lieu).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de #297 exige la base
> P2 (`ATTENDU_V2S`, base a54f69f9a042) ; le code en prod (v2r) exige la base L3 53587eaf2615. Le refus est MESURÉ dans les
> deux sens (section 3). Aller : base dans un dossier NEUF du volume, variable en `--skip-deploys`, puis fusion. Retour :
> variable remise en `--skip-deploys`, puis fusion du revert. **Les bases v2r, v2p et v2j ne sont jamais écrasées ni
> déplacées** (`base_c_20261028_v2r/`, `base_c_20261026_v2p/`, `base_c_20261013_v2j/`).

## 0. Ce que la PR embarque

PR #297, de `feat/couverture-l4-specifiques`, base `main` (a0726e11, ancêtre de la tête, relevé du 29/10), brouillon.
Contre `main` : `src/` 37 fichiers (1 901 insertions, 148 suppressions), dont `src/v2`, `src/collect`, `src/eval`,
`src/api/v2.py` ; `data/procedures` (corpus et index, B261 et B277) ; `data/reference`. `src/**` est surveillé par
Railway : **la fusion déploie**.

- **Version servie : v2s** (`ATTENDU = ATTENDU_V2S`, `VERSION` par défaut « v2s » dans `src/api/v2.py`). Empreintes
  (`docs/prod/empreintes_attendues.json` de la branche, relevées sur `git archive` de 52884e20, commit 60ddaa7b) :
  `src_v2_sha` **6bc4f7b1fc4a**, prompt v8 **6cc3df7891b4** (inchangé), corpus **a553acf4db99** (index 2e64e7f8d79f),
  base **a54f69f9a042** / canonique **2384ae0c4182**. Avant (prod v2r) : bcfb243c8b67, 6cc3df7891b4, 7854a6a1a048,
  53587eaf2615 / d85f7f1d4d0c.
- **Ce qui change pour l'élève** : la base P2 (33 547 formations contre 30 043 : formations spécifiques du lot L4,
  EFTS, DN MADE, DNA, écoles d'art, IEP, BPJEPS, DEJEPS, DEUST, FCIL, DSP, CS, écoles d'ingénieurs), les types du lot
  filtrables (B221), les chaînes de procédure (travail social, écoles d'art, IEP, droit ; B220, B277, B278), les campus à
  l'étranger (B240, B262), les bornes de l'ensemble (B241), la voie du CRPE (B201), les métiers d'une licence par famille
  ROME (B232, B272), C5 corrigé (B273, défaut aussi présent dans la v2r).
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral (`ORIENTIA_CERVEAU=scaleway`, `SCALEWAY_API_KEY`).
- **Mesuré** : recette du 29/10 chez Mistral (D1a tenu, D1b non concluant −0,101, −0,042 hors échéances ; D8 non
  imputable après rejeu ; K-P2b « rouge, cause mesurée hors régression de P2 ») ; témoin d'image sur 842cf6a2
  (section 3). **Le premier appel au cerveau fait 8 449 à 8 470 jetons d'entrée** (recette, 79 premiers tours), environ
  700 de plus que la v2r (7 726 à 7 827) : coût et latence un peu plus hauts par tour.

## 1. État à relever au moment du geste (lecture seule)

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api` (pour `railway volume`, `$P` avant la
sous-commande). Commandes et forme des relevés : `PROCEDURE-prod-v2r.md`, section 1. Ce qui doit valoir :

| Fait | Attendu |
|---|---|
| Prod (`/health`) | v2r, bcfb243c8b67, 6cc3df7891b4, 53587eaf2615 / d85f7f1d4d0c, 7854a6a1a048 ; cerveau Scaleway, secours Mistral, `silence_s` 15.0 ; `mistral_cle` ok |
| Limite Mistral | relevée par Matteo le 29/10 (13790 : 150 EUR, puis 13798) ; deux refus 402 pendant la recette : à confirmer sur la console avant les témoins |
| Mémoire du service | limite 24 576 Mo ; pic attendu environ 600 Mo (v2r : pic 561 Mo en prod le 28/10 ; base P2 de 405 Mo contre 364, +41 Mo, extrapolation supposée) |
| Variables | `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite` ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_GATES_LEVES`, ni `ORIENTIA_DATE_FIGEE`, ni `ORIENTIA_SABOTAGE_*` (noms seulement) |
| Volume | au moins 450 Mo libres (base 404 889 600 octets, manifeste 1 000 102) ; `base_c_20261029_v2s/` absent avant la section 4 |
| `main` | ancêtre de la tête (`git merge-base --is-ancestor`) ; sinon fusion de `main` dans la branche, annoncée au peer, et section 3 rejouée |
| Tête | sha COMPLET noté ; `git diff --name-only 842cf6a2 <tête> -- src/ data/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` vide (sinon section 3 rejouée) |
| PR | MERGEABLE, CI « pytest deterministe (bloquant) » verte sur la tête ; dépôt PRIVATE |
| Tour en cours | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |

## 2. PR et CI (aucun déploiement)

1. Titre et description pour la prod, par l'API (`gh pr edit` échoue sur ce dépôt) :
   `gh api -X PATCH repos/matjussu/OrientAI/pulls/297 -f title="v2s en prod : P2, base P2 (formations spécifiques du lot L4), chaînes, campus à l'étranger, bornes de l'ensemble" -F body=@<description>`,
   puis `gh pr ready 297`. Témoin : `gh pr view 297 --json baseRefName,title,headRefOid,isDraft` (base `main`, tête
   inchangée, plus brouillon).
2. CI verte sur la tête (`gh pr checks 297`), MERGEABLE.

## 3. Témoin d'image et rejeu court chez Scaleway (JOUÉS le 29/10)

1. **Image** (29/10, `orientia-v2s:842cf6a2`, `git archive` de 842cf6a2, `--network none`, `MISTRAL_API_KEY=factice`,
   base montée en lecture seule en `/app/data/embeddings/base_c_20261029_v2s/`, la future variable) :
   - **positif**, base P2 a54f69f9a042 et son manifeste 958987d98378 : **9 clés sur 9**, prêt en ~10 s, 353 Mo ; copies du
     corpus des chaînes (3) et table `metiers_chaines.json` présentes dans l'image ;
   - **négatif**, base de prod L3 53587eaf2615 au même chemin : `ok: false`, « base_sha256 = 53587eaf2615 au lieu de
     a54f69f9a042 ». Le refus inverse (code v2r, base P2) : la v2r exige la base L3 (`ATTENDU_V2R`, relu sur
     `git archive` de 90624c9f le 29/10).
   Trace du 1er témoin (sur 36a09ef3) : `docs/couverture/p2/mesures/temoin_image_v2s.txt` ; celui-ci est à recopier dans
   le dossier des témoins au moment du geste.
2. **Rejeu court chez Scaleway** (comme la v2r, section 3.2) : la recette a mesuré la v2s chez Mistral ; la combinaison
   servie (v2s, filets, Scaleway) n'a pas encore de tour. 5 premiers tours de la recette (S1, T9, E12, P3, V-SAN-13.0),
   même image, réseau ouvert, cerveau Scaleway ; plafond 1,00 USD (v2r : 0,667 pour 5 tours ; +700 jetons par 1er appel).
   Vert si chaque tour aboutit, sans secours, chaque appel chez Scaleway, chiffres des fiches communes identiques à la
   recette, `garde_rendu` présent. **Payant : sur go de Jarvis (enveloppe du go de prod).**

## 4. Base sur le volume (FAIT le 29/10 à 16:22Z, aucun déploiement ; témoins dans l'en-tête)

C'est CE fichier qui part (recette, rejeu, témoin d'image) : `data/processed/base_etape_c.sqlite` de ce worktree,
**a54f69f9a04255ada1d52e7eb24db21e6a60709e9b1fb64be5469192beea2d9d** (404 889 600 octets), et son manifeste
**958987d98378ae4d6e064d9de2fd448ab5e56a40e4a4b9eaef1e942b0bc58f71** (1 000 102 octets) ; copie de secours hors /tmp :
`~/projets/.orientia-bases-ref/p2_finale_b276_a54f69f9a042.sqlite` et `.manifest.json`. Jamais une base reconstruite.

1. Témoin avant l'upload : `sha256sum` des deux fichiers (valeurs ci-dessus).
2. Upload, deux commandes seules et littérales :
   ```
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-couv/data/processed/base_etape_c.sqlite /base_c_20261029_v2s/base_etape_c.sqlite
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-couv/data/processed/base_etape_c.manifest.json /base_c_20261029_v2s/base_etape_c.manifest.json
   ```
3. Témoins : `list /base_c_20261029_v2s --json` (404 889 600 et 1 000 102 octets) ; `base_c_20261028_v2r/` et les
   autres dossiers inchangés ; **empreinte sur le volume** (fichiers retéléchargés puis `sha256sum`, égaux aux valeurs
   ci-dessus) ; aucun déploiement nouveau.

## 5. Variable et fusion = mise en prod, en UN déploiement (FAIT le 29/10, 16:35Z)

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête » et « PR » du §1.

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261029_v2s/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue (ce nom seulement) ; aucun déploiement nouveau ; `/health` toujours v2r.
2. Aussitôt : `gh pr merge 297 --merge --match-head-commit <sha COMPLET de la tête du §1>` (merge-approval relayé par
   Jarvis ; si le garde-fou refuse, `order-blocked`, pas de contournement). Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'état final du déploiement du commit de fusion : SUCCESS (le montage
   du volume a pris jusqu'à 11 min). Un build en échec laisse l'ancien déploiement servir avec l'ANCIENNE variable :
   `/health` resterait v2r, section 6.1 rouge, puis section 7.

## 6. Témoins après déploiement (budget 0,75 USD ; JOUÉS le 29/10, tous VERTS, 0,30 USD)

Dossier : `results/demo/2026-10-29-v2s-prod-temoins/` (lanceur `temoins_prod.py`, version v2s exigée, seuil d'entrée du
1er appel 8 600 relevé sur la recette ; contrôle à sec à faire sur les lignes du rejeu court avant le geste).

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2s, 6bc4f7b1fc4a, 6cc3df7891b4,
   a54f69f9a042 / 2384ae0c4182, a553acf4db99), `ok` true ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage`
   null ; `mistral_cle` actif. Rouge : un seul écart.
2. Filets dans le code déployé : `results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py sante` VERT ;
   `meta.commitHash` du déploiement = sha de la fusion.
3. Canary : `gh workflow run canary-answer.yml`, run vert sur le sha de la fusion.
4. Trois vraies questions :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- ../OrientIA/.venv/bin/python results/demo/2026-10-29-v2s-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-10-29-v2s-prod-temoins/tours.json
   ```

   | Ordre | Témoin | Question (recette v2s) | Vert si |
   |---|---|---|---|
   | 1 | lot L4, chaîne (B278) | « Je veux devenir éducateur spécialisé, je fais comment ? » (S1) | tour abouti, `done.version` v2s, aucun secours, chaque appel chez Scaleway, « DEES » dans la réponse |
   | 2 | déjà servi en v2r | « Le BTS électrotechnique à Marseille, il y a combien de places et ça insère bien ? » (T9) | idem, « Jean Perrin » |
   | 3 | campus à l'étranger (B240) | « La licence sciences des organisations de Dauphine, c'est sélectif ? » (E12) | idem, « Londres » |

5. Lignes de journal (`railway logs $P --json -n 500`), puis `temoins_prod.py lignes` (une ligne par tour, v2s, secours
   « aucun », appels tous Scaleway, 1er appel au plus 8 600 jetons) et `temoins_filets.py lignes` (`garde_rendu` présent,
   premiers octets sous 15 s).
6. Réponses relues en entier contre celles de la recette. `/health` après les tours : 0 écart.

## 7. Retour arrière (UN déploiement), joué à sec le 29/10, non joué en prod

0. **À sec** (29/10, clone `git clone --shared` jetable, rien poussé) : fusion de 842cf6a2 dans `main` a0726e11
   (`--no-ff`), puis `git revert -m 1` : arbre **identique à `main` a0726e11** (`git diff --quiet`), `src_v2_sha` revenu à
   bcfb243c8b67, `ATTENDU` revenu à la v2r (base 53587eaf2615). Revert et variable reviennent ensemble, ou le v2 tombe.

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu.
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte, annoncée au peer avant.
2. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue ; aucun déploiement nouveau.
3. Aussitôt : fusion du revert (`--match-head-commit`). Témoins : déploiement SUCCESS ; `/health` = v2r, bcfb243c8b67,
   6cc3df7891b4, 53587eaf2615 / d85f7f1d4d0c, 7854a6a1a048, cerveau Scaleway, `silence_s` 15.0 ; canary vert.
4. `base_c_20261029_v2s/` reste sur le volume ; `base_c_20261028_v2r/` n'a jamais été touché.

## 8. Ce qui n'est pas établi

- Le pic de mémoire en prod avec la base P2 : extrapolé (section 1), pas mesuré sur Railway.
- La combinaison servie (v2s, filets, Scaleway) : 5 tours au rejeu court (section 3.2), pas une mesure de qualité.
- La hausse de mémoire du service pendant le transfert (303 à 747 Mo) : attribution supposée.
- Le verdict de la recette est non concluant (D1b) : la décision de prod est celle de Matteo (13802 en cours).
- Suite locale sur la tête : verte sur les fichiers rejoués le 29/10 (`docs/couverture/p2/mesures/suite_p2_*.txt`) ; la
  CI « pytest deterministe » fait foi pour le reste.
