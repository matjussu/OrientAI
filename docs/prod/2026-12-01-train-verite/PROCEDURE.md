# Train « vérité » : procédure de prod (ordre 2026-11-30-2035)

AUCUN geste de prod sans le go de Matteo relayé par Jarvis. Ce document est prêt avant le go ; les valeurs marquées
« À RELEVER » se remplissent à la construction de la base et au C6, jamais de mémoire.

Projet Railway `a6e661aa-c18b-4338-ba91-a4bbcd6a899c`, environnement `production`, service `orientia-api`, volume
`orientia-api-volume`. Aucun secret affiché, aucune variable listée par valeur.

## 0. Ce qui part

| Item | Où | Effet en prod |
|---|---|---|
| B765, B711, B490/B577, B496/B543, taux d'accès | `src/v2` (rendu de `lire_fiche`) | `src_v2_sha` change |
| Taux d'accès, définition du champ | `data/reference/champs_etape_c.csv` | table `champ` de la base neuve |
| Rendu vérité 2 : B771, B38, B772, B780 (Claudette 2, fusion b0cec8dc ; B780 à valider par Matteo) | `src/v2` | `src_v2_sha` change |
| Consigne v12 (l. 7, 24, 47) et résumé B418 (Claudette 2 ; texte VALIDÉ par Matteo le 01/12, reporté de 25aa692c ; la proposition du 30/11 était b426e2d6aa04) | `docs/cerveau/v2/prompt_conseiller_v12.txt`, `src/v2` | version v2x, prompt 4e8134864012 |
| B510 | `src/collect/couts.py` (étape B du corpus) | base neuve |
| B647 | `src/collect/ecoles_v3b.py`, `controles_v3b.py` (étape C) | base neuve |

Donc : code, consigne ET base neuve, ensemble. Le prompt v12 est dans l'image (`Dockerfile:54`, `.dockerignore:66`) ; la variable `ORIENTIA_V2_VERSION`, si elle est posée en prod, doit valoir v2x ou être absente (À RELIRE avant le go, nom seul). Le code du train tourne sur l'ancienne base (rendu juste, B510 et B647 absents) ;
l'ancien code tourne sur la nouvelle base (aucune colonne neuve). Les empreintes épinglées (`ATTENDU_V2W`,
`src/api/v2.py:318`) imposent pourtant le couple : la base et la variable d'abord, la fusion ensuite, jamais l'inverse.

Empreintes attendues après la mise en prod :

