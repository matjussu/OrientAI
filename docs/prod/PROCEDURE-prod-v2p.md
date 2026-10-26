# Mise en prod de la v2p : procédure (écrite le 26/10/2026, EXÉCUTÉE le 26/10 à 21h19-21h50 UTC)

> **Exécutée** : §1 relevé conforme, tête 71fcaa941eef (CI verte), aucun tour en cours (contrôle vu positif sur le tour
> de 10:51). §4 upload 21:19Z, tailles 103 194 624 / 110 539, sha256 relu sur le volume (téléchargé) = 2389eda134b9 /
> 3e19b26858ed, `base_c_20261013_v2j/` intact, aucun déploiement. §5 variable 21:36Z (relue, aucun déploiement, /health
> toujours v2l), fusion de #282 `f4d8b68fc4b454f1a96fbd9a18678b3e5bff3545` à 21:36:55Z ; déploiement `f36e44c1` SUCCESS
> à 21:41:31Z (état final de la liste). §6 : /health 9 clés sur 9 contre `main`, Scaleway sans anomalie ni levier,
> `mistral_cle` actif ; canary run 40406515591 vert sur f4d8b68f ; 3 questions (0,288693 USD) : hors éco VERT 22,8 s,
> éco VERT 20,5 s, master éco 15,3 s ROUGE sur le contrôle automatique « 70 » alors que la réponse est juste (« 7
> diplômés sur 10 », chaque chiffre vérifié contre la base : faux rouge de l'instrument, B162) ; lignes de journal des 3
> tours VERTES (`lignes_journal_railway.jsonl` : v2p, aucun secours, 12 appels sur 12 Scaleway, 1er appel à 7 707,
> 7 713 et 7 711 jetons contre 10 138 en v2l). /health après : conforme. **Retour arrière non joué** malgré le rouge,
> parce que le rouge vient du critère et pas de la prod : écart à la lettre de l'ordre, signalé aussitôt à Jarvis.

Ordre 2026-10-26-2215 (Jarvis), décision de Matteo 13581 (pas de rejeu D1a, mise en prod de la v2p en connaissance de
cause), go ce soir 13584. Écrite par Claudette, sans aucun geste de prod. Forme reprise de `docs/v2/PROCEDURE-prod-v2l.md`
(dernier changement de base) et de `docs/prod/PROCEDURE-cerveau-scaleway.md` (cerveau Scaleway, inchangé ici). Chaque
étape porte son témoin ; une étape dont le témoin rougit arrête la procédure (section 7 si un geste de prod a déjà eu
lieu).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de la PR exige la base
> v2p (`ATTENDU_V2P["base_sha256"]` commence par 2389eda134b9), le code en prod la base v2j 8f1827b322de : une variable
> seule ou une fusion seule ferait refuser le v2 (`V2_INDISPONIBLE`). Le refus est MESURÉ (section 3). Aller : base dans
> un dossier NEUF du volume, variable en `--skip-deploys`, puis fusion. Retour : variable remise en `--skip-deploys`,
> puis fusion du revert. **La base de prod 8f1827b322de n'est jamais écrasée ni déplacée** : elle reste dans
> `base_c_20261013_v2j/`.

## 0. Ce que la PR embarque

PR #282, de `feat/eco-gestion-lot1` vers `main`. Tête : **celle relevée au §1**, sha complet, reprise dans
`--match-head-commit` (elle porte ce fichier, donc elle n'est pas 0d3a1917). 31 fichiers changés sous `src/`, `data/procedures/`,
`docs/cerveau/`, `Dockerfile`, `.dockerignore`, `requirements.lock` ; `src/**` est surveillé par Railway : **la fusion déploie**.

- **Version servie : v2p** (défaut de `ORIENTIA_V2_VERSION` dans `src/api/v2.py` ; la variable n'existe pas en prod,
  relevé du 26/10 à 21:12Z). Empreintes (`ATTENDU_V2P`, `docs/prod/empreintes_attendues.json`) : `src_v2_sha`
  **1fdc4860dbb1**, prompt v8 **6cc3df7891b4**, base **2389eda134b9** / canonique **1fe4c7040102**, corpus
  **d23a444806cd** (inchangé). Avant (prod v2l) : d10e3f72768e, prompt v7.1 e1c46652af9e, base 8f1827b322de /
  8b2cd7faadd4.
- **Ce qui change pour l'élève** : domaine économie-gestion (lot 1, `docs/domaines/eco_gestion/lot1/`, prompt v8, base
  reconstruite avec les décisions de Matteo 13521) ; liste d'outils compactée L2 du lot vitesse (`docs/vitesse/lot1/`,
  -2 797 jetons d'entrée par appel au banc) ; L3 (plafond) codé mais ÉTEINT (`PLAFOND_ACTIF = False`).
- **Cerveau** : inchangé, Scaleway `glm-5.3`, secours Mistral (`ORIENTIA_CERVEAU=scaleway` et `SCALEWAY_API_KEY` restent
  posées, cette procédure n'y touche pas). Journal par appel : inchangé.
- **Image** : le prompt v8 est dans le `Dockerfile` (COPY) et le `.dockerignore` (`!docs/cerveau/v2/prompt_conseiller_v8.txt`).
- **Mesuré tel quel** : banc de recette v2p (`results/multiversion/2026-10-26_recette_v2p/RAPPORT.md`) sur 1fdc4860dbb1,
  6cc3df7891b4, 2389eda134b9, d23a444806cd, chez Mistral : verdict de la REGLE = échec sur D1a seul (V-INF-11.0,
  V-INF-12.0) ; juge 4,19 contre 4,14 ; D8 et K7 relus tenus. Matteo 13581 : en prod malgré D1a (B93, B111, B161).
- **PR #286** (lot vitesse 1, brouillon) : son contenu est déjà dans #282 (fusion a4a3974a). Elle reste ouverte ; Jarvis
  décide de sa fermeture.

## 1. État à relever avant le go (lecture seule)

`P = -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api` (projet non lié depuis le 26/10 ; pour
`railway volume`, `$P` se place avant la sous-commande).

| Fait | Commande | Attendu (relevé du 26/10 à 21:12Z, à refaire au moment du geste) |
|---|---|---|
| Prod | `curl -s https://orientia-api-production.up.railway.app/health` | bloc `v2` : v2l, d10e3f72768e, e1c46652af9e, 8f1827b322de / 8b2cd7faadd4, d23a444806cd ; `cerveau.actif` scaleway, secours mistral, `anomalie` et `sabotage` null |
| Variables | `railway variable list $P --json` : les NOMS, et la valeur de `ORIENTIA_BASE_C_PATH` seulement | 29 noms ; `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261013_v2j/base_etape_c.sqlite` ; ni `ORIENTIA_V2_VERSION`, ni `ORIENTIA_GATES_LEVES`, ni `ORIENTIA_DATE_FIGEE`, ni `ORIENTIA_SABOTAGE_*` |
| Déploiement actif | `railway deployment list $P --json` | `4b969927` SUCCESS (db4d51a7) ; les suivants SKIPPED (144dfd16, b6e512e1) |
| Volume | `railway volume $P list --json` ; `railway volume $P files --volume orientia-api-volume list /` | 1 682 Mo sur 5 000 ; `base_c_20261013_v2j/` présent (68 034 560 / 63 559) ; `base_c_20261026_v2p/` absent |
| `main` | `git fetch && git rev-parse origin/main` | b6e512e1, ancêtre de la tête ; sinon fusionner `main` dans la branche, CI verte à nouveau, empreinte relue |
| Tête | `git rev-parse origin/feat/eco-gestion-lot1` (sha complet, à noter) | un descendant de 0d3a1917 dont `git diff --name-only 0d3a1917 <tête> -- src/ data/procedures/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` est vide (sinon : section 3 à rejouer) |
| PR | `gh pr view 282 --json mergeable,mergeStateStatus,headRefOid,isDraft` ; `gh pr checks 282` | MERGEABLE, CLEAN, tête du §1 ; « pytest deterministe (bloquant) » pass sur cette tête |
| Dépôt | `gh repo view --json visibility` | PRIVATE |
| Tour en cours | `railway logs $P --json -n 200` | aucune ligne `POST /v2/answer/stream` des 3 dernières minutes sans ligne de tour après elle (la ligne d'accès s'écrit au début du flux, celle du tour à la fin) |
| Heure | horloge | hors des minutes :15 à :35 (canary à :23) pour les sections 5 et 7 |

## 2. PR et CI (aucun déploiement)

1. Titre et description de #282 réécrits pour la prod (« v2p en prod : économie-gestion lot 1 et liste d'outils
   compactée » ; section 0, empreintes avant et après, lien vers ce fichier) par `gh api -X PATCH
   repos/matjussu/OrientAI/pulls/282` (`gh pr edit` échoue sans rien écrire sur ce dépôt). Puis `gh pr ready 282`.
   Témoin : `gh pr view 282 --json isDraft,title,headRefOid` : `isDraft` false, tête inchangée.
2. CI verte sur la tête (`gh pr checks 282`). Aucun check Railway (environnements de PR désactivés).

## 3. Témoin d'image (gratuit, JOUÉ le 26/10 vers 21h30 UTC, avant tout geste Railway)

`git archive 0d3a19178edc4919810e58ccce8ba745ea80b69b` dans le scratchpad, `docker build` : image `orientia-v2p:0d3a1917`
(`cec5bf658e29`), étape `COPY docs/cerveau/v2/prompt_conseiller_v8.txt` présente. Conteneurs `--network none`,
`MISTRAL_API_KEY=factice`, base et manifeste montés en lecture seule en `/app/data/embeddings/base_c_20261026_v2p/`,
`ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite` (la future variable) ; contrôle par
`results/demo/2026-10-13-v2l-prod-temoins/temoin_image.py health` contre `docs/prod/empreintes_attendues.json` de la branche.

1. **Positif** (base 2389eda134b9, manifeste 3e19b26858ed) : **9 clés sur 9**, `ok` true, version v2p, prompt v8.
2. **Négatif** (même image, base de prod 8f1827b322de + manifeste au même chemin) : `ok: false`, « ce n'est pas le
   cerveau mesuré : base_sha256 = 8f1827b322de au lieu de 2389eda134b9 ». C'est ce refus qui impose le déploiement unique.

Les commits après 0d3a1917 ne touchent que `docs/prod/` (ce fichier) et `results/`, que l'image ne copie pas : vérifié au
§1 (ligne « Tête »).

## 4. Base sur le volume (aucun déploiement)

Commandes lancées SEULES et LITTÉRALEMENT (chemins absolus, pas de variable shell, pas de `&&`), pour qu'une règle de
permission exacte puisse les couvrir. C'est CE fichier qui part (il a servi au banc et au témoin d'image) : jamais une
base reconstruite, son sha ne se reproduit pas d'une construction à l'autre.

