# Sonde : poursuites d'études des BTS dans les jeux ouverts Onisep

Sonde du 27/10/2026, gratuite, en lecture seule pour le dépôt `~/projets/OrientIA-wt-couv` (aucune écriture, aucune commande git, aucun appel de modèle, aucun pytest). Dossier de travail : `/tmp/claude-1000/-home-matteo-linux-projets/812a0fe3-4acb-4776-aec4-38473ed584a8/scratchpad/l1/onisep` (noté `$W` ci-dessous). Les téléchargements sont dans `$W/dl/<un dossier par fichier>/`, les scripts dans `$W/scripts/`, tous lancés avec `python3 -I` depuis `$W`.

## 0. Réserve principale : les fichiers à jour n'ont pas pu être téléchargés

- `api.opendata.onisep.fr`, `opendata.onisep.fr` et `www.onisep.fr` répondent **403** à cette machine le 27/10/2026, en curl comme en `urllib` Python par défaut (mesure : `curl -s -o /dev/null -w '%{http_code}'` sur 4 URL, et `scripts/dl.py` qui lève `HTTP Error 403`). Même le zip des fiches métiers, téléchargé avec succès le 05/10 selon `data/reference/sources_officielles.json`, rend 403. WebFetch rend aussi 403. Le dépôt a déjà noté ce blocage (`docs/cerveau/etape4/CONTRAT-etape4.md:321`, « Onisep inaccessible (403) », 26/09).
- Le lien data.gouv (`/api/1/datasets/r/<id>`) redirige en 302 vers la même URL Onisep ; l'API tabulaire de data.gouv rend 404 pour ces ressources (non indexées) ; aucun miroir sur data.education.gouv.fr ni sur data.enseignementsup-recherche.gouv.fr (recherche catalogue « onisep » : 0 jeu pertinent). Le navigateur Chrome connecté n'était pas disponible (extension non connectée). Je n'ai pas contourné le filtre (pas d'usurpation d'agent utilisateur).
- **Toutes les mesures ci-dessous portent donc sur des copies archivées par la Wayback Machine**, téléchargées via `https://web.archive.org/web/<horodatage>id_/<URL Onisep>` :
  - Idéo-Fiches formations : seule copie archivée, celle du **14/07/2021** (fichier XML interne daté du 28/06/2021). Requête CDX : `web.archive.org/cdx/search/cdx?url=api.opendata.onisep.fr/downloads/5fe07a9ecc960/5fe07a9ecc960.zip`.
  - Idéo-Formations initiales en France : CSV archivé le **10/09/2024**.
- Ce qui vaut pour la version courante (27/10/2026) est donc **supposé** à partir de ces copies, sauf mention contraire. Le relevé le plus récent de la structure des poursuites est indirect : le code public de `mission-apprentissage/c-est-qui-le-pro` (`server/src/jobs/formations/importIdeoFichesFormations.ts`, dernier commit le 22/04/2025, lu via `gh api`) lit encore `poursuites_etudes.poursuite_etudes.formation_poursuite_Etudes` et doit **joindre chaque poursuite par son libellé** au jeu Formations initiales pour obtenir l'identifiant FOR (il journalise « La formation de poursuite d'étude ... n'existe pas » quand le libellé ne joint pas). Cela suggère qu'en avril 2025 les poursuites étaient toujours des libellés sans identifiant (supposé, non mesuré sur le fichier de 2025).

## 1. Les jeux officiels

Métadonnées lues par l'API data.gouv le 27/10/2026 (`curl https://www.data.gouv.fr/api/1/datasets/<slug>/`, sauvegardées dans `$W/api/`).

