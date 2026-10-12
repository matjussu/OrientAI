# Données ouvertes nationales sur l'accès aux études de santé (PASS, LAS, MMOPK)

Inventaire vérifié le 10/10/2026 pour OrientAI. Tout ce qui est marqué « vérifié » a été ouvert ou interrogé par moi ce jour ; le reste est marqué « non vérifié ». Les fichiers téléchargés sont dans ce dossier, empreintes en fin de document.

Périmètre de référence (nos fiches) : jeu `fr-esr-parcoursup` session 2025, 800 fiches (287 `PASS` + 513 `Licence_Las`), 134 libellés d'établissement, 135 UAI distincts. Mesuré par l'API le 10/10/2026, extrait dans `temoin_parcoursup2025_fiches_pass_las.csv`.

## 1. Tableau des sources

| # | Source | Éditeur | Millésime des données | Licence | Granularité | Ce que ça permet de dire | Couverture de nos 800 fiches |
|---|---|---|---|---|---|---|---|
| A | SISE, jeu « Principaux diplômes et formations préparés » (extrait PASS, LAS par mention, 2e année MMOPK) | MESR-SIES | inscrits 2006-07 à 2024-25 (jeu modifié le 07/11/2025) | Licence Ouverte v2.0 (Etalab) | université (UAI, id Paysage) x diplôme x intitulé | effectif PASS par université ; effectif L.AS par mention de licence et par année (L1, L2, L3) ; inscrits en 2e année de médecine, pharmacie, odontologie, maïeutique, kiné (diplôme d'État isolé) par université | appariement direct par UAI : 174/287 PASS et 337/513 LAS ; le reste demande une table UAI antenne vers université (non faite) |
| B | SISE, jeu « Effectifs d'étudiants inscrits » (extrait PASS, LAS, 2e année santé) | MESR-SIES | 2017-18 à 2024-25 (modifié le 12/11/2025) | Licence Ouverte v2.0 (Etalab) | université x diplôme x grande discipline | idem A, plus nouveaux bacheliers et grande discipline de la LAS ; mais la 2e année santé y mélange MMOP et paramédical | même appariement que A |
| C | Arrêté du 13/09/2021, objectifs nationaux pluriannuels (ONP) 2021-2025, annexes I à IV | Ministères Santé et ESR, JORF n°0217 du 17/09/2021 | période 2021-2025 (cumul sur 5 ans) | texte réglementaire publié au JO ; conditions de réutilisation de Légifrance non lues (non vérifié). Supposé librement réutilisable comme document réglementaire, à confirmer | université (et établissement de formation pour la maïeutique) x filière MMOP | « l'université X s'est engagée à former au moins N médecins/pharmaciens/dentistes/sages-femmes sur 2021-2025 » | université de rattachement de toutes les fiches PASS publiques ; les LAS d'universités sans UFR santé passent par l'université conventionnée (art. 3 de l'arrêté) |
| D | Note Flash SIES 2025-31, tableaux xlsx | MESR-SIES | cohortes néo-bacheliers 2020 à 2022, session 2024 | Licence Ouverte v2.0 (lien Etalab sur la page) | national | taux de passage en 2e année MMOPK en 1 ou 2 ans (PASS 47,5 %, LAS 25,7 %), par majeure de LAS, par mention au bac, origine sociale | national seulement, 0 fiche au niveau formation |
| E | DREES, enquête Écoles 2024 et séries longues 1966-2024 | DREES | année 2024 (publié le 31/10/2025) ; séries mises à jour le 29/05/2026 | Licence Ouverte v2.0 (Etalab) | région (et national) | kiné et sages-femmes : inscrits en 1re année par région, places financées, nombre entré via PASS/LAS (kiné : 856 ; sages-femmes : 421) | régional seulement |
| F | Cour des comptes, « L'accès aux études de santé. Quatre ans après la réforme », décembre 2024 | Cour des comptes | données 2019 à 2023 | reproduction autorisée avec citation de la source et sans altération (mentions légales, recopiées en section 3) | national ; une annexe par université (médecine uniquement) | chiffres clés, objectifs d'admission en 2e année de médecine par université (tableau 21, p. 135) | médecine seulement, PDF non structuré |
| G | Avis CRSA Bretagne (10/12/2025) et Grand Est (24/11/2025) sur les objectifs 2026-2030 | ARS Bretagne, ARS Grand Est | 2026-2030 (propositions) | non vérifié (aucune mention de licence lue dans les PDF) | région | objectifs régionaux 2026-2030 proposés (Bretagne : médecine 2 675, pharmacie 625, odontologie 630, maïeutique 246 sur 5 ans) | 2 régions sur 18 |
| H | Arrêté du 7 mai 2026 (JO du 14/05/2026, NOR SFHH2612939A) | Ministères Armées, Santé, ESR | règle, pas de données | texte officiel | aucune | les propositions d'objectifs par université deviennent des « seuils minimaux » | sans objet |
| I | Onisep Idéo (formations initiales, actions de formation régionales) | Onisep | mis à jour le 09/10/2026 | ODbL (fiche data.gouv) ; contenus éditoriaux du site sous autorisation préalable | type de formation ; offre par établissement (XML LHEO par région) | existence d'un PASS ou d'une LAS par établissement, libellé du parcours (« LAS option accès santé », L1/L2) ; aucune capacité | recoupe nos fiches Parcoursup, n'apporte pas de chiffre |
| J | DREES, projections des effectifs de médecins à l'horizon 2070 | DREES | publié le 06/10/2026 | non lu (champ licence vide dans l'API) | national et ancienne région | hypothèse tendancielle de 12 200 entrées annuelles en 2e année de médecine | aucune au niveau formation |

## 2. Ce qui donne des chiffres par université ou par formation

### A. SISE « diplômes préparés » (le plus riche)

- Jeu : https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-principaux-diplomes-et-formations-prepares-etablissements-publics/ (API v2.1, 531 062 enregistrements, licence lue dans les métadonnées : « Licence Ouverte v2.0 (Etalab) »).
- Fichier : `sise_diplomes_prepares_pass_las_mmopk2_par_etab_2006-07_a_2024-25.csv` (6 390 lignes). Filtre : `diplome in (SANTE_PASS, LIC_L_LAS, LIC_L_LSPS)` ou (niveau BAC+2 et type de diplôme = DE docteur en médecine, pharmacie, chirurgie dentaire, maïeutique, DE sage-femme, DE masseur-kinésithérapeute).
- Totaux nationaux 2024-25 mesurés sur le fichier : PASS 25 439 inscrits dans 32 établissements ; LAS 27 640 inscrits (L1 à L3), 83 mentions de licence distinctes, 64 établissements ; 2e année (BAC+2) : médecine 11 566, pharmacie 3 980, odontologie 1 546, maïeutique 810 + 259 (deux intitulés), kiné 2 819 (26 universités seulement : la plupart des IFMK ne sont pas dans SISE).
- Pour un lycéen : « à Clermont, 541 inscrits en PASS et 350 en L1 LAS en 2024-25 ; 271 inscrits en 2e année de médecine, 120 en pharmacie, 82 en odontologie ». Rapport inscrits en 2e année sur inscrits en 1re année = ordre de grandeur de la sélectivité locale.
- Limites, mesurées : ce sont des **inscrits**, pas des admis ni des capacités ; redoublants inclus. Contrôle de vraisemblance : Lille, 814 inscrits en 2e année de médecine en 2024-25 contre un objectif d'admission de 2 823 sur 5 ans (565 par an, Cour des comptes tableau 21) : l'écart n'est pas expliqué, à vérifier avant tout usage comme « places ». Établissements publics seulement (Institut catholique de Lille absent). La LAS est rattachée à l'université porteuse ; pas de lien direct à la fiche Parcoursup (pas de code formation Parcoursup dans SISE).
- Couverture de nos fiches (appariement direct par UAI, script dans ce rapport, 2024-25) : PASS 174/287, LAS 337/513. Non appariés surtout par UAI différents (antennes, pôles, composantes) : Université de Brest (24 fiches), Antilles pôle Martinique (19), Saint-Étienne (19), Sorbonne Paris Nord Bobigny (15), Paris-Saclay campus d'Orsay (14), Montpellier antenne de Nîmes (11). Une table de correspondance relèverait la couverture ; non mesuré.

### B. SISE « effectifs d'étudiants inscrits »

- Jeu : https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-sise-effectifs-d-etudiants-inscrits-esr-public/ (2 814 149 enregistrements, Licence Ouverte v2.0).
- Fichier : `sise_effectifs_pass_las_mop2_par_etab_2017-18_a_2024-25.csv`.
- Apport propre : nouveaux bacheliers (PASS 2024-25 : 23 223 sur 25 439 ; L1 LAS : 12 419 sur 14 880) et grande discipline de la LAS (sciences de la vie 10 006, sciences fondamentales 4 182, SHS 3 612, STAPS 3 010, droit 2 549...).
- **Défaut mesuré** : la 2e année santé y est « Autres formations de santé, BAC+2 » ventilée par discipline (Médecine, Odontologie, Pharmacie), qui inclut des diplômes paramédicaux (orthophonie, orthoptie, préparateur en pharmacie...). Exemple Lille médecine : 980 ici contre 814 dans le jeu A. La maïeutique n'y est pas isolée (secteurs santé présents : Médecine, Odontologie, Pharmacie, Pluridisciplinaire santé). Utiliser A pour la 2e année.

### C. ONP 2021-2025 par université (arrêté du 13/09/2021)

- URL : https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000044053576 (curl rend 403 ; lu dans le navigateur).
- Fichiers : `onp_2021-2025_extraction_brute_legifrance.txt` (extraction des 4 tableaux HTML, cellules fusionnées notées `{rsN}`) et `onp_2021-2025_par_universite_arrete_13-09-2021.csv` (normalisé : filière, ARS, université, établissement de formation, objectif, seuil min, seuil max, note).
- Contrôles : l'empreinte sha256 de l'extraction calculée dans la page (9 876 octets, 163 lignes, début d86e8ca5a3f0) est identique à celle du fichier ; la somme des objectifs par ligne égale le TOTAL de chaque annexe (médecine 51 505, pharmacie 17 065, odontologie 7 265, maïeutique 5 220).
- Limites : objectifs cumulés sur 5 ans (diviser par 5 donne un ordre de grandeur annuel, pas la capacité votée d'une année) ; regroupements (Île-de-France pharmacie et odontologie en un seul bloc de 3 000 et 825 ; Brest et Rennes en pharmacie ; Aix-Marseille et Côte d'Azur en pharmacie) ; les capacités annuelles réelles sont votées par chaque université et ne figurent dans aucun jeu national trouvé.
- **ONP 2026-2030** : pas d'arrêté publié au 10/10/2026 (recherche Légifrance, voir section 4). Seuls existent l'arrêté du 7 mai 2026 (seuils minimaux) et des avis régionaux (G).

### F. Cour des comptes, tableau 21 (médecine par université)

- PDF : https://www.ccomptes.fr/sites/default/files/2024-12/20241211-Lacces-aux-%C3%A9tudes-de-sante.pdf (149 pages, téléchargé : `ccomptes_2024-12_acces_etudes_sante.pdf`).
- Annexe 12, tableau 21 (p. 135) : ONP médecine et « objectifs pluriannuels d'admission en deuxième année » par université (exemple lu : Lyon I ONP 4 345, objectif d'admission 4 692 ; Lille 2 495 et 2 823), plus l'évolution des inscrits en 2e année hors redoublants 2022/2020. Extraction texte en colonnes désordonnées : à ressaisir à la main avec relecture si on veut l'utiliser.
- Annexe 4, tableau 10 : capacités votées et admis par filière et par voie (PASS, LAS1, LAS2-3, passerelles), national, année 2022-23.

