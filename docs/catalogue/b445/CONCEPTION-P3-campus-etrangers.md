# P3 : formations neuves du catalogue 2026 à l'étranger, conception (17/11/2026)

Décision de Jarvis du 16/11 (P3 de B445, par délégation, renversable) : oui, par le mécanisme des campus à l'étranger,
lignes relues une à une. Modèle : B262 (`docs/couverture/p2/b262_table_campus.py`, table
`data/reference/domaines/campus_etranger.csv`, pages archivées). À faire de jour ; rien n'est codé ici.

## 1. Ce qui manque

`session_catalogue` écarte une neuve dont l'établissement est inconnu en 2025 et dont le catalogue ne donne ni
département ni commune (`docs/catalogue/b445/LECTURE-B445.md`, section 2). Quatre d'entre elles sont à l'étranger (le
catalogue 2026 n'a pour elles que le nom et des coordonnées) :

| gta | UAI | Établissement (nom au catalogue) | Ce que dit le nom |
|---|---|---|---|
| 50517 | 2160028G | ESSCA School of Management - Shanghai (Chine) | campus d'une école française |
| 50516 | 1370012U | ESSCA School of Management - Luxembourg (Luxembourg) | campus d'une école française |
| 51317 | 2470008S | EM Normandie - Programme Grande Ecole - Campus de Dubaï (Emirats Arabes Unis) | campus d'une école française |
| 39676 | 1380021Y | Ecole supérieure d'arts plastiques de la ville de Monaco - Pavillon Bosio (Monaco) | école monégasque, pas un campus |

En 2025, une formation à l'étranger arrive par la ligne de session avec `dep` 99, `dep_lib` « Etranger », `acad_mies`
« Etranger » et une ville (`ville_etab`, ex. « Singapour 139408 ») ; la base en fait un lieu au département 99. Le nom
ne suffit pas à poser une ville (règle du 17/11 : aucune commune lue dans un nom ou dans des coordonnées arrondies).

## 2. Conception

1. **Table** `data/reference/catalogue/lieux_neuves_etranger.csv`, une ligne par `gta` : ville et pays lus sur une page
   officielle de l'établissement, URL, nom du fichier archivé, sha256 de la page, extrait relu mot pour mot, statut,
   relecteur, date. Écrite par un script (modèle B262 : la page est relevée par curl, archivée sous
   `data/reference/catalogue/sources/`, l'extrait est cherché dans la page archivée ; rien n'est écrit sinon).
2. **`session_catalogue`** : pour une neuve écartée faute de lieu, une ligne valide de la table donne `dep` 99,
   `dep_lib` « Etranger », `acad_mies` « Etranger » et `ville_etab` = la ville de la page ; sans ligne valide, elle reste
   dehors comme aujourd'hui (motif compté).
3. **`campus_etranger.csv`** (B262) : une ligne de rattachement à l'établissement en France (identifiant Paysage) pour
   les trois campus d'écoles françaises, sur la même page ou une autre, relue de même ; aucune pour l'école de Monaco,
   qui n'est le campus d'aucune école française (elle entre avec son lieu seulement).
4. **Garanties et leviers** (règle 9) : une neuve sans ligne valide reste dehors (levier : ligne `a_relire` appliquée) ;
   l'extrait doit être dans la page archivée et la page doit avoir son sha (levier : extrait modifié d'un caractère,
   le script refuse d'écrire la ligne).

## 3. Coût

Quatre pages à relever et relire ; une modification de `session_catalogue` (lecture de la table), ses tests ; une
reconstruction de la base du train. À refaire sur le catalogue 2027 du 17/12 pour les neuves à l'étranger qu'il
apportera.
