# Contrat site-moteur : bloc `ecole` de `GET /v2/fiches` (fiche d'école, variante B), version 1

Conception : `../CONCEPTION-fiche-ecole-b.md`. Les deux côtés valident les mêmes vecteurs : `vecteurs.json`, écrit par
`extraire_vecteurs.py` sur la base servie (`_origine.base_sha_fichier`). Le moteur rend, pour chaque vecteur, exactement
`vecteurs[].ecole`. Le site affiche exactement `vecteurs[].affichage` (titre, intitulé dessous, tuiles du bandeau).

## 1. Règles générales

- Le bloc est **additif**. Il est présent seulement sur une fiche qui porte `ecole_cle` (379 fiches dans la base
  `6c6761484548`). Tout le reste de la réponse est inchangé, `nom` et `selon_ecole` compris.
- **Absence** : un champ dont la base ne porte pas la valeur vaut `null`, jamais 0, jamais une chaîne vide. Un sous-bloc
  entier sans donnée (`prix`, `places`, `devenir`) vaut `null`.
- Nombres : entiers en euros, en places ou en points de pourcentage. Le site les formate (espace insécable, « € », « % »).
- Le site tolère : une fiche sans `ecole` s'affiche comme avant ; un champ inconnu est ignoré (schéma `passthrough`).

## 2. Champs

| Champ | Type | Unité ou valeurs | Absent |
|---|---|---|---|
| `version` | chaîne | « 1 » | jamais |
| `mode` | chaîne | `reference` : entrée du fichier `src/api/fiche_ecole_ref.json` lue ; `base_seule` : fichier absent, tiré d'une autre base, ou sans entrée pour cette fiche | jamais |
| `titre.type` | chaîne ou null | Bachelor, BBA, Programme grande école, MSc, MBA, Master, Diplôme d'ingénieur | null : repli |
| `titre.type_source` | chaîne ou null | onisep, parcoursup, rncp | null avec `type` |
| `titre.libelle` | chaîne | « type, établissement » ; repli « Diplôme visé par l'État, établissement » | jamais |
| `titre.intitule` | chaîne ou null | intitulé de l'Onisep, sans l'école entre parenthèses, majuscule initiale | null en mode `base_seule` |
| `reconnaissance.vise` | booléen | visé par l'État ou conférant un grade | jamais |
| `reconnaissance.grade` | chaîne ou null | licence, master | null : sans grade |
| `reconnaissance.rncp` | chaîne | « RNCP40810 » ; cité en source, jamais dans une phrase | jamais |
| `reconnaissance.rncp_fin` | chaîne | « JJ/MM/AAAA », comme la base | null si inconnu |
| `niveau` | objet ou null : `entree_bac_plus`, `sortie_bac_plus`, `duree_ans`, entiers | bac+N, années | null en mode `base_seule` : la tuile de niveau est absente |
| `valeur` | chaîne | phrase sans « (RNCPnnnnn) » ni consigne réservée au modèle | jamais |
| `prix.total_eur` | entier ou null | euros, tout le cursus, tarif publié par l'Onisep | null : fourchette ou total non publié |
| `prix.par_an_eur` | entier ou null | euros, moyenne annuelle déjà calculée à la construction | null |
| `prix.texte` | chaîne ou null | phrase de l'Onisep (fourchette, total partiel, apprentissage) | null |
| `places.portee` | chaîne | « programme » : chiffres du ministère pour tout le programme | `places` null si aucune porte |
| `places.session` | entier | 2026 | |
| `places.toute_ecole` | booléen | le document ne précise pas le campus | |
| `places.voies[]` | liste | `colonne` (principale, prepa, ast_1re_annee...), `voie` (libellé du document ou null), `nombre` (entier ou null : non communiqué), `debut_programme` (entier), `campus` (chaîne ou null) | |
| `devenir.portee` | chaîne | ecole_tous_campus, diplome | `devenir` null : non publié |
| `devenir.suivis` | entier | diplômés suivis | |
| `devenir.parts_pct` | objet | `emploi_salarie_fr`, `poursuite_etudes`, `autre` : entiers qui font 100 (plus grand reste, `rendu_v3b.parts_devenir`) | |
| `devenir.promotion` | chaîne | « 2024 » | |
| `devenir.salaire_median_net_eur`, `devenir.salaire_promotion` | entier ou null, chaîne ou null | euros nets par mois ; promotion du salaire | null : non publié |

## 3. Portée des places

`ecole.places` dit les places du ministère pour **tout le programme**. Les places de **cette formation** restent dans
`rubriques.places` (Parcoursup). Le site ne les additionne jamais. Dans le bandeau, Parcoursup passe d'abord. Sinon, le
site prend la somme des portes `principale` et `prepa` qui ont un nombre, et dit sa portée : « tout le programme », ou
« campus de X » quand toutes ces portes nomment le même campus.

## 4. Bandeau (site)

Règles écrites dans `extraire_vecteurs.affichage` et à reproduire à l'identique ; le détail est dans la conception,
section 4. Seuils proposés, que Matteo tranche : `seuils.autre_pct` = 50 et `seuils.petit_effectif` = 50.

## 5. Vecteurs

| id | Pourquoi |
|---|---|
| psup:26156 | ESSEC, bachelor, Parcoursup, devenir, grade de licence |
| psup:26129 | PSB, titrée « Formation des écoles de commerce et de management », programme grande école, salaire |
| psup:12043 | EGC Chalon, sans devenir, visé sans grade (repli du titre), places pour toute l'école |
| univ:e503246ef39 | ESSEC, programme grande école, fiche `univ:` d'école, sans Parcoursup |
| psup:26125 | NEOMA Reims, école à plusieurs campus, devenir « tous campus confondus » |
| univ:ef185526a77 | Clermont School of Business, porte BCE au campus de Clermont (40), Marrakech hors fiche (B597) |
| univ:ed51e2fcf34 | ESSEC et CentraleSupélec, prix en fourchette, repli du titre, « autre » au-dessus de 50 % |

À l'étape 2, une fiche est ajoutée aux vecteurs si la construction en révèle une qui n'est pas couverte, par exemple une
porte « non communiqué » (psup:48261).

## 6. Fichier de référence et témoin (construction, 21/11)

L'intitulé de l'Onisep, le niveau et le type ne sont pas dans la base (conception, section 1). Ils viennent de
`src/api/fiche_ecole_ref.json`, écrit par `python -m src.collect.fiche_ecole_ref <base>` et copié dans l'image (`COPY
src/`). Le fichier porte l'empreinte de la base dont il est tiré. Si la base servie en a une autre, ou si la clé d'école
d'une fiche diffère, le bloc passe en mode `base_seule` : type lu dans le nom seul (155 fiches sur 379), intitulé et
niveau à null. `/health` porte le bloc `fiche_ecole` (dernier) : `fichier` (empreinte du fichier lu), `base_attendue`,
`actif`. Provisoire : les trois champs rentrent dans la base au train du catalogue 2027, et le fichier disparaît.

