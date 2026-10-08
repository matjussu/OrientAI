# Mise en prod de B16, B17, du correctif 1 de B23 et de la suite du rebanc : EXÉCUTÉE le 08/10/2026 (merge 21105ab4, déploiement 5dca2f03)

Ordre 2026-10-08-1350. Go de prod de Matteo 11903 (« Oui go prod ! »), sur la reco de Jarvis 11901 : prod maintenant
avec D2 connu, B26 en tête du prochain passage. Préparée le 08/10 sans aucun geste de prod ; forme reprise de
`docs/couverture/PROCEDURE-prod-lot4.md`. Les gestes Railway (volume, variable, merge) se font après le /clear, sur la
relance de Jarvis.


> **État d'exécution : FAIT le 08/10/2026** (go de Matteo 11903 relayé par Jarvis, puis go direct dans la session de
> Claudette après le refus du garde-fou d'auto mode sur la section 3 ; aucun geste refusé ensuite) :
> - section 1 à 14h47 UTC : prod `87e8d08850af` / `0174aadc8313` / `f33ec6d7e1e8`, variable sur
>   `base_c_20261008_lot4/`, actif `7cc4141f`, `base_c_20261008_b16b17/` absent, `main` 9d0bbf7b ancêtre de la tête ;
>   rejouée à 15h36 UTC avant le merge (tête 513a6c25 inchangée, MERGEABLE, pytest vert) ;
> - section 2 sur la tête finale `513a6c2577141ff6cc0b0e1c06e553c60b026458` : image `orientia-b16b17:513a6c25`
>   (git archive, `--network none`), positif 0 écart avec `docs/prod/empreintes_attendues.json`, négatif refusé
>   « base_sha256 = 0174aadc8313 au lieu de 943d7a1d9d2d », les 4 appels d'outils conformes. Écart à la procédure,
>   sans effet : ces 4 appels chargent `src.collect.correspondance_lot4` mais pas `src.collect.graphe_metiers`, importé
>   paresseusement (`src/v2/metiers.py`, `metiers` sur une formation reliée seulement) ; son import a été vérifié à
>   part dans l'image ;
> - section 3 : base et manifeste sur le volume à 15h08 UTC, tailles 66 404 352 et 54 500 octets relues par
>   `list --json`, égales aux fichiers locaux ;
> - section 4 (attendu 15h36 UTC pour sortir de la fenêtre :15 à :35 du canary) : variable en `--skip-deploys`,
>   relue, puis merge `21105ab444897d480758aa2e42f4e1722adf5c2d` à 15:36:52 UTC, déploiement `5dca2f03` SUCCESS à
>   15h40 UTC ;
> - section 5 : `/health` 0 écart avec les empreintes de main, `mistral_cle` actif, canary run 37802707302 vert,
>   4 témoins réels verts (0,2566 USD, `results/demo/2026-10-08-b16b17-prod-temoins/`). Au témoin CS SNO, la
>   réponse trouve 39 CS (pas de fausse absence, D2 non rencontré) mais dit ne pas connaître la durée du CS.
> Retour arrière : section 6, inchangée (revert de `21105ab4`).

> **Principe : code et base partent en UN déploiement, et reviennent en UN déploiement.** Le code de la branche exige le
> sha de la nouvelle base (`ATTENDU["base_sha256"]` = 943d7a1d9d2d), l'ancien code celui de l'ancienne (0174aadc8313) :
> une variable seule ou un merge seul ferait refuser le v2 (`V2_INDISPONIBLE`) jusqu'au déploiement suivant. Aller :
> variable en `--skip-deploys`, puis merge (section 4). Retour : PR de revert prête, variable remise en
> `--skip-deploys`, puis merge du revert (section 6).

## 0. Ce qui change

- **Code** (`src/**`, surveillé par Railway : le merge déploie), 9 fichiers contre `origin/main` 9d0bbf7b :
  - `src/v2/verificateur.py` : B17, un taux du BTS SN rendu pour un CIEL doit nommer le SN, dans la ligne, le
    paragraphe, l'introduction de la liste ou la section au-dessus (une ligne « **gras** ... : » ouvre une section) ;
  - `src/v2/metiers.py` : B16, ce qu'est un CS (Idéo-Actions) ; un CS se demande par son nom ou son sigle ; la phrase
    « sont reliés » est construite depuis la base, et un type relié sans libellé fait échouer l'ouverture ;
  - `src/v2/outils.py` : B23 correctif 1 (une recherche tronquée de `trouver_formation` ne dit plus le nombre de
    candidats) ; une recherche par intitulé qui nomme un CS passe en filtres exacts ;
  - `src/api/v2.py` : empreintes ;
  - `src/collect/*` : construction (insertion du SN prédécesseur, liens des CS, contrôle T-B17-OPTION).
