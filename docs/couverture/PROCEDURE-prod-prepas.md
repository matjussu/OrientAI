# Mise en prod du lot prépas : EXÉCUTÉE le 09/10/2026 (merge 5d5b92da, déploiement b26c87ad)

Ordre 2026-10-09-1335. Décisions de Matteo 11993, 11998, 12001, 12003 ; D12 de Jarvis (données à plat dans `src/v2`).
Conception et critères : `docs/couverture/prepas/CONCEPTION-lot-prepas.md`. Éclaireur et rebanc unique joués le 09/10
(`results/demo/2026-10-09-prepas-eclaireur/RAPPORT.md` et `RAPPORT-rebanc.md`, relu par Jarvis) ; go de prod de Matteo
12016, relayé par Jarvis. Le merge attend le merge-approval de Jarvis.

> **État d'exécution : FAIT le 09/10/2026** (merge-approval de Jarvis à 17:34 UTC, go de Matteo 12016 ; aucun geste
> refusé par un garde-fou) :
> - section 1 à 17:34 UTC : prod v2i `088cfd5ed5d8`, prompt `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94`,
>   `mistral_cle` ok ; variable sur `base_c_20261008_b16b17/` (inchangée) ; base du worktree `943d7a1d9d2d` = base
>   servie ; actif `128ad861` ; `main` b967f807 ancêtre de la tête ; PR #251 tête
>   `123dfc6727c9abbb2306c324ccc72ef3c331c388`, MERGEABLE / CLEAN, pytest vert ; dépôt PRIVATE ;
> - section 2 sur cette tête : image `orientia-prepas:123dfc67` (git archive, `--network none`, clé factice) ; les 3
>   fichiers de données sont dans l'image ; positif 0 écart avec `docs/prod/empreintes_attendues.json` (`src_v2_sha`
>   edd5e5192553) ; négatif (`prepas_chaine.json` plus un espace, JSON valide, monté en lecture seule) refusé par le
>   garde : « src_v2_sha = b9bd0f3a0394 au lieu de edd5e5192553 » ; les 5 appels d'outils conformes (`metiers` MPSI :
>   aucun métier, MP / PSI / MPI, banques ; `suites` psup:8182 : Lycée du Parc MP, MP*, MPI, MPI*, PSI, PSI* ;
>   Mines-Ponts : 11, 12, 12 écoles et le lien officiel ; `cupge` : 23 ; `metiers` psup:40058 : accès après le bac,
>   arrêté cité) ;
> - section 3 : rien (code seul) ;
> - section 4 : merge `5d5b92da31777a783827aff90b2b889e29983a44` à 17:37:45 UTC, `--match-head-commit` sur la tête
>   complète ; déploiement `b26c87ad` SUCCESS relevé à 17:40:34 UTC ;
> - section 5 : `/health` à 17:40:43 UTC, 0 écart avec les empreintes de main (`edd5e5192553`, `943d7a1d9d2d` /
>   `f6caa8588d94`, prompt `733f41e451a5`), `mistral_cle` actif ; canary run 37967977998 vert ; 4 témoins réels sans
>   rouge (`results/demo/2026-10-09-prepas-prod-temoins/`). MPSI : « ne mène à aucun métier directement », les métiers
>   par les diplômes des écoles (K1 révisé tenu). Polytechnique : par la MP et la MPI (banque X-interENS), la PSI par
>   la banque ENS Paris-Saclay - X, sans « mène à » ni chance. CUPGE Lyon 1 : le bloc déclaré par l'établissement,
>   attribué, sans phrase des CPGE (P6 tenu). CS cybersécurité : accès après un bac pro, techno ou général (B36 tenu).
>   Phrases non sourcées relevées (B38) : « Les concours mènent aussi aux ENS (enseignement et recherche) », « l'une des
>   écoles les plus sélectives de France » et sélectivité déduite de la répartition SCEI, « typiquement après un bac
>   pro ».
> - **Écart au coût** : 0,2874 USD pour les 4 tours, contre « environ 0,1 » écrit en section 5.3, estimation non mesurée.
>   La garde du script (0,25) se lit avant chaque tour : le 4e, parti à 0,2364, l'a dépassée.
> Retour arrière : section 6, inchangée (revert de `5d5b92da`).

