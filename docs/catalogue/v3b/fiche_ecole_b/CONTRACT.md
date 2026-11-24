# Contrat site-moteur : bloc `ecole` de `GET /v2/fiches` (fiche d'école, variante B), version 3 (bloc) et 4 (affichage)

Version 3 du bloc, 4 de l'affichage (ordre 2026-11-24-0720, B571, CONTRACT écrit avant le code des deux côtés à la
demande de Jarvis) : une fiche qui prépare le diplôme d'une AUTRE école le dit dans son titre et sous son titre. Défaut
relu le 19/11 (contre-relecture S-32) : « École des Hautes Études Commerciales de Paris : Master of Science and
Technology », diplôme délivré par l'École polytechnique ; mesure du 24/11 sur la base 6c6761484548 : 8 fiches portent
`ecole_delivre_par`, et le bloc v2 n'en disait rien (0 sur 8 à l'écran). Champ ajouté : `delivre_par`. Règle changée :
`titre.libelle` de ces 8 fiches. Les 371 autres fiches rendent le même bloc qu'en version 2, `delivre_par` à null.

Affichage version 3 (contre-relecture du 21/11 au soir) : le moment d'entrée suit la colonne de la porte (« après une
prépa ») ; la tuile des places ne somme jamais ; étiquettes de deux lignes, portée et effectif du devenir dans la
section ; parcours étendu à « track » et « cursus » (27 fiches) ; `prix.suite` pour un prix de 1re année. Le bloc garde
`version: "2"` : ses champs n'ont fait que s'ajouter (`prix.suite`).