| | Idéo-Formations initiales en France | Idéo-Fiches formations |
|---|---|---|
| Page | https://www.data.gouv.fr/datasets/ideo-formations-initiales-en-france | https://www.data.gouv.fr/datasets/ideo-fiches-formations |
| Page producteur | https://opendata.onisep.fr/data/5fa591127f501/2-ideo-formations-initiales-en-france.htm | https://opendata.onisep.fr/data/5fe07a9ecc960/... (403, non lue) |
| Producteur | Onisep | Onisep |
| Licence (champ `license` de l'API) | `odc-odbl` (ODbL) | `odc-odbl` (ODbL) |
| Dernière mise à jour (`last_update`) | 2026-10-27T00:00:09 | 2026-10-27T00:00:04 |
| Formats | json, csv, ods, xml, xlsx | zip contenant un XML |
| URL CSV / zip | https://api.opendata.onisep.fr/downloads/5fa591127f501/5fa591127f501.csv | https://api.opendata.onisep.fr/downloads/5fe07a9ecc960/5fe07a9ecc960.zip |
| Périmètre (description) | toutes les formations du secondaire au supérieur, « sur 14 colonnes » ; avertissement du 20/01/2026 : changement de structure | formations ayant au moins un lien avec un métier du référentiel métiers Onisep ; périmètre « plus restreint » que Formations initiales |
| Poursuites d'études | **aucune colonne** (14 colonnes listées, voir 2) | **oui** : balises `poursuites_etudes` et `descriptif_poursuite_etudes` |

La question posée visait Formations initiales ; la mesure montre que **c'est Idéo-Fiches formations qui porte les poursuites**, pas Formations initiales.

Fichiers téléchargés (taille, sha256 du flux, mesurés par `scripts/dl.py`) :

| Fichier | Source archivée | Octets | sha256 |
|---|---|---|---|
| `dl/fiches_zip_wb2021/fiches_formations.zip` | Wayback 20210714162639 | 1 146 633 | `a1712b5a58ea603e4440e318af3d6b765a568558313219aae3b026ad3b031752` |
| `dl/fiches_xml_wb2021/Onisep_Ideo_Fiches_Formations_28062021.xml` (extrait du zip) | idem | 12 354 858 | `360bd504ebc0afb6b635b48482042bffc79f6ceea79e6ef08d22574aeb98d336` (`sha256sum`) |
| `dl/fi_csv_wb2024/formations_initiales.csv` | Wayback 20240910041055 | 2 330 629 | `68f09d686ef4283183519393185972dd1d153ba64b79c66e5919dff05bfaebe3` |
| `dl/fi_json_wb2025/formations_initiales.json` | Wayback 20250212195729 | 1 048 576 | `82a9e6bd...` : **tronqué** (JSON invalide à l'octet 1 048 563, mesure `json.load`), écarté |

Le CSV 2024 compte 5 763 lignes, toutes à 14 colonnes (mesure `csv.reader`). Sa complétude par rapport au fichier servi en 2024 n'est pas vérifiable : non mesuré.

## 2. Schéma

**Idéo-Formations initiales (CSV archivé 2024)**, en-tête exact : `code NSF ; code scolarité ; sigle type formation ; libellé type formation ; libellé formation principal ; sigle formation ; durée ; niveau de sortie indicatif ; code RNCP ; niveau de certification ; libellé niveau de certification ; tutelle ; URL et ID Onisep ; domaine/sous-domaine`. Aucun champ de poursuite. L'identifiant FOR est en fin d'URL (`.../formation/slug/FOR.2029`). La description data.gouv du 27/10/2026 énumère toujours 14 colonnes du même contenu ; l'effet du changement de structure du 20/01/2026 n'est pas mesuré.

**Idéo-Fiches formations (XML 28/06/2021)**, comptage des balises par `iterparse` : 2 291 `formation`. Champs par formation (chacun présent 2 291 fois) : `identifiant` (FOR.xxx), `code_scolarite`, `libelle_complet`, `sigle`, `libelle_generique`, `libelle_specifique`, `type_option`, `type_Formation` (`type_formation_sigle`, `type_formation_libelle_court`, `type_formation_libelle`), `duree_formation`, `descriptif_format_court`, `descriptif_acces`, `url`, `nsf_discipline`, `nsf_fonction`, `niveau_certification`, `niveau_etudes` (`id` REF.xxx, `libelle`), `niv_code`, `annee_premiere_session`, `annee_derniere_session`, `nature_certificat`, `attendus`, `element_enseignement`, `sous_tutelle`, **`descriptif_poursuite_etudes`**, **`poursuites_etudes`**, `metiers_formation` (`metier` : `id` MET.xxx, `libelle`, `synonymes`), `publications`, `sources_numeriques`, `sous_domaines_web`, `creation_date`, `modification_date`.

Champs de poursuite, forme exacte :

```xml
<descriptif_poursuite_etudes> <p>texte HTML libre</p> </descriptif_poursuite_etudes>
<poursuites_etudes>
  <poursuite_etudes>
    <type_Poursuite>poursuite d'études conditionnelle</type_Poursuite>
    <formation_poursuite_Etudes>licence mention gestion</formation_poursuite_Etudes>
    ...
  </poursuite_etudes>
</poursuites_etudes>
```

- `formation_poursuite_Etudes` est un **libellé seul, sans identifiant FOR ni code** (2 094 occurrences dans tout le fichier, aucun attribut).
- `type_Poursuite` : 469 occurrences dans tout le fichier ; pour les BTS, 100 blocs « poursuite d'études conditionnelle » et 6 sans type (`scripts/etape3.py`).
- `descriptif_poursuite_etudes` : texte HTML rédactionnel, souvent plus général que la liste.

## 3. Les BTS dans Idéo-Fiches formations (2021)

Mesure : `python3 -I scripts/etape3.py dl/fiches_xml_wb2021/Onisep_Ideo_Fiches_Formations_28062021.xml etape3_bts_fiches2021.json`.

- Formations de type BTS ou BTSA (`type_formation_sigle`) : **110** (94 BTS, 16 BTSA). Pour comparaison, le CSV Formations initiales 2024 en compte 125 (104 BTS, 21 BTSA).
- Avec au moins une poursuite listée : **101 sur 110** (91,8 %). Avec un `descriptif_poursuite_etudes` non vide : 103.
- Les 9 sans liste : prothésiste dentaire, analyses de biologie médicale, support à l'action managériale, management opérationnel de la sécurité, génie des équipements agricoles, métiers de la mode vêtements, métiers de la mode chaussure et maroquinerie, FED option A, FED option C.
- Distribution du nombre de poursuites par BTS (nombre : effectif) : 0:9, 1:21, 2:13, 3:10, 4:8, 5:9, 6:6, 7:5, 8:7, 9:5, 10:1, 11:1, 12:2, 13:1, 14:1, 15:1, 16:1, 18:2, 19:2, 21:1, 25:2, 26:2. Parmi les 101 renseignés : minimum 1, médiane 4, maximum 26, total **626 citations** (260 libellés distincts, `scripts/etape5.py`).

Cinq exemples complets (identifiant, libellé, poursuites listées telles quelles) :

1. **FOR.1054 BTS Comptabilité et gestion** (4) : Diplôme de comptabilité et de gestion ; Diplôme du programme grande école de l'EM Normandie ; Diplôme supérieur en marketing, commerce et gestion (EGC) ; licence mention gestion.
2. **FOR.2317 BTS Management commercial opérationnel** (5) : Responsable en marketing, commercialisation et gestion (EGC) ; Responsable de développement commercial (réseau Négoventis) ; Responsable de la distribution (réseau Négoventis) ; licence pro mention management des activités commerciales ; licence pro mention commercialisation de produits et services.
3. **FOR.5987 BTS Services informatiques aux organisations option A** (13) : Concepteur de systèmes d'information ; Classe préparatoire ATS ingénierie industrielle ; Expert en informatique et systèmes d'information (SUPINFO) ; idem (EPSI) ; Responsable en ingénierie systèmes et réseaux (CESI) ; ARCHIVE Manager en systèmes d'information (CESI) ; Concepteur en architecture informatique ; Administrateur(trice) systèmes, réseaux et bases de données ; Chef(fe) de projet logiciel et réseau ; Administrateur(trice) système, réseau et sécurité ; Chef de projet en système d'information (ESIMED) ; licence pro mention métiers de l'informatique : administration et sécurité des systèmes et des réseaux ; licence pro mention métiers des réseaux informatiques et télécommunications.
4. **FOR.3338 BTSA Aménagements paysagers** (6) : Diplôme de l'école supérieure d'architecture des jardins ; CS Arboriste élagueur ; diplôme d'ingénieur de l'Institut national supérieur des sciences agronomiques, agroalimentaires, horticoles et du paysage spécialité paysage ; diplôme d'ingénieur de l'Institut supérieur d'agriculture Yncréa Hauts-de-France spécialité paysage ; licence pro mention aménagement paysager : conception, gestion, entretien ; Classe préparatoire ATS Métiers de l'horticulture et du paysage.
5. **FOR.262 BTS Diététique** (2) : Classe préparatoire ATS ingénierie industrielle ; licence pro mention métiers de la santé : nutrition, alimentation.

Lecture qualitative (jugement à la lecture, non chiffré) : les listes sont **partielles et éditoriales**. Exemple 1 : la liste du BTS CG ne cite aucune licence pro alors que son descriptif texte les nomme en premier ; elle cite deux écoles privées précises. Des entrées archivées subsistent (2 citations préfixées « ARCHIVE », mesure `etape5.py`), et 2 citations sont vides.

## 4. Appariement aux spécialités BTS de Parcoursup 2025

Source OrientAI : `data/raw/parcoursup_2025.csv` (`fili` = BTS, 5 351 lignes) et `data/raw/parcoursup_apprentissage_2025.csv` (`fili` = 1_BTS, 9 547 lignes), colonne `fil_lib_voe_acc`. Total **14 898 formations**, 232 libellés distincts, **117 spécialités** après normalisation (fusion de « X » et « X - en apprentissage »).

Normalisation (`scripts/norm.py`) : NFKD, majuscules sans accents, mots alphanumériques, mots vides retirés (DE, DU, DES, LA, LE, LES, ET, EN, POUR, SUR, OPTION, SPECIALITE, BTS, BTSA, MARITIME...), « en apprentissage » et « (1ère année commune) » retirés, lettre d'option retirée (« Option A : Y » et « option A Y » donnent la même clé). Variante v2 (`toks2`) : pluriels (S ou X final retiré), « audio-visuel » collé, abréviations « opt », « techn. », « exploit. » développées. Classes : A clé identique ; B clé Parcoursup strictement incluse dans une ou plusieurs clés Onisep (Parcoursup générique, Onisep par option) ; C une seule clé Onisep strictement incluse dans la clé Parcoursup ; D rien.

Mesures : `scripts/etape4b.py` (normalisation v1, sortie `etape4_classes.json`) et `scripts/etape4c.py` (v2, sortie `etape4_classes_v2.json`).

| Cible Onisep | Norm. | A exact | B Psup dans Onisep | C Onisep dans Psup | D non apparié |
|---|---|---|---|---|---|
| Fiches formations 2021 (110 BTS) | v1 | 64 spé. / 10 914 form. (73,3 %) | 8 / 1 336 (9,0 %) | 14 / 759 (5,1 %) | 31 / 1 889 (12,7 %) |
| Fiches formations 2021 | **v2** | **71 / 11 403 (76,5 %)** | **8 / 1 336 (9,0 %)** | **15 / 753 (5,1 %)** | **23 / 1 406 (9,4 %)** |
| Formations initiales 2024 (124 clés) | v1 | 86 / 12 523 (84,1 %) | 6 / 1 143 (7,7 %) | 10 / 577 (3,9 %) | 15 / 655 (4,4 %) |
| Formations initiales 2024 | **v2** | **97 / 13 100 (87,9 %)** | **7 / 1 153 (7,7 %)** | **9 / 483 (3,2 %)** | **4 / 162 (1,1 %)** |

Vérification des classes B et C (relecture de chaque paire, jugement manuel) : en v1, une paire C est fausse (« Fluide, énergie, domotique - option C » vers « BTS Bâtiment », 94 formations) ; v2 la corrige (appariement exact à FED option C). En v2, les 8 paires B sont justes (SIO, MHR, CPRP, esthétique, traitement des matériaux vers leurs options ; banque, biologie médicale, bioqualité) et les 15 paires C sont plausibles (BTSA technico-commercial générique pour ses spécialités, ACSE pour ses options territoires, BTS rénovés : diététique vers « diététique et nutrition », biotechnologies, bioanalyses).

Bilan sur la source qui porte les poursuites (Fiches formations 2021, v2, A+B+C) : **94 spécialités sur 117, 13 492 formations Parcoursup sur 14 898 (90,6 %)**. La classe B pose une question de conception : une spécialité Parcoursup sans option (SIO, MHR...) renvoie à 2 ou 3 fiches Onisep, donc à l'union de leurs poursuites.

Non appariées les plus fréquentes, Fiches 2021 v2 (formations Parcoursup) : CIEL option A informatique et réseaux 458 ; services et prestations des secteurs sanitaire et social 286 ; collaborateur juriste notarial 145 ; métiers de l'élevage 86 ; agronomie et cultures durables 65 ; métiers de la coiffure 64 ; BioQUALIM aliments et processus technologiques 61 ; développement et animation de projets territoriaux 56 ; métiers du végétal 49 ; audiovisuel option techniques d'ingénierie 26 ; maintenance des systèmes option D 18 ; motorisations toutes énergies 16. Deux causes, lues sur les libellés : (a) BTS créés ou rebaptisés après 2021 (CIEL remplace « systèmes numériques », présent dans la fiche 2021 sous FOR.5991 et FOR.6109 ; BioQUALIM, élevage, agronomie, végétal), ce que la version courante corrigerait sans doute (supposé) ; (b) BTS anciens absents du périmètre Fiches 2021 (SP3S, CJN, coiffure), car sans lien métier ou non publiés à cette date (supposé). Contre Formations initiales 2024 v2, il ne reste que 4 spécialités non appariées (élevage 86, projets territoriaux 56, construction et aménagement de véhicules 12, orthoprothésiste 8).

## 5. Vers quoi pointent les poursuites citées

Mesure : `python3 -I scripts/etape5.py etape3_bts_fiches2021.json dl/fi_csv_wb2024/formations_initiales.csv etape5_poursuites.json`. On essaie d'abord de résoudre chaque libellé de poursuite vers une fiche du CSV Formations initiales 2024 par égalité de libellé (même méthode que c-est-qui-le-pro), puis on classe par type (type Onisep si résolu, sinon mots-clés du libellé).

- Résolution vers un identifiant FOR : **483 citations sur 626 (77,2 %) par libellé exact**, **502 (80,2 %) après normalisation** (casse, accents, espaces) ; 0 libellé ambigu (un seul FOR par libellé résolu). Attention : la fiche date de 2021 et le CSV de 2024 ; cet écart joue sans doute contre la résolution (supposé).
- Répartition des 626 citations par type :

| Type de poursuite | Citations | Part | Présent dans Parcoursup 2025 ? (`fili` / `form_lib_voe_acc`) |
|---|---|---|---|
| licence professionnelle | 259 | 41,4 % | marginal : 33 formations « LP - ... » (30 + 3 en apprentissage) ; 11 des 96 mentions LP citées se retrouvent dans un libellé LP de Parcoursup (sous-chaîne normalisée) |
| diplôme d'ingénieur (cycle, admission parallèle) | 208 | 33,2 % | type présent (« Ecole d'Ingénieur », 585 formations post-bac), mais pas le cycle ingénieur ni la spécialité citée ; admission parallèle hors Parcoursup (supposé) |
| classe préparatoire ATS | 61 | 9,7 % | **absent** : 0 ligne contenant « ATS » dans `fil_lib_voe_acc` ou `lib_for_voe_ins` |
| titres et diplômes d'école non résolus (CESI, EPSI, Négoventis, EGC...) | 39 | 6,2 % | hors (lecture des libellés ; 2 citations vides comprises) |
| formation d'école spécialisée (résolue) | 26 | 4,2 % | hors |
| école de commerce | 9 | 1,4 % | type présent (256) |
| licence (L3) | 8 | 1,3 % | type présent (licences en L1), entrée en L3 hors Parcoursup (supposé) |
| certificat de spécialisation | 4 | 0,6 % | présent (369 + 645) |
| BP, DEJEPS, BTS, DU, DSAA, titre professionnel, DCG, DE | 12 | 1,9 % | présents : BTS 2, DEJEPS 2, DU 1, DCG 1, DE 1 ; absents : BP 3, DSAA 1, TP 1 |

- **Part qui pointe vers un type présent dans Parcoursup 2025** : 495 sur 626 (79,1 %) en comptant les licences pro ; **236 sur 626 (37,7 %) sans elles**, et ce sont presque toutes des entrées en cours de cursus (cycle ingénieur, L3) que Parcoursup ne porte pas comme telles. Part qui pointe **hors** de nos jeux : 131 sur 626 (20,9 %), soit ATS 61, titres et écoles 65, BP, DSAA, TP 5.
- MonMaster : **0 citation** de type master (classement de `etape5.py`), donc non concerné.

## 6. Conclusion (5 lignes)

1. Oui pour la présence : Idéo-Fiches formations (ODbL, XML, mise à jour du 27/10/2026), pas Formations initiales, porte une liste `formation_poursuite_Etudes` pour 101 BTS sur 110 en 2021 (médiane 4, maximum 26).
2. Non pour l'identifiant : les poursuites sont des libellés sans FOR. On les résout par libellé exact vers Formations initiales dans 77 % des cas (80 % normalisé), et le code public de c-est-qui-le-pro montre que la jointure par libellé était encore nécessaire en avril 2025 (supposé pour 2026).
3. L'appariement BTS est facile : 90,6 % des formations Parcoursup 2025 rejoignent une fiche 2021 (A+B+C, v2), 98,9 % contre Formations initiales 2024 ; les manques viennent des BTS rénovés après 2021.
4. Ce que pointent les poursuites est surtout hors de nos jeux : 41 % de licences pro (33 formations seulement dans Parcoursup), 33 % de cycles ingénieurs, 10 % de prépas ATS absentes de Parcoursup, et les listes sont partielles et éditoriales (le BTS CG ne cite aucune licence pro).
5. Travail restant : obtenir le zip courant (Onisep bloque cette machine en 403 : téléchargement manuel par Matteo ou depuis un autre réseau), remesurer couverture et forme sur le fichier 2026, joindre libellé vers FOR via Formations initiales, regrouper par option, et décider s'il faut des fiches cibles (LP, ATS, cycles ingénieurs) ou une simple mention sourcée « Onisep cite ».

## Annexe : fichiers produits

- `$W/scripts/` : `dl.py`, `norm.py`, `etape3.py`, `etape4.py`, `etape4b.py`, `etape4c.py`, `etape5.py`
- `$W/etape3_bts_fiches2021.json` (110 BTS avec poursuites), `$W/etape4_classes.json`, `$W/etape4_classes_v2.json`, `$W/etape5_poursuites.json`
- `$W/api/*.json` (métadonnées data.gouv), `$W/ext/importIdeoFichesFormations.ts` (code c-est-qui-le-pro, lu via `gh api`)
