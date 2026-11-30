"""Marques du lot 4 de la couverture (ordre 2026-10-08-0820) : écrites par la construction dans la preuve des liens
`releve_de` (`graphe_metiers.py`), lues par l'outil `metiers` du code servi (`src/v2/metiers.py`).

Module sans import et sans lecture de fichier, à garder ainsi : il est importé par le code servi. Avant lui (ordre
2026-11-30-1855), `src/v2/metiers.py` importait ces quatre chaînes depuis `graphe_metiers`, ce qui chargeait à l'appel la
chaîne de construction ; `graphe_fil_maths` y ouvre `data/reference/domaines/inclusion.csv` à l'import, fichier absent de
l'image. Mesure du 30/11 : chaque appel `metiers` sur une fiche finissait en `FileNotFoundError` en prod (banc vérité de
Claudette 2, et journaux Railway du déploiement 64c51df1). Garde : `tests/api/test_image_outils_servis.py`.
"""
REGLE_LOT4 = "correspondance_for_lot4_2026"
OPTION_NON_DITE = "la fiche Parcoursup ne précise pas l'option"
PARCOURS_NON_PUBLIES = "parcours ouverts non publiés par la cartographie Parcoursup 2025"
PARCOURS_LU = "parcours lu dans la cartographie Parcoursup 2025"