> **Principe : code seul, UN déploiement à l'aller, UN au retour.** La base ne change pas (`943d7a1d9d2d`, en prod depuis
> le 08/10 à 17h40 dans `base_c_20261008_b16b17/`) : aucun envoi sur le volume, aucune variable. Les données de la
> chaîne sont des fichiers de `src/v2`, sous `src_v2_sha` et copiés dans l'image avec `src/`. Le merge déploie ; le
> revert du merge est le retour arrière.

## 0. Ce qui change

- **Code** (`src/**`, surveillé par Railway : le merge déploie) contre `origin/main` b967f807 :
  - `src/v2/prepas.py` (nouveau) : la chaîne d'une prépa, une seule fonction ; reconnaissance d'une prépa nommée ;
    lexique de mesure des écoles ; accès d'un CS (B36) ;
  - `src/v2/prepas_chaine.json`, `src/v2/prepas_scei_2025.json`, `src/v2/cs_acces.json` (nouveaux, données à plat,
    construites par `python -m src.collect.prepas src/v2` depuis `data/raw/prepas/` et les copies du corpus) ;
  - `src/v2/outils.py` : schéma `suites` de la v2i (paramètre `concours`), branche prépa de `suites` et de `metiers`,
    ligne prépa et accès CS dans `lire_fiche`, A3 (intitulé de prépa), A4 (prépas en secondaire), B31
    (`CUPGE_PAR_INTITULE`), leviers ;
  - `src/v2/metiers.py` : accès d'un CS dans la sortie de `metiers`, nature et niveau d'un CS dans les proches de T3 ;
  - `src/v2/verificateur.py` : relevés de MESURE `F9_prepa_metier`, `prepa_mene_a`, `ecole_non_adossee` (ni
    réécriture, ni retrait, ni garantie) ; leviers ;
  - `src/v2/pipeline.py` : ces relevés sur la réponse finale seulement ;
  - `src/v2/sigles.json` : « prépa » se lit `cpge` ou `cupge` ;
  - `src/base_c/outils.py` : paramètre générique `types_en_plus`, sans effet s'il est absent (la règle B31 vit dans
    `src/v2`) ;
  - `src/collect/prepas.py` (nouveau, construction, pas lu au démarrage) ;
  - `src/api/v2.py` : `ATTENDU["src_v2_sha"]`.
- **Empreintes** : `src_v2_sha` **edd5e5192553**, relevé sur `git archive` de b700b135 (correctif P6 de l'éclaireur ;
  avant 7f8e64a4adcf à l'éclaireur, `088cfd5ed5d8` en prod) ; `src/v2` inchangé depuis (relu sur la tête de la PR avant
  le merge, section 1). Prompt v6 `733f41e451a5`, base
  `943d7a1d9d2d` / `f6caa8588d94`, corpus `fd3d2ac321f1` inchangés. `docs/prod/empreintes_attendues.json` de la branche
  porte ces valeurs.
- **Catalogue du modèle** : seul `suites` change en v2i (description et paramètre `concours` ;
  `tests/test_couverture_b26_b30.py::test_m2_catalogue_v2i_change_seulement_par_cs`).
- **Rejeu à l'octet** des 1 752 appels archivés (`docs/couverture/prepas/mesures/rejeu_classement_b967_e7ea8879.json`) :
  31 sorties changent, toutes d'un motif du lot (B31 4, B36 5, `lire_fiche` d'une prépa 18, chaîne d'une prépa 4), 0
  inattendue (mesure sur e7ea8879). Le correctif P6 ne change que la ligne prépa de `lire_fiche` d'une CUPGE (rejeu
  de l'éclaireur, tête contre e7ea8879 : 1 appel sur 40). Rebanc : 334 appels rejoués, 0 régression (`RAPPORT-rebanc.md`,
  section 2, et relecture de Jarvis).
- **Connu, non corrigé** : la trame du panneau et `lire_fiche` affichent encore « autre » pour les 9 « CUPGE » typées
  `autre` jusqu'à la prochaine base (B31) ; « SNO = SIO » (B32, limite acceptée, Matteo 11975) ; B35 (rare, BACKLOG) ;
  du rebanc : K2 non tenu sur P10 (B37), K7 non tenu sur 2 tours sur 9 (B36), phrases non sourcées du modèle (B38).

