# Correctif : un bachelor d'école d'ingénieurs ne reçoit plus le taux du diplôme d'ingénieur

Ordre 2026-10-02-1910 (Jarvis), option a choisie par Matteo (11253) : correctif immédiat, hors chantier débouchés.
**Rien n'est en prod tant que Matteo n'a pas donné un go séparé.** PR distincte du contrat débouchés (#225).

## 1. L'erreur

Les 19 fiches d'écoles d'ingénieurs de la base C qui affichaient une insertion étaient toutes des bachelors (bac + 3)
portant le taux du **diplôme d'ingénieur** de leur école (`docs/debouches/mesures/contrat.json`, C13 ; recompté par
Jarvis). Le cerveau la lisait dans l'essentiel de `lire_fiche` ; le panneau ne l'affichait pas (garantie G-P5).

Cause : `src/collect/insertion.py`, branche « Ecole d'Ingénieur » de B-1 : quand l'école n'a qu'un diplôme dans
InserSup, il est attaché à la fiche sans regarder si elle est un cycle d'ingénieur ou un bachelor.

## 2. Le correctif

Contrôle de niveau par **liste blanche**, avant la recherche de l'établissement : seule une fiche de filière détaillée
« Formation d'ingénieur Bac + 5 » peut recevoir une ligne InserSup « Formation ingénieur ». Toute autre fiche de la
filière est `non_disponible`, rattachement `niveau_ingenieur`, raison : « le taux publié par InserSup est celui du
diplôme d'ingénieur de l'école, pas d'un bachelor (bac + 3) » (ou « pas d'une formation en bac + 4 »). Mesure qui fonde
la liste (corpus B-2, 585 fiches de la filière) : 508 « Formation d'ingénieur Bac + 5 », 76 « Formation Bac + 3 », 1
« Formation Bac + 4 ». La règle « diplôme unique » reste pour les cycles.

