# Sources ouvertes de l'enseignement supérieur : relevé par métadonnées (16/11/2026)

Méthode : lecture des API data.gouv.fr (`/api/1/datasets/<id>/`), Opendatasoft du MESR
(`data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/<id>` et `/records`), Opendatasoft de la
Caisse des dépôts, en-têtes de fichiers lus par requête Range (quelques Ko) ou fichiers complets de moins de 5 Mo.
Relevé fait par un sous-agent de Claudette 2 le 16/11/2026, relu par elle ; trois points recoupés à part par une seconde
lecture d'API (licence ODbL d'Onisep et date du 20/10, identifiant et licence du RNCP, comptes et champs de SISE 3b).
Les réponses d'API brutes sont restées hors dépôt.
Abréviations de licence data.gouv : `lov2` = Licence Ouverte 2.0, `fr-lo` = Licence Ouverte 1.0, `odc-odbl` = ODbL.
« non vérifié » = non lu par moi ; « non trouvé » = aucun jeu confirmé par une réponse d'API.

## 1. Tableau de synthèse

| # | Source | Identifiant confirmé | Licence (champ lu) | Dernière MAJ (champ lu) | Volume (lu) | Grain utile |
|---|---|---|---|---|---|---|
| 1a | Onisep Idéo-actions de formation initiale, univers sup | data.gouv `607934f531d60a476607d37b` (onisep `605344579a7d7`) | ODbL (`license`=odc-odbl) | 2026-10-20 (`last_update`) | CSV 26,3 Mo ; lignes non vérifiées | action = formation x lieu (UAI) |
| 1b | Onisep Idéo-formations initiales en France | `68b0df7b5fc04a2f363846bb` (onisep `5fa591127f501`) | ODbL | 2026-10-20 | 5 799 lignes (compté) | formation (FOR.x, RNCP, code scolarité) |
| 1c | Onisep Idéo-structures d'enseignement supérieur | `5fa5e386afdaa6152360f323` (onisep `5fa586da5c4b6`) | ODbL | 2026-10-20 | 8 949 structures (compté dans le .shx) | établissement (UAI, SIRET, statut, tutelle) |
| 1d | Onisep Idéo-fiches formations (XML) | `65f4e107bc456c48c0e09b75` (onisep `5fe07a9ecc960`) | ODbL | 2026-11-06 | 2 349 fiches (compté) | formation + nature du certificat + métiers |
| 1e | Onisep Idéo-fiches métiers (XML) | `65f4e1142b6f0e75cc7cd1aa` (onisep `5fe0808a2da6f`) | ODbL | 2026-11-06 | 1 138 fiches (compté) | métier + ROME + formations min. requises + salaire texte |
| 1f | Onisep Idéo-métiers (CSV) | `5fa5e38978ad06b169de1e1d` (onisep `5fa5949243f97`) | ODbL | 2026-10-20 | 1 560 lignes (compté) | métier + code ROME |
| 1g | Onisep table de passage codes certifications et formations | `61539e77b428f10a8af5b2f4` (onisep `6152ccdf850ef`) | ODbL | 2026-10-23 | 5 245 lignes (compté) | Certif Info x RNCP x code scolarité x Idéo FOR |
| 2 | RNCP et RS (France compétences) | `5eebbc067a14b6fecc9c9976` (slug `repertoire-national-des-certifications-professionnelles-et-repertoire-specifique`) | Licence Ouverte 2.0 (`license`=lov2) | 2026-11-16 (quotidien) | 30 800 fiches dont 6 616 actives (5 073 RNCP, 1 543 RS) (compté) | certification |
| 3a | SISE effectifs inscrits, établissements publics MESR | `fr-esr-sise-effectifs-d-etudiants-inscrits-esr-public` | Licence Ouverte v2.0 | `modified` 2025-11-12 | 2 814 149 enreg. ; 2017-18 à 2024-25 | établissement x diplôme (regroupé) x niveau x discipline x profil |
| 3b | Principaux diplômes et formations préparés (SISE, code diplôme) | `fr-esr-principaux-diplomes-et-formations-prepares-etablissements-publics` | Licence Ouverte v2.0 | 2025-11-07 | 531 062 enreg. ; 2006-07 à 2024-25 | **établissement x code diplôme SISE x intitulé x année d'études** |
| 3c | Atlas régional, effectifs (non agrégeables) | `fr-esr-atlas_regional-effectifs-d-etudiants-inscrits` | Licence Ouverte v2.0 | 2026-10-12 | 490 840 ; 2001-02 à 2025-26 | zone géo x type de formation (public et privé) |
| 3d | Atlas régional, détail par établissement | `fr-esr-atlas_regional-effectifs-d-etudiants-inscrits-detail_etablissements` | Licence Ouverte v2.0 | 2026-10-12 | 150 044 ; rentrées 2015 à 2025 | **UAI établissement/composante x degré d'études, privé compris** |
| 4a | Principaux établissements d'enseignement supérieur | `fr-esr-principaux-etablissements-enseignement-superieur` | Licence Ouverte v2.0 | 2025-02-26 | 245 (160 public, 85 privé) | établissement (UAI, Paysage, SIRET) |
| 4b | Listes écoles visées / grade master, CTI, EESPIG | aucun jeu ouvert (non trouvé sur data.gouv ni dans les 217 jeux publics de data ESR) | - | - | - | voir section 4 |
| 5 | CGE | aucune liste téléchargeable trouvée ; réutilisation soumise à autorisation écrite | - | - | - | - |
| 6a | ROME 4.0 (France Travail) | data.gouv `58da857388ee384902e505f5` | Licence Ouverte 1.0 (`license`=fr-lo) | 2026-10-20 ; ROME v62 publiée 19/10/2026 | 1 923 fiches (`unix_referentiel_code_rome` : 1 923 lignes) | métier (code ROME, appellations) |
| 6b | InserSup | `fr-esr-insersup` | Licence Ouverte v2.0 | 2026-07-29 ; `date_jeu`=2026_S1 | 1 036 781 enreg. | **établissement x code diplôme SISE x INF FRESQ ; salaires q1/q2/q3** |
| 6c | DARES Métiers en 2030 | non trouvé sur data.gouv ; page DARES derrière un captcha | non vérifié | - | - | FAP (non vérifié) |
| 6d | Céreq Génération | non trouvé en open data (data.gouv : 0 résultat ; cereq.fr HTTP 500) | non vérifié | - | - | - |
| 6e | Apec | seul jeu data.gouv : adresses des centres Apec ; apec.fr HTTP 403 | - | - | - | - |
| 7 | Admissions parallèles (Passerelle, Tremplin, AST) | non trouvé | - | - | - | - |
| 8a | Culture : établissements d'enseignement supérieur | `5af1210ab595080488bcde6b` | Licence Ouverte 1.0 (fr-lo) | 2025-08-27 | 114 lignes (compté) | établissement, sans UAI |
| 8b | MonCompteFormation : offre de formation (CPF) | CDC `moncompteformation_catalogueformation` ; data.gouv `62673976b11acf20def11a3b` | Licence Ouverte v2.0 | 2026-11-13 | 210 466 enreg. | formation x organisme (SIRET), code RNCP, Certif Info, ROME |
| 8c | Cartographie des formations Parcoursup | `fr-esr-cartographie_formations_parcoursup` | Licence Ouverte v2.0 | 2025-12-17 | 157 497 | (Parcoursup, pour mémoire) |
| 8d | Trouver mon master (TMM) | `fr-esr-tmm-...-parcours-de-format` et 2 autres | Licence Ouverte v2.0 | 2022-06-30 (périmé) | 27 021 | (MonMaster, pour mémoire) |
| 8e | BCN (N_FORMATION_DIPLOME) | non ouvert à ma lecture : bcn.depp.education.fr rend 503 ; seule copie data.gouv = ministère de l'Agriculture 2017, licence `notspecified` | non vérifié | 2017-08-25 (copie) | - | - |

