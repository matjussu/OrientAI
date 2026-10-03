# Domaines, marche M1 : ajout que rien ne lit (ordre 2026-10-03-1255)

Plan validé par Matteo (« ok recos », 11295) : `docs/domaines/PLAN-rangement-par-domaine.md`. Contrat débouchés v1.3,
sections 2.3, 2.5 et 16. Code : `src/collect/graphe_domaines.py`. Mesures : `mesures/preuve.json`, produit par
`resumer.py` depuis les fichiers de comparaison (aucun chiffre de ce rapport n'est tapé hors de ces fichiers).

## 1. Ce que fait M1

- **Nomenclatures officielles dans le graphe**, chargées en entier depuis leur source (noeuds `domaine`) :
  - SISE lue dans InserSup : 4 domaines de licence, 15 disciplines, 52 secteurs. MonMaster est contrôlé sur les mêmes
    codes et libellés (0 écart, sinon la construction s'arrête).
  - NSF extraite du document INSEE archivé (`data/reference/domaines/sources/insee_nsf_fqp03.pdf`, sha `19a35c49`)
    par `docs/domaines/extraire_nsf.py` : 4 domaines, 17 sous-domaines, 93 groupes, comptes du décret vérifiés.
- **Libellés d'élève** (P12) : les 11 de la question Q2 (`affichage.csv`), posés sur les postes officiels
  (`affiche_comme.csv`) et hérités par les postes enfants. Tous `a_valider_par_matteo` (Q7).
- **Rangement de chaque formation** (`rangee_dans`, colonne `role`) : 3 945 formations, 0 sans principal, 50 doubles
  licences à deux principaux d'ordre 1 (marque `double_diplome`). Détail par type dans `mesures/preuve.json`
  (`rangements`). La liste nommée, une ligne par formation, est `rangements.csv`.
- **Raison d'inclusion inchangée** : `formation.domaine` et `domaine_regle` ne bougent pas ; elle devient aussi un
  secondaire quand elle s'affiche autrement que le principal. Exemple de Matteo, psup:35342 (Économie et gestion,
  Lyon 2) : principal secteur SISE 62 « Économie et gestion », secondaire Informatique.

## 2. Preuve

| Mesure | Résultat |
|---|---|
| Sorties des outils, ancien code (main 6af9a47b, base c84404ba22aa) contre nouveau (f4105394, base 76d1a9dd51df) | 27 711 sorties, 27 711 identiques, 0 écart |
| Témoin positif (établissement de psup:35342 modifié dans une copie) | 11 écarts, tous sur psup:35342 ou ses paires : l'instrument voit un changement |
| Image de prod (Dockerfile, SQLite 3.46.1) contre dump local (SQLite 3.45.1) | 27 711 identiques, 0 écart |
| Image, base neuve montée sans réseau | `/health` : v2 ok, `base_sha_fichier` 76d1a9dd51df, `src_v2_sha` 54c2ee199c5c inchangé |
| Image, ancienne base montée (témoin négatif) | v2 refusé : « base_sha256 = c84404ba22aa au lieu de 76d1a9dd51df » |
| T-REJEU (git archive f4105394, bruts en lien dur, pipeline complet) | empreinte canonique 3e14bdda5f3d, égale à la base livrée ; sha du fichier différent (dossier de construction dans `meta`, comme avant) |
| Diff par clé, toutes tables hors `meta` | `noeud` +196 et 50 modifiés (les 50 doubles licences, attribut `double_diplome`) ; `lien` +5 605, colonne `role` nulle sur les anciens ; `regle` +15 ; 0 ligne retirée ; aucune autre table touchée |
| Vues de lecture, test `test_les_vues_ne_lisent_pas_les_domaines` | retirer tous les noeuds et liens de domaine ne change aucune ligne de `valeur_lue`, `insertion_lue`, `fait_expose` (témoin : retirer un lien `releve_de` les change) |
| Contrôles bloquants | T-PRINCIPAL, T-HIERARCHIE, T-AFFICHAGE, T-SECONDAIRE, T-NATURES verts sur la base ; les 7 sabotages `rangement_*` rougissent chacun leur cible (`tests/test_domaines.py`) |
| Garantie structurelle | `role` rempli si et seulement si la nature est `rangee_dans` : CHECK du schéma, 3 insertions refusées en test |
| Audit indépendant (`python -m src.eval.audit_base_c`) | 25 contrôles verts sur 25, déterminisme compris |
| Suite de tests | 3 975 réussis, 44 ignorés, 0 échec (après mise à jour de l'épingle de base) |

## 3. À relire avant M2 (rien de cela n'est lu en M1)

Les liens `propose` (2 026 formations en ont au moins un, colonne `a_relire` de `rangements.csv`) :

- **BTS par le MEFSTAT11** : la position du groupe NSF (caractères 7 à 9) reste SUPPOSÉE (D5 du socle ; la
  documentation BCN lue le 03/10 ne la fixe pas). Conséquence visible : les BTS CIEL (458) tombent en NSF 201
  « commandes des transformations industrielles », donc affichés « Sciences de l'ingénieur », avec Informatique en
  secondaire. C'est le classement officiel InserJeunes, à confirmer par Matteo.
- **Règles par type** (`regles_par_type.csv`) : CPGE (MPSI, MP2I : Maths ; PCSI, TPC : Physique-chimie ; PTSI, TSI :
  Sciences de l'ingénieur ; BCPST, TB : Sciences de la vie), CUPGE, « autres », titres pro, écoles d'ingénieurs, deux
  spécialités de BTS absentes d'InserJeunes (biologie médicale, diététique).
- **Libellés et rattachements à trancher** (notes de `affiche_comme.csv`) : MIASHS (secteur 04) affichée Maths ;
  secteur 42 « Mathématique et informatique » affiché Informatique ; « Sciences pour la santé » et « Sciences
  biomédicales » (discipline SISE 09) affichées Sciences de la vie ; écoles vétérinaires (NSF 212) en Sciences de la
  vie ; secrétariat médical (NSF 324) en Économie et gestion.
- **Doubles licences** (`doubles_licences.csv`) : 45 classées par script, 13 à la lecture (5 doubles licences, dont
  les 4 « Sciences biomédicales / X », et 8 licences avec un autre diplôme), toutes `propose`.
- **Deux mentions publiées par InserSup sous un autre libellé** (`alias_mention.csv`) : STAPS, Information-communication.
- **Secondaires** tirés de l'intitulé et de la raison d'inclusion : `propose`. 170 PASS et LAS n'ont pas de secondaire
  (option ou majeure en texte libre, hors mention de licence).

## 4. Mise en prod (go séparé de Matteo)

Même séquence que l'étape 3 : l'épingle `base_sha256` change même si aucune sortie ne change, donc un merge seul
couperait le v2.

1. Envoi de `base_etape_c.sqlite` et de son manifeste (le manifeste porte `base_empreinte` de `/health`) dans un dossier
   neuf du volume, sans `--overwrite` ; témoin : sha relu après téléchargement.
2. `railway variables --set ORIENTIA_BASE_C_PATH=data/embeddings/<dossier neuf>/base_etape_c.sqlite --skip-deploys` ;
   témoin : aucun déploiement.
3. Merge, aussitôt, tête vérifiée.
4. Témoins : `railway deployment list` ; `/health` (76d1a9dd51df, 3e14bdda5f3d, `src_v2_sha` 54c2ee199c5c) ; canary ;
   `/v2/fiches` sur quelques fiches. Aucun tour réel nécessaire : aucune sortie ne change.

Retour arrière : variable remise sur `data/embeddings/base_c_20261003/base_etape_c.sqlite`, puis revert du merge.