| Empreinte | Avant (prod du 30/11, 3d937b1a) | Après |
|---|---|---|
| `src_v2_sha` | cc1b698171e1 | a1db3e94d7d1 (arbre assemblé 8cc336a3, `git archive` ; avant l'assemblage : fdb1268abb43) |
| `base_sha_fichier` | 9956b97769a3 | 06178b961537 (sha256 complet dans `ref/train-verite-2026-12-01/base/base_sha.txt`) |
| `base_empreinte` | fa27712ecab1 | ca11f5e2d50d (manifeste 5b3179da27b0) |
| `prompt_fichier_sha` | b76f2e49189e | 4e8134864012 (consigne v12 validée par Matteo le 01/12 ; la proposition assemblée le 30/11 était b426e2d6aa04) |
| `corpus_sha` | 1c66a8112920 | inchangé |
| version | v2w | v2x (ce code ne sert qu'elle : la v2w refuse de démarrer) |

## 1. Avant le go (hors prod)

1. FAIT le 30/11 (21h01-21h17) : base construite par `construire.sh`, témoin d'instrument vert, écarts table par
   table expliqués (rapport, section 9), promue dans `clairiere/ref/train-verite-2026-12-01/base/` (lecture seule).
2. FAIT (8b16ec43) : C6, `ATTENDU_V2W`, `docs/prod/empreintes_attendues.json`, `src/api/fiche_ecole_ref.json` et
   `docs/catalogue/v3b/fiche_ecole_b/vecteurs.json` régénérés. Suite complète FAITE sur la tête assemblée 2acd03af (rapport,
   section 11) : 352 unités, 6 968 verts, 0 échec. RESTE : statut du CLAUDE.md, à la mise en prod.
3. Copie de secours de la base neuve et de son manifeste dans `clairiere/bases/` (comme le 30/11 pour 9956b97769a3).
4. Export de la fusion prêt (`preparer_export.sh`, comme le 30/11), `sha_src_v2` imprimé égal au C6.
5. Export de retour arrière : `clairiere/ref/metiers-image-2026-11-30/export_71c8bdff` (code servi depuis 19h24 le
   30/11). Relu le 30/11 vers 21h : 480 fichiers, `sha_src_v2` recalculé sur son `src/v2` : cc1b698171e1. À relire
   juste avant le go.

## 2. Gestes (sur le go)

1. **Avant** : `/health` relu (attendu : la ligne « Avant » du tableau). Témoins « avant » joués sur la prod elle-même
   (section 3), qui doivent être ROUGES : c'est la preuve qu'ils discriminent.
2. Envoi au volume, dans un DOSSIER NEUF : `railway volume files --volume orientia-api-volume upload <base>
   /base_c_20261201_verite/base_etape_c.sqlite`, puis le manifeste à côté (nom fixe). Retéléchargement et comparaison
   des empreintes ; `base_c_20261201_train/` (servie) intacte ; aucun déploiement parti.
3. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261201_verite/base_etape_c.sqlite
   --skip-deploys`. Valeur relue (nom seul affiché).
4. Fusion de la PR par `gh pr merge --merge --match-head-commit <tête>` (merge-approval de Jarvis). Le déploiement
   GitHub qui part seul est SKIPPED ou remplacé : la source de vérité est `railway deployment list`.
5. `railway up` depuis l'export de la fusion (dossier neuf, rien d'autre ne s'y lance).
6. Déploiement SUCCESS ; lignes de démarrage sans garde ni erreur ; `/health` = colonne « Après » ; canary local
   (`scripts/prod/canary_health.py`).
7. Témoins « après » (section 3) : tous VERTS.
8. `moteur/` : `git pull --ff-only`, lien de la base vers la base neuve et son manifeste, `rev-parse HEAD` égal au
   commit de fusion, `run_api.sh --comme-prod` sans écart d'empreinte (règle « moteur = prod »).

## 3. Témoins discriminants (gratuits, hors modèle)

Joués par `/v2/recherche` et `/v2/fiches` quand la route porte l'information, sinon par `lire_fiche` sous `railway run`
avec le code de la prod (aucun appel de modèle). Chacun est faux sur la prod d'avant et vrai après :

| Item | Témoin | Avant | Après |
|---|---|---|---|
| B765 | `lire_fiche univ:ef185526a77` | « Ligne de la page 3 » et « Ligne de la page 4 » | une seule liste, « 190 places » une fois |
| B711 | `lire_fiche psup:43298` | « … Compiègne (Oise) \| Public \| … » | plus de « Public » dans l'en-tête |
| B490 | `lire_fiche psup:30821 detail` | aucune ligne « Ces parts portent » | « Ces parts portent sur 3 admis en 2025 … » |
| B496 | `lire_fiche psup:10270` | deux lignes InserJeunes, rien d'autre | la ligne « La source (InserJeunes) publie deux lignes … » |
| Taux | `lire_fiche psup:35520` | « rang du dernier appelé » | « Sur tous les candidats qui ont postulé … 44 % … » |
| B510 | `lire_fiche psup:31191 detail` (SKEMA) | « Frais de scolarité par an : 11000 euros » | plus de « par an » seul ; total et texte de la source |
| B647 | `lire_fiche psup:26128` (NEOMA Reims) | aucun devenir de l'école | devenir InserSup, « chiffres de l'école, tous campus confondus » |

Le témoin B510 et le témoin B647 dépendent de la base : ils ne sont verts qu'avec la base neuve ET le code du train.

## 4. Retour arrière

Dans cet ordre : variable `ORIENTIA_BASE_C_PATH` remise à `data/embeddings/base_c_20261201_train/base_etape_c.sqlite`
(`--skip-deploys`), puis `railway up` depuis l'export de 71c8bdff (section 1, point 5), puis revert de la fusion sur
`main`. Les deux bases restent sur le volume ; rien n'est supprimé. Le retour arrière remet les défauts du train et l'ancienne consigne, et
seulement eux. **Plus vrai depuis le 01/12 à 11h52** : B784 (#374, `169226ec`) est servi sur ce code, et ce retour
arrière le retire aussi. Le revert de la fusion sur un `main` qui porte `169226ec` n'a pas été essayé ; à CI verte, il
déploierait seul, et la variable doit donc être remise AVANT lui (`CLAUDE.md`, section 7, mesure du 01/12). `railway
up` lancé hors du dossier de l'export : avec `--path-as-root` (même section).

## 5. Variante b (ordre 2026-12-01-0110) : si Matteo la retient à la place du train

Branche `train/verite-2026-12-01-b` (code et C6 jusqu'à e6b2ed9a, documents seuls ensuite) : le train (099e6ff8) plus le rendu vérité 3 de Claudette 2 (B794 :
voie de SCEI dans le nom de la ligne ; B795 : « pas encore repris ici » dit que le chiffre est publié à la source),
fusion 4debd465. Suite complète verte sur e6b2ed9a (rapport, section 12).

Pour la mise en prod, **rien d'autre ne change que le commit et `src_v2_sha`** :

| Empreinte | Train | Variante b |
|---|---|---|
| commit à fusionner (PR) | tête de `train/verite-2026-12-01` | tête de `train/verite-2026-12-01-b`, relue au go (code : e6b2ed9a) |
| `src_v2_sha` | a1db3e94d7d1 | 065efc7eb2ae (`git archive` de 4debd465 ; C6 e6b2ed9a) |
| `base_sha_fichier`, `base_empreinte` | 06178b961537, ca11f5e2d50d | inchangés |
| `prompt_fichier_sha` | b426e2d6aa04 | inchangé (4e8134864012 dans l'assemblage final, section 6) |
| `corpus_sha` | 1c66a8112920 | inchangé |
| version | v2x | inchangée |

Mêmes gestes (sections 1 à 4), même base, même dossier du volume, même variable, même retour arrière. Seuls changent :
la PR (ouverte depuis `train/verite-2026-12-01-b`), l'export de la fusion (`sha_src_v2` imprimé égal à 065efc7eb2ae) et
la colonne « Après » de `/health` pour `src_v2_sha`. Les deux branches ne se fusionnent pas l'une après l'autre : on en
retient une. Témoins de la section 3 inchangés, plus ceux de Claudette 2 pour B794 et B795
(`results/demo/2026-12-01-rendu-verite-3/RAPPORT.md`).

Catalogue 2026 des deux suites complètes (train et variante b) : `ORIENTIA_CATALOGUE_DIR` pointait vers le dossier
`construction/out` d'une session de travail du 30/11 (`/tmp`, effaçable). Copié le 01/12 vers
`clairiere/ref/train-verite-2026-12-01/catalogue/` (28 fichiers, sha256 relus identiques des deux côtés, liste dans
`ref/train-verite-2026-12-01/catalogue.SHA256SUMS`). Témoin : `fiches_du_catalogue` sur la base 06178b961537 accepte la
copie (manifeste d1d1264f41d9, celui que la base garde dans `meta.entrees.catalogue`) et lève `ValueError` sur un dossier
absent. Les quatre fichiers du catalogue (`session_catalogue_2026.*`) sont aussi identiques octet pour octet à ceux de
`ref/v3b-construction-2026-11-19/out`, le défaut de `suite_locale.sh` : la copie ferme le risque, elle ne crée pas la
seule version durable.

## 6. Assemblage final (ordre 2026-12-01-0832) : ce qui part en prod

Décisions de Matteo du 01/12 au matin (16166 à 16177), go de prod 16179 : la variante b, la consigne v12 au texte
validé (l. 24 : la définition du taux d'accès dans la consigne ; l. 7 sans l'exemple du taux d'accès ; l. 47 et B418
inchangés), la phrase du taux d'accès des masters telle quelle, et la fin simple de la définition de « formation
sélective » (B780, `DEFINITION_SELECTIVE_TETE_SIMPLE` servie). Pas de suite complète ni de rejeu payant pour ces
retouches de texte (16168) : tests ciblés et empreintes.

Branche `train/verite-2026-12-01-final`, partie de la variante b (1ce978da) : 0f883dcc (définition simple), b45fc3e7
(consigne validée, 6 fichiers de `feat/consigne-v12` 25aa692c), f14ff948 (C6), puis documents et témoins seuls. La tête
de la PR est relue au go.

| Empreinte | Avant (prod, 71c8bdff) | Après |
|---|---|---|
| `src_v2_sha` | cc1b698171e1 | b9a222bd037c (`git archive` de b45fc3e7 ; témoin : e6b2ed9a rend 065efc7eb2ae) |
| `prompt_fichier_sha` | b76f2e49189e | 4e8134864012 |
| `base_sha_fichier`, `base_empreinte` | 9956b97769a3, fa27712ecab1 | 06178b961537, ca11f5e2d50d (volume : `base_c_20261201_verite/`) |
| `corpus_sha` | 1c66a8112920 | inchangé |
| version | v2w | v2x (`ORIENTIA_V2_VERSION` absente en prod, relevé du 01/12 : le code prend v2x par défaut) |

Mêmes gestes (sections 2 et 4). Export de la fusion : `sha_src_v2` imprimé égal à b9a222bd037c. Témoins : section 3
(outils, en local) et `results/demo/2026-12-01-train-verite-prod-temoins/` (tours réels avant et après).