## 2. Détail par source

### 1. Onisep (organisation data.gouv `534fff9ba3a7292c64a78031`, 59 jeux listés par `/api/1/organizations/<id>/datasets/`)

Toutes les licences lues : `odc-odbl` (ODbL, partage à l'identique). Fichiers servis par `data.onisep.fr/api/v1/downloads/<code>/<code>.<ext>`.
L'API `api.opendata.onisep.fr/api/1.0/dataset/605344579a7d7/search` rend HTTP 403 sans identifiant d'application (lu le 16/11).

**1a. Idéo-Actions de formation initiale, univers enseignement supérieur** (`607934f531d60a476607d37b`)
- Fichiers (`resources[]`) : CSV 26 270 271 o, JSON 50 054 512 o, XML 63 122 779 o, XLSX 9 713 760 o, ZIP (shapefile) 8 918 511 o, ODS, GeoJSON. Le plus complet : XML ou CSV `https://data.onisep.fr/api/v1/downloads/605344579a7d7/605344579a7d7.csv`.
- Nombre de lignes : non vérifié (fichier > 5 Mo, non téléchargé).
- Champs (en-tête CSV lu par Range) : `Action de Formation (AF) identifiant Onisep`, `Formation (FOR) libellé`, `FOR URL et ID Onisep`, `FOR indexation domaine web Onisep`, `FOR type`, `FOR nature du certificat`, `FOR URL référentiel`, `FOR niveau de sortie`, `Lieu d'enseignement (ENS) libellé`, `ENS URL et ID Onisep`, `ENS code UAI`, `ENS statut`, adresse, CP, commune, département, académie, région, lat/long, téléphone, site web, hébergement, accessibilité, `AF durée cycle standard`, `AF modalités scolarité`, `AF éléments d'enseignement`, `AF coût scolarité`, `AF modalités accueil`, `AF page web`, dates.
- Utile : UAI du lieu, statut public/privé, nature du certificat (visa, grade, CTI...), coût, durée. Pas de code RNCP ni code scolarité au niveau de l'action : jointure par l'ID `FOR.x` vers 1b ou 1g. Exemple lu : un DU de l'IUT de Cachan (`AF.69821`, `FOR.3783`, UAI `0940609B`) : les DU y figurent.

**1b. Idéo-Formations initiales en France** (`68b0df7b5fc04a2f363846bb`)
- CSV 2 416 463 o `https://data.onisep.fr/api/v1/downloads/5fa591127f501/5fa591127f501.csv` (téléchargé, 5 799 lignes, 16 colonnes).
- Champs et taux de remplissage compté : `code NSF` 5413, `code scolarité` 3221, `sigle type formation` 2102, `libellé type formation` 5799, `libellé formation principal` 5799, `sigle formation`, `durée`, `niveau de sortie indicatif`, `code RNCP` 3863, `niveau de certification`, `tutelle` (non renseigné pour 2 620), `URL et ID Onisep`, `domaine/sous-domaine`, dates.
- Types les plus fréquents (compté) : formation d'école spécialisée 1711, diplôme d'ingénieur 640, master 323, mastère spécialisé 268, DU 183, Master of Science 104, diplôme d'école de commerce visé bac+4/5 98, visé bac+3 60, bachelor en sciences et ingénierie 62.

**1c. Idéo-Structures d'enseignement supérieur** (`5fa5e386afdaa6152360f323`)
- CSV 5 026 205 o, ZIP shapefile 1 750 970 o (téléchargé : 8 949 enregistrements d'après la taille du .shx). Contient aussi des lycées (exemple lu : Lycée Jean Macé, Rennes), puisqu'ils portent BTS et CPGE.
- Champs (en-tête lu) : `code UAI`, `n° SIRET`, `type d'établissement`, `nom`, `sigle`, `statut`, `tutelle`, `université de rattachement libellé et UAI`, `établissements liés`, adresse, commune (COG), département, académie, région, coordonnées, `journées portes ouvertes`, `URL et ID Onisep`, dates.

**1d. Idéo-Fiches formations** (`65f4e107bc456c48c0e09b75`) : ZIP 1 471 067 o contenant `Ideo-Fiches formations.xml` (16,5 Mo), plus documentation XLSX.
- 2 349 fiches (compté), `code_scolarite` non vide pour 1 800.
- Éléments : `identifiant` (FOR.x), `code_scolarite`, `libelle_complet`, `sigle`, `type_Formation`, `duree_formation`, `descriptif_acces`, `nsf_discipline`, `niveau_certification`, `niveau_etudes`, `nature_certificat/libelle_nature_certificat`, `attendus`, `sous_tutelle`, `poursuites_etudes/.../formation_poursuite_Etudes id="FOR.x"`, `metiers_formation/metier/id` (MET.x), `sources_numeriques`.
- **Nature du certificat** (compté) : diplôme national ou d'État 1222, grade de master 768, titre habilité CTI 444, grade de licence 327, inscrite au RNCP 283, label CGE 87, diplôme d'école revêtu d'un visa 87, DU 15. C'est la seule source ouverte lue qui qualifie visa / grade / CTI / label CGE au niveau formation.
- Lien formation vers métier : oui, `metiers_formation` (6 756 liens).

**1e. Idéo-Fiches métiers** (`65f4e1142b6f0e75cc7cd1aa`) : ZIP 2 768 590 o, `Ideo-Fiches metiers.xml` (13,1 Mo).
- 1 138 fiches. `romesV3/romeV3` (976 valeurs), `formations_min_requise/formation_min_requise/id` (FOR.x, 7 184 liens), `niveau_acces_min`, `metiers_associes`, `secteurs_activite`, `statuts`, `vie_professionnelle` (HTML).
- Salaire : texte libre dans `vie_professionnelle` (« Salaire du débutant : A partir de 1868 euros brut par mois »), 889 fiches mentionnent « salaire » (compté). Pas de champ chiffré.

**1f. Idéo-Métiers Onisep** (`5fa5e38978ad06b169de1e1d`) : CSV 637 300 o, 1 560 lignes ; `libellé métier`, `lien site onisep.fr`, `code ROME` (1 331 remplis), `libellé ROME`, `GFE`, `domaine/sous-domaine`.

**1g. Table de passage codes certifications et formations** (`61539e77b428f10a8af5b2f4`) : CSV 1 622 531 o, 5 245 lignes.
- `Certif Info (CI) Identifiant`, `CI Niveau européen`, `CI Intitulé type diplôme`, `CI Intitulé`, `CI Certifiant`, `CI Code RNCP` (5 199), `CI Code Scolarité` (3 566), `RNCP Intitulé`, `RNCP Type enregistrement`, `V_Formation_Diplôme Libellé long` (libellé BCN, 3 566), `Idéo Identifiant formation` (3 227), `Idéo Libellé complet formation`, `Statut`.
- C'est la table pivot RNCP / code scolarité (BCN) / Certif Info / Idéo.

### 2. RNCP et Répertoire spécifique (France compétences)

- L'identifiant fourni `5eebbc067a14b6fecae9f86b` rend HTTP 404 (« The requested URL was not found »). Le slug fonctionne et renvoie l'`id` **`5eebbc067a14b6fecc9c9976`**.
- `license`=lov2, `frequency`=daily, `last_update`=2026-11-16T02:04:57, organisation France compétences, 8 742 ressources (historique quotidien).
- Fichiers du jour : `export-fiches-csv-2026-11-16.zip` 9 754 228 o (le plus pratique), `export-fiches-rncp-v4-1-2026-11-16.zip` 75 301 281 o (XML, le plus complet), `export-fiches-rs-v4-1-...zip` 12 303 827 o. URL CSV : `https://static.data.gouv.fr/resources/repertoire-national-des-certifications-professionnelles-et-repertoire-specifique/20261116-020009/export-fiches-csv-2026-11-16.zip`. XSD et dictionnaire PDF annoncés dans la description.
- Contenu du ZIP CSV (répertoire central lu par Range) : `Standard`, `Blocs_De_Compétences`, `Certificateurs` (SIRET), `Partenaires` (SIRET, habilitation, 32,8 Mo décompressé), `Rome`, `Formacode`, `Nsf`, `CCN`, `VoixdAccès`, `Ancienne_Nouvelle_Certification`.
- `Standard` (décompressé seul, par Range) : 30 800 fiches, 6 616 `ACTIVE` (5 073 RNCP, 1 543 RS). Champs : `Id_Fiche`, `Numero_Fiche`, `Intitule`, `Abrege_Libelle`, `Abrege_Intitule`, `Nomenclature_Europe_Niveau`, `Date_Decision`, `Date_Fin_Enregistrement`, `Type_Enregistrement`, `Actif`.
- RNCP actives niveaux 6 et 7 par `Abrege_Intitule` (compté) : vide 1 210 (titres sur demande, dont bachelors et MSc privés), Titre ingénieur 594, Master 305, Licence pro 180, Diplôme visé grade de master 95, Diplôme visé 91, Diplôme conférant le grade de Licence 83, grade de Master 53, Diplôme visé grade de licence 46.
- Lien métier : `export_fiches_CSV_Rome` (`Numero_Fiche`, `Codes_Rome_Code`, `Codes_Rome_Libelle`). Pas d'UAI : l'établissement passe par SIRET (certificateurs, partenaires).

### 3. SISE et Atlas (data.enseignementsup-recherche.gouv.fr)

Le catalogue public compte 217 jeux (`total_count` du catalogue, liste complète dans `raw/ods_catalog.tsv`).

**3a. `fr-esr-sise-effectifs-d-etudiants-inscrits-esr-public`** : `license` Licence Ouverte v2.0, `modified` 2025-11-12, `records_count` 2 814 149, années 2017-18 à 2024-25 (group_by). Export : `.../datasets/fr-esr-sise-effectifs-d-etudiants-inscrits-esr-public/exports/csv`.
Champs : `etablissement_id_uai`, `etablissement_id_paysage`, `etablissement_lib`, `etablissement_type`, `dn_de`, `cursus_lmd`, `diplome_rgp`, `diplome`, `diplome_lib`, `niveau`, `niveau_lib`, `degetu`, `gd_discipline`, `discipline`, `sect_disciplinaire`, `spec_iut`, profil (sexe, bac, mobilité), `effectif`, `nouv_bachelier`, implantation. Pas de code diplôme fin ni d'intitulé de mention.

**3b. `fr-esr-principaux-diplomes-et-formations-prepares-etablissements-publics`** : Licence Ouverte v2.0, `modified` 2025-11-07, 531 062 enregistrements, années 2006-07 à 2024-25.
Champs clés : `etablissement_id_uai`, `etablissement_id_paysage`, `diplome_rgp`, `diplome`, `typ_diplome`, **`diplom`** (code diplôme SISE, ex. `1000301`), **`libelle_intitule_1`**, `libelle_intitule_2`, **`niveau` / `niveau_lib`** (1ère, 2ème, 3ème année, Sans précision), `degetu`, disciplines, `effectif`, `femmes`, `hommes`.
**Réponse à la question du grain** : oui, établissement x code diplôme x intitulé x année d'études. L1/L2/L3 = `diplome_rgp` Licence avec `niveau_lib` 1ère/2ème/3ème année ; M1/M2 = Master 1ère/2ème année. Limites lues : `niveau_lib`=Sans précision sur 247 000 lignes sur 531 062 ; en 2024-25, 16 718 lignes ont un niveau précisé.
Couverture (group_by `diplome_rgp`) : formations d'ingénieurs 22 130, IEP 890, diplôme de l'ENS 1 480, grade de licence / master (y compris grands établissements), diplômes visés en management 58, Bachelor OF 50, autres formations (DU) 43 824. Les DU sont agrégés par discipline et niveau (exemple lu : « Diplômes d'université en sciences de gestion - bac+4 à bac+5 », Caen), pas par titre de DU. Public sous tutelle MESR seulement (`etablissement_type` : Université, Grand établissement, École, Autre).

**3c. `fr-esr-atlas_regional-effectifs-d-etudiants-inscrits`** : Licence Ouverte v2.0, `modified` 2026-10-12, 490 840, 2001-02 à 2025-26. Grain géographique (`niveau_geographique`, `geo_id`) x `rgp_formations_ou_etablissements` (écoles de commerce, ENS, écoles d'art, paramédical, STS, CPGE...) x `secteur` (public/privé). Pas d'établissement.

**3d. `fr-esr-atlas_regional-effectifs-d-etudiants-inscrits-detail_etablissements`** : Licence Ouverte v2.0, 150 044, rentrées 2015 à 2025.
Champs : `rentree`, `categorie_etablissement`, `secteur_etablissement`, **`id_etablissement` (UAI)**, `id_composante`, libellés, commune, `geo`, `degetu`, `degre_etudes`, `effectifhdccpge`.
Catégories (rentrée 2024, compté) : écoles de commerce, gestion et vente 1 868 ; écoles supérieures artistiques et culturelles 1 211 ; écoles d'ingénieurs 1 045 ; écoles d'architecture 136 ; écoles vétérinaires 18 ; ENS 25 ; journalisme 227 ; paramédical 1 202. Couvre le privé (exemple lu : EGC Ain, UAI `0011402U`, Privé, BAC + 3, 33 inscrits). Pas de diplôme, seulement le degré d'études.

### 4. Listes ministérielles et labels

- **Principaux établissements** (`fr-esr-principaux-etablissements-enseignement-superieur`) : Licence Ouverte v2.0, `modified` 2025-02-26, 245 enregistrements (Université 65, Grand établissement 25, École 145, Autre 10 ; public 160, privé 85). Champs : `uai`, `etablissement_id_paysage`, `siret`, `type_d_etablissement`, `secteur_d_etablissement`, `statut_juridique_long`, `identifiant_ror`, `identifiant_wikidata`, `inscrits_2010` à `inscrits_2024`. Pas de qualification EESPIG lue dans la liste des champs.
- **Écoles de commerce à diplôme visé / grade de master** : aucun jeu sur data.gouv (recherches « grade de master », « diplômes visés », « commerce gestion » : 0) ni dans le catalogue data ESR. La liste existe comme arrêté publié au Bulletin officiel (référence trouvée par recherche web : BO 2026 Hebdo 10, `ESRS2604539A`, « Liste des écoles autorisées à délivrer un diplôme conférant le grade de licence ou de master ... ou un diplôme visé ») ; la page rend HTTP 403 (Cloudflare) à ma lecture : contenu, format et licence non vérifiés. Substituts ouverts lus : RNCP `Abrege_Intitule` (« Diplôme visé grade de master » 95 actives...) et Onisep 1d `nature_certificat`.
- **CTI** : pas d'export public. La page `cti-commission.fr/documents-de-reference/donnees-certifiees` renvoie vers un portail à identifiant (`espace-ecole.cti-commission.fr/login`) ; les « datasheet » sont téléchargées par l'école elle-même. data.gouv « CTI ingénieur » : 0. Substituts ouverts : RNCP `Abrege_Intitule`=« Titre ingénieur » (594 fiches actives), Onisep 1d « Titre habilité par la CTI » (444 fiches), SISE 3b « Formations d'ingénieurs » (public).
- **EESPIG** : aucun jeu trouvé (data.gouv « EESPIG » : 0 ; data ESR « EESPIG » : 0). Seule liste trouvée par recherche : PDF FESIC 2022 (non lu, non officiel ministère).
- **Diplômes conférant grade licence/master (bachelors)** : pas de jeu dédié ; présents dans SISE 3b (`diplome_rgp` « Diplômes conférant le grade de Licence » etc., public seulement), RNCP, Onisep 1d.

### 5. CGE

Pages `cge.asso.fr/labels-accreditations/mastere-specialise/`, `msc-master-of-science/`, `formations-labellisees/` : aucun lien de fichier (xlsx, csv, export) trouvé dans le HTML. Mentions légales lues : « Toute reproduction partielle ou totale du contenu de ce site ... doit faire l'objet d'une autorisation écrite préalable délivrée par le Délégué général de la CGE ». Donc : pas de liste ouverte. Substitut ouvert : Onisep 1b (type « mastère spécialisé » 268, « Master of Science » 104) et 1d (« Label de la CGE » 87).

### 6. Métiers, insertion, salaires

**6a. ROME 4.0** (`58da857388ee384902e505f5`, `license` fr-lo = Licence Ouverte 1.0, `last_update` 2026-10-20).
- Export complet : `https://api.francetravail.fr/api-nomenclatureemploi/v1/open-data/csv` (ZIP `RefRomeCsv.zip`, 4 556 970 o téléchargé ; aussi `/xml` 6,1 Mo et `/json`). `version.txt` : « ROME 4.0 version 62 - 26M10 », publiée le 19/10/2026, « 1923 métiers ».
- 30 fichiers `unix_*_v462_utf8.csv` : `referentiel_code_rome` (code_rome, libelle_rome, transition_eco/num/demo, emploi_reglemente, emploi_cadre), `referentiel_appellation` (14 330 appellations), `texte` (definition, acces_metier), compétences, savoirs, contextes, mobilité, RIASEC.
- Lien vers formation : **aucun code structuré** (un seul « RNCP » dans tout le ZIP, `grep -c`). L'accès au métier est en texte libre (`acces_metier`). Liens indirects : RNCP vers ROME (fichier `Rome` de l'export RNCP), Onisep métiers vers ROME, et table Formacode v14 x ROME publiée par France Travail (`261014-ref-formacode-v14-rome-26m10-v62-pour-open-data.xlsx`, non téléchargée).

**6b. InserSup** (`fr-esr-insersup`) : Licence Ouverte v2.0, `modified` 2026-07-29, 1 036 781 enregistrements, `date_jeu` 2026_S1 seul millésime de diffusion.
- Champs utiles : `etablissement` (UAI), `uo_lib`, `id_paysage`, `type_diplome` / `type_diplome_long`, **`diplome`** (code SISE, ex. `2300002`, le même code que `diplom` de 3b : vérifié, l'appel avec `diplom='2300002'` rend « Droit » à Poitiers), `libelle_diplome`, **`inf`** (identifiant national de formation FRESQ, ex. `1420390P`), `uai_fresq`, `in_fresq`, `promo`, `nb_sortants_*`, `tx_sortants_en_emploi_*`, `tx_..._stable_*`, **`salaire_q1/q2/q3_6..30`**.
- Types (compté) : Master LMD 359 454, licence pro 242 577, licence générale 158 254, ingénieurs 137 233, **visé bac+5 grade master 52 662**, visé bac+3/4 grade licence 33 480, visé bac+3 15 551, BUT 16 266, MEEF 13 920. Couvre donc des écoles privées visées (exemple lu : École de gestion et de commerce de La Réunion).
- 937 599 lignes ont `diplome`≠`all` (grain diplôme) ; 101 859 ont un salaire q2 à 12 mois renseigné (hors « nd »).
- Lien métier : aucun (pas de code ROME).

**6c. DARES Métiers en 2030** : data.gouv « métiers 2030 » : 0 ; seul jeu DARES voisin lu : nomenclature FAP 2021 (`66df098c24d76afbdd709396`, licence `notspecified`). La page `dares.travail-emploi.gouv.fr/dossier/les-metiers-en-2030` rend une vérification de sécurité (captcha). Fichier de données et licence : non vérifiés. Lien métier vers formation : non (nomenclature FAP, selon recherche, non vérifié).

**6d. Céreq Génération** : data.gouv « Céreq » et « génération céreq » : 0 ; `cereq.fr/enquetes/generation` HTTP 500. Le questionnaire 2020 indique que les réponses sont couvertes par le secret statistique (recherche web). Pas d'open data confirmé.

**6e. Apec** : data.gouv « Apec » : seul jeu `5bb63863634f416bcbbbfb17` (adresses des centres, fr-lo). `apec.fr` HTTP 403. Aucun baromètre en open data trouvé.

**Onisep « lien métiers formations »** : pas de jeu de ce nom dans les 59 jeux Onisep listés ; le lien est porté par 1d (`metiers_formation`) et 1e (`formations_min_requise`), par identifiants FOR.x / MET.x.

### 7. Admissions parallèles

data.gouv « admission parallèle » : 0 ; « Passerelle » : 2 jeux hors sujet (SNCF, auto-école) ; « Tremplin » : 3 jeux hors sujet ; « concours » : 79 jeux, aucun sur les concours d'écoles en titre (10 premiers lus). Catalogue data ESR : aucun identifiant pertinent. **Aucune source ouverte trouvée.**

### 8. Autres sources hors Parcoursup et MonMaster

- **SISE 3b** est la meilleure source ouverte pour DU (agrégés), diplômes d'établissement, grade licence/master des grands établissements, ENS, IEP, ingénieurs publics.
- **Atlas détail 3d** recense les écoles privées (commerce, art, architecture, vétérinaires) par UAI et degré d'études, sans diplôme.
- **Onisep 1a/1b/1d** recense les formations d'école (bachelors, MSc, mastères spécialisés, visés, CTI) par UAI de lieu.
- **Culture** (`5af1210ab595080488bcde6b`, fr-lo, 2025-08-27) : CSV 27 226 o, 114 lignes ; champs `Régions`, `Domaines` (arts plastiques 52, architecture 20, musique-danse 16, théâtre 11...), `Établissements (Sièges et Sites)`, adresse, site, géoloc. **Pas d'UAI**. Le jeu « Liste des diplômes de l'enseignement supérieur Culture » (`536998f0a3a729239d2050d1`) date de 2014 (ODT).
- **MonCompteFormation, offre** (CDC `moncompteformation_catalogueformation`, Licence Ouverte v2.0, 2026-11-13, 210 466) : `code_rncp`, `code_certifinfo`, `type_referentiel`, `intitule_certification`, `siret`, `code_rome_1..5`, `code_formacode_1..5`, `frais_ttc_*`, `nombre_heures_*`. Formation continue surtout, mais porte des certifications RNCP de niveau 6-7 (non quantifié).
- **BCN** : non ouvert à ma lecture (site 503 le 16/11). Le libellé BCN « V_Formation_Diplôme » est disponible via la table de passage Onisep 1g. Copie ancienne : `59a0264ac751df73a78030e1` (Agriculture, 2017, `notspecified`, CSV 25 Mo).
- **Agriculture, vétérinaires, architecture** : pas de jeu dédié trouvé sur data.gouv (« enseignement supérieur agricole » : 0 ; « écoles nationales supérieures d'architecture » : 0 ; « écoles vétérinaires » : 0) ; couverts partiellement par 3d et Onisep.
- **data.education.gouv.fr** : catalogue Opendatasoft rend HTTP 401 à ma requête ; non vérifié (InserJeunes CFA y est, via data.gouv `60b5b0ed2571d1002e2fcb3e`, lov2).

## 3. Clés de jointure observées

- UAI : Onisep 1a/1c, SISE 3a/3b, Atlas 3d, InserSup (`etablissement`), principaux établissements, Parcoursup, TMM.
- Code diplôme SISE : 3b `diplom` = InserSup `diplome` (vérifié sur un cas).
- INF FRESQ : InserSup `inf` seulement parmi les jeux lus.
- RNCP : RNCP, Onisep 1b et 1g, CPF.
- Code scolarité (BCN) : Onisep 1b, 1d, 1g.
- Certif Info : Onisep 1g, CPF.
- Idéo FOR.x : Onisep 1a, 1b, 1d, 1e, 1g.
- ROME : ROME 4.0, RNCP (fichier Rome), Onisep 1e/1f, CPF.
- Absente des jeux lus : une clé directe Onisep FOR.x vers code SISE `diplom` (supposé passer par code scolarité ou libellé, non vérifié).

## 4. Ajout de Claudette 2 (16/11)

- **DARES Métiers en 2030** : une copie est déjà au dépôt de référence, `data/processed/dares_metiers_2030.json` (1 049 lignes
  FAP x région, rapport DARES de 2022, collecteur `src/collect/dares_metiers_2030.py` de l'époque du v1). Licence écrite
  « Etalab 2.0 » dans le collecteur, **non revérifiée** (la page DARES rend un captcha). Non branchée à la base : aucun
  fait métier n'en vient (`mesure_base.json`). Passage FAP vers ROME nécessaire, à sourcer.
- **Calendrier Parcoursup 2027** : ouverture du catalogue le jeudi 17/12/2026, inscriptions le lundi 18/01/2027 (PDF du
  ministère, `parcoursup.gouv.fr/.../2026-10/calendrier-parcoursup-2027-805.pdf`, ouvert et lu le 16/11, page 2 :
  « JEUDI 17 DÉCEMBRE 2026, Ouverture de la carte des formations 2027 », « DU LUNDI 18 JANVIER AU JEUDI 11 MARS 2027 »).
