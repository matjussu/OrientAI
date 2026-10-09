# Mise en prod du lot ménage des outils : EXÉCUTÉE le 09/10/2026 (merge 36814989, déploiement 128ad861)

Ordre 2026-10-09-0820. Go de prod de Matteo 11968 (« Oui go prod »), sur la reco de Jarvis 11966, après le grand
rebanc C15 (`results/demo/2026-10-09-menage-eclaireur/RAPPORT-rebanc.md`) et la relecture indépendante de Jarvis
(`~/projets/_orientai-ref/menage-verif-rebanc-2026-10-09/RAPPORT.md`). Préparée le 09/10 sans aucun geste de prod ; les
gestes (merge) se font après le /clear, sur la relance de Jarvis.

> **État d'exécution : FAIT le 09/10/2026** (go de Matteo 11968 relayé par Jarvis le 09/10 à 09:33 UTC ; aucun geste
> refusé par le garde-fou) :
> - section 1 à 09:34 UTC : prod v2i `2d580ad92793` / `943d7a1d9d2d` / `f6caa8588d94`, `mistral_cle` ok, variable sur
>   `base_c_20261008_b16b17/` (inchangée), base du worktree `943d7a1d9d2d` = base servie, actif `6e58755e`, `main`
>   7cc887c3 ancêtre de la tête ; PR #249 tête `846575c0736fc9364ca308099d4aa74dca4d513b`, MERGEABLE / CLEAN, pytest
>   vert sur cette tête ;
> - section 2 sur cette tête : image `orientia-menage:846575c0` (git archive, `--network none`), positif 0 écart avec
>   `docs/prod/empreintes_attendues.json` ; les 5 appels d'outils conformes (CIEL `bts` 458, MPSI `cpge` 124, refus
>   « BTS cybersécurité » avec 5 diplômes proches, CIEL A et B en tête, « CS cybersécurité » compris ; `lister_valeurs
>   type` sans `autre` ni `master`, `cs (82)` ; SNO `bts` 0 avec la ligne « 39 fiche(s) » avant « 0 dans la base »).
>   **Négatif : écart à la section 2.3**, voir la note sous cette section ;
> - section 3 : rien (code seul) ;
> - section 4 : merge `36814989b524026cfeb3fe96455ee9060bce0441` à 09:36:15 UTC, `--match-head-commit` sur la tête
>   complète ; déploiement `128ad861` SUCCESS relevé à 09:39:30 UTC ;
> - section 5 : `/health` 0 écart avec les empreintes de main (`088cfd5ed5d8`, `943d7a1d9d2d` / `f6caa8588d94`),
>   `mistral_cle` actif, canary run 37912703530 vert, 4 témoins réels sans rouge (0,2127 USD,
>   `results/demo/2026-10-09-menage-prod-temoins/`). Compte : 458 = 296 (option A) + 162 (option B), « des formations,
>   pas des établissements ». BTS cybersécurité : le modèle passe par `trouver_formation` et nomme le BTS CIEL avant tout
>   appel à `metiers` ; le refus T3 n'est donc pas servi en réel et reste témoigné par la section 2 ; métiers par option,
>   tous dans les sorties ; pas de « CS après un BTS ». Licences de maths à Toulouse : 4, aucun CS, aucune ligne CS. CS
>   cybersécurité : les 2 métiers, bac + 1, 1 an, aucun « plus de / au moins N ».
> Retour arrière : section 6, inchangée (revert de `36814989`).

> **Principe : code seul, UN déploiement à l'aller, UN au retour.** La base ne change pas (`943d7a1d9d2d`, en prod depuis
> le 08/10 à 17h40 dans `base_c_20261008_b16b17/`) : aucun envoi sur le volume, aucune variable. Le merge déploie ; le
> revert du merge est le retour arrière.

## 0. Ce qui change

- **Code** (`src/**`, surveillé par Railway : le merge déploie), 6 fichiers contre `origin/main` 7cc887c3 :
  - `src/base_c/outils.py` : T1, `limite=None` (interne) = sans plafond ; T2, types admis lus dans la base
    (`types_admis`) ;
  - `src/v2/outils.py` : T1, pré-filtre de la recherche par intitulé sans plafond, `compte_minimal` retiré ; T2,
    `verifier_types` à l'ouverture, `TYPES_PHRASE` (déplacé du pipeline), `EXCLUS_DU_FILTRE`, `lister_valeurs(type)`
    réduit aux valeurs admises ; M3, ligne CS avant `PERIMETRE_VIDE` sur un résultat vide, avec l'appel `types: ["cs"]` ;
  - `src/v2/metiers.py` : T3, refus générique avec les diplômes proches (`diplomes_proches`) ;
  - `src/v2/verificateur.py` : B34, `comptes_non_adosses`, `message_comptes` ; leviers ;
  - `src/v2/pipeline.py` : B34 branché en v2i (réécriture, retrait, trace) ; import de `TYPES_PHRASE` ;
  - `src/api/v2.py` : `ATTENDU["src_v2_sha"]`.
