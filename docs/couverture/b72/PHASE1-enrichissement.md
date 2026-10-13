# B72, phase 1 : enrichir les fiches par nos données, A ou B (13/10/2026)

Ordre 2026-10-13-0836 (Jarvis), préférence de Matteo 12222 à 12224 pour un mécanisme alimenté par nos données. Lecture
seule, 0 USD : base 9b47dad5f5e5, `src/v2` de main 8341aa4e, sources brutes déjà collectées. Scripts dans ce dossier,
sorties dans `out/`. Aucune ligne de code du dépôt.

## 1. Inventaire des champs : qui porte la discipline ?

Le problème (MESURE-B72.md) : l'élève dit la discipline (« orthophonie »), l'intitulé dit le métier (« orthophoniste »).
Un champ n'aide que s'il porte le mot de la discipline.

| Champ | Source, licence | Ce qu'il porte pour le CCO (témoin) | Couverture des 9 disciplines santé | Maths / info |
|---|---|---|---|---|
| intitulé, filière, `type_libelle` de la fiche | Parcoursup (Licence Ouverte) | « Certificat de capacité d'Orthophoniste » : le métier | métier seulement ; `type_libelle` des IFSI dit « soins infirmiers », mais il est écrit dans notre code (`src/collect/types_formation.py:76`), pas lu d'une source | intitulé de la mention |
| diplôme national (lien `releve_de`) | Parcoursup 2025, règle `correspondance_for_sante_2026` | « certificat de capacité d'orthophoniste » : le métier | 640 fiches santé sur 1 512 ont un diplôme national | 1 451 info, 259 sciences |
| métier Onisep du diplôme (`metier_lu`, `accessible_avec`) | Idéo-Fiches métiers (ODbL) | « orthophoniste » : le métier | 56 diplômes, 112 métiers ; mot du métier partout | idem |
| fiche ROME 4.0 du métier (code en base, libellé dans le zip v61) | France Travail (Licence Ouverte) | J1406 « Orthophoniste » ; appellations « Logopède », « Logopédiste » | métier partout (« Infirmier en soins généraux », « Ergothérapeute ») | sans objet |
| domaine NSF (`rangee_dans`) | nomenclature NSF | 331 « Santé » | toutes les fiches paramédicales, sans distinction | « Mathématiques » (114), trop large |
| domaine web Idéo-Actions (« FOR indexation domaine ») | Onisep (ODbL) | « santé, social, sport/paramédical » | même valeur pour tout le paramédical | trop large |
| nom court de la cartographie Parcoursup (`nmc`) | MESR (Licence Ouverte) | « CCO » : un sigle | sigles seulement | sigles |
| nom d'établissement | Parcoursup | « UFR de médecine… » | « soins infirmiers » dans 18 IFSI sur 344 | sans objet |
| **Formacode de la fiche RNCP du diplôme** (fiche -> diplôme national -> FOR Idéo-Actions au même libellé -> « FOR URL référentiel » -> export RNCP) | Idéo-Actions (ODbL) + export RNCP de France compétences du 04/10/2026 (Licence Ouverte) | RNCP38986 : **43480 « Orthophonie »**, et 44074 « Prévention éducation santé », 43435 « Encadrement santé » | **6 sur 8** : orthophonie, ergothérapie, psychomotricité, orthoptie, podologie (« Podologie pédicurie »), audioprothèse ; pas la radiologie (« Manipulation électroradiologique »), pas les soins infirmiers (« Infirmier ») ; 529 fiches santé, chaque fois toutes les fiches du diplôme | **0** : la chaîne ne relie aucune fiche (libellés des diplômes nationaux différents de ceux d'Idéo) ; la fiche RNCP de la licence de maths porte bien « Mathématiques » (RNCP40113) |
| **sigle de filière Parcoursup `fili` = « IFSI »** | Parcoursup (Licence Ouverte) | sans objet | 344 IFSI sur 344 ; le développé « institut de formation en soins infirmiers » est le nom que portent 18 établissements en base et les noms Parcoursup (`g_ea_lib_vx`) ; le texte réglementaire qui le fixe n'est **pas relu ici** | sans objet |

Sorties : `out/table_formacode.json` (chaîne fiche par fiche), `chaine_b72.py` et `formacode_b72.py`.

**Maths et info n'ont pas le problème** : sur les 435 appels archivés, la seule paire de même sens hors santé est
« sciences -> science » (1 appel ; `out/stricte.txt`). Un enrichissement n'y est pas utile aujourd'hui.

## 2. Faux voisins : les Formacodes génériques

Une fiche RNCP porte souvent, à côté de la discipline, des Formacodes génériques. La fréquence ne les sépare pas
(`chaine_b72.py`, fiches RNCP actives) : « Prévention éducation santé » 17, « Encadrement santé » 15, « Infirmier » 9,
« Analyse médicale » 5, « Imagerie médicale » 4, **« Psychologie cognitive » 3** (sur l'audioprothésiste), « Psychomotricité »
2, « Orthophonie » 1. Aucun seuil ne garde « Infirmier » sans garder « Psychologie cognitive ».

## 3. Effet simulé en mémoire

`enrichi_simule_b72.py` (`out/enrichi_simule.txt`, `out/enrichi_bilan.json`) : l'enrichissement est ajouté en mémoire au
pré-filtre de la base, à la garde d'intitulé et aux mots de `trouver_formation`. Aucun fichier du dépôt n'est modifié.
- **A** = tous les Formacodes du diplôme + développé IFSI (529 fiches enrichies).
- **B** = les 6 Formacodes de discipline seulement (liste blanche, chacun sourcé par la fiche RNCP de son diplôme) +
  développé IFSI (462 fiches).

| Mesure | main | A | B |
|---|---|---|---|
| fiches du diplôme rendues par `chercher_formations` (orthophonie, ergothérapie, psychomotricité, orthoptie, podologie, audioprothèse) | 0, 0, 0, 0, 0, 0 | 20, 20, 20, 16, 14, 11 | identique à A |
| « soins infirmiers » / « infirmiers » | 0 / 0 trouvées | **344 / 344** | **344 / 344** |
| « radiologie » | 0 D.E sur 28 (36 DTS) | inchangé | inchangé |
| V-SAN-06.0, rejeu exact | psup:4591 | 4591, **28053**, 28054 | identique à A |
| sonde « psychologie » | 23 | **34** (+11 audioprothésistes) | 23 |
| sondes « prévention », « encadrement » | 0, 0 | **54, 54** | 0, 0 |
| sonde « santé » | 373 | **427** | 373 |
| sondes « psychologie cognitive », « analyse médicale » | 0, 0 | 11, 3 | 0, 0 |
| sondes « mathématiques », « informatique », « imagerie médicale », « licence santé » | 250, 1134, 36, 369 | inchangées | inchangées |
| 435 appels archivés : appels qui changent, fiches gagnées, appels qui perdent (fiches) | | 28, 188, 6 (8) | 28, 188, 6 (8) |

Les archives ne départagent pas A et B (mêmes 28 appels) : leurs recherches ne portaient pas sur les mots génériques.
Ce sont les sondes qui le font, et elles sont du côté de B.

## 4. Les 6 appels qui perdent des fiches

Une seule cause : la limite de résultats (20 pour `chercher_formations`, 10 pour `trouver_formation`) avec l'ordre actuel.
- « orthophonie » et « Orthophonie », sans lieu : 23 trouvées pour 20 rendues, et l'ordre par identifiant texte place
  psup:4591 (la licence de préparation, seule correspondance **littérale**) après les psup:28xxx. Elle sort.
- « Sorbonne psychomotricité » et ses variantes (3 appels) : un master d'informatique de Sorbonne, qui ne correspondait
  qu'à « Sorbonne », cède sa place à un D.E Psychomotricien. Perte saine.
- « ISRP psychomotricité » : trois D.E Psychomotricien (Les Mureaux, Mulhouse, Nevers) cèdent leur place à d'autres D.E
  Psychomotricien à score égal, dont l'ISRP. Permutation neutre.

**Traitement proposé** : à score égal, une correspondance littérale passe avant une correspondance par enrichissement
(dans `chercher_formations` hors tri par distance, et dans `trouver_formation`). Il garde psup:4591 visible et les
instituts nommés « psychomotricité » ; il ne change rien quand il n'y a pas d'enrichissement.

## 5. Recommandation : B, sous la forme d'un mécanisme

B est le mécanisme que Matteo demande, avec un garde-fou mesuré. L'enrichissement est calculé par un script depuis nos
sources (chaîne Idéo-Actions -> RNCP -> Formacode, et sigle de filière Parcoursup) ; seule la liste des codes Formacode
retenus est choisie à la main, parce que A produit des faux voisins mesurés (section 3) qu'aucune règle de fréquence
n'écarte (section 2). Chaque mot ajouté garde sa source : code Formacode et numéro RNCP, ou filière Parcoursup.

- **Forme proposée** (sur go) : un fichier dérivé à plat dans `src/v2` (fiche ou diplôme -> mots ajoutés, avec la
  source de chaque mot), écrit par un script de `src/collect` depuis les fichiers bruts et relu par l'index des outils,
  comme `prepas_scei_2025.json`. La base ne change pas ; `src_v2_sha` change : déploiement de code seul.
- **Couverture** : les 6 disciplines Formacode et « soins infirmiers » (344 sur 344). Restent hors champ : « radiologie »
  (aucune de nos sources ne porte ce mot pour le D.E de manipulateur ; les 36 DTS « imagerie médicale et radiologie »
  sortent déjà) et les maths et l'info (pas de cas mesuré).
- **Licences, à vérifier avant le code** : Idéo-Actions est sous ODbL (attribution, déjà faite pour nos autres usages
  d'Idéo) ; l'export RNCP est publié sous Licence Ouverte par France compétences, mais le référentiel Formacode
  appartient au Centre Inffo, et le droit de réutiliser ses libellés n'est **pas établi** par ce que j'ai lu.
- **Tests** : témoin qui rougit sans le correctif (tableau d'accès des 7 disciplines sur la base ; rejeu de V-SAN-06.0) ;
  test sans base sur le fichier dérivé (chaque mot porte une source, aucun code hors de la liste blanche) ; sonde de
  faux voisins (« psychologie », « prévention », « santé ») qui doit rester égale à main ; rejeu des 435 appels, à
  l'octet hors des 28 attendus.
