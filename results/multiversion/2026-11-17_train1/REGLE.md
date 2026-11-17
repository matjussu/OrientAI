# Règle du banc du train 1 (écrite avant le premier tour, 17/11/2026)

Ordre 2026-11-16-1340 ; demande de Jarvis du 17/11 (après la troisième passe verte de la revue d'affichage) : plafond
total 5 USD, arrêt automatique si l'artefact manque au premier tour, juge aveugle comme le 16/11.

## 1. Bancs

- **(a) Supérieur** : `superieur_avant`, sha 2367a55410da (`BANCS_SHA`), les 30 conversations d'un tour du banc du
  16/11, rejouées à l'identique, **Claire seule** (ChatGPT déjà mesuré le 16/11 : `results/multiversion/
  2026-11-16_superieur_avant/chatgpt__superieur_avant.jsonl`).
- **(b) Lycéens, non-régression** : `vertical`, sha f467374be3d7, **10 conversations tirées avant le jeu**, graine
  **20261117**, parmi les 57 conversations jouées et jugées par la v2t à sa recette du 30/10
  (`results/multiversion/2026-10-30_recette_v2t/`) :
  `V-INF-02, V-INF-10, V-INF-13, V-INF-14, V-INF-15, V-INF-20, V-MAT-01, V-MAT-02, V-SAN-16, V-SAN-19`
  (`random.Random(20261117).sample(liste triée des 57 ids, 10)`, puis triée).

## 2. Version jouée

- `v2w` du lanceur, code de `feat/train-1` (commit et `src_v2_sha` relevés sur `git archive` et notés en section 6
  avant le premier tour), `demarrer()` exige `ATTENDU_V2W`.
- **Base du train promue** (geste T-DERIVE du 17/11, section 7), passée par `ORIENTIA_BASE_C_PATH` ; son empreinte de
  fichier est celle d'`ATTENDU_V2W`. Rien ne part en prod : la base reste locale jusqu'au go de Matteo pour le train.
- Variables du processus de banc seulement (jamais en prod), comme le 16/11 : `ORIENTIA_V2_VERSION=v2w`,
  `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`.
  Date figée : **2026-11-16** pour (a) (celle du banc du 16/11), **2026-10-13** pour (b) (celle de la recette v2t). Cerveau :
  `ORIENTIA_CERVEAU` non posée, Mistral `zai-glm-5-3`, comme les deux références.

## 3. Garde

- Plafond dur Mistral **4,50 USD** pour (a) et (b) ensemble (`--plafond-mistral 4.5`, un seul registre de budget), aucun
  appel OpenAI ; réserve **0,30 USD** par conversation (la plus chère de la recette v2t : 0,253).
- Estimation (supposée, d'après les budgets réels) : (a) environ 1,3 USD (16/11 : 2,38 au total dont 1,09 pour
  ChatGPT) ; (b) environ 1,4 USD (10 conversations à 0,14 en moyenne, 0,25 au plus).
- Arrêt par le contrôle d'artefacts après la 1re conversation de chaque banc (règle 13779), et sur tout tour sans coût
  facturé. Paquets de 5 conversations au premier plan, sous le verrou `clairiere-lourd` ; (a) puis (b).
- **Un seul passage**, pas de rejeu sans accord de Jarvis.

## 4. Juge

Juge aveugle du lanceur (`juger preparer`, `claude -p` par le lanceur shell du tag, sans clé API), rubrique de la
batterie (références, compréhension, expression, couverture sur 5 ; refus ; erreur factuelle ; cause d'échec), aucune
fiche de référence donnée au juge, un seul passage. Les réponses de référence sont jugées DANS LA MÊME PASSE, étiquettes
mélangées :
- (a) les 30 réponses du train, celles de la v2w du 16/11 et celles de ChatGPT du 16/11 ;
- (b) les tours du train et ceux de la v2t du 30/10, sur les 10 conversations tirées.

## 5. Décision (écrite avant le jeu)

Score d'un tour = somme des quatre critères (sur 20).
- **(b) Non-régression lycéens : ÉCHEC** si l'une de ces conditions tient : (i) un tour du train avec une erreur
  factuelle ou un refus que la v2t n'a pas sur le même tour ; (ii) plus de 2 tours où le train fait 3 points ou plus de
  moins que la v2t ; (iii) moyenne du train inférieure de plus de 1 point à celle de la v2t. **VERT** si aucune ne tient.
  Entre les deux (une seule condition limite, à 1 tour ou 0,2 point près) : zone grise, Matteo tranche.
- **(a) Supérieur** : lecture, pas de seuil d'échec global (banc de mesure du 16/11). Le rapport donne par question le
  score du train contre celui de la v2w du 16/11 et de ChatGPT, nomme chaque question où le train perd 3 points ou plus
  et chaque erreur factuelle nouvelle (à lire une à une avant tout go), et vérifie les questions que le train devait
  toucher (Q03 licences pro en alternance, Q04 BTS vers L3, entrées en cours d'études).

## 6. Code joué (rempli avant le premier tour)

- Branche `feat/train-1`, commit 520fea3e (code et corpus du banc ; cette section est commitée juste après, sans toucher
  `src/`). `src_v2_sha` b1b84e41afe7 (relevé sur `git archive` de b123f887, `src/v2` inchangé depuis), prompt
  b76f2e49189e, corpus 7f55d16cf496 (fiche « Comment je fonctionne » au compte du train, Matteo 15626, index recalculé).
- Démarrage à blanc de la v2w, hors réseau, sur la base promue : vert (17/11).

## 7. Base promue (geste T-DERIVE)

`~/projets/_orientai-ref/train1-2026-11-17/base_etape_c.sqlite` : fichier 22f16f78ce20, empreinte canonique d0a98214c9a7,
34 895 formations, tous les contrôles verts. Bilan du geste : `docs/catalogue/train1/DERIVE-reference-2026-11-17.md`.
