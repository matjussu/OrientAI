# B72 : formation présente en base, non trouvée par la recherche (13/10/2026)

Ordre 2026-10-13-0806 (Jarvis), go de Matteo 12218 : mesurer gratuitement, proposer un correctif sans coder. Lecture
seule : base `data/processed/base_etape_c.sqlite` sha256 9b47dad5f5e5 (la base servie), code `src/v2` de main 8341aa4e
(diff nul, `out/contexte.txt`). Aucun modèle, aucun réseau, 0 USD. Scripts dans ce dossier, sorties dans `out/`.

## 1. Cause de V-SAN-06.0 : lexicale

Banc de recette v2i (`results/multiversion/2026-10-12_recette_v2i/`, P2) : « Je n'ai pas trouvé d'école d'orthophonie
dans ma base à moins de 150 km de Montpellier », alors que psup:28053 (certificat de capacité d'orthophoniste, UFR de
médecine de Montpellier) est en base.

Rejeu exact des appels du tour (`sonde_b72.py`, `out/sonde.txt`) :

| Appel | Fiches rendues |
|---|---|
| `chercher_formations` intitule_contient « orthophonie », pres_de Montpellier 150 km (celui du tour) | psup:4591 seule (licence de préparation, son intitulé contient « orthophonie ») |
| `trouver_formation` « orthophonie », Montpellier (celui du tour) | psup:4591 seule |
| **témoin** : `chercher_formations` « orthophoniste », même rayon | **psup:28053**, psup:28054 |
| **témoin** : `trouver_formation` « orthophoniste », Montpellier | **psup:28053** |

L'intitulé normalisé de la fiche est « certificat de capacite d orthophoniste ». La règle de `chercher_formations`
(« chaque mot du motif commence un mot de l'intitulé », `_contient`) ne relie pas « orthophonie » à « orthophoniste » ;
`trouver_formation` compare des mots entiers. Le même rayon rend la fiche dès que le mot est le bon : ce n'est ni le
rayon, ni le géocodage de Montpellier, ni un filtre de type, ni le pré-filtre plafonné de B24.

Part du modèle : l'outil `metiers`, appelé avant dans le même tour, lui avait donné le nom exact du diplôme
(« certificat de capacité d'orthophoniste », 22 formations dans la base) ; il a cherché la discipline.

## 2. Portée

**Classe en cause : diplômes de santé intitulés par le métier, cherchés par la discipline** (`acces_b72.py`,
`out/acces.txt`). Avec `chercher_formations`, le mot de la discipline rend 0 fiche du diplôme dans 8 cas sur 9 :

| Diplôme (fiches en base) | Discipline : fiches du diplôme rendues | Métier : fiches rendues |
|---|---|---|
| Certificat de capacité d'orthophoniste (22) | orthophonie : 0 | orthophoniste : 20 (22 trouvées) |
| D.E ergothérapeute (29) | ergothérapie : 0 | 20 (29) |
| D.E psychomotricien (21) | psychomotricité : 0 | 20 (21) |
| Certificat de capacité d'orthoptiste (21) | orthoptie : 0 | 20 (21) |
| D.E pédicure-podologue (14) | podologie : 0 | 14 |
| D.E audioprothésiste (11) | audioprothèse : 0 | 11 |
| D.E manipulateur en électroradiologie (28) | radiologie : 0 (36 DTS trouvés) | électroradiologie : 20 (28) |
| D.E infirmier (344) | soins infirmiers : 0 | infirmier : 20 (344) |
| Masseur-kinésithérapeute (0) | aucune fiche de ce diplôme en base ; « kinésithérapie » trouve 15 licences d'accès (STAPS, portail santé), dont l'intitulé porte la discipline | |

`trouver_formation` en rattrape une partie par l'établissement (ergothérapie 15/29, podologie 8/14, psychomotricité
3/21), aucune pour l'orthophonie, l'orthoptie, l'audioprothèse ni la radiologie.

**Sur les archives** (`inventaire_b72.py`, `portee_b72.py`, `stricte_b72.py`) : 435 appels de recherche uniques
(`chercher_formations` avec intitulé 257, `trouver_formation` 178) relevés dans 1 575 tours des `results/**/*.jsonl` ;
428 rejoués (5 en erreur au rejeu). Chacun est rejoué en remplaçant un mot du motif par une variante de même racine
présente dans les intitulés (préfixe commun d'au moins 6 lettres et d'au moins la longueur du mot moins 3). Une fiche ne
compte que si son intitulé contient la variante, pas le mot d'origine, et tous les autres mots du motif (sans ce filtre,
88 appels « gagnent » des fiches, surtout par des effets de classement de `trouver_formation` : `out/portee.txt`).
Contrôle positif : V-SAN-06.0 est retrouvé (orthophonie -> orthophoniste, psup:28053 et 28054).

