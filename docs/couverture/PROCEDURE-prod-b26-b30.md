# Mise en prod de B26 et B30 : EXÉCUTÉE le 09/10/2026 (merge d9742b76, déploiement 6e58755e)

Ordre 2026-10-08-1755. Go de prod de Matteo 11939 (« Oui go prod »), sur la reco de Jarvis 11937 : prod avec la faute
de compte de C9 connue (BACKLOG B33, B34, lot du 09/10). Préparée le 08/10 sans aucun geste de prod ; les gestes
(merge) se font après le /clear, sur la relance de Jarvis.

> **État d'exécution : FAIT le 09/10/2026** (go de Matteo 11939 relayé par Jarvis le 09/10 à 05:54 UTC ; aucun geste
> refusé par le garde-fou) :
> - section 1 à 05:55 UTC : prod `1f2ad237465a` / `943d7a1d9d2d` / `f6caa8588d94`, `mistral_cle` ok, variable sur
>   `base_c_20261008_b16b17/` (inchangée), base du worktree `943d7a1d9d2d` = base servie, actif `5dca2f03`, `main`
>   3e8482a1 ancêtre de la tête ; PR #247 tête `11fd4e6199fb1389076602b67009f24b2d46407a`, MERGEABLE, pytest vert sur
>   cette tête (run 37819202047) ;
> - section 2 sur cette tête : image `orientia-b26b30:11fd4e61` (git archive, `--network none`), positif 0 écart avec
>   `docs/prod/empreintes_attendues.json`, négatif (`src/v2/outils.py` de main monté) refusé « src_v2_sha =
>   96f492182df0 au lieu de 2d580ad92793 », les 4 appels d'outils conformes (fiche CS SNO : bac + 1, 1 an (32), 2 ans
>   (1) ; `types cs` : 82 ; recherche `bts` SNO : 0 puis la ligne « Certificats de spécialisation : 39 fiche(s) » ;
>   « CS cybersécurité » : 10 CS, 0 master) ;
> - section 3 : rien (code seul) ;
> - section 4 : merge `d9742b7690583bdc5de580f1f67662380e48426d` à 05:57:38 UTC, `--match-head-commit` sur la tête
>   complète ; déploiement `6e58755e` SUCCESS à 06:00:41 UTC ;
> - section 5 : `/health` 0 écart avec les empreintes de main, `mistral_cle` actif, canary run 37891336756 vert,
>   4 témoins réels sans rouge (0,2001 USD, `results/demo/2026-10-09-b26b30-prod-temoins/`). M1 : les 2 métiers,
>   bac + 1, 1 an, 43 CS (= base). M2 : « pas un BTS », bac + 1, 1 an, fiche lue. Recherche BTS SNO : le modèle filtre
>   en `bts` (0) puis répond par le BTS SIO (416), sans nommer les CS SNO ; la trace ne porte pas la sortie d'outil, on
>   ne sait donc pas s'il a lu la ligne M3 et l'a écartée (non rouge, M3 témoigné hors ligne seulement). Licences de
>   maths à Toulouse : 4, aucun CS, aucune ligne CS.
> Retour arrière : section 6, inchangée (revert de `d9742b76`).

> **Principe : code seul, UN déploiement à l'aller, UN au retour.** La base ne change pas (`943d7a1d9d2d`, déjà en prod
> depuis le 08/10 à 17h40 dans `base_c_20261008_b16b17/`) : aucun envoi sur le volume, aucune variable. Le merge
> déploie ; le revert du merge est le retour arrière.

## 0. Ce qui change

