# Relecture : 20 actions Onisep de licence ou master « hors base »

16/11/2026. Tirage : `random.seed(20261116)`, `random.sample` sur les 1 386 actions de licence ou master que
`compare_onisep.rapprocheur` déclare hors base (Onisep `8be533eb71b0`, base `2e86c1b31161`). Pour chacune, recherche
en base des fiches du même type, du même département, dont la mention contient les deux premiers mots longs.

| # | Action Onisep (mention, lieu, dép.) | Verdict | Pourquoi |
|---|---|---|---|
| 1 | licence histoire, UFR LLSH, 988 | à vérifier | Nouvelle-Calédonie : aucune fiche candidate dans le département |
| 2 | master enseignement et éducation, 2nd degré, Facultés libres de l'Ouest, 49 | nommage | la base porte « MEEF 2nd degré » au même établissement |
| 3 | master enseignement et éducation, prof. des écoles, INSPE, 987 | nommage | idem, Polynésie (candidat non affiché par le filtre de mots) |
| 4 | master enseignement et éducation, 2nd degré, INSPE, 34 | nommage | MEEF à Montpellier en base |
| 5 | licence informatique, UFR des sciences, 91 | nommage | la base a des licences d'informatique à Orsay et Évry, sous d'autres libellés |
| 6 | licence STAPS éducation et motricité, 59 | nommage | Onisep accole le parcours à la mention ; STAPS en base à Lille |
| 7 | master enseignement et éducation, 2nd degré, UFR de chimie, 75 | nommage | MEEF à Sorbonne Université en base |
| 8 | master enseignement et éducation, prof. des écoles, INSPE, 58 | nommage | MEEF 1er degré en base |
| 9 | master enseignement et éducation, 2nd degré, INSPE, 84 | nommage | MEEF en base |
| 10 | master STAPS, 38 | nommage | parcours accolé ; STAPS Grenoble en base |
| 11 | master enseignement et éducation, 2nd degré, INSPE, 80 | nommage | MEEF Amiens en base |
| 12 | licence professorat des écoles, INSPE, 72 | **vrai manque** | licence créée pour la rentrée 2026, absente de la session 2025 que porte la base |
| 13 | master droit des espaces et activités maritimes, Brest, 29 | nommage | « DROITS DES ESPACES... » en base |
| 14 | master génie civil, Centrale Lyon ENISE, 42 | à vérifier | aucune fiche candidate |
| 15 | licence droit français - droits étrangers, 92 | nommage | double cursus de Nanterre ; la base porte la mention « Droit » |
| 16 | licence STAPS entraînement sportif, 974 | nommage | STAPS au Tampon en base |
| 17 | licence administration publique, IPAG, 87 | **vrai manque** | licence ouverte en L3 seulement, hors Parcoursup |
| 18 | licence professorat des écoles, INSPE, 79 | **vrai manque** | comme 12 |
| 19 | master science de la durabilité, 988 | à vérifier | Nouvelle-Calédonie |
| 20 | master MIASHS, 59 | nommage | « ...-MIASHS » en base à Lille |

**Bilan** (compté sur le tableau) : 14 nommage, 3 vrais manques, 3 à vérifier. Sur cet échantillon, sept « manques »
sur dix sont des défauts du rapprochement.

**Ce qu'on en tire, supposé (échantillon de 20)** : la couverture réelle des licences et masters d'Onisep est plutôt
vers 90 % que vers 78-79 %. Les vrais manques ont deux causes nommées : les formations nées en 2026 (le catalogue de
la session 2027 les apportera) et les licences qui n'ouvrent qu'en L3 (hors Parcoursup par construction).