Périmètre de la règle (mesuré, pas d'enquête au-delà) : les autres branches InserSup sont concordantes en niveau par
construction (`TYPES_INSERSUP`) ; sur le corpus B-2, 343 BUT disponibles portent 343 lignes de type BUT, 1 580 licences
1 580 lignes « Licence générale ». Hors base, le corpus B-2 portait 15 autres bachelors à tort (34 en tout), non servis ;
le même correctif les corrige à la reconstruction.

## 3. Ce qui change dans la base : 31 fiches, rien d'autre

Diff table par table sur les clés primaires de `src.base_c.CLES` (`diff_bases.py`, sortie `diff.json`), entre la base
servie (`2472b5f03105`) et la base reconstruite (`338a2e7c6482`) :

| Table | Ajoutées | Retirées | Modifiées |
|---|---:|---:|---:|
| valeur | 0 | 0 | **31** (champ `insertion` seulement) |
| insertion_ligne | 0 | **19** | 0 |
| meta | 0 | 0 | 1 (`entrees` : sha du corpus B-2 seulement, le chemin est le même) |
| source, champ, formation, lieu, alternance_lien, concept, commune | 0 | 0 | 0 |

**19 fiches changent de statut** (disponible vers non disponible ; taux d'emploi salarié à 12 mois qui était servi) :

| Fiche | École | Taux servi à tort |
|---|---|---:|
| psup:26467, psup:47595 | ESILV, Paris la Défense | 70,86 % |
| psup:30818 | ESIEA Paris | 68,38 % |
| psup:30824, psup:36037, psup:36040 | EFREI Paris | 66,55 % |
| psup:36038, psup:36041 | EFREI Bordeaux | 66,55 % |
| psup:30827, psup:47189, psup:47190, psup:47191 | ESEO Angers | 79,27 % |
| psup:35156, psup:42823 | ISEP Paris | 56,88 % |
| psup:39030 | 3iL | 66,67 % |
| psup:44399, psup:48340, psup:48341 | EPITA Paris | 69,69 % |
| psup:48277 | ESME Sudria | 70,52 % |

**12 fiches changent de raison seulement** (elles restaient non disponibles, avec une raison fausse) :
- 9 bachelors dont la raison laissait croire qu'un des diplômes d'ingénieur de l'école pouvait les décrire
  (« N diplômes d'ingénieur de cette école dans InserSup : impossible de dire lequel ») : psup:33152 ESIEE Paris,
  psup:35153 et psup:35154 ESAIP Angers, psup:47188 ESAIP Aix-en-Provence, psup:39031 ISEN Méditerranée, psup:39319
  ECAM LaSalle, psup:44425, psup:44427 et psup:44428 CESI (Toulouse, Rouen, Dijon) ;
- 2 bachelors à l'établissement non identifié : psup:39320 Lycée Emmanuel d'Alzon, psup:47193 Lycée St Joseph de Tivoli ;
- 1 « Formation Bac + 4 » à l'établissement non identifié : psup:45550 École Centrale Lyon.

Les 10 cycles d'ingénieur de la base ne changent pas (aucun n'avait d'insertion : écoles à plusieurs diplômes ou non
identifiées).

## 4. Preuves

| Preuve | Résultat |
|---|---|
| Reproductibilité (copie jetable : `git archive` de main + bruts en lien dur, hors arbre de travail) | le pipeline rejoué **sans** correctif redonne l'empreinte canonique `54f8aab3110f`, celle de la prod. Le sha du fichier diffère (`574a4c4fe0a6`) : mise en page SQLite, pas contenu ; c'est l'empreinte canonique qui fait foi. B-1 seule ne redonne pas son fichier du 23/09 (`087d4799` contre `9863d2b4` ; deux commits de B-1 sont postérieurs à sa construction, 23/09 12:05) mais l'écart ne se propage pas à la base |
| Avec correctif, copie jetable puis arbre de travail | même empreinte canonique `6e6200d75985` aux deux endroits (construction déterministe) ; fichier livré `338a2e7c6482` |
| Diff | 31 + 19 + 1 ligne de meta, comme annoncé au plan court (section 3) |
| Tests (fixture de lignes RÉELLES, `tests/fixtures/etape_b/`, régénérée par `extraire.py` : ajout pur, 0 ancienne entrée changée) | bachelor à école à diplôme unique (39030) : non disponible ; bachelor 47188 : non disponible ; cycle à diplôme unique (38, ENIB Brest) : **garde son lien** ; cycle à 8 diplômes (29189, INSA Rennes) : ambigu |
| Falsification | `ORIENTIA_SABOTAGE_INSERTION=niveau_ignore` : les 3 tests de garde des bachelors **rougissent**, les 2 tests de cycles restent verts ; un levier inconnu est refusé |
| Suite complète, réseau extérieur coupé (`unshare -rn`, `lo` levée, témoin « Network is unreachable ») | 3 929 réussis, 44 ignorés, 0 échec |
| Image (`docker build` depuis un clone propre, `orientia-fix-bachelors:274f07e6`, 1,2 Go), conteneur `--network none`, clé factice, base montée à `data/embeddings/base_c_20261002/` | `/health` v2 : `ok: true`, `base_sha_fichier 338a2e7c6482`, `base_empreinte 6e6200d75985`, `src_v2_sha 54c2ee199c5c` (inchangé), prompt `380505e5c9ff` |
| Témoin négatif, même image, ANCIENNE base montée | `/health` v2 : `ok: false`, « ce n'est pas le cerveau mesuré : base_sha256 = 2472b5f03105 au lieu de 338a2e7c6482 » |
| Sans modèle, `lire_fiche(psup:26467)` dans chaque conteneur | nouvelle base : « Insertion professionnelle : non disponible (le taux publié par InserSup est celui du diplôme d'ingénieur de l'école, pas d'un bachelor (bac + 3)) », pas de 70,86 ; ancienne : « Insertion (InserSup, promotion 2024, INGENIEUR DIPLOME DE L'ECOLE SUPERIEURE D'INGENIEURS LEONARD DE VINCI...) » |

`src/v2/` n'est pas touché : `src_v2_sha` reste `54c2ee199c5c`, pas de re-banc. Fichiers changés : `src/collect/insertion.py`,
`src/api/v2.py` (`ATTENDU["base_sha256"]`), `docs/prod/empreintes_attendues.json`, `CLAUDE.md`, les tests et leur
fixture, `results/donnee_etape_c/manifest_base.json`. Le front n'est pas touché (G-P5).

## 5. Mise en prod (sur go de Matteo), un seul déploiement

Mesures de référence :
- changer une variable Railway lance un déploiement du dernier main ; `--skip-deploys` l'évite (mémoire du 28/09) ;
- si un build échoue, le déploiement actif reste en place **avec ses anciennes variables** (même mesure) ;
- la base est lue par `ORIENTIA_BASE_C_PATH` (`data/embeddings/base_etape_c.sqlite` aujourd'hui), le manifeste cherché
  à côté sous un nom fixe (`src/api/v2.py`, l.197, `base.with_name("base_etape_c.manifest.json")`).

**Les fichiers du merge déclenchent un déploiement** : `railway status --json` (02/10) donne les chemins surveillés du
service, dont `/src/**`. Le merge change `src/collect/insertion.py` et `src/api/v2.py` : il déploie. Témoin positif : le
merge #220 (`d9833182`, qui touchait `src/api/`) a produit le déploiement de production 6806510243, statut GitHub
« Success - orientia-api-production.up.railway.app » ; les 4 merges docs seules qui ont suivi (#221 à #224) ont tous
été « No deployment needed - watched paths not modified ».

| # | Geste | Témoin |
|---|---|---|
| 1 | Envoi sur le volume, dans un dossier NEUF : `railway volume files upload data/processed/base_etape_c.sqlite /base_c_20261002/base_etape_c.sqlite` et son manifeste à côté ; l'ancienne base n'est ni écrasée ni supprimée | `railway volume files list /base_c_20261002` : 2 fichiers, tailles exactes ; `/health` inchangé |
| 2 | `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261002/base_etape_c.sqlite --skip-deploys` | `railway status --json` : actif toujours `eb65483e`, aucun nouveau déploiement |
| 3 | **Aussitôt après 2** : `gh pr merge <n> --merge --match-head-commit <tête>` ; un seul déploiement porte le nouveau code et la nouvelle variable | build vert, déploiement actif nouveau |
| 4 | Témoins | `/health` : v2 ok, `base_sha_fichier 338a2e7c6482`, `base_empreinte 6e6200d75985`, `src_v2_sha 54c2ee199c5c` ; canary vert (il lit `empreintes_attendues.json` sur main) ; un tour réel sur psup:26467 (ESILV, bachelor) qui ne cite plus 70,86 %, plafond 0,10 USD |

**La fenêtre entre 2 et 3** se tient à quelques minutes : la PR est déjà approuvée et sa tête vérifiée avant le geste
2. Si le conteneur actif redémarre dans cette fenêtre, reprend-il les variables de son déploiement ou la nouvelle ?
**Non mesuré (SUPPOSÉ : celles de son déploiement, puisqu'une variable ne s'applique que par un nouveau déploiement).**
Geste prévu : s'il y a le moindre redémarrage ou nouveau déploiement non voulu dans la fenêtre, remettre aussitôt
l'ancienne valeur (`--skip-deploys`), puis reprendre la séquence.

## 6. Retour arrière (écrit avant le merge)

Dans cet ordre :
1. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_etape_c.sqlite --skip-deploys` : l'ancienne base
   est restée intacte sur le volume ;
2. **voie principale, déterministe** : `git revert -m 1 <merge>` sur une branche, PR, merge sur go : main redéploie avec
   l'ancien `ATTENDU` et l'ancien `empreintes_attendues.json`, la variable déjà remise en 1 ;
3. voie rapide, si l'urgence l'exige : `scripts/prod/rollback_railway.py --deploiement eb65483e-0b72-4835-bc0d-6e09f8d54e9a --executer`
   (`canRollback` lu avant). Qu'il reprenne les variables d'`eb65483e` ou les actuelles n'est **pas mesuré** : c'est
   pourquoi le geste 1 vient d'abord, et que le revert reste la voie principale.

Témoin du retour : `/health` retrouve `2472b5f03105` et `54f8aab3110f` ; canary vert après le revert.

Copies locales de l'état d'avant : `data/processed/*.avant-fix-bachelors-2026-10-02` (10 fichiers, hors git).

## 7. Mise en prod (02/10/2026, go de Matteo 11261, délégation nommée à Claudette)

| # | Geste | Témoin |
|---|---|---|
| 1 | Envoi sur le volume `orientia-api-volume` (production, monté sur `/app/data/embeddings`) : `/base_c_20261002/base_etape_c.sqlite` et son manifeste, sans `--overwrite` | 61 407 232 o et 3 009 o, égaux aux fichiers locaux ; l'ancienne base `/base_etape_c.sqlite` intacte (61 415 424 o) ; `/health` inchangé |
| 2 | `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261002/base_etape_c.sqlite --skip-deploys` | variable lue à la nouvelle valeur ; production toujours sur `eb65483e`, aucun déploiement |
| 3 | `gh pr merge 226 --merge --match-head-commit 2bd58bf3…`, aussitôt après 2 | merge `589ff356` ; statut Railway « Success » à 19:55:12 (pending dès 19:52:49) ; actif `2a2fe9bb-6e30-4e54-b1ae-e9a66e4ef687` |
| 4 | Témoins | `/health` : v2 ok, `base_sha_fichier 338a2e7c6482`, `base_empreinte 6e6200d75985`, `src_v2_sha 54c2ee199c5c`, clé Mistral 200 ; canary (run 37044004654 sur `589ff356`) vert ; un tour réel (`temoin_prod.py`, sortie `temoin_prod.json`) sur psup:26467 : HTTP 200, 5,2 s, garanties vertes, 0,0401 USD, **aucun 70,86 %**, la réponse dit que le taux publié est celui du diplôme d'ingénieur, pas du bachelor |

Observation, pas un écart : la réponse propose ensuite le taux du diplôme d'ingénieur comme « l'indicateur le plus
proche pour se faire une idée de l'école », en le nommant comme tel. Aucun chiffre ne glisse, mais c'est un pont entre
niveaux suggéré par le modèle, à garder en tête pour le lot d'affichage du contrat débouchés (principe P1).

Voie de retour toujours prête : l'ancienne base reste sur le volume ; section 6.
