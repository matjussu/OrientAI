# Lot L2 de la couverture totale : les masters (rapport du 27/10/2026)

Ordre 2026-10-27-1310 (plan de Matteo 13616 : P1 = L0 + L1 + L2). 0 USD, aucun banc. Branche `feat/couverture-l2-masters`,
empilée sur `feat/couverture-l1-bts`. Règle 13 : chaque chiffre cite sa mesure.

## 0. En bref

- **Base P1** (BTS et masters) :
  - 24 975 formations, dont 8 157 masters (6 440 neufs) ;
  - empreinte canonique b820966e8e45, fichier 63eca724a17b, 288 Mo ;
  - tous les contrôles bloquants verts ;
  - construite en 1 min 40, 2,45 Go de pic (`/usr/bin/time -v`, première construction, refusée par T-DOMAINE et T-DERIVE).
- **Règle** : tout parcours MonMaster entre au domaine de la clé d'affichage de son secteur SISE, sinon de sa discipline.
  Les secteurs nommés de la table gardent leur domaine ; l'AEI reste exclue (13369). 6 440 masters neufs : 6 270 par une
  ligne d'affichage validée, 170 par une ligne proposée (section 3).
- **Complétude des 6 440 masters neufs**. La définition du 07/10 exige pour un master un métier et une insertion, pas de
  suite (`docs/couverture/insertion/mesures/mesure.py`, TYPES_SUITE).

| Critère | Construit | Exposé |
|---|---|---|
| Relié à une mention nationale | 6 270 | |
| Métier | 4 067 | 0 |
| Insertion | 4 932 | 93 |
| Métier et insertion | 3 808 | 0 |

- **Relecture groupée** (`RELECTURE-masters.md`), une séance, quatre sections :
  - une décision d'insertion pour tous les domaines neufs ;
  - 18 mentions prises de MonMaster ;
  - 13 frontières ;
  - métiers de 144 mentions.

## 1. Ce que le lot change