| Classe (relue à la main) | Appels avec un lieu (« près de X ») | Sans lieu |
|---|---|---|
| même sens : discipline et métier | **15 appels uniques, 32 occurrences, 24 fiches ratées** | 9 appels, 18 occurrences, 56 fiches |
| intitulés anglais | 0 | 0 |
| autre sens (à ne pas relier) | 6 (informatique -> information 5, electric -> electronique 1) | 3 |

Paires du « même sens » (`out/stricte.txt`) : ergothérapie -> ergothérapeute 11 appels, orthophonie -> orthophoniste 7,
orthophoniste -> orthophonie 2, psychomotricité -> psychomotricien 1, architecture -> architecte 1, comptable ->
comptabilité 1, sciences -> science 1. Le singulier ou pluriel (mathématiques) et l'anglais disparaissent au filtre :
c'étaient des effets de classement.

## 3. Correctif proposé (non codé, sur go)

Une **table fermée discipline -> métier**, ajoutée comme lecture de plus dans `termes()` (le mot d'origine reste une
lecture), donc vue par `chercher_formations` et `trouver_formation` :

orthophonie -> orthophoniste, ergothérapie -> ergothérapeute, psychomotricité -> psychomotricien, orthoptie ->
orthoptiste, podologie -> podologue, audioprothèse -> audioprothésiste, radiologie -> électroradiologie, infirmiers ->
infirmier.

- **Pas de racinisation générique** : elle relierait « informatique » à « information » (5 appels avec lieu dans les
  archives) et « électrique » à « électronique ».
- **Pas dans `sigles.json`** : ce ne sont pas des sigles, et `SIGLES` sert aussi aux filières (`outils.py`, ligne 648).
  Un fichier à part, dont chaque lecture est vérifiée contre la base comme les sigles (`tests/test_v2_outils.py`).
- **Effet simulé en mémoire** (`alias_simule_b72.py`, `out/alias_simule.txt`, aucun fichier du dépôt modifié) : par la
  discipline, `chercher_formations` rend 20 sur 22 orthophonistes (limite de 20), 20 sur 29 ergothérapeutes, 20 sur 21
  psychomotriciens, 16 sur 21 orthoptistes, 14 sur 14 podologues, 11 sur 11 audioprothésistes, 13 sur 28 manipulateurs,
  20 sur 344 infirmiers. Le rejeu exact de V-SAN-06.0 rend psup:28053. Sur les 435 appels archivés, 28 changent ; 6
  perdent une à trois fiches, poussées hors de la limite de résultats (20 ou 10) par les nouvelles.
- **Limite** : « soins infirmiers » reste à 0 dans `chercher_formations` (« soins » n'est pas dans l'intitulé) ; le
  corriger demanderait une lecture par expression, hors de cette table.
- **Tests** : (a) hors base, `termes("orthophonie")` porte les deux lectures et `termes("informatique")` n'en gagne
  aucune ; (b) sur la base, le tableau d'accès ci-dessus en test, rouge sur le code de main (rejoué sur le commit
  fautif), vert avec la table ; (c) le rejeu exact de V-SAN-06.0 rend psup:28053. (b) et (c) ont besoin de la base,
  hors git, et seront ignorés par la CI : seul (a) y tourne. La garantie sur la base se prouve donc en local et au
  rejeu, et le compte rendu doit le dire.
- **Prod** : la table vit dans `src/v2`, donc `src_v2_sha` change : nouvelle empreinte dans `ATTENDU` et
  `docs/prod/empreintes_attendues.json`, déploiement sur go de Matteo, comme les lots précédents.