Version 2 (21/11, après la relecture indépendante E1 et E2, constats classés par Jarvis) : précision du parcours, repli
« Diplôme d'école visé par l'État », référence juridique hors de la phrase, prix structuré, rôle, entrée et caractère
international de chaque porte. Les règles d'affichage sont celles de `extraire_vecteurs.affichage` (version 2).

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
| `version` | chaîne | « 3 » | jamais |
| `mode` | chaîne | `reference` : entrée du fichier `src/api/fiche_ecole_ref.json` lue ; `base_seule` : fichier absent, tiré d'une autre base, ou sans entrée pour cette fiche | jamais |
| `titre.type` | chaîne ou null | Bachelor, BBA, Programme grande école, MSc (version 3 : aussi « Master of Science », 1 fiche), MBA, Master, Diplôme d'ingénieur | null : repli |
| `titre.type_source` | chaîne ou null | onisep, parcoursup, rncp | null avec `type` |
| `titre.libelle` | chaîne | « type, établissement » ; repli « Diplôme d'école visé par l'État, établissement ». Version 3 : si `delivre_par` n'est pas null, « type, délivré par <delivre_par.nom> » ; sans type, « Diplôme délivré par <delivre_par.nom> » (forme sans élision, relecture R2 du 24/11) | jamais |
| `delivre_par` | objet ou null | version 3 : `nom`, l'école qui délivre le diplôme, article initial en minuscule (« l'École polytechnique », « l'École de design Nantes Atlantique ») ; `lieu`, l'établissement où la formation a lieu (= `etablissement` de la fiche) | null : la fiche prépare le diplôme de son propre établissement, ou le lien n'est pas établi (verdict `non_etabli`, IDRAC et ESCI) |
| `titre.precision` | chaîne ou null | parcours ou option lu dans le nom Parcoursup (« Parcours Sport-Etudes (Football) ») ; 18 fiches | null |
| `titre.intitule` | chaîne ou null | intitulé de l'Onisep, sans l'école entre parenthèses, majuscule initiale | null en mode `base_seule` |
| `reconnaissance.vise` | booléen | visé par l'État ou conférant un grade | jamais |
| `reconnaissance.grade` | chaîne ou null | licence, master | null : sans grade |
| `reconnaissance.rncp` | chaîne | « RNCP40810 » ; cité en source, jamais dans une phrase | jamais |
| `reconnaissance.rncp_fin` | chaîne | « JJ/MM/AAAA », comme la base | null si inconnu |
| `niveau` | objet ou null : `entree_bac_plus`, `sortie_bac_plus`, `duree_ans`, entiers | bac+N, années | null en mode `base_seule` : la tuile de niveau est absente |
| `valeur` | chaîne | phrase sans « (RNCPnnnnn) », sans référence juridique, sans consigne réservée au modèle | jamais |
| `valeur_reference` | chaîne ou null | « Code de l'éducation, D. 613-38 à D. 613-45 », cité en source (140 fiches) | null |
| `prix.statut` | chaîne | total, partiel (le total ne couvre pas toute la durée : `controles_v3b.couverture`), fourchette, premiere_annee, non_publie ; `texte` en mode `base_seule` | en mode `reference`, `prix` est toujours un objet (`statut: non_publie` si rien) ; null seulement en mode `base_seule` sans aucun prix |
| `prix.total_eur`, `prix.annees` | entier ou null | euros ; années couvertes par le total | null |
| `prix.par_an_eur` | entier ou null | total ÷ années, arrondi à la centaine (partiel : le montant annuel publié) | null |
| `prix.min_eur`, `prix.max_eur` | entier ou null | bornes d'une fourchette, tout le cursus | null |
| `prix.premiere_annee_eur` | entier ou null | prix de la 1re année seule | null |
| `prix.annee_tarif` | chaîne ou null | « 2026 » | null |
| `prix.suite` | chaîne ou null | suite du cursus quand seul le prix de la 1re année est publié (texte de l'Onisep) | null |
| `prix.gratuit_apprentissage` | chaîne ou null | pour_l_apprenti (fiche d'apprentissage, selon la fiche), en_apprentissage (selon l'école) ; lu dans la base (`cout.gratuit_*`), 20 fiches | null |
| `prix.texte` | chaîne ou null | phrase de la base (celle de Claire) | null |
| `places.portee` | chaîne | « programme » : chiffres du ministère pour tout le programme | `places` null si aucune porte |
| `places.session` | entier | 2026 | |
| `places.toute_ecole` | booléen | le document ne précise pas le campus | |
| `places.voies[]` | liste | `colonne` (principale, prepa, ast_1re_annee...), `voie` (libellé du document ou null), `nombre` (entier ou null : non communiqué), `debut_programme`, `entree_bac_plus` (entier : bac+N auquel la porte fait entrer ; ast_Ne : debut + N - 1), `role` (null, egalite, egalite_partie, partie, total), `internationale` (booléen), `campus` (chaîne ou null) | |
| `devenir.portee` | chaîne | ecole_tous_campus, diplome | `devenir` null : non publié |
| `devenir.suivis` | entier | diplômés suivis | |
| `devenir.parts_pct` | objet | `emploi_salarie_fr`, `poursuite_etudes`, `autre` : entiers qui font 100 (plus grand reste, `rendu_v3b.parts_devenir`) | |
| `devenir.promotion` | chaîne | « 2024 » | |
| `devenir.salaire_median_net_eur`, `devenir.salaire_promotion` | entier ou null, chaîne ou null | euros nets par mois ; promotion du salaire | null : non publié |

## 3. Portée des places

`ecole.places` dit les places du ministère pour **tout le programme**. Les places de **cette formation** restent dans
`rubriques.places` (Parcoursup). Le site ne les additionne jamais. Dans le bandeau, Parcoursup passe d'abord. Sinon, et
seulement si la fiche n'est pas un parcours (`titre.precision` null ; sinon « Non publié, places de ce parcours »), le
site prend les portes **de l'entrée de la fiche** (`entree_bac_plus` égal à `niveau.entree_bac_plus`), non
internationales, hors parts et totaux d'une autre porte. Version 3 : il ne les additionne **jamais**. Une seule porte :
son nombre et son nom, avec le moment selon sa colonne (« 445 places au concours BCE, après une prépa » ; « 380 places
après un bac+3, sur titres »). Plusieurs portes, ou une porte `egalite` dont une part entre à une autre année :
« Plusieurs voies d'entrée, voir Places ». Aucune : « Non publié ». Jamais « tout le programme » dans la tuile.
Une part qui nomme un campus (`egalite_partie`) s'écrit « dont N à X » sous sa porte ; la table la range dans une colonne
d'admission sur titres (133 lignes sur 133, mesure du 21/11), le rôle fait foi.

## 4. Bandeau (site)

Version 4 : sous le titre, quand `delivre_par` n'est pas null, une ligne « Lieu de la formation : <delivre_par.lieu> »
(champ `lieu` des vecteurs ; null sinon, aucune ligne). Le titre vient de `titre.libelle`, déjà juste côté moteur.

Règles écrites dans `extraire_vecteurs.affichage` (version 2) et à reproduire à l'identique :
- niveau : « Bac+N », « en D ans, après le bac », « après un bac+N », « après une prépa » (portes de cette entrée toutes de
  prépa) ou « après une prépa ou un bac+2 » (les deux) ; étiquette de reconnaissance sous le titre
  (« Grade de master », « Visé, sans valeur de master ou de licence ») ;
- prix : selon `prix.statut` (par an en moyenne ; par an, k années sur D publiées ; fourchette du cursus ; 1re année ;
  « Gratuit, pour l'apprenti » ; « Non publié ») ;
- places : section 3 ;
- devenir : la situation la plus fréquente (« en emploi salarié en France », « étudient en France ») ; sous
  `seuils.petit_effectif` (50) « sur N diplômés » (les comptes par situation ne sont pas en base : parts au dixième
  seulement, relevé du 21/11), sinon la part non détaillée dès `seuils.autre_dit_pct` (10) ; au-delà de
  `seuils.autre_pct` (50, Matteo 15892) : « Devenir mal connu ». Portée (« ce diplôme, tous campus ») et effectif en tête
  de la note de la section, jamais dans la tuile ;
- étiquettes de deux lignes au plus à 390 px (mesurées dans le navigateur par verify/ecole-b.verif.mjs).

## 5. Vecteurs

| id | Pourquoi |
|---|---|
| psup:26156 | ESSEC, bachelor, Parcoursup, devenir, grade de licence |
| psup:26129 | PSB, titrée « Formation des écoles de commerce et de management », programme grande école, salaire |
| psup:12043 | EGC Chalon, sans devenir, visé sans grade (repli du titre), places pour toute l'école |
| univ:e503246ef39 | ESSEC, programme grande école, fiche `univ:` d'école, sans Parcoursup |
| psup:26125 | NEOMA Reims, école à plusieurs campus, devenir « tous campus confondus » |
| univ:ef185526a77 | Clermont School of Business, porte BCE au campus de Clermont (40), Marrakech hors fiche (B597) |
| univ:ed51e2fcf34 | ESSEC et CentraleSupélec, prix en fourchette, admission sur dossier, « autre » au-dessus de 50 % |
| univ:ea785331ae9, psup:51917, univ:eb39fbd029e, psup:26268, univ:e4293d13080, psup_app:48138, psup:12047 | version 2 : porte de l'entrée (TBS), parcours (ISC), prix partiel (GEM), gratuité (EM Strasbourg), autre entre 40 et 50 % (IFM), gratuit pour l'apprenti, 1re année seule |

| univ:ebb1200083c, psup:43298, univ:e3bd9db5c24 | version 3 (B571) : diplôme délivré par une autre école (HEC et Polytechnique ; une fiche Parcoursup, UTC et EDHEC ; article « L' » en tête du nom, Besign et l'École de design Nantes Atlantique) |

**Deux sources indépendantes pour `delivre_par`** : l'oracle (`extraire_vecteurs.py`) lit la table relue
`data/reference/v3b_tiers.csv` (verdict `autre_ecole`, colonne `delivre_par`), par la clé d'école de la fiche ; le moteur
lit la phrase de la base (`ecole_delivre_par`, « Le diplôme est délivré par X ; la formation a lieu à Y », gabarit unique
de `src/collect/ecoles_v3b.py`). Les 11 verdicts `autre_ecole` de la table donnent 8 fiches : les 3 autres visent le
lieu partenaire d'une action à deux lieux (ESRA à l'EUR de Cannes, deux fois ; NEOMA à l'École Fauchon), dont la fiche
est celle de l'école elle-même (mesure du 24/11).

À l'étape 2, une fiche est ajoutée aux vecteurs si la construction en révèle une qui n'est pas couverte, par exemple une
porte « non communiqué » (psup:48261).

## 6. Fichier de référence et témoin (construction, 21/11)

L'intitulé de l'Onisep, le niveau et le type ne sont pas dans la base (conception, section 1). Ils viennent de
`src/api/fiche_ecole_ref.json`, écrit par `python -m src.collect.fiche_ecole_ref <base>` et copié dans l'image (`COPY
src/`). Le fichier porte l'empreinte de la base dont il est tiré. Si la base servie en a une autre, ou si la clé d'école
d'une fiche diffère, le bloc passe en mode `base_seule` : type lu dans le nom seul (155 fiches sur 379), intitulé et
niveau à null. `/health` porte le bloc `fiche_ecole` (dernier) : `fichier` (empreinte du fichier lu), `base_attendue`,
`actif`. Provisoire : les trois champs rentrent dans la base au train du catalogue 2027, et le fichier disparaît.