| Endroit | Changement | Commit |
|---|---|---|
| `inclusion.csv`, `inclusion.py` | ligne `M10 master secteur_sise * -> sise` ; `cles_fil()` donne toutes les clés SISE au fil licence-master | d44fb41a |
| `base_etape_c.py` | domaine d'un parcours « sise » = clé d'affichage de son secteur, sinon de sa discipline (lignes SISE de `affiche_comme.csv`, quel que soit le statut) ; `domaine_regle` reste « MM:<secteur> » (filtre `secteurs` des outils) | d44fb41a |
| `graphe_fil_maths.py` | une mention absente des cibles de l'annexe 2026 prend son noeud du libellé MonMaster exact (`mention_master_monmaster_2025`, règle exacte, déclarée dans `regles.csv`) ; avant : alarme et aucun lien | d44fb41a |
| `compatibilite_domaine.csv` | 41 lignes `insersup_sectdis` écrites par règle (secteur SISE vers sa clé d'affichage) pour T-DOMAINE | d44fb41a |
| `controles_lots.csv`, `controles_domaine.py` | lot MM contrôlé par fiche (`mm_perimetre.csv`, 8 157 lignes), colonne `selection` et colonne `affichage` des listes | 99a8811b |

## 2. Témoins

| Mesure | Résultat |
|---|---|
| Faits d'avant, passe 1 (attendu commité avant, 344b4cca) | contre L1 : 22 023 faits, 0 absent, 0 changé, 15 105 neufs ; contre la v2p : 9 245, 0 absent, 0 changé |
| Faits d'avant, passe 2, mentions MonMaster (attendu 79f403f3) | contre la passe 1 : 37 128, 0 absent, 0 changé, 32 neufs |
| Référence de dérive | +15 137 lignes, 0 retirée (`git diff --numstat`) |
| T-DOMAINE avant les 41 compatibilités | refus, ex. un master « maths » rattaché à une ligne InserSup « Pluridisciplinaire sciences fondamentales » ; vert après |
| Témoin rouge `ORIENTIA_SABOTAGE_C=mm_mauvais_domaine` | un master de droit rangé en sciences humaines : construction refusée, T-MM-PERIMETRE |
| T-MM-AFFICHAGE avant la colonne `affichage` | refus sur des masters d'informatique (domaine « informatique », clé « info ») ; vert après |
| Tests ciblés | `test_inclusion_l0` 14, `test_controles_domaine` 3, `test_fil_maths` 21 (compte de la relecture 11360 passé de 172 à 265, expliqué), joués un par un, basetemp mesuré |

## 3. Masters neufs, ce qui reste à décider

- **Insertion (B200)** : 4 932 masters neufs ont un rattachement « même établissement, même mention », proposé. Une
  décision de Matteo pour tous les domaines neufs, sur un échantillon de 30 (deux par domaine au moins), le montrerait.
  Les 93 masters neufs rangés « Maths » lisent déjà la validation 11360 du périmètre maths : à confirmer.
- **Mentions hors de l'annexe (B202)** : 18 mentions, MEEF en tête, reliées par le libellé MonMaster exact. Avant cette
  règle, 1 411 masters n'avaient aucune mention nationale (mesure sur la base de la passe 1).
- **Frontières (B203)** : MEEF 1 121 en sciences humaines ; mentions de santé rangées par leur discipline (273 en
  sciences de la vie, 53 en sport, 35 en sciences humaines, 28 en droit, 3 en maths) ; théologie 13 ; AEI 10 exclue.
- **Affichages proposés (B204)** : 170 masters (technologie et sciences industrielles 64, pluridisciplinaire sciences 34,
  génie civil 34, génie des procédés 28, théologie 10) ne sont ni montrés ni dans le fil.
- **Métiers (B201)** :
  - 144 mentions portent 594 métiers proposés, dont 4 sous bac + 2. La règle R1 du 05/10 vise les licences et les
    masters : elle est appliquée telle quelle.
  - 98 mentions n'ont aucune formation Onisep trouvée par libellé exact (2 203 masters, MEEF et LLCER en tête).

## 4. Test d'accès masters

`spec_acces_masters.json` (13 mentions, quatre formulations par `chercher_masters`, 5 filtres par domaine), joué sous
`unshare -rn` sans le périmètre (B180) : `mesures/ACCES-masters.md`.
- 53 verts, dont les filtres par domaine droit, lettres et communication, sciences humaines, vie et sport.
- Rouges :
  - les métiers par mention, « pas encore relié » : levés par la relecture ;
  - « master MEEF 2e degré » inconnu de `metiers` ;
  - quelques recherches par sigle (B194, pour P1).

## 5. Base P1 : taille et latence

`mesures/recherches_base_p1.json`, médiane de 5 :
- licences à Lyon 2,2 ms ;
- « droit » 50,8 ms ;
- masters « droit » 46,2 ms ;
- domaine santé en Bretagne 204,7 ms ;
- domaine éco des licences à Paris 275,3 ms (B205).
Les recherches par domaine montent avec la base ; leur coût est dans `src/v2` (B195), à corriger dans la version de P1.

## 6. Livrables

| Livrable | Où |
|---|---|
| Table SISE des mentions (domaine d'affichage) par la mécanique L0 | ligne M10 de `inclusion.csv`, `mm_perimetre.csv` (domaine et clé par parcours) |
| Insertion InserSup appariée, mesurée | section 0 et `mesures/completude_masters.json` |
| Métiers par mention, R1 du 05/10 | relecture, section 4 |
| Complétude (métier, insertion ; pas de suite exigée) | section 0 |
| Base P1, contrôles verts, dérive par le geste avec attendus avant, faits de la v2p inchangés | sections 0 et 2 |
| Test d'accès, questions de recette | `mesures/ACCES-masters.md`, `QUESTIONS-recette-p1-masters.md` |
| Relecture groupée | `RELECTURE-masters.md`, `relecture/*.csv` |
| BACKLOG | B200 à B206 |

Pour P1 (`src/v2`, version que nommera Jarvis) : B180 (clés d'affichage dans `perimetre.json`, `DomaineCle`), B194
(sigles), B195 (requêtes par fiche, B205).

## 7. Écarts de ma main

- **Affichages proposés dans la relecture** : la première version cherchait la ligne d'affichage sur le poste du
  rangement, et ne voyait pas les 34 masters de la discipline 33, rangés en secteur et affichés par leur discipline.
  Relu depuis `mm_perimetre.csv`.
- **Contrôle d'affichage des masters** : la liste ne portait que le domaine, alors qu'un domaine d'avant n'est pas une
  clé d'affichage (informatique, info). Vu au premier passage du contrôle, corrigé par une colonne `affichage`.