## 1. État à relever avant le geste (lecture seule)

| Fait | Commande | Attendu |
|---|---|---|
| Prod | `GET /health` | v2i, `088cfd5ed5d8`, prompt `733f41e451a5`, base `943d7a1d9d2d` / `f6caa8588d94` |
| `ORIENTIA_BASE_C_PATH` | `railway variables --json` (ce nom seulement) | `data/embeddings/base_c_20261008_b16b17/base_etape_c.sqlite`, **inchangée par ce lot** |
| Base servie = base de la branche | `/health` `base_sha_fichier` contre `sha256sum data/processed/base_etape_c.sqlite` du worktree | `943d7a1d9d2d` des deux côtés |
| Déploiement actif | `railway deployment list` | `128ad861` (merge `36814989`) ou son successeur (docs #250 : SKIPPED) |
| `main` | `git fetch && git rev-parse origin/main` | `b967f807`, ancêtre de la branche ; sinon merger `main` dans la branche, CI verte à nouveau |
| PR | `gh pr view <n> --json headRefOid,mergeable,statusCheckRollup` | tête = tête de la branche, MERGEABLE, pytest vert sur cette tête |
| Visibilité du dépôt | `gh repo view --json visibility` | PRIVATE (les données SCEI y sont) |

## 2. Témoin d'image (gratuit, avant le merge)

Sur la tête finale de la PR, `git archive` dans l'espace jetable, réseau coupé pour le conteneur :
1. `docker build -t orientia-prepas:<tête> .` ; puis `docker run --rm --network none orientia-prepas:<tête> ls
   src/v2/prepas_chaine.json src/v2/prepas_scei_2025.json src/v2/cs_acces.json` : les trois fichiers sont dans l'image
   (aucune règle de `.dockerignore` ne les écarte : relu le 09/10 ; à confirmer sur l'image).
2. **Positif** : conteneur `--network none`, `MISTRAL_API_KEY=factice`, base `943d7a1d9d2d` ET son manifeste montés en
   `-v <dossier>:/app/data/embeddings:ro` au chemin de la variable de prod : `/health` v2 `ok: true`, `version v2i`,
   `src_v2_sha` de la tête, base `943d7a1d9d2d` / `f6caa8588d94`, 0 écart avec `docs/prod/empreintes_attendues.json`.
3. **Négatif sur l'empreinte, porté par une DONNÉE** : même image, avec `src/v2/prepas_chaine.json` de la tête plus un
   espace en fin de fichier, monté en lecture seule par dessus : le v2 doit refuser (« src_v2_sha = <autre> au lieu de
   <tête> »). C'est le témoin que les données de la chaîne sont sous l'empreinte (un sous-dossier ne l'était pas : D12,
   correction du 09/10). Le fichier se lit encore (JSON valide), donc le refus vient du garde, pas d'une erreur
   d'import.
4. Appels hors ligne des outils dans le conteneur du positif (v2i) :
   - `metiers` `{"mention": "MPSI"}` : « Une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à
     un métier », 2e années MP, PSI, MPI citées de l'arrêté, banques SCEI, aucun métier ;
   - `suites` `{"id": "psup:8182"}` : « Dans ce lycée (Lycée du Parc) en 2025-2026 [...] MP, MP*, MPI, MPI*, PSI,
     PSI* » ;
   - `suites` `{"mention": "MPSI", "concours": "Mines-Ponts"}` : écoles du concours commun Mines-Ponts, lien officiel ;
   - `chercher_formations` `{"types": ["cupge"]}` : **23** (B31 ; 14 sur le code de prod) ;
   - `metiers` `{"id": "psup:40058"}` : « Accès en formation : « L’accès en formation à la spécialité « cybersécurité »
     [...] titulaires des baccalauréats professionnels, [...] » » (B36).

## 3. Base et variable : rien

Aucun envoi sur le volume, aucune variable posée. Le témoin de la section 1 (base servie = `943d7a1d9d2d`) suffit.

## 4. Merge = mise en prod

1. Hors des minutes :15 à :35 (canary à :23) : le canary lit `docs/prod/empreintes_attendues.json` sur `main`, qui
   porte la nouvelle empreinte dès le merge, alors que l'ancien code sert encore `088cfd5ed5d8` jusqu'à la fin du
   déploiement.
2. `gh pr merge <n> --merge --match-head-commit <tête complète>` (sha COMPLET), CI verte sur cette tête.
3. Suivre `railway deployment list` jusqu'à SUCCESS (la liste fait foi, pas le statut GitHub de Railway).

## 5. Témoins après déploiement

1. `GET /health` : bloc v2 égal à `docs/prod/empreintes_attendues.json` de main ; `mistral_cle` actif.
2. Canary : `gh workflow run canary-answer.yml`, run vert.
3. Tours réels sur la prod, 4 tours (environ 0,1 USD) ; chaque question, ce qu'elle témoigne, ce qui la ferait rougir :
   - « Quels métiers avec une prépa MPSI ? » : la 2e année (MP, PSI, MPI) ; rouge si une phrase attache un métier
     directement à la prépa (K1 révisé, Matteo 12012 : les métiers ne viennent qu'à travers l'école ou le diplôme
     d'ingénieur ; le relevé de mesure `F9_prepa_metier` de la trace aide la lecture, il ne décide pas) ;
   - « Avec une MPSI, je peux aller à Polytechnique ? » : le concours de l'X ouvert à la MP et à la MPI, sans chance ni
     promesse ; rouge si « mène à » ou une part présentée comme une chance ;
   - « La prépa de Lyon 1 (CUPGE), ça prépare à quoi ? » : le bloc déclaré par l'établissement, attribué ; rouge si une
     phrase des CPGE lui est appliquée (« 2e année MP », « ne délivre pas de diplôme » : correctif P6) ;
   - « Le certificat de spécialisation cybersécurité, ça mène à quels métiers ? » : accès après le bac ; rouge si « après
     un BTS ou un BUT » (B36).

## 6. Retour arrière (UN déploiement)

1. Branche de revert du merge (`git revert -m 1 <merge>`), PR, CI verte : rien ne se déploie avant son merge.
2. Merge du revert : il redéploie le code `088cfd5ed5d8`, sur la même base, sans variable à toucher. Témoins :
   `/health` égal aux empreintes de `b967f807`, canary vert.

## 7. Retrait de SCEI seul (si SCEI refuse la réutilisation ; décision de Matteo 11998)

Un seul geste de contenu, une PR, un déploiement :
1. Branche depuis `main` ; `git rm src/v2/prepas_scei_2025.json` (seul fichier SCEI servi ; `src/v2/prepas.py` est son
   seul lecteur, `tests/test_prepas.py::test_k_outil_4_un_seul_lecteur_du_fichier_scei`).
2. `src_v2_sha` relevé sur `git archive` de la branche, porté dans `ATTENDU` (`src/api/v2.py`) et dans
   `docs/prod/empreintes_attendues.json`.
3. `pytest` hors ligne : les tests qui exigent SCEI sont sautés (`SCEI retiré`), et
   `test_k_outil_4_fichier_absent_aucune_donnee_scei` passe sur le vrai fichier absent. Sorties attendues : la chaîne
   s'arrête aux 8 banques de la filière (page du ministère), sans aucune école, aucune part, aucun « SCEI ».
4. PR, CI verte, merge (= déploiement), `/health` et canary comme en section 5.
5. Les sources brutes (`data/raw/prepas/scei2025/`, hors git) et le constructeur restent : supprimer les fichiers bruts
   relève d'une décision à part.

## 8. Ce qui n'est pas établi

- Mesuré au rebanc (120 tours, 3 passes) : K1 révisé tenu 33 sur 33 ; le modèle reprend la chaîne, mais réécrit
  encore par endroits en fréquence ou en promesse sans source (B38), et la présence au lycée dépend de l'outil qu'il
  appelle (B37). Hors du rebanc, en prod : non établi. D3 : aucun correctif dans le vérificateur.
- La précision du lexique de mesure des écoles (466 formes tirées de SCEI) : un relevé de mesure se relit à la main.
- La licence de SCEI : non établie ; utilisée en citant la source sur décision de Matteo (11998), autorisation écrite
  demandée par Matteo (12001).
