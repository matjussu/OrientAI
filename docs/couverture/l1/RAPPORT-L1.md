# Lot L1 de la couverture totale : les BTS (rapport du 27/10/2026)

Ordre 2026-10-27-1200 (go de Matteo 13634 ; avenant 13636 : fiches complètes, suite, métier, insertion). 0 USD : aucun
appel de modèle, aucun banc. Branche `feat/couverture-l1-bts` (worktree `OrientIA-wt-couv`, depuis main 8788143e).
Règle 13 : chaque chiffre cite sa mesure.

## 0. En bref

- **Base** :
  - 18 535 formations, dont 12 005 BTS neufs (avant : 6 530) ;
  - empreinte canonique 7acb52731fe3, fichier 01b9d5a55dd2, construite sans erreur, tous les contrôles bloquants verts ;
  - construction mesurée à 1 min 22 et 2,28 Go de pic sans les métiers (`/usr/bin/time -v`) ; avec les métiers, durée non mesurée.
- **Rangement** : tout BTS entre avec pour domaine la clé d'affichage de son groupe NSF. Groupe trouvé pour :
  - 11 261 BTS par InserJeunes ;
  - 744 par la table (RNCP).
  1 908 restent dehors, comptés (1 652 sans groupe, 256 dans un groupe sans domaine d'affichage).
- **Complétude des 12 005 BTS neufs** (construit) :
  - métier : 11 491 ;
  - insertion : 3 865 (scolaire 2 543 sur 3 946, apprentissage 1 322 sur 8 059) ;
  - suite : 0, faute de source (section 5).
  Exposé avant la relecture de Matteo : métier 209.
- **Relecture groupée** (`RELECTURE-bts.md`), une séance, quatre sections :
  - 99 lignes NSF, dont 27 groupes à donner ;
  - 7 affichages proposés, qui gouvernent 3 502 BTS ;
  - 4 spécialités sans domaine d'affichage ;
  - 71 formations Onisep et leurs 339 métiers.
- **B183** : sur la base BTS, les recherches de base sont 3 à 30 fois plus rapides, sorties identiques. Le reste du coût
  des recherches par domaine est dans `src/v2`, pour P1 (B195).
- **Ce que la base BTS attend de P1** (`src/v2`, B180, B194) : les clés d'affichage des domaines NSF dans
  `perimetre.json` (sinon le code servi refuse de l'ouvrir), `DomaineCle`, les sigles.

## 1. B187 : domaine des formations en apprentissage

| Mesure | Résultat | Trace |
|---|---|---|
| Avant : fiches d'apprentissage sans règle de domaine (construction à blanc L0) | 10 823 sur 11 536 | `docs/couverture/l0/RAPPORT-L0.md`, B187 |
| Règle | ligne `fili BTS` de `inclusion.csv` : tout BTS, scolaire et en apprentissage, entre ; domaine = clé d'affichage de son groupe NSF (`src/collect/nsf_bts.py`) | commit 82595092 |
| Fiches d'apprentissage dans le corpus | 9 815 (avant : 701) | étape B rejouée |
| BTS neufs rangés | 12 005 = 11 261 par InserJeunes (lycée, puis CFA) + 744 par la table (RNCP) | `comptes_construction` du manifeste |
| BTS restés dehors | 1 652 sans groupe (spécialités à donner), 256 dans un groupe sans domaine d'affichage (343, 345) | idem |
| Lecture CFA et lecture lycée | même groupe pour 108 des 109 spécialités publiées par les deux jeux (Design de mode : lycée 241 et 242, CFA 242) | sonde du 27/10, reprise dans la docstring de `nsf_bts.py` |
| Échantillon relu | 40 BTS rangés par groupe NSF, tirés au hasard (graine 20261027) : pour 40 sur 40, le groupe lu correspond au contenu de la spécialité selon le libellé NSF (commerce 312, comptabilité 314, électricité 255, transport 311, tourisme 334, génie civil 230, forêt 213, secrétariat 324…) ; jugement manuel. Le domaine affiché dépend ensuite des lignes d'affichage (section 4). | ci-dessus |

Reste hors BTS (lot L4) : environ 1 900 fiches d'apprentissage (CS, titres pro, DEUST, EFTS, BPJEPS) sans règle de domaine.

## 2. B183 : latence des recherches

Correctif dans `src/base_c/outils.py` (hors `src_v2_sha`, aucune intersection avec `feat/vitesse-lot2`, qui ne touche que
`src/v2/pipeline.py`) :
- les filtres par lieu et par domaine passent d'une sous-requête corrélée, rejouée pour chaque formation, à
  `f.id IN (SELECT ...)` ;
- l'intitulé normalisé est gardé par connexion.

| Recherche (médiane de 5) | v2p avant | v2p après | base BTS avant | base BTS après |
|---|---|---|---|---|
| licences à Lyon | 23,2 ms | 1,1 ms | 65,4 ms | 2,1 ms |
| « droit » | 40,6 ms | 15,7 ms | 152,2 ms | 49,6 ms |
| BTS « commerce » | 10,0 ms | 4,5 ms | 122,1 ms | 45,8 ms |
| masters « droit » | 15,3 ms | 6,2 ms | 19,8 ms | 7,9 ms |
| domaine santé en Bretagne | 93,1 ms | 74,7 ms | 166,9 ms | 137,5 ms |
| domaine éco, licences à Paris | 138,8 ms | 108,2 ms | 266,5 ms | 183,7 ms |

- Les sorties sont identiques, 12 sur 12, sur les deux bases (`mesures/b183_*`).
- Test : mêmes fiches dans le même ordre qu'un oracle SQL en forme corrélée (`tests/test_b183_recherche.py`).
- Le reste des recherches par domaine vient de `_las_secondaires` dans `src/v2`, soit 83 ms des 121 ms d'une recherche
  éco à Paris sur la v2p (profil) : B195, pour P1.

## 3. Table NSF des spécialités

- **Table** : `data/reference/domaines/bts_nsf.csv`, écrite par règle (`python -m src.collect.table_bts_nsf`). Elle a
  103 spécialités (options regroupées), soit 14 898 formations de Parcoursup 2025.
- **Sources** :
  - 68 InserJeunes ;
  - 8 RNCP (fichier Nsf de l'export du 04/10/2026, fiche active de même libellé) ;
  - 5 ambiguës ;
  - 22 à donner.
- **Statut** : les 4 lignes déjà validées (11302) sont gardées ; toutes les autres sont `propose`.
- **Normalisation** : deux variantes d'écriture relevées sont retirées, « opt : » et « (1ère année commune) ». En
  revanche, « - Spécialité … » ne l'est PAS : la retirer fusionnait des spécialités de groupes différents (mesuré : les
  ambiguës passaient de 35 à 236 formations).
- **Rangement des BTS** (`graphe_domaines`) : groupe lycée (`domaine_nsf_mefstat11`, inchangé), puis CFA
  (`domaine_nsf_inserjeunes_cfa`), puis table (`domaine_nsf_table`). Un groupe de la table ne passe pas avant une règle
  par type qui s'applique. Cette garde vient d'une régression vue au diff : les BTS Biologie médicale et Diététique,
  rangés en Santé par une règle validée, en sortaient et perdaient 152 liens métiers.
- **Témoin de non-régression du rangement**, à périmètre inchangé : diff contre la v2p limité aux 4 domaines d'affichage
  et aux 2 règles déclarées.

## 4. Base, contrôles, témoins

| Mesure | Résultat |
|---|---|
| Contrôle par fiche du lot BTS (`controles_lots.csv`, ligne BTS, `bts_perimetre.csv` : 12 005 lignes écrites par script) | vert |
| Lot 2 de l'éco (les BTS d'éco-gestion) dans la liste de l'éco | vert |
| Témoin rouge (go de Jarvis) : `ORIENTIA_SABOTAGE_C=bts_mauvais_domaine`, un BTS d'éco-gestion rangé en ingénieur | construction refusée, T-BTS-PERIMETRE |
| Référence de dérive, passe 1 (attendu commité avant, efb23a36) | 9 245 faits de la v2p inchangés, 12 417 neufs, référence +12 417 lignes et 0 retirée |
| Référence de dérive, passe 2, métiers (attendu ba92c382) | contre la v2p : 0 absent, 0 changé ; +361 faits de fiches métiers |
| Vérificateur de l'attendu, témoin rouge | un fait de la v2p modifié dans une copie : code 1 (le premier essai avait modifié un fait neuf, non discriminant, rejoué) |
| Reproductibilité | même empreinte canonique sans le geste (f62473d556c4 avant métiers) |

Limite assumée : `bts_perimetre.csv` utilise le même module NSF que la construction. Le contrôle prouve que chaque fiche
arrive avec son domaine, pas que le groupe est juste. C'est la relecture de Matteo qui le tranche.

`T-BTS-METIER` admet zéro lien métier exposé : colonne `metier_vide = admis` du registre, raison écrite. Les métiers des
BTS neufs restent proposés jusqu'à la relecture ; partout ailleurs, zéro lien exposé reste une faute.

## 5. Fiches complètes (avenant 13636)

| Critère | BTS déjà en base (987) | BTS neufs (12 005), construit | BTS neufs, exposé |
|---|---|---|---|
| Métier | 987 | 11 491 | 209 |
| Insertion | 446 | 3 865 | 3 865 |
| Suite sourcée | 0 | 0 | 0 |

Trace : `docs/couverture/l1/completude_bts.py`, `mesures/completude_bts.json`.

- **Métiers** : la correspondance filière vers formation Onisep du lot 4 couvre tout BTS du périmètre NSF.
  - Mode « diplome » pour les BTS sans option.
  - Une filière qui a déjà sa ligne santé la garde.
  - 5 filières sans formation Onisep unique (438 fiches) sont rendues à la relecture.
  - +75 lignes à la correspondance, 0 retirée.
- **Insertion** : en apprentissage, 5 120 fiches n'ont « aucune ligne InserJeunes sous l'UAI de cet établissement ».
  L'UAI de Parcoursup désigne le lieu de formation, InserJeunes publie le CFA. Repli national proposé (B192).
- **Suites** : aucune source. Sonde Onisep (`mesures/SONDE-ideo-formations.md`) : les poursuites sont dans
  « Idéo-Fiches formations » (ODbL), en libellés sans identifiant.
  - Mesuré sur des copies archivées : 101 BTS sur 110 en citent (fiches 2021).
  - Cibles : 41 % licences pro (33 dans Parcoursup 2025), 33 % cycles ingénieurs, 10 % prépas ATS (0 dans Parcoursup).
  - Onisep répond 403 à cette machine. Sous-lot à décider sur cette mesure (B193).

## 6. Test d'accès BTS

`docs/couverture/l1/spec_acces_bts.json` (17 spécialités, quatre formulations de METHODE.md, 3 cas libres), joué sous
`unshare -rn` sans le périmètre (le code servi refuse d'ouvrir cette base, B180). Résultat : `mesures/ACCES-bts.md`.
- 61 verts.
- 17 rouges « pas encore relié » : métiers proposés, levés par la relecture.
- 27 rouges antérieurs au lot, qui touchent les BTS :
  - sigles inconnus de `trouver_formation` et de `metiers` (B194) ;
  - filtre par un domaine neuf refusé par `DomaineCle` (B180) ;
  - « BTS en économie-gestion » à 0 par domaine tant que le rangement est proposé (B190).
- BTS MCO en apprentissage à Lyon : 20 du type visé sur 20.

## 7. Livrables et décisions

| Livrable | Où |
|---|---|
| Règle de domaine de l'apprentissage, mesurée | sections 1 et 4 |
| Profil et correctif de B183, avant et après | section 2, commit 7196b1a3 |
| Table NSF des spécialités | `data/reference/domaines/bts_nsf.csv` |
| Base BTS, contrôles verts, test d'accès, relecture | sections 4 et 6, `RELECTURE-bts.md` |
| Relecture groupée pour Matteo, une séance | `docs/couverture/l1/RELECTURE-bts.md` et `relecture/*.csv` |
| Questions de recette des domaines touchés | `QUESTIONS-recette-p1-bts.md` (brouillon, à relire par Jarvis puis Matteo) |
| BACKLOG | B190 à B197 |

Décisions demandées à Matteo, toutes dans la relecture groupée :
- groupes NSF (27 à donner) ;
- 7 affichages, dont 2 « à trancher » (travail social 332, communication 32) ;
- domaine des groupes 343 et 345 ;
- R1 pour les BTS ;
- métiers des 71 formations Onisep.

Pour P1 (version que nommera Jarvis) : B180 (perimetre.json, DomaineCle), B194 (sigles), B195 (requêtes par fiche).

## 8. Écarts de ma main

- **Disque** : une série de 289 tests (dont `test_domaines.py` et `test_socle_debouches.py`, qui construisent des bases)
  a écrit environ 11 Go dans son basetemp. C: est tombé à 12 Go et le banc de Claudette 2 s'est arrêté (repris sans
  dépense perdue, relevé de Jarvis). Règle depuis : `df` avant, tests qui construisent des bases un par un, `du -sh` du
  basetemp (B197).
- **Témoin de l'attendu** d'abord non discriminant : un fait neuf modifié. Rejoué sur un fait de la v2p.
- **Section « affichages proposés » de la relecture générique** : elle comptait une ligne même quand une ligne validée
  plus proche gouvernait la fiche (578 BTS SAM faussement listés). Corrigé : seule la ligne la plus proche compte.
- **Étiquette de comptage** : une ligne de table sans groupe était comptée « table ». Corrigé.