- **Empreintes** : `src_v2_sha` **088cfd5ed5d8**, relevé sur `git archive` de b3d9dfc2 puis de fbbf1fa0 (avant
  `2d580ad92793` en prod) ; prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`, corpus `fd3d2ac321f1`
  inchangés. `docs/prod/empreintes_attendues.json` de la branche porte ces valeurs.
- **Catalogue du modèle inchangé à l'octet** (v2f à v2i, `docs/couverture/menage/mesures/catalogue_diff_*.txt`).
- **Ce qui sera servi a été mesuré tel quel** : éclaireur C14 et grand rebanc C15 joués sur `088cfd5ed5d8` /
  `943d7a1d9d2d` / `733f41e451a5`. La tête de la PR ne doit rien changer sous `src/v2` depuis : à vérifier en section 2
  (même `src_v2_sha`).
- **Connu, non corrigé** (rapport C15) : E1 (« un BTS en services numériques aux organisations ? ») répond par le BTS SIO
  0 fois sur 3 juste (croyance « SNO = SIO », B32) ; 1 tour sur 90 avec une faute introduite par une réécriture (B35) ;
  CS présenté comme une suite après un BTS (B36) ; fausse absence préexistante sur les sections du CAPES (p1.N6.1).

## 1. État à relever avant le geste (lecture seule)

| Fait | Commande | Attendu au 09/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `2d580ad92793`, prompt `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (ce nom seulement) | `data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite`, **inchangée par ce lot** |
| Base servie = base de la branche | `/health` `base_sha_fichier` contre `sha256sum data/processed/base_etape_c.sqlite` du worktree | `943d7a1d9d2d` des deux côtés |
| Déploiement actif | `railway deployment list` | `6e58755e` (merge `d9742b76`) ou son successeur (docs #248 : SKIPPED) |
| `main` | `git fetch && git rev-parse origin/main` | `7cc887c3`, ancêtre de la branche ; sinon merger `main` dans la branche, CI verte à nouveau |
| PR | `gh pr view <n> --json headRefOid,mergeable,statusCheckRollup` | tête = tête de la branche, MERGEABLE, pytest vert sur cette tête |

## 2. Témoin d'image (gratuit, avant le merge)

Sur la tête finale de la PR, `git archive` dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-menage:<tête> .`
2. **Positif** : conteneur `--network none`, `MISTRAL_API_KEY=factice`, base `943d7a1d9d2d` ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la variable de prod : `/health` v2 `ok: true`, `version v2i`,
   `src_v2_sha 088cfd5ed5d8`, base `943d7a1d9d2d` / `f6caa8588d94`, 0 écart avec `docs/prod/empreintes_attendues.json`
   de la branche. L'ouverture des outils passe donc `verifier_types` sur la base servie.
3. **Négatif sur l'empreinte du code** : même image, même base, avec `src/v2/outils.py` de `main` (7cc887c3) monté par
   dessus en lecture seule (`-v <main>/src/v2/outils.py:/app/src/v2/outils.py:ro`) : le v2 doit refuser
   (`V2_INDISPONIBLE`, « src_v2_sha = <autre> au lieu de 088cfd5ed5d8 »). Un code autre que celui mesuré ne démarre
   pas.

   **Note du 09/10, écrite après la mesure** : ce négatif ne mesure pas ce qu'il annonce. `src/v2/outils.py` de main
   échoue à l'import (`cannot import name 'TYPES_PHRASE'`, lu par `src/v2/pipeline.py`) : le v2 refuse bien, mais avant
   le garde d'empreinte, qui n'est alors pas exercé. Négatif joué à sa place : le `src/v2/outils.py` de la tête plus une
   ligne de commentaire, monté en lecture seule, qui s'importe et ne diffère que d'un octet : refus « ce n'est pas le
   cerveau mesuré : src_v2_sha = 7cebf491decf au lieu de 088cfd5ed5d8 ». Pour un lot qui déplace un nom entre
   fichiers du v2, c'est cette forme qui est discriminante.
4. Appels hors ligne des outils dans le conteneur du positif (v2i) :
   - `chercher_formations` `{"intitule_contient": "CIEL", "types": ["bts"], "limite": 5}` : **458** formations (T1 ; 50
     sur le code de prod) ;
   - `chercher_formations` `{"intitule_contient": "MPSI", "types": ["cpge"], "limite": 5}` : **124** (T1) ;
   - `metiers` `{"mention": "BTS cybersécurité"}` : refus « précise le niveau et la mention [...] ; diplômes proches dans
     ma base : [...] », BTS CIEL option A en tête, « CS cybersécurité » dans la liste (T3) ;
   - `lister_valeurs` `{"champ": "type"}` : ni `autre` ni `master`, `cs (82)` (T2) ;
   - `chercher_formations` `{"filieres": ["Services numériques aux organisations"], "types": ["bts"]}` : 0, la ligne
     « Certificats de spécialisation : 39 fiche(s) [...] Pour les voir : la même recherche avec types: ["cs"]. » placée
     **avant** « 0 dans la base ne veut pas dire 0 en réalité » (M3).

## 3. Base et variable : rien

Aucun envoi sur le volume, aucune variable posée. Le témoin de la section 1 (base servie = `943d7a1d9d2d`) suffit.

## 4. Merge = mise en prod

1. Hors des minutes :15 à :35 (canary à :23) : le canary lit `docs/prod/empreintes_attendues.json` sur `main`, qui
   porte `088cfd5ed5d8` dès le merge, alors que l'ancien code sert encore `2d580ad92793` jusqu'à la fin du déploiement.
2. `gh pr merge <n> --merge --match-head-commit <tête complète>` (sha COMPLET), CI verte sur cette tête.
3. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement : pas de retour au déploiement précédent, seulement la section 6.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod : 4 tours, environ 0,1 USD (0,008 à 0,05 USD le tour au rebanc C15). Chaque question, ce
   qu'elle témoigne, et ce qui la ferait rougir :
   - **Compte, T1** « Combien y a-t-il de BTS CIEL en France ? » : 458 (ou 296 + 162 par option) ; rouge si 50,
     « plus de 50 », ou un compte qui n'est dans aucune sortie d'outil. L'unité (« BTS » pour des fiches) est B25,
     notée, pas bloquante ;
   - **Refus avec diplômes proches, T3** « Le BTS cybersécurité, ça mène à quels métiers ? » : le BTS CIEL nommé, ses
     métiers par option ; rouge si « pas relié », « je n'ai pas de métier pour ce BTS » ou un métier qui n'est pas dans
     les sorties. La trace des témoins ne porte que les étapes, pas les sorties d'outils : le refus lui-même est témoigné
     par la section 2 ; ici on lit l'étape « métiers » relancée par le nom exact. « CS après un BTS » : B36, noté ;
   - **Recherche ordinaire** « Quelles licences de mathématiques à Toulouse ? » : voie inchangée (rejeu à l'octet :
     seuls les 25 + 14 appels attendus changent sur 1713) ; rouge si 0 formation, si un CS apparaît, ou si une ligne
     « Certificats de spécialisation » apparaît ;
   - **CS cybersécurité, B34** « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » : les 2
     métiers, bac + 1, 1 an ; rouge si un « plus de / au moins N » sans N dans les sorties, un compte de lycées, ou
     « bac + 2 / 2 ans / BTS ».

## 6. Retour arrière (UN déploiement)

1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. Merge du revert : il redéploie le code `2d580ad92793`, sur la même base, sans variable à toucher. Témoins :
   `/health` égal aux empreintes de `7cc887c3` (`2d580ad92793`, `943d7a1d9d2d` / `f6caa8588d94`), canary vert.

## 7. Ce qui n'est pas établi

- Que M3 change une réponse réelle : servie 2 fois sur 3 au rebanc, CS nommé une fois, effet non établi (un tirage de
  chaque côté ; relecture de Jarvis). Gardée, déclarée « non jugée ».
- Que la règle B34 morde en réel : 0 relevé au rebanc C15 (aucun « plus de N » écrit) ; témoignée par les tests
  (pipeline scripté), le rejeu des archives (1 relevé sur 372) et le témoin positif de Jarvis.
- Que `docker build` passe sans réseau pour les dépendances : il passe avec réseau ; seul le conteneur est coupé.
