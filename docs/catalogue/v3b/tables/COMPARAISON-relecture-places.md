# B528 : comparaison de la relecture indépendante des places avec la table refaite (18/11/2026)

Relecture : deux relecteurs, dossier fermé `~/projets/_orientai-ref/v3b-relecture-places-2026-11-18/` (60 lignes :
20 changées, 40 tirées, graine 20261123 ; pages entières en image, rien de la table). Comparaison par script :
`comparer_relecture_places.py`, porte par porte sur (colonne, nombre ou NC, campus) ; sortie
`comparaison_relecture_places.json`.

**Témoin du comparateur** (règle 9) : à chaque passage, trois défauts sont injectés dans une copie de la table (un nombre
changé, une porte retirée, un campus changé) sur des lignes confirmées ; le script échoue si l'un des trois ne sort pas.
Les trois sortent.

## 1. Écarts

261 portes relues sur 60 lignes. Au premier passage, 6 écarts ; tous relus sur l'image de la page.

| Fichier | Ligne | Écart | Qui a raison, pourquoi |
|---|---|---|---|
| P-10 | 7 | campus « Clermont » (relecteur) / « Clermont-Ferrand » (table) | les deux : même ville ; c'était une erreur du comparateur, qui comparait des chaînes. Corrigé : il compare maintenant par la règle de la construction (`meme_campus`). |
| P-38 | 222 | « dont entrée décalée : 12 », porte du relecteur | la table : le relecteur l'a recopié, mais il écrit lui-même « compris dans les 60, ne se compte pas en plus » (p. 45) |
| P-60 | 199 | « dont en entrée décalée : 20 » | la table, même raison (p. 39) |
| P-42 | 13 | « Institut de l'Engagement : 3 », colonnes 1re et 2e année (relecteur) / colonne `ast` sans année (table) | d'accord sur le fond : la case couvre les deux colonnes (p. 5, image) ; la table ne lui donne pas d'année et la fiche n'en dira pas |

**Aucun nombre ne diffère, aucun « NC » ni aucun campus non plus.** Il reste 4 écarts, sans défaut de la table.

Libellés comparés à part (le relecteur les recopie à sa façon) : 224 concordent, 34 diffèrent. Il y a 32 différences de forme : l'un des relecteurs écrit « aucun » quand le libellé est dans la colonne de la banque, ou recopie « NC 25/26 », ou ajoute les marques de saut de page. Les 2 autres sont un **vrai défaut**, ci-dessous.

## 2. Points signalés par les relecteurs

- **Sauts de page (P-04, P-05, P-09, P-10, P-18, P-26)** :
  - Sur les 252 lignes, 20 rangées sont coupées par un saut de page. Leurs nombres étaient déjà tous vérifiés par le recoupement indépendant : le bloc de la rangée court d'une page à la suivante.
  - Le mécanisme a pourtant fait perdre deux libellés, à cause de deux-points doublés (« Unframed France: : 68 ») : Rennes, ligne 27, pour 68 et 100 (P-09), et sa sœur Rennes, ligne 181 (« Concours propre France: : 250 »). L'extracteur passe maintenant les deux-points répétés.
  - Sur les 18 autres rangées coupées, aucune porte sans libellé ne cache un libellé du document : les cellules ne contiennent que le nombre.
- **P-42 (ICN)** : « Institut de l'Engagement : 3 » est sans année (colonne `ast`). Les deux « 50 » de la case sans trait sont deux portes : « Concours AST 1 » et « Concours Lorrain » (p. 5, image).
- **Totaux (P-02 et sœurs)**. Règle écrite dans `relire_places.roles` : quand la porte principale chiffrée d'une ligne égale la somme de TOUTES ses admissions sur titres chiffrées, elle est le **total** et ces admissions sont ses **parties**.
  - Mesure sur les 252 lignes : 41 lignes par la règle (30 à plusieurs parties, dont 13 des 18 lignes EGC, et 11 à une seule partie, comme P-41 et P-44), plus ISC Paris, ligne 162, décidée : 200 (Campus Paris) + 100 (Campus Orléans) = 300. Soit **42**.
  - Les sœurs signalées sont toutes marquées : P-02 = ligne 31 (1 072), P-13 = 162, P-15 = 203, P-21 = 185, P-26 = 182, P-28 = 250.
  - Deux égalités sur une partie seulement d'une colonne, relues, ne sont PAS des totaux : ligne 13 (BCE 100 = 50 + 50, colonnes différentes) et ligne 111 (30 = « Voie FR » 15 + « Voie » 15 en 3e année).
  - Le rôle suit la porte jusqu'à la fiche. **Contrôle T-V3B-TOTAL** : toute porte « total » ou « partie » de la table porte ce rôle sur la fiche. Levier `total_et_parties`, avec un témoin fautif : le 1 072 d'emlyon et ses parties, sans rôle.
  - La fiche dira « N places en tout, réparties ainsi : … », jamais deux portes à additionner. Le rendu est celui de C3.
- **P-29 (RUBIKA, ligne 237)** : « France : 50 » en 1re année pour 40 places au concours propre. Le document se contredit. La table le recopie tel quel, sans réconciliation inventée, et ce n'est pas un total (la somme ne tombe pas juste). Proposition : la fiche dit les nombres tels que publiés. Si tu préfères ne rien afficher pour cette ligne, c'est une ligne de décision.
- **P-11 et P-22 (GEM, lignes 130 et 129)** : la case « Nb de places » est vide.
  - La table garde la banque sans nombre, et la construction n'écrit pas de porte sans nombre (ni zéro, ni « NC » : le document n'écrit pas NC).
  - La fiche de la ligne 129 donne seulement les admissions par année (200, 25, 280). La ligne 130 est hors périmètre.
- **P-41 (Émile Cohl 3D, 28 / 28) et P-44 (emlyon finance, 250 = 125 + 125)** : couverts par la règle des totaux. La fiche dit « 28 places, en 1re année », et non 28 + 28.
- **P-25 (EDHEC, 60 et 105 dans une case) et P-24 (Télécom EM, 70 et 40 par alignement)** : les deux corrections de la table refaite sont confirmées par le relecteur, sans écart.
