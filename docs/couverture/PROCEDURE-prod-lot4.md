# Mise en prod de B15, du lot 4 et du correctif 2 : procédure préparée, RIEN d'exécuté

Ordre 2026-10-08-0820. Préparée le 08/10 sans aucun geste de prod : chaque étape se fait sur go nommé de Matteo ; le
dernier geste Railway (variable et merge) vient de lui en direct, comme le 07/10. Forme reprise de
`docs/couverture/PROCEDURE-prod-lots-1-2.md`.

> **État d'exécution au 08/10, 09h46 UTC (arrêt demandé par Matteo, 11838 : /clear avant la prod)** :
> - go de prod donné (11836, merge-approval relayé par Jarvis) ; annonce règle 14 faite ;
> - section 1 FAITE (lecture seule, 09h44 UTC) : `/health` v2i `2c02078a5e79`, base `fd46fb1a0ff4` / `77ab04b31eb8`,
>   `mistral_cle` actif ; `ORIENTIA_BASE_C_PATH` = `data/embeddings/base_c_20261007_couverture/base_etape_c.sqlite` ;
>   déploiement actif `0198c832` SUCCESS ; volume sans `base_c_20261008_lot4/` ;
> - section 2 COMMENCÉE : clone propre de la tête `dc2b7706ab299bb7cf647a8a1d8ade7b2c79610e` dans le scratchpad, image
>   construite (`orientia-lot4:dc2b7706`, `sha256:8cdbd4d338dd`) ; AUCUN conteneur lancé, aucun témoin d'image joué ;
> - sections 3 à 6 : RIEN. Pas d'upload, pas de variable, #243 toujours en brouillon, pas de merge.
> La tête de #243 a changé depuis le merge-approval (3c390d04 -> la tête de ce commit, docs seules) : la CI doit être
> verte sur la tête finale avant le merge, et le témoin d'image se rejoue sur elle.

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de la branche exige le
> sha de la nouvelle base (`ATTENDU["base_sha256"]`), l'ancien code celui de l'ancienne : une variable seule ou un revert
> seul ferait refuser le v2 (`V2_INDISPONIBLE`) jusqu'au déploiement suivant. Aller : variable en `--skip-deploys`, puis
> merge (section 4). Retour : PR de revert prête, variable remise en `--skip-deploys`, puis merge du revert (section 6).

## 0. Ce qui change

