# Mise en prod de la v2r (P1) : procédure (écrite le 28/10/2026, EXÉCUTÉE le 28/10 de 06:59Z à 07:09Z)

> **Exécutée** (go de l'étape 8 par Jarvis à 06:58Z) : §2 #296 re-ciblée sur `main`, prête, CI verte sur d9207888
> (run 40647056298), CLEAN ; §1 aucun tour en cours (aucune ligne v2 sur 200), `/health` v2p. §5 variable à 07:00:00Z
> (relue, aucun déploiement, `/health` toujours v2p), fusion de #296 `90624c9f4768e469f7f176c4c3b2a604392ad0d1` à
> 07:00:07Z ; déploiement `78416130` SUCCESS à 07:05:19Z, `90768cda` REMOVED. §6 : `/health` 9 sur 9 contre `main`,
> Scaleway, secours Mistral ; filets VERTS (`silence_s` 15.0, fichiers dans le commit déployé) ; canary run 40647872259
> vert sur 90624c9f ; 3 questions VERTES (0,378281 USD) ; lignes de journal VERTES (v2r, aucun secours, tout chez
> Scaleway, 1er appel 7 726 à 7 735 jetons, `garde_rendu` null, premiers octets 0,26 à 0,99 s) ; `/health` après
> conforme ; mémoire 312 Mo en moyenne, pic 561 Mo. #297 re-ciblée sur `main`. Retour arrière non joué (aucun rouge).
> Trace : `results/demo/2026-10-28-v2r-prod-temoins/RAPPORT.md`.

Ordre 2026-10-28-0720-claudette2-clairiere-prod-p1 (Jarvis), go de Matteo 13691 (P1 en prod et fusion de #295). Écrite
par Claudette 2, déclinée de `docs/prod/PROCEDURE-prod-v2p.md` (dernier changement de base, exécutée le 26/10). Chaque
étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu
lieu). **Faits avant le stop de l'étape 7 de l'ordre** : fusion de #295, fusion de `main` dans la branche, suite, témoin
d'image, rejeu court, base sur le volume (sections 1 à 4). **Attend le go de Jarvis** : sections 5 et 6.

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de #296 exige la base
> L3 (`ATTENDU_V2R`, base 53587eaf2615), le code en prod la base v2p 2389eda134b9 : une variable seule ou une fusion seule
> ferait refuser le v2 (`V2_INDISPONIBLE`). Le refus est MESURÉ (section 3). Aller : base dans un dossier NEUF du volume
> (fait), variable en `--skip-deploys`, puis fusion. Retour : variable remise en `--skip-deploys`, puis fusion du revert.
> **Les bases v2p et v2j ne sont jamais écrasées ni déplacées** : `base_c_20261026_v2p/` et `base_c_20261013_v2j/`.

## 0. Ce que la PR embarque

PR #296, de `feat/v2r-moteur-p1`, aujourd'hui vers `feat/couverture-l3-licences-but` : à **re-cibler sur `main`** avant la
fusion (CLAUDE.md, section 8 : une PR empilée fusionnée dans une autre branche n'atteint jamais `main`). Elle contient
les commits de #290 (L1, BTS), #291 (L2, masters) et #293 (L3, licences, BUT, CPGE littéraires), ceux de la v2r, et la
fusion de `main` ecef39be (7d012276). Contre `main` : 499 fichiers, dont `src/v2` (9), `src/collect` (11), `src/eval`
(4), `src/api` (1), `src/base_c` (1), `data/procedures` (4), `data/reference` (24). `src/**` est surveillé par Railway :
**la fusion déploie** (les fusions de docs seuls donnent SKIPPED : #292 le 27/10, #295 le 28/10, `d821beda`).

- **Version servie : v2r** (`ATTENDU = ATTENDU_V2R` dans `src/api/v2.py` ; `ORIENTIA_V2_VERSION` n'existe pas en prod,
  relevé du 28/10 à 06:24Z). Empreintes (`docs/prod/empreintes_attendues.json` de la branche) : `src_v2_sha`
  **bcfb243c8b67**, prompt v8 **6cc3df7891b4** (inchangé), corpus **7854a6a1a048**, base **53587eaf2615** / canonique
  **d85f7f1d4d0c**. Avant (prod v2p) : 1fdc4860dbb1, 6cc3df7891b4, d23a444806cd, 2389eda134b9 / 1fe4c7040102.
- **Ce qui change pour l'élève** : la base L3 (30 043 formations contre 6 530 : BTS de toutes spécialités, masters,
  licences et BUT par leur mention, CPGE littéraires), la phrase de périmètre (17 domaines), le filtre `domaines` (17
  clés), les sigles de BTS et de BUT (B194), la chaîne des prépas réservée aux voies scientifiques (B212).
- **Filets B172 et B174** (en prod depuis le 27/10, `fd84ccac`) : apportés par la fusion de `main` dans la branche
  (7d012276). Sans cette fusion, une fusion de #296 les aurait gardés (git garde ce que `main` a déjà), mais la prod aurait
  servi une combinaison non mesurée, et un `railway up` depuis la branche les aurait retirés. `src_v2_sha` inchangé par la
  fusion (bcfb243c8b67 avant et après, les filets vivent dans `src/api`).
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral (`ORIENTIA_CERVEAU=scaleway`, `SCALEWAY_API_KEY` restent).
- **Mesuré** : recette P1 réussie selon la règle (`results/multiversion/2026-10-28_recette_v2r/RAPPORT.md`, chez
  Mistral, sans les filets) ; témoin d'image et rejeu court sur le code fusionné, chez Scaleway (section 3).
- **Après la fusion** : #290 voit ses commits dans `main` ; #291 et #293 restent ouvertes (base sur une autre branche),
  Jarvis décide de leur fermeture. #297 (L4, Claudette 1) se re-cible sur `main` (section 6.7).

## 1. État relevé (lecture seule, 28/10 entre 06:23Z et 06:41Z ; à refaire au moment du geste)

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api` (projet non lié ; pour `railway volume`, `$P`
se place avant la sous-commande).

| Fait | Commande | Relevé du 28/10 |
|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` (06:23:48Z) | `v2.ok` true, v2p, 1fdc4860dbb1, 6cc3df7891b4, 2389eda134b9 / 1fe4c7040102, d23a444806cd ; cerveau `actif` scaleway, secours mistral `zai-glm-5-3`, `silence_s` 15.0, `anomalie` et `sabotage` null ; `mistral_cle` actif, ok ; `conversations_actives` 0 |
| Mémoire du service | `railway metrics $P --memory --since 7d --json` (06:24Z) | limite **24 576 Mo** ; actuelle 142 Mo, moyenne 162 Mo, **pic 414 Mo** sur 7 jours |
| Pic attendu avec la base de 364 Mo | image du code fusionné, base L3 montée (`docker stats`, section 3) ; B184 | conteneur : 250 Mo au démarrage, 257 Mo après 5 tours ; B184 : processus des outils 89,7 Mo (v2p) contre 259,5 Mo (base de 394 Mo), soit +170 Mo. Attendu en prod : environ 310 Mo au repos (142 + 170) et **environ 585 Mo au pic** (414 + 170), sous 3 % de la limite. Extrapolation additive, supposée. Le contrôle d'empreinte lit la base par blocs (`_sha256_fichier`), pas en entier |
| Variables | `railway variable list $P --json` : les NOMS, la valeur de `ORIENTIA_BASE_C_PATH` seulement | 29 noms ; `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite` ; `ORIENTIA_CERVEAU` = scaleway ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_GATES_LEVES`, ni `ORIENTIA_DATE_FIGEE`, ni `ORIENTIA_SABOTAGE_*` |
| Déploiement actif | `railway deployment list $P --json` | `90768cda` SUCCESS (fd84ccac, filets) ; après lui `d821beda` SKIPPED (ecef39be, #295) |
| Volume | `railway volume $P list --json` ; `railway volume $P files --volume orientia-api-volume list /` | **1 786 Mo sur 5 000** avant l'upload, soit 3 214 Mo libres ; `base_c_20261026_v2p/` (103 194 624 / 110 539) et `base_c_20261013_v2j/` (68 034 560 / 63 559) présents ; `base_c_20261028_v2r/` absent avant la section 4. Après l'upload : environ 2 849 Mo libres (calcul ; la mesure du volume relue à 06:41Z disait encore 1 786 Mo, non rafraîchie) |
| `main` | `git fetch && git rev-parse origin/main` | ecef39be, ancêtre de la tête (`git merge-base --is-ancestor`) |
| Tête | `git rev-parse origin/feat/v2r-moteur-p1` (sha complet, à noter au geste) | un descendant de 7d012276 dont `git diff --name-only 7d012276 <tête> -- src/ data/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` est vide (sinon : section 3 à rejouer) |
| PR | `gh pr view 296 --json mergeable,mergeStateStatus,headRefOid,isDraft,baseRefName` ; `gh pr checks 296` | MERGEABLE ; « pytest deterministe (bloquant) » pass sur 7d012276 (run 40643506681) ; base `feat/couverture-l3-licences-but` jusqu'à la section 2 |
| Dépôt | `gh repo view --json visibility` | PRIVATE |
| Tour en cours | `railway logs $P --json -n 200` | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle |
| Heure | horloge | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |

## 2. PR et CI (aucun déploiement)

1. Re-cibler #296 sur `main`, titre et description pour la prod, par l'API (`gh pr edit` échoue sur ce dépôt, erreur
   GraphQL « Projects (classic) ») :
   ```
   gh api -X PATCH repos/matjussu/OrientAI/pulls/296 -f base=main -f title="v2r en prod : P1, base L3 (BTS, masters, licences, BUT, CPGE littéraires), avec les filets B172 et B174" -F body=@<fichier de description>
   ```
   Témoin : `gh pr view 296 --json baseRefName,title,headRefOid` : base `main`, tête inchangée. Puis `gh pr ready 296`.
2. CI verte sur la tête (`gh pr checks 296`), `mergeable` MERGEABLE contre `main`. Aucun check Railway.

## 3. Témoin d'image et rejeu court (JOUÉS le 28/10, avant tout geste Railway)

Trace : `results/demo/2026-10-28-v2r-rejeu-fusion/` (`temoin_image.txt`, `RAPPORT.md`).

1. **Image** : `git archive 7d0122764ed05f5e4c2198b749b361672968e809`, `docker build` : `orientia-v2r:7d012276`, étape
   `COPY docs/cerveau/v2/prompt_conseiller_v8.txt` présente, `src/api/garde_rendu.py` et `src/api/flux_scaleway.py`
   dans l'image. Conteneurs `--network none`, `MISTRAL_API_KEY=factice`, base et manifeste montés en lecture seule en
   `/app/data/embeddings/base_c_20261028_v2r/`, `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite`
   (la future variable) ; contrôle `results/demo/2026-10-13-v2l-prod-temoins/temoin_image.py health`.
   - **Positif** (base 53587eaf2615, manifeste 1fcc3e7a0a9f) : **9 clés sur 9**, v2r ; prêt en 14 s. Avec
     `ORIENTIA_CERVEAU=scaleway` : 9 sur 9, cerveau Scaleway, secours Mistral, `silence_s` 15.0.
   - **Négatif** (même image, base de prod v2p 2389eda134b9 au même chemin) : `ok: false`, « ce n'est pas le cerveau
     mesuré : base_sha256 = 2389eda134b9 au lieu de 53587eaf2615 ».
2. **Rejeu court** (0,667238 USD sur 1,50) : la même image, réseau ouvert, cerveau Scaleway, 5 premiers tours de la
   recette (T9, M10, L6, E5, V-INF-02) : VERT x5, fiches de la recette retrouvées (4/4, 8/8, 1/1, aucune des deux côtés,
   5/7), chiffres des fiches communes identiques, `garde_rendu` présent et null sur les 5 lignes, premiers octets 0,16 à
   0,95 s. Relu en entier : un défaut de généralisation lu en T9 (famille de B241), sans lien avec la fusion.

Les commits après 7d012276 ne touchent que `results/` et `docs/` hors de `docs/cerveau/` (ce fichier, BACKLOG, REPRISE),
que l'image ne copie pas : à vérifier au §1 (ligne « Tête »).

## 4. Base sur le volume (FAIT le 28/10 à 06:35Z, aucun déploiement)

C'est CE fichier qui part (il a servi à la recette, au témoin d'image et au rejeu) : jamais une base reconstruite.

1. Témoin avant l'upload : `sha256sum` de `/home/matteo_linux/projets/OrientIA-wt-vitesse2/data/processed/base_etape_c.sqlite`
   et `.manifest.json` : **53587eaf2615**… (364 068 864 octets) et **1fcc3e7a0a9f**… (1 300 037 octets).
2. Upload, deux commandes seules et littérales :
   ```
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-vitesse2/data/processed/base_etape_c.sqlite /base_c_20261028_v2r/base_etape_c.sqlite
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-vitesse2/data/processed/base_etape_c.manifest.json /base_c_20261028_v2r/base_etape_c.manifest.json
   ```
   Les 364 Mo sont passés en une fois (06:35:22Z).
3. Témoins relevés :
   - `list /base_c_20261028_v2r --json` : 364 068 864 et 1 300 037 octets ; `base_c_20261026_v2p/` et
     `base_c_20261013_v2j/` inchangés (tailles et dates du 26/10 et du 13/10) ;
   - **empreinte sur le volume**, fichiers retéléchargés (`download`) puis `sha256sum` :
     `53587eaf261573a97067fac14acd964d7d10761675f93ab47994908364c09e12` et
     `1fcc3e7a0a9f1c75a9b7d4f535111f113d495d96a6bb2048a1e09c40dccab299`, identiques ;
   - `railway deployment list` : aucun déploiement nouveau (`d821beda` SKIPPED reste le dernier).

## 5. Variable et fusion = mise en prod, en UN déploiement (sur go de Jarvis)

Hors des minutes :15 à :35. Relire juste avant les lignes « Tour en cours », « Tête » et « PR » du §1.

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : `railway variable list $P --json`, ce nom seulement, porte la nouvelle valeur ; aucun déploiement nouveau ;
   `/health` toujours v2p.
2. Aussitôt : `gh pr merge 296 --merge --match-head-commit <sha COMPLET de la tête du §1>`. Si le garde-fou du mode auto
   refuse, ne pas contourner : `order-blocked` à Jarvis. Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'**état final** du déploiement du commit de fusion : SUCCESS (le montage
   du volume a pris 11 min le 26/10). Railway retire ensuite `90768cda` : pas de retour au déploiement précédent,
   seulement la section 7. Un build en échec laisse l'ancien déploiement servir avec l'ANCIENNE variable (procédure v2p,
   section 5.3) : `/health` resterait v2p, section 6.1 rouge, puis section 7.

## 6. Témoins après déploiement (budget 0,75 USD)

Dossier : `results/demo/2026-10-28-v2r-prod-temoins/`.

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2r, bcfb243c8b67, 6cc3df7891b4,
   53587eaf2615 / d85f7f1d4d0c, 7854a6a1a048), `ok` true ; cerveau `actif` scaleway, secours mistral, `anomalie` et
   `sabotage` null ; `mistral_cle` actif. Rouge : un seul écart.
2. Filets dans le code déployé : `.venv/bin/python results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py sante`
   VERT (`silence_s` = `SILENCE_S` du code, 15.0) ; `meta.commitHash` du déploiement = sha de la fusion, dont
   `src/api/garde_rendu.py` et `src/api/flux_scaleway.py` sont des fichiers (`git cat-file -e <fusion>:src/api/garde_rendu.py`).
3. Canary : `gh workflow run canary-answer.yml`. Témoin : run vert sur le sha de la fusion.
4. **Trois vraies questions** (`temoins_prod.py`, copie du lanceur v2p, version v2r exigée ; contrôle à sec :
   `controle_a_sec.txt`, vert sur les lignes v2r du rejeu, rouge sur les lignes v2p) :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- .venv/bin/python results/demo/2026-10-28-v2r-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-10-28-v2r-prod-temoins/tours.json
   ```
   Gardes avant chaque tour : `/health` égal aux empreintes, cerveau Scaleway sans anomalie ni levier ; total + 0,30 USD
   sous 0,75 USD.

   | Ordre | Témoin | Question (recette v2r) | Vert si |
   |---|---|---|---|
   | 1 | BTS, domaine neuf | « Le BTS électrotechnique à Marseille, il y a combien de places et ça insère bien ? » (T9) | tour abouti, `done.version` v2r, aucun secours, chaque appel servi par Scaleway, « Jean Perrin » dans la réponse |
   | 2 | master, domaine neuf | « Master de chimie à Montpellier, combien de places ? » (M10) | idem, « 30 » dans la réponse |
   | 3 | déjà servi en v2p | « Licence d'informatique à Rennes, c'est sélectif ? » (E15) | idem |

5. **Lignes de journal** : `railway logs $P --json -n 500 > results/demo/2026-10-28-v2r-prod-temoins/logs.jsonl`, puis
   `temoins_prod.py lignes <tours.json> <logs.jsonl>` (une ligne par tour, v2r, secours « aucun », appels tous Scaleway
   avec leurs jetons, 1er appel au plus 8 138 jetons ; v2r : 7 726 à 7 827 à la recette) et
   `results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py lignes <tours.json> <logs.jsonl>` (clé `garde_rendu`
   présente, premiers octets sous 15 s).
6. Réponses relues en entier dans `tours.json`, contre celles de la recette et du rejeu court.
7. `/health` après les tours : 0 écart. Puis #297 re-ciblée sur `main` : `gh api -X PATCH repos/matjussu/OrientAI/pulls/297
   -f base=main` (annoncé à Claudette 1 avant), base relue par `gh pr view 297 --json baseRefName`.

## 7. Retour arrière (UN déploiement aussi), joué à sec le 28/10, non joué en prod

0. **À sec** (28/10, clone `git clone --shared` jetable dans le scratchpad, rien poussé) : fusion de 48a63764 dans
   `main` ecef39be (`--no-ff`, 46066a60), puis `git revert -m 1` : arbre **identique à `main` ecef39be**
   (`git diff --quiet`), `src_v2_sha` revenu à 1fdc4860dbb1, `empreintes_attendues.json` revenu à v2p. Ce code est celui
   qui sert aujourd'hui avec la base v2p (déploiement 90768cda, filets compris) : revert et variable reviennent ensemble,
   ou le v2 tombe (section 3, refus symétrique).

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu.
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte. Annoncée au peer avant :
   opération git sur `main` partagé. Témoin : PR MERGEABLE ; aucun déploiement nouveau.
2. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue ; aucun déploiement nouveau.
3. Aussitôt : fusion du revert (`--match-head-commit`). Témoins : déploiement SUCCESS (état final) ; `/health` = v2p,
   1fdc4860dbb1, 6cc3df7891b4, 2389eda134b9 / 1fe4c7040102, d23a444806cd, cerveau Scaleway, `silence_s` 15.0 (les
   filets restent, ils sont dans `main` depuis fd84ccac) ; canary vert.
4. `base_c_20261028_v2r/` reste sur le volume ; `base_c_20261026_v2p/` n'a jamais été touché.

Pendant un build, l'ancien déploiement sert jusqu'au SUCCESS du nouveau (lots précédents).

## 8. Ce qui n'est pas établi

- Le pic de mémoire en prod avec la base L3 : extrapolé (section 1), pas mesuré sur Railway avant le déploiement.
- La durée du démarrage sur Railway : 14 s en local (dont le hachage des 364 Mo) ; sur le volume Railway, non mesurée.
- La recette a mesuré la v2r chez Mistral sans les filets ; la combinaison servie (v2r, filets, Scaleway) n'a que les
  5 tours du rejeu court et les 3 témoins de la section 6.
- Suite locale sur l'arbre fusionné (`results/demo/2026-10-28-v2r-rejeu-fusion/SUITE.md`) : 5 070 verts, 6 rouges dans
  5 fichiers, tous rouges avant la fusion aussi ; 5 sont figés sur les comptes de la base v2p (verts sur elle, B246), 1
  est un écart des sigles de B194 (B245). La CI, sans base, les saute.