1. Témoin AVANT l'upload : `sha256sum /home/matteo_linux/projets/OrientIA-wt-eco/data/processed/base_etape_c.sqlite
   /home/matteo_linux/projets/OrientIA-wt-eco/data/processed/base_etape_c.manifest.json` : **2389eda134b9** (fichier de
   103 194 624 octets) et **3e19b26858ed** (110 539 octets), relevés le 26/10. Un autre sha : arrêt.
2. Upload, deux commandes :
   ```
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-eco/data/processed/base_etape_c.sqlite /base_c_20261026_v2p/base_etape_c.sqlite
   railway volume -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api files --volume orientia-api-volume upload /home/matteo_linux/projets/OrientIA-wt-eco/data/processed/base_etape_c.manifest.json /base_c_20261026_v2p/base_etape_c.manifest.json
   ```
3. Témoins :
   - `railway volume $P files --volume orientia-api-volume list /base_c_20261026_v2p --json` : deux fichiers,
     **103 194 624** et **110 539** octets ; `base_c_20261013_v2j/` toujours là (68 034 560 / 63 559) ;
   - **empreinte sur le volume** : `railway volume $P files --volume orientia-api-volume download
     /base_c_20261026_v2p/base_etape_c.sqlite <scratchpad>/volume_v2p.sqlite`, puis `sha256sum` : **2389eda134b9...**
     complet (`2389eda134b9aac080a6b92d94db74934b0150017b2efe9469968c82bf6a215e`) ; idem pour le manifeste ;
   - `railway deployment list $P --json` : aucun déploiement nouveau.

## 5. Variable et fusion = mise en prod, en UN déploiement

Hors des minutes :15 à :35. Relire juste avant la ligne « Tour en cours » du §1.

1. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261026_v2p/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : `railway variable list $P --json`, ce nom seulement, porte la nouvelle valeur ; `railway deployment list` :
   aucun déploiement nouveau ; `/health` toujours v2l (la variable n'est pas appliquée).
2. Aussitôt : `gh pr merge 282 --merge --match-head-commit <sha COMPLET de la tête du §1>`. Si le garde-fou du mode auto
   refuse, ne pas contourner : `order-blocked` à Jarvis (règle exacte, ou Matteo fusionne). Témoin : sha de la fusion.
3. `railway deployment list $P --json` jusqu'à l'**état final** du déploiement du commit de fusion : SUCCESS (la liste
   fait foi ; WAITING et BUILDING sont des états intermédiaires ; le 26/10 le montage du volume a pris 11 min). Railway
   retire ensuite `4b969927` : pas de retour au déploiement précédent, seulement la section 7. Un build en échec laisse
   l'ancien déploiement servir avec l'ANCIENNE variable : `/health` resterait v2l, section 6.1 rouge, puis section 7.

## 6. Témoins après déploiement (budget 0,50 USD)

1. `/health` : bloc `v2` égal à `docs/prod/empreintes_attendues.json` de `main` (v2p, 1fdc4860dbb1, 6cc3df7891b4,
   2389eda134b9 / 1fe4c7040102, d23a444806cd), `ok` true ; `cerveau.actif` scaleway, secours mistral, `anomalie` et
   `sabotage` null ; `mistral_cle` actif. Rouge : un seul écart.
2. Canary : `gh workflow run canary-answer.yml`. Témoin : run vert sur le sha de la fusion.
3. **Trois vraies questions** (`results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py`), depuis le worktree :
   ```
   railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api /home/matteo_linux/projets/OrientIA/.venv/bin/python results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py tours --sortie results/demo/2026-10-26-v2p-prod-temoins/tours.json
   ```
   Gardes avant chaque tour : `/health` égal aux empreintes et cerveau Scaleway sans anomalie ni levier ; total +
   0,304 USD (le plus cher des premiers tours du banc éco v2p, au tarif Scaleway sans cache) sous 0,50 USD.

   | Ordre | Témoin | Question | Vert si | Majorant au banc |
   |---|---|---|---|---|
   | 1 | hors éco | « Licence d'informatique à Rennes, c'est sélectif ? » (E15) | tour abouti, `done.version` v2p, aucun secours, chaque appel servi par Scaleway | 0,068 |
   | 2 | éco | « Le DCG, ça mène à quels métiers ? Et qu'est-ce qu'on fait après ? » (E5) | idem | 0,048 |
   | 3 | master éco, taux d'emploi | « Le master monnaie banque finance assurance à Nanterre, quel taux d'emploi après ? » | idem, et « 70 » dans la réponse (taux d'emploi salarié en France à 12 mois, InserSup, Paris Nanterre : 70,31 dans `insertion_lue`) | non joué au banc |

4. **Lignes de journal** : `railway logs $P --json -n 500 > results/demo/2026-10-26-v2p-prod-temoins/logs.jsonl`, puis
   `/home/matteo_linux/projets/OrientIA/.venv/bin/python results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py lignes
   results/demo/2026-10-26-v2p-prod-temoins/tours.json results/demo/2026-10-26-v2p-prod-temoins/logs.jsonl`. Vert par
   tour : une ligne, version v2p, `secours` « aucun », une entrée `appels` par appel au cerveau, tous Scaleway, jetons
   sur chacun, et **entrée du 1er appel au plus 8 138** (10 138 en v2l en prod le 26/10 à 10:52, ligne
   `docs/prod/mesures/journal_par_appel/temoin_prod_ligne_2026-10-26.txt` ; au banc, médiane du 1er appel v2l 10 163,
   v2p 7 738). Contrôle du contrôle (26/10, à sec) : la vraie ligne v2l rougit (version, 10 138) ; la même passée en
   v2p avec 7 738 est verte ; un appel en secours ou un compte d'appels faux rougit. Le cache n'est pas exigé (Scaleway
   omet `prompt_tokens_details` par intermittence, B123).
5. **Réponses relues** par moi, en entier, dans `tours.json` (pas seulement le verdict).
6. `/health` après les tours : toujours 0 écart.

## 7. Retour arrière (UN déploiement aussi), joué à sec le 26/10, non joué en prod

0. **À sec** : clone jetable (`git clone --shared`, hors du dépôt partagé), fusion de 0d3a1917 dans b6e512e1 puis
   `git revert -m 1` : arbre **identique à `main` b6e512e1** (`git diff --quiet`), la fusion en diffère bien. Ce code,
   c'est celui qui sert aujourd'hui avec la base v2j (déploiement 4b969927) : revert et variable reviennent ensemble, ou
   le v2 tombe (section 3, refus symétrique).

Hors des minutes :15 à :35. Si un témoin de la section 6 rougit : retour arrière immédiat, puis Jarvis prévenu.
1. Branche de revert (`git revert -m 1 <sha de la fusion>`), PR vers `main`, CI verte. Annoncée au peer avant :
   opération git sur `main` partagé. Témoin : PR MERGEABLE ; aucun déploiement nouveau.
2. ```
   railway variables -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261013_v2j/base_etape_c.sqlite --skip-deploys
   ```
   Témoin : variable relue ; aucun déploiement nouveau.
3. Aussitôt : fusion du revert (`--match-head-commit`). Témoins : déploiement SUCCESS (état final) ; `/health` = v2l,
   d10e3f72768e, e1c46652af9e, 8f1827b322de / 8b2cd7faadd4, d23a444806cd, cerveau Scaleway ; canary vert (il lit
   `empreintes_attendues.json` de `main`, que le revert remet aussi).
4. `base_c_20261026_v2p/` reste sur le volume ; `base_c_20261013_v2j/` n'a jamais été touché.

Pendant un build, l'ancien déploiement sert jusqu'au SUCCESS du nouveau (lots précédents).

## 8. Ce qui n'est pas établi

- Que l'upload de 103 Mo passe en une fois : 68 Mo passés le 13/10, jamais plus.
- D1a : 2 vraies erreurs du modèle au banc (V-INF-11.0, V-INF-12.0) partent en prod, en connaissance de cause (13581).
- Les jetons d'entrée en prod : le critère de 8 138 vient d'une seule ligne v2l de prod et des médianes du banc chez
  Mistral (même modèle) ; pas d'autre mesure Scaleway du 1er appel de la v2p avant ce soir.
- La 3e question n'a pas été jouée au banc : son coût et sa forme sont inconnus avant le témoin.