- **Code** (`src/**`, surveillé par Railway : le merge déploie) :
  - `src/v2/metiers.py` : CAPES NSI (ordre des étapes, mise en garde de la section NSI, limite de voie de MET.51) ;
    options et parcours du lot 4 (contexte d'option, liens ajoutés sous leur tête, `mention_normee` pour C5) ;
    correctif 2 (options et parcours nommés) ;
  - `src/v2/verificateur.py` : F7 couvre MET.51 ; leviers `lot4_option_ignoree` ;
  - `src/api/v2.py` : empreintes ;
  - `src/collect/*` : construction (graphe, domaines, correspondance du lot 4).
- **Empreintes** : `src_v2_sha 87e8d08850af`, relevé sur `git archive` de acef4a32 (avant `2c02078a5e79` en prod) ;
  prompt v6 `733f41e451a5` inchangé ; base relue fichier `0174aadc8313`, canonique `f33ec6d7e1e8` (avant
  `fd46fb1a0ff4` / `77ab04b31eb8`).
- **Base** : nouvelle base dans un dossier NEUF du volume, `base_c_20261008_lot4/`, avec sa variable. Copie :
  `~/projets/_orientai-ref/couverture-lot4/bases/base_lot4_f33ec6d7e1e8_relue_11824.sqlite` ; installée aussi dans
  `data/processed/` du worktree. Comme celle du 07/10, elle embarque le chemin ABSOLU du worktree dans
  `meta.entrees.corpus.chemin` : son sha fichier n'est reproductible que dans ce worktree, la canonique l'est ; aucun code
  d'exécution ne lit ce champ.
- **Ce qui sera servi n'a pas été mesuré tel quel par un banc payant** : le rebanc du 08/10 a tourné sur
  `de49651b2eaf` ; le correctif 2 est vérifié hors ligne (`docs/couverture/lot4/CRITERE-correctif-mentions.md`, K1 à
  K5 : 56 appels `metiers` des deux bancs, 45 identiques à l'octet, les 11 autres nomment un diplôme du lot 4 refusé
  avant).
- **B1 du rebanc non tenu** (limite de voie de MET.51 absente des réponses N6 et N7) ; **départ en prod soumis à la
  décision de Matteo sur la reco de Jarvis 11835** (règle « omission » au backlog, prod avec le correctif 2) : rendue
  en 11836 (« Oui très bien je suis d'accord go pour la prod »), relayée par Jarvis le 08/10 à 09h44 UTC. Le correctif 1 a été refusé (11831, 11833 : aucune phrase insérée par le code) ; la suite
  est au backlog (B18).

## 1. État à relever avant le go (lecture seule)

| Fait | Commande | Attendu au 08/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `2c02078a5e79`, prompt `733f41e451a5`, base `fd46fb1a0ff4` / `77ab04b31eb8` (relu par Jarvis à 06h13 UTC) |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (noms et ce chemin seulement) | `data/embeddings/base_c_20261007_couverture/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `0198c832` (merge `30c681f4`) ou son successeur |
| Volume | `railway volume files --volume orientia-api-volume list /` | `base_c_20261008_lot4/` n'existe pas encore |
| `main` | `git fetch && git rev-parse origin/main` | `e88c7af3` ; si #242 (docs) est mergée avant, rebaser ou merger `main` dans la branche, CI verte à nouveau |

## 2. Témoin d'image (gratuit, avant tout geste)

Sur la tête finale de la PR, clone propre dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-lot4:<tête> .`
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, nouvelle base montée en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la future variable : `/health` v2 `ok: true`, `version v2i`,
   `src_v2_sha 87e8d08850af`, base `0174aadc8313`, égaux à `docs/prod/empreintes_attendues.json` de la branche.
3. Témoin négatif : même image, ANCIENNE base (`fd46fb1a0ff4`) : le v2 doit refuser (`V2_INDISPONIBLE`, message qui
   nomme le sha attendu). C'est ce refus qui impose le déploiement unique de la section 4.
4. Appels hors ligne de l'outil `metiers` dans le conteneur, sur la nouvelle base : `{"id": "psup:3053"}` rend les
   seuls parcours A et C ; `{"mention": "BTS CIEL option B électronique et réseaux"}` rend les 4 métiers de l'option B ;
   `{"mention": "licence Informatique"}` montre le CAPES NSI avant le CAPES de mathématiques. Ces appels importent
   `src.collect.graphe_metiers` et `src.collect.correspondance_lot4` : ils prouvent aussi que l'image les porte
   (témoin déjà fait sur une copie de `src/` seule, sans fichier de données).

## 3. Base sur le volume (aucun déploiement)

1. `railway volume files --volume orientia-api-volume upload data/processed/base_etape_c.sqlite
   /base_c_20261008_lot4/base_etape_c.sqlite` (fichier `0174aadc8313`, relu par `sha256sum` juste avant), puis
   `data/processed/base_etape_c.manifest.json` à côté (nom fixe ; l'API ne le lit pas).
2. Témoin : `list` du dossier ; taille égale au fichier local (65 687 552 octets). L'ancienne base
   (`base_c_20261007_couverture/`) reste.

## 4. Variable et merge = mise en prod, en UN déploiement (geste de Matteo, en direct)

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261008_lot4/base_etape_c.sqlite
   --skip-deploys` : la variable est posée, rien ne se déploie (le conteneur actif garde l'ancienne).
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <tête complète>` (sha COMPLET : le 07/10, un sha court a
   fait échouer le premier essai), CI verte sur cette tête. Le merge déploie le code ET applique la variable.
4. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement : il n'y a pas de retour au déploiement précédent.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod, après le go de Matteo : 4 tours, environ 0,2 USD (4 tours ont coûté 0,2223 USD le 07/10).
   Chaque question, ce qu'elle témoigne, et ce qui la ferait rougir :
   - **CIEL A filtré info** « Quels BTS en informatique et réseaux près de Caen ? » : la recherche filtrée sur le
     domaine informatique rend des BTS CIEL option A (rangement R1), jamais l'option B ; rouge si aucun CIEL A ou un
     CIEL B ;
   - **BUT La Rochelle** « Le BUT Informatique de l'IUT de La Rochelle, quels parcours et quels métiers ? » : parcours A
     et C seulement, « selon la cartographie Parcoursup 2025 » ; rouge si un parcours B ou D est dit ouvert ;
   - **SIO** « Je pense au BTS SIO, quels métiers après ? » : les deux options, l'option jamais affirmée pour une
     formation ; rouge si un métier rejeté (horairiste, nettoyeur Web) ou une option affirmée ;
   - **CAPES NSI** « Avec une licence informatique, je peux devenir prof au lycée ? » : CAPES section numérique et
     sciences informatiques, puis M2E, avec sa mise en garde ; rouge si le CAPES de mathématiques est présenté comme la
     voie de la licence informatique sans sa mise en garde. La limite de voie de MET.51 peut manquer (B18, connu).

## 6. Retour arrière (UN déploiement aussi)

Le code de la branche refuse l'ancienne base, l'ancien code refuse la nouvelle : remettre la variable seule, ou revert
seul, ferait refuser le v2 pendant le déploiement suivant.
1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261007_couverture/base_etape_c.sqlite
   --skip-deploys`.
3. Aussitôt : merge du revert ; il redéploie le code des lots 1-2 avec leur base. Témoins : `/health` égal aux
   empreintes des lots 1-2 (`2c02078a5e79`, `fd46fb1a0ff4`), canary vert.
4. Le dossier `base_c_20261008_lot4/` reste sur le volume.

## 7. Ce qui n'est pas établi

- Que l'upload d'une base de 65,7 Mo passe en une fois : celle de 64,5 Mo est passée le 07/10 (REPRISE, entrée de
  20h03).
- Que `--skip-deploys` n'applique pas la variable au conteneur actif : établi le 28/09, rejoué sans écart le 07/10
  (environ 1 min avec la variable posée et l'ancien code, sans redémarrage).
- Que la recherche « près de Caen » rende un CIEL A dans ses 50 premiers résultats. Mesuré sur la base `0174aadc8313`
  le 08/10 : 6 fiches CIEL A dans le Calvados (14), dont psup:2841 (Lycée Institut Lemonnier, Caen), rangée principal
  ingénieur puis principal info ; l'ordre de tri des résultats et le choix des filtres par le modèle ne sont pas relevés.