## 3. Détail des autres sources

### D. SIES Note Flash 2025-31 et ses tableaux

- Page : https://www.enseignementsup-recherche.gouv.fr/fr/parcours-et-reussite-des-etudiants-en-premiere-annee-d-etudes-de-sante-les-resultats-de-la-session-100432 ; la page porte le lien vers la Licence Ouverte v2.0 Etalab.
- Tableaux : https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2025-11/nf-sies-2025-31-tableaux-et-graphiques--38647.xlsx (téléchargé, 13 feuilles).
- Contenu utile pour un lycéen (néo-bacheliers 2022) : passage en 2e année MMOPK en un an PASS 33,75 %, LAS 19,47 % ; en un ou deux ans PASS 47,51 %, LAS 25,74 % ; par mention au bac (TB 77,0 % en un ou deux ans, sans mention 3,6 %) ; par majeure de LAS (sciences de la vie 34,8 %, AES 7 %, droit 7 %), avec la répartition des admis par filière.
- **Anomalie mesurée** dans la feuille « Numerus apertus 2021-2025 » : maïeutique 17 070 et pharmacie 5 220, alors que l'arrêté du 13/09/2021 donne pharmacie 17 065 et maïeutique 5 220 ; médecine 50 450 contre 51 505 dans l'arrêté. Libellés probablement inversés : ne pas reprendre cette feuille sans la source primaire.
- Rien par université dans la note ni dans le xlsx (recherche « universit », « établissement », « académ » dans le texte du PDF : 0 ligne pertinente).
- Plus récent : aucune note PASS/LAS session 2025. Le calendrier SIES 2026 (https://www.enseignementsup-recherche.gouv.fr/fr/calendrier-2026-des-publications-statistiques-du-sies-100795) compte 213 lignes, 0 contenant « santé », alors que le même filtre trouve « licence » (3) et « Parcoursup » (8). Il annonce « Parcoursup 2026 : propositions et admissions » le 27/10/2026 et « Les effectifs étudiants en 2025-2026 » en décembre 2026 (donc SISE 2025-26 attendu fin 2026).

### E. DREES, formation aux professions de santé (kiné, sages-femmes)

- Jeu : https://data.drees.solidarites-sante.gouv.fr/explore/dataset/491_la-formation-aux-professions-de-sante/ (aussi sur data.gouv : https://www.data.gouv.fr/datasets/la-formation-aux-professions-de-sante), licence lue dans l'API : « Licence Ouverte v2.0 (Etalab) ».
- Fichiers : `drees_enquete_ecoles_2024.xlsx` (feuilles Kine, SagF, Inscrits1ere, PlacesFin par région), `drees_formation_professions_sante_series_longues_1966-2024.xlsx`.
- Kiné 2024 : 2 659 admis après sélection, dont 856 entrés via PASS/LAS ; sages-femmes : 899 admis, dont 421 via PASS/LAS (tableau 1C). Inscrits en 1re année par région (ex. Île-de-France kiné 860, sages-femmes 147).
- DREES ne publie pas, dans son catalogue (265 jeux), de jeu sur l'entrée en 2e année des études médicales (DFGSM2) : requêtes « étudiants », « médecine », « numerus », « études médicales », « PASS » sans résultat pertinent. La 2e année médicale par université se lit dans SISE (A).

### F bis. Cour des comptes : chiffres clés et licence

- Chiffres de la synthèse (lus dans le PDF) : PACES 2019, 57 000 étudiants, 9 700 admis en médecine, 3 900 en pharmacie, 1 400 en odontologie, 1 000 en maïeutique ; deux ans après l'année d'accès santé, 63 % des étudiants ont perdu une année (79 % avant la réforme) ; inscription en LAS « subie dans 53 % des cas » (sondage Cour) ; 29 universités sur 36 avec UFR santé combinent PASS et LAS ; 125 M€ de subvention 2020-2024.
- Licence, recopiée des mentions légales (https://www.ccomptes.fr/fr/mentions-legales) : « la reproduction des contenus de ce site est autorisée, sous réserve du respect : de la mention explicite du site www.ccomptes.fr comme source des éléments reproduits et des mentions permettant de déterminer la nature et l'origine des documents reproduits (date, intitulé, formation juridictionnelle...) ; de l'intégrité des données ». Ce n'est pas la Licence Ouverte : citer, ne pas altérer.

### G et H. Objectifs 2026-2030

- CRSA Bretagne : https://www.bretagne.ars.sante.fr/system/files/2026-03/Avis%20ONP%20avec%20voeuVRRO-DEF.pdf (objectifs **régionaux bretons**, pas nationaux ; un moteur de recherche les présentait comme nationaux, c'est faux).
- CRSA Grand Est : https://www.grand-est.ars.sante.fr/media/145154/download (avis défavorable, sans chiffres).
- Arrêté du 7 mai 2026 : PDF du JO via https://www.fhf.fr/sites/default/files/2026-05/Arr%C3%AAt%C3%A9%20du%207%20mai%202026.pdf ; Légifrance JORFTEXT000054100954.
- Non vérifié : un bilan ONDPS 2021-2025 daté du 19/12/2025 existe d'après un moteur de recherche (https://peps.sante.gouv.fr/actu/2025/25_ondps_bilan-formation-ps-2021-2025_19122025.pdf), mais le serveur refuse la connexion (curl : délai dépassé ; WebFetch : ECONNREFUSED). Contenu inconnu.
- La page ONDPS du ministère (https://sante.gouv.fr/ministere/acteurs/instances-rattachees/ondps-observatoire-national-de-la-demographie-des-professions-de-sante/article/actualites, publiée le 15/10/2025) ne propose que des comparaisons européennes, une base internat médecine et un rapport infirmiers : aucun fichier d'objectifs ou de capacités par université.

### I. Onisep

- Idéo-Formations initiales : https://www.data.gouv.fr/datasets/ideo-formations-initiales-en-france (ODbL). Le PASS y est une fiche générique (« parcours d'accès spécifique santé », FOR.3884) ; la LAS n'y est pas une formation à part.
- Idéo-Actions de formation (exemple testé : Normandie, XML LHEO de 62 Mo dans un zip de 4,5 Mo) : 3 actions PASS et des parcours « LAS option accès santé » rattachés aux licences, L1 ou L2 ; aucune balise de capacité ou d'effectif.
- Contenus éditoriaux du site, recopiés de https://www.onisep.fr/Infos-legales : « toute reproduction et/ou communication de tout ou partie du contenu du site est soumise à autorisation préalable et expresse de l'Onisep » ; et « Les documents qui ne sont pas grevés de droits de tiers sont mis à disposition gratuitement par l'Onisep sur le site http://opendata.onisep.fr/ ». Donc : open data Idéo réutilisable (ODbL), pages éditoriales non.

### Parcoursup : rien de plus récent que ce que nous avons

- `fr-esr-parcoursup` = session 2025 (modifié le 09/03/2026), 287 PASS + 513 LAS. Aucun jeu session 2026 au 10/10/2026 ; la note Parcoursup 2026 est annoncée au 27/10/2026.

## 4. Non trouvé, avec requêtes et témoins

**Témoins positifs (l'instrument trouve ce qui existe) :**
- Catalogue ESR (217 jeux) : `where=search("parcoursup")` rend 13 jeux dont `fr-esr-parcoursup` ; `search("PACES")` rend `fr-esr-parcours-des-bacheliers-en-paces`.
- data.gouv : `q=parcoursup` rend 18 jeux dont « Parcoursup 2025 » ; `q=PACES` rend 2 jeux.
- DREES (265 jeux) : `search("formation")` rend `491_la-formation-aux-professions-de-sante`.
- Légifrance, recherche JORF sur le titre « objectifs nationaux pluriannuels », tri par date : rend l'arrêté du 13/09/2021 (connu) et celui du 7 mai 2026.
- Premier essai ESR invalide détecté : ma première requête avec `select=metas.default.title` renvoyait une erreur ODSQL, lue d'abord comme « None » partout ; corrigée avant toute conclusion.

**Requêtes sans résultat pertinent** (journal complet : `journal_requetes_catalogues.csv`, 75 requêtes avec total et identifiants rendus) :
- ESR, `where=search(...)` : « LAS » 0, « MMOP » 0, « MMOPK » 0, « numerus » 0, « apertus » 0, « DFGSM » 0, « parcours accès spécifique santé » 0, « accès spécifique santé » 0, « option santé » 0 ; « accès santé » et « licence accès santé » ne rendent que le baromètre de la science ouverte ; « santé », « médecine », « pharmacie », « maïeutique », « odontologie », « kinésithérapie », « capacités », « première année » ne rendent que SISE, Parcoursup, PACES 2017 et des jeux hors sujet. Note : la recherche ne lit que les métadonnées ; PASS et LAS existent bien **dans** les enregistrements SISE (sources A et B), invisibles au catalogue.
- data.gouv, `q=` : « PASS LAS » 0, « parcours accès spécifique santé » 0, « licence accès santé » 0, « numerus apertus » 0, « numerus clausus » 0, « numerus » 0, « apertus » 0, « MMOPK » 0, « MMOP » 0, « études de santé » 0, « ONDPS » 0, « objectifs nationaux pluriannuels » 0, « capacités d accueil santé » 0, « maïeutique » 0, « kinésithérapie » 0, « odontologie » 0 ; « PASS » et « LAS » rendent des homonymes (Pass Sport, Thales LAS).
- DREES : « numerus » 0, « études médicales » sans rapport, « PASS » sans rapport.
- Légifrance : aucun arrêté fixant les ONP 2026-2030 (même recherche que le témoin).

**Conclusions négatives, à cette date :**
1. Aucun jeu national ouvert des **capacités d'accueil votées par université** pour l'année en cours (ni MMOPK par voie PASS/LAS). Les capacités annuelles restent sur les sites des universités (notre relevé manuel) ; le national ne donne que les ONP 2021-2025 sur 5 ans (C) et un tableau 2022-23 agrégé (Cour, annexe 4).
2. Aucun jeu ouvert de **taux d'admission en 2e année par université ou par formation**. Le SIES ne publie ces taux qu'au national (D). Approche possible : rapport inscrits 2e année (A, année N+1) sur inscrits PASS + L1 LAS (A, année N), à construire et valider ; ce serait une estimation, pas une mesure officielle.
3. Aucun jeu des **mineures** proposées par PASS. Pour la LAS, la mention de licence porteuse est dans SISE (A) avec effectifs ; la liste des mineures PASS reste sur les fiches Parcoursup et les sites universitaires.
4. Aucun **ONP 2026-2030 par université** publié.

## 5. Fichiers et empreintes (sha256sum, 10/10/2026)

```
fb50fcfcf127e0ca84b372b230afdfb0665ecc4cf6a9198f225e35c7a3cca609  ccomptes_2024-12_acces_etudes_sante.pdf
5a1de0b073e5fbb4d93b8a45c6e610c4d1a77c71b659dce8651be05245affdfe  crsa_bretagne_avis_onp_2026-2030_2025-12-10.pdf
ca763f4a45fcb293f09ec904c60d79dab6ed1d1a7508e5d95ef6c11bbee573be  crsa_grand-est_avis_orp_2026-2030_2025-11-24.pdf
392cf8f612d31689c49b697b2c47abaca7c3701d991dbdae36d7c2c9d81fdd23  drees_enquete_ecoles_2024.xlsx
718d5aa6db8a2a42dc75b16dd440558a529dc0c29ee5c4394c39f7ef5a2c7db2  drees_formation_professions_sante_series_longues_1966-2024.xlsx
126f4bcb303cad571ae28a20de36c59b88837cf92b2b1fb720ae6b9d3bdbda9a  jo_2026-05-14_arrete_7mai2026_onp_seuils_minimaux.pdf
07c7ca953af2b7c57fffdf3bae96f9c405ec4c6fbae0077c854fa9553fa62aa5  journal_requetes_catalogues.csv
9b7597b93fcd40b8127eceb9abd8230989d1a2d316e4982a3d48af0ce3a952c1  nf-sies-2025-31-tableaux-et-graphiques.xlsx
d86e8ca5a3f089bb178fee7fa273b3e92a69fde01ba3436d3cab00848403b9ce  onp_2021-2025_extraction_brute_legifrance.txt
8b8fa9fdc0bae56e3daf84dce5908270727fb64e79c6c83a321b54e358daca21  onp_2021-2025_par_universite_arrete_13-09-2021.csv
1dff0a504b1cce6c8e695bd0529da275eb1b39f3ea8be3a210eab54d68346fc7  sise_diplomes_prepares_pass_las_mmopk2_par_etab_2006-07_a_2024-25.csv
eff42c52994a715bf24a05b4af3f02b62ba1bbde27c93d0e5e8f610d3495b66b  sise_effectifs_pass_las_mop2_par_etab_2017-18_a_2024-25.csv
de5415f72adacf341d9a274c66117b99a70d49e4e71d4779b00a903d513bf955  temoin_parcoursup2025_fiches_pass_las.csv
```

Volume total : 6,3 Mo. Requêtes d'export SISE (rejouables) : API `.../datasets/<id>/exports/csv` avec `select`, `where` et `group_by` décrits en section 2.