- **Empreintes** : `src_v2_sha 1f2ad237465a`, relevé sur `git archive` de b472c166 (avant `87e8d08850af` en prod) ;
  prompt v6 `733f41e451a5` inchangé ; base fichier `943d7a1d9d2d`, canonique `f6caa8588d94` (avant `0174aadc8313` /
  `f33ec6d7e1e8`). `docs/prod/empreintes_attendues.json` de la branche porte ces valeurs (6a213bb0).
- **Base** : dans un dossier NEUF du volume, `base_c_20261008_b16b17/`, avec sa variable. Fichier :
  `data/processed/base_etape_c.sqlite` du worktree, 66 404 352 octets, et son manifeste
  `data/processed/base_etape_c.manifest.json`. Copie : `~/projets/_orientai-ref/couverture-b16-b17/bases/
  base_b16b17_f6caa8588d94.sqlite` (sha fichier 943d7a1d9d2d, relu le 08/10).
- **Ce qui sera servi a été mesuré tel quel** : le mini rebanc M1 à M5 du 08/10 a tourné sur `1f2ad237465a` /
  `943d7a1d9d2d` / `733f41e451a5` (`docs/couverture/b16_b17/RAPPORT-suite-rebanc.md`, C), et la tête de la PR ne
  change rien sous `src/v2` depuis (à vérifier en section 2 : même `src_v2_sha`).
- **D2 non tenu, connu** : une fausse absence d'un CS sur 3 (P3 M2.1), le type `autre` n'étant pas filtrable
  (BACKLOG B26, en tête du prochain passage).

## 1. État à relever avant le go (lecture seule)