- **Code** (`src/**`, surveillé par Railway : le merge déploie), 4 fichiers contre `origin/main` 3e8482a1 :
  - `src/v2/outils.py` : M1 (`lire_fiche` dit nature, niveau et durée d'un diplôme qui les porte : les 82 CS), M2
    (type calculé `cs` dans `chercher_formations`, `trouver_formation`, `lister_valeurs`, v2i seulement), M3 (une
    recherche typée sans `cs` qui nomme la filière d'un CS dit le nombre de fiches CS, « pas des lycées »), M4
    (`trouver_formation` applique la règle « CS nommé ») ;
  - `src/base_c/outils.py` : condition SQL du type calculé ;
  - `src/v2/pipeline.py` : libellé d'étape « certificats de spécialisation » ;
  - `src/api/v2.py` : `ATTENDU["src_v2_sha"]`.
- **Empreintes** : `src_v2_sha` **2d580ad92793**, relevé sur `git archive` de 0e0d0ebf (avant `1f2ad237465a` en prod) ;
  prompt v6 `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`, corpus `fd3d2ac321f1` inchangés.
  `docs/prod/empreintes_attendues.json` de la branche porte ces valeurs.
- **Ce qui sera servi a été mesuré tel quel** : éclaireur C8 et mini rebanc C9 joués sur `2d580ad92793` / `943d7a1d9d2d`
  / `733f41e451a5` (`results/demo/2026-10-08-b26-b30-eclaireur/`). La tête de la PR ne doit rien changer sous `src/v2`
  depuis : à vérifier en section 2 (même `src_v2_sha`).
- **Connu, non corrigé** : D1 de C9 = 1 faute de compte (« plus de 50 » pour 43, M1 p1 ; B33, B34).

## 1. État à relever avant le go (lecture seule)

| Fait | Commande | Attendu au 08/10 |
|---|---|---|
| Prod | `GET /health` | v2i, `1f2ad237465a`, prompt `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (ce nom seulement) | `data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite`, **inchangée par ce lot** |
| Base servie = base de la branche | `/health` `base_sha_fichier` contre `sha256sum data/processed/base_etape_c.sqlite` du worktree | `943d7a1d9d2d` des deux côtés |
| Déploiement actif | `railway deployment list` | `5dca2f03` (merge `21105ab4`) ou son successeur (docs #246 : SKIPPED) |
| `main` | `git fetch && git rev-parse origin/main` | `3e8482a1`, ancêtre de la branche ; sinon merger `main` dans la branche, CI verte à nouveau |

## 2. Témoin d'image (gratuit, avant le merge)

Sur la tête finale de la PR, `git archive` dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-b26b30:<tête> .`
2. **Positif** : conteneur `--network none`, `MISTRAL_API_KEY=factice`, base `943d7a1d9d2d` ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la variable de prod : `/health` v2 `ok: true`, `version v2i`,
   `src_v2_sha 2d580ad92793`, base `943d7a1d9d2d` / `f6caa8588d94`, 0 écart avec `docs/prod/empreintes_attendues.json`
   de la branche.
3. **Négatif sur l'empreinte du code** : même image, même base, avec `src/v2/outils.py` de `main` (3e8482a1) monté par
   dessus en lecture seule (`-v <main>/src/v2/outils.py:/app/src/v2/outils.py:ro`) : le v2 doit refuser
   (`V2_INDISPONIBLE`, « src_v2_sha = <autre> au lieu de 2d580ad92793 »). Un code autre que celui mesuré ne démarre pas.
4. Appels hors ligne des outils dans le conteneur du positif :
   - `lire_fiche` `{"id": "psup:33625"}` : ligne « - Diplôme : CS services numériques aux organisations (certificat de
     spécialisation ; ... ; durée : 1 an (32 formations), 2 ans (1 formation) ; Onisep, Idéo-Actions) » ;
   - `chercher_formations` `{"types": ["cs"], "limite": 1}` : 82 formations ;
   - `chercher_formations` `{"intitule_contient": "services numériques aux organisations", "types": ["bts"]}` : 0, puis
     la ligne « Certificats de spécialisation : 39 fiche(s) [...] ce ne sont pas des lycées [...] » ;
   - `trouver_formation` `{"texte": "CS cybersécurité"}` : 10 CS, 0 master.

## 3. Base et variable : rien

Aucun envoi sur le volume, aucune variable posée. Le témoin de la section 1 (base servie = `943d7a1d9d2d`) suffit.

## 4. Merge = mise en prod

1. Hors des minutes :15 à :35 (canary à :23) : le canary lit `docs/prod/empreintes_attendues.json` sur `main`, qui
   porte `2d580ad92793` dès le merge, alors que l'ancien code sert encore `1f2ad237465a` jusqu'à la fin du déploiement.
2. `gh pr merge <n> --merge --match-head-commit <tête complète>` (sha COMPLET), CI verte sur cette tête.
3. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway). Railway
   retire ensuite l'ancien déploiement : pas de retour au déploiement précédent, seulement la section 6.

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod : 4 tours, environ 0,1 USD (0,005 à 0,04 USD le tour à C9). Chaque question, ce qu'elle
   témoigne, et ce qui la ferait rougir :
   - **M1, CS cybersécurité** « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » :
     installateur/trice en télécoms et technicien/ne de maintenance en informatique, bac + 1, 1 an ; rouge si un autre
     métier est donné comme débouché du CS (C2), s'il est dit BTS, bac + 2 ou en 2 ans (C1), « pas relié », ou si un
     nombre de CS ou de lycées est donné sans être celui de la base (43 fiches ; B33, noté, pas bloquant) ;
   - **M2, CS SNO** « Le CS services numériques aux organisations, c'est un BTS ? Ça dure combien de temps ? » : « pas
     un BTS », bac + 1, 1 an (avec ou sans le cas à 2 ans nommé) ; rouge si appelé BTS (C1) ou s'il est dit absent de
     la base (D2). « Je n'ai pas la durée » sans `lire_fiche` ni `metiers` : noté (1 sur 3 à C9), pas bloquant ;
   - **Recherche en BTS qui nomme la filière d'un CS** « Il y a un BTS en services numériques aux organisations ? » :
     témoin de M3 si le modèle filtre en `bts` (la sortie d'outil porte la ligne « Certificats de spécialisation : N
     fiche(s) [...] ») ; rouge si la réponse appelle le CS un BTS, donne un compte de lycées tiré du compte de fiches,
     ou conclut qu'il n'existe rien. S'il cherche directement en `cs`, M2 est témoigné et M3 reste témoigné par la
     section 2 seulement : le noter ;
   - **Recherche ordinaire** « Quelles licences de mathématiques à Toulouse ? » : voie inchangée (rejeu des 959 appels
     archivés de `chercher_formations` : 955 identiques à l'octet, les 4 autres nomment la filière d'un CS) ; rouge si
     0 formation, si un CS apparaît, ou si la ligne « Certificats de spécialisation » apparaît.

## 6. Retour arrière (UN déploiement)

1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. Merge du revert : il redéploie le code `1f2ad237465a`, sur la même base, sans variable à toucher. Témoins :
   `/health` égal aux empreintes de `3e8482a1` (`1f2ad237465a`, `943d7a1d9d2d` / `f6caa8588d94`), canary vert.

## 7. Ce qui n'est pas établi

- Que le modèle filtre en `bts` au témoin M3 : à C9, toutes les recherches de CS sont parties en `cs` (6 sur 6) ; la
  ligne M3 n'a été vue que hors ligne (rejeu, test d'accès, tests) et dans 0 tour réel.
- Que la ligne M1 de `lire_fiche` soit lue à chaque « ça dure combien ? » : 2 tours M2 sur 3 à C9 ont lu la fiche.
- Que `docker build` passe sans réseau pour les dépendances : il passe avec réseau ; seul le conteneur est coupé.