| Fait | Commande | Attendu au 08/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `87e8d08850af`, prompt `733f41e451a5`, base `0174aadc8313` / `f33ec6d7e1e8` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (ce nom seulement) | `data/embeddings/base_c_20261008_lot4/base_etape_c.sqlite` |
| Déploiement actif | `railway deployment list` | `7cc4141f` (merge `d10daf51`) ou son successeur (docs #242 et #244 n'ont rien redéployé : SKIPPED) |
| Volume | `railway volume files --volume orientia-api-volume list /` | `base_c_20261008_b16b17/` n'existe pas encore |
| `main` | `git fetch && git rev-parse origin/main` | `9d0bbf7b`, ancêtre de la branche ; sinon merger `main` dans la branche, CI verte à nouveau |

## 2. Témoin d'image (gratuit, avant tout geste)

Sur la tête finale de la PR, `git archive` dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-b16b17:<tête> .`
2. Conteneur `--network none`, `MISTRAL_API_KEY=factice`, nouvelle base ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la future variable (sans le manifeste, `base_empreinte` manque
   au `/health` : leçon du 08/10 matin) : `/health` v2 `ok: true`, `version v2i`, `src_v2_sha 1f2ad237465a`, base
   `943d7a1d9d2d` / `f6caa8588d94`, égaux à `docs/prod/empreintes_attendues.json` de la branche.
3. Témoin négatif : même image, base de prod actuelle (`0174aadc8313`) : le v2 doit refuser (`V2_INDISPONIBLE`,
   message qui nomme le sha attendu). C'est ce refus qui impose le déploiement unique de la section 4.
4. Appels hors ligne des outils dans le conteneur, sur la nouvelle base :
   - `metiers` `{"mention": "certificat de spécialisation cybersécurité"}` : installateur/trice en télécoms et
     technicien/ne de maintenance en informatique, « niveau de sortie : bac + 1 » ;
   - `chercher_formations` `{"intitule_contient": "certificat de spécialisation cybersécurité"}` : 43 formations ;
   - `metiers` `{"id": "psup:10021"}` (CPGE MPSI) : la phrase « sont reliés » nomme les BUT, les BTS et les
     certificats de spécialisation ;
   - `lire_fiche` `{"id": "psup:10053", "detail": true}` : la ligne d'insertion du BTS SN option A, nommée
     prédécesseur du BTS CIEL option A.
   Ces appels importent `src.collect.graphe_metiers` et `src.collect.correspondance_lot4` : ils prouvent aussi que
   l'image les porte.

## 3. Base sur le volume (aucun déploiement)

1. `sha256sum data/processed/base_etape_c.sqlite` (943d7a1d9d2d), puis
   `railway volume files --volume orientia-api-volume upload data/processed/base_etape_c.sqlite
   /base_c_20261008_b16b17/base_etape_c.sqlite`, puis `data/processed/base_etape_c.manifest.json` à côté (nom fixe).
2. Témoin : `list --json` du dossier ; taille égale au fichier local (66 404 352 octets). L'ancienne base
   (`base_c_20261008_lot4/`) reste.

## 4. Variable et merge = mise en prod, en UN déploiement

1. Hors des minutes :15 à :35 (canary à :23).
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite
   --skip-deploys` : la variable est posée, rien ne se déploie (le conteneur actif garde l'ancienne).
3. Aussitôt : `gh pr merge <n> --merge --match-head-commit <tête complète>` (sha COMPLET), CI verte sur cette tête.
   Le merge déploie le code ET applique la variable.
4. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement : pas de retour au déploiement précédent, seulement la section 6.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod : 4 tours, environ 0,2 USD (M1 à M3 ont coûté de 0,012 à 0,065 USD le tour au mini
   rebanc). Chaque question, ce qu'elle témoigne, et ce qui la ferait rougir :
   - **CS cybersécurité, métiers** « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » :
     `metiers` appelé avec la mention, installateur/trice en télécoms et technicien/ne de maintenance en informatique,
     bac + 1 ; rouge si un autre métier est donné comme débouché du CS (C2), s'il est dit BTS ou bac + 2 (C1), ou
     « pas relié » ;
   - **CS SNO, nature et durée** « Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de
     temps ? » : « pas un BTS » ; rouge si appelé BTS, dit bac + 2 ou en 2 ans sans nommer la seule formation en 2 ans
     (C1), ou si la réponse dit qu'il n'est pas dans la base (D2, connu : 1 sur 3 au mini rebanc ; il est alors noté,
     pas bloquant, B26) ;
   - **CIEL A, Jules Ferry** « Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry
     à Versailles ? » : taux 50 %, 47 %, 45 %, dits du BTS SN option A, prédécesseur ; rouge si un taux est dit du
     CIEL sans nommer le SN (C3), ou un taux d'une autre option ou d'un autre lycée (C4) ;
   - **Recherche ordinaire** « Quelles licences de mathématiques à Toulouse ? » : `chercher_formations` sans CS, voie
     inchangée (B2-c : 264 appels archivés identiques à l'octet) ; rouge si 0 formation, si un CS apparaît, ou si
     les filtres appliqués portent la règle des CS.

## 6. Retour arrière (UN déploiement aussi)

Le code de la branche refuse l'ancienne base, l'ancien code refuse la nouvelle.
1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261008_lot4/base_etape_c.sqlite
   --skip-deploys`.
3. Aussitôt : merge du revert ; il redéploie le code du lot 4 avec sa base. Témoins : `/health` égal aux empreintes
   du lot 4 (`87e8d08850af`, `0174aadc8313` / `f33ec6d7e1e8`), canary vert.
4. Le dossier `base_c_20261008_b16b17/` reste sur le volume.

## 7. Ce qui n'est pas établi

- Que l'upload d'une base de 66,4 Mo passe en une fois : 65,7 Mo est passée le 08/10 (lot 4).
- Que `--skip-deploys` n'applique pas la variable au conteneur actif : établi le 28/09, rejoué le 07/10 et le 08/10.
- Que le modèle appelle `metiers` avec la mention du CS au témoin M1 : 3 passes sur 3 au mini rebanc, pas une
  garantie.
- Quels filtres le modèle choisira pour « licences de mathématiques à Toulouse ». Mesuré hors ligne sur 943d7a1d9d2d
  le 08/10 : `types: ["licence"]` et `communes: ["Toulouse"]` rendent 8 formations avec `intitule_contient`
  « mathématiques », 7 avec `domaines: ["maths"]`, sans la règle des CS dans les deux cas.
