# Accès aux études de santé : ce que publient les universités (échantillon de 10)

Collecte du 10/10/2026 pour OrientAI. Point de départ : `liens_places.json`, soit les 94 liens « Nombre de places offertes en MMOP » relevés sur les 720 fiches Parcoursup 2026 PASS et LAS.

**Méthode**
- Sources officielles uniquement : pages des universités et UFR, délibérations de CA et de CFVU, MCC. Tout site tiers (prépas privées, etc.) est signalé comme non-source.
- Chaque document qui porte un nombre est sauvé dans `univ/<slug>/` avec son sha256 (tableau Sources de chaque section).
- Les nombres sont recopiés tels que publiés, avec la ligne qui les porte. « Lecture visuelle » veut dire un PDF ou une image sans couche texte, lu à l'oeil.
- Ce qui n'a pas été lu est marqué « non vérifié ».

**Contrôles et réserves**
- Les sections 01 à 10 ont été produites par cinq sous-agents (deux universités chacun) sur une consigne commune.
- Recontrôle sur fichier local, par sondage : Brest, délibération CA 2025-48, tableau en image relu (médecine 130 / 12 / 103 / 15 / 260) ; Sorbonne, 215 et 212 retrouvés dans `sorbonne/pass-et-las.html`.
- Les autres nombres n'ont pas été recontrôlés une seconde fois.
- Ponctuation des citations : pour Poitiers, Angers et la phrase de licence de Grenoble, les demi-cadratins de la source ont été remplacés par « - » (règle de style). Ces citations sont exactes mot pour mot, pas signe pour signe.

**Vocabulaire de millésime, piège à retenir**
- Les universités ne désignent pas toutes la même année de la même façon.
- « Capacités 2026-2027 » veut dire, selon l'université, l'une de deux choses :
  - l'entrée en 2e année en septembre 2026 (Antilles, Poitiers, Rennes) ;
  - la cohorte PASS/LAS inscrite en 2026-2027, donc une entrée en 2e année en septembre 2027 (pages d'Angers, Sorbonne, Montpellier).
- Chaque section précise laquelle.

## 01. Université de Brest (Université de Bretagne Occidentale, UBO)

**Liens Parcoursup testés** (10/10/2026, curl -L) :
- https://www.univ-brest.fr/faculte-medecine/fr -> 200, page d'accueil de la Faculté de médecine et sciences de la santé : page générique (menu), mène en 1 clic aux pages « Places offertes - Sélection 2026 » (PASS et L.AS) qui portent des capacités chiffrées.
- https://www.univ-brest.fr/faculte-medecine/fr/page/places-offertes -> 404 (mort). La page a été renommée : `/faculte-medecine/fr/page/places-offertes-selection-2026` (PASS, 200) et `/faculte-medecine/fr/page/places-offertes-selection-2026-0` (L.AS, 200).

### a. Capacités d'accueil

Source primaire : délibérations du conseil d'administration (CA) de l'Université de Brest, publiées dans le recueil des actes (GED « Délibérations CA 2025 / 2026 », listée par l'intranet public https://intranet.univ-brest.fr/fr/ca-conseil-dadministration-deliberations-des-conseils-centraux/deliberations-du-conseil, liste des fichiers récupérée via le proxy public `/api/nuxeo/tree` que la page appelle elle-même).

**Sélection 2026 = entrée en 2e année à la rentrée 2026-2027** : délibération n°2025-48, CA du 3 juillet 2025, adoptée (Pour 32, Contre 0, Abstention 2), transmise au recteur le 08/07/2025. PDF scanné sans couche texte : **lecture visuelle** du rapport d'information annexé.

| Sélection MMOPMr 2026 | Maïeutique | Médecine | Odontologie | Pharmacie | Masso-kinésithérapie | Psychomotricité |
|---|---|---|---|---|---|---|
| PASS | 12 | 130 | 23 | 15 | 19 | 2 |
| LAS 1 | 2 | 12 | 3 | 5 | 3 | 0 |
| LAS 2/3 | 7 | 103 | 17 | 10 | 4 | 2 |
| Passerelles | 3 | 15 | 7 | 0 | 0 | 0 |
| Total | 24 | 260 | 50 | 30 | 26 | 4 |

**Sélection 2027 = entrée en 2e année à la rentrée 2027-2028** : délibération n°2026-38, CA du 2 juillet 2026 (séance n°4), adoptée (Pour 29, Contre 0, Abstention 2), fait à Brest le 3 juillet 2026, transmise au recteur le 09/07/2026. Couche texte présente (rapport d'information), extrait pdftotext -layout :

```
 Sélection 2027 Maïeutique Médecine Odontologie Pharmacie
                                                                     Masso-
                                                                                 Psychomotricité
                                                                  kinésithérapie
      PASS             12         130           23         15           19              2
     LAS 1             2          11            3          5            3               0
    LAS 2/3            7          103           17         10           4               2
   Passerelles         3          16            7          0            0               0
      Total            24         260           50         30           26              4
```
Différences 2027 vs 2026 : Médecine LAS 1 passe de 12 à 11, Médecine passerelles de 15 à 16 ; totaux inchangés. Le document parle encore de « PASS, L.AS 1, L.AS 2/3 et passerelles » pour la sélection 2027.

Pas de distinction LAS 2 / LAS 3 : la voie est publiée en bloc « LAS 2/3 ».

Confirmations secondaires (même établissement) :
- Page « Places offertes - Sélection 2026 » PASS (mise à jour le 03/09/2025) : « Maïeutique: 12 places / Médecine: 130 places / Odontologie: 23 places / Pharmacie: 15 places / ... Masso-Kinésithérapie : 19 places / ... Psychomotricité : 2 places » puis L.AS 1 et L.AS 2/3 identiques au tableau. Pied de page : « Capacités d'accueil votées au Conseil d'Administration de l'Université de Bretagne Occidentale le 16 février 2023. » : mention périmée ou erronée (les chiffres correspondent à la délibération du 3 juillet 2025).
- Plaquette « PASS ou LAS » (PDF créé le 13/11/2025), page « Places ouvertes rentrée 2026 » (lecture visuelle, lignes en pictogrammes) : mêmes chiffres, y compris passerelles 3 / 15 / 7 / - .

Capacités de 1re année (rentrée 2026-2027, Parcoursup) : délibération n°2025-81, CA du 11 décembre 2025, adoptée (Pour 23, Contre 3, Abstention 7). Extrait (colonne « 2026 ») :
```
                                                                         PASS option L3S                                       45      45 ...
32a                                                                      PASS option L3S Sciences infirmières                  45      45
32b                                                                      PASS option Eco gestion                               45      45
32c                                                                      PASS option LLCER Anglais                             20      20
32d                                                                      PASS option Biotechnologie santé                      10      10
32e                                                                      PASS option Mathématiques-Physique                    10      10
32f                                                                      PASS option Philosophie                               10      10
32g                                                                      PASS option Sciences de la vie                        180     180
32h                                                                      PASS option Sciences de la terre                      20      20
32i                                                                      PASS option Physique, Chimie                          120     120
32j                                                                      PASS option MPMEI                                     80      80
 32k                                                                   PASS option ISI                                     40       40
  32l                                                                  PASS option STAPS                                   35       35
32m ... Santé - site de Quimper    PASS option Biotechnologie santé Quimper            30       30
                                   PASS option STAPS Quimper                           20       20
 32n                               PASS option Mathématiques-Physique Quimper          10       10
```
Écart relevé : la plaquette 2025-26 annonce « STAPS Quimper ... 14 » et « Capacités d'accueil : 720 places » ; la délibération 2025-81 porte 20 pour STAPS Quimper en 2026.
La même délibération porte les L.AS 1 « option santé 60 ects » (colonne 2026) : Droit Brest 25, Droit Quimper 15, Économie et management 20, Philosophie 20, BCG 80, Physique-chimie 15, STAPS 40, Sciences sanitaires et sociales 25, LLCER Anglais Brest 20, LLCER Anglais Quimper 15, LEA Anglais-Espagnol Quimper 15, Histoire de l'art et archéologie 15, Histoire-géographie art et archéologie 15, MPMEI (Mathématiques-Économie, Informatique) 40, ISI 40, AES (AGE/AGT Brest) 20 (lignes recopiées de pdftotext -layout, colonne « Capacités 2026 »).

### b. Taux de réussite

Publié par l'université, mais en effectifs (candidats et admis), pas en pourcentage : plaquette « PASS ou LAS », page « Taux de réussite en 2024/25 » (lecture visuelle, confirmée par la couche texte) :
- PASS : 663 inscrits en PASS ; candidats / admis par filière : Maïeutique 127 / 14, Médecine 492 / 132, Odontologie 267 / 28, Pharmacie 127 / 23, Kiné 164 / 22 ; « Nb total admis » 219.
- LAS 1 : 60 inscrits en LAS, « 89 CANDIDATS » ; Maï 6 / 1, Med 36 / 3, Odo 16 / 0, Pha 3 / 0, Kin 28 / 3 ; total admis 7.
- LAS 2 et LAS 3 : 226 inscrits en LAS, « 417 CANDIDATS » ; Maï 48 / 4, Med 188 / 67, Odo 37 / 13, Pha 37 / 5, Kin 107 / 5 ; total admis 94.

Définition non donnée (les « candidats » sont des candidatures par filière, un étudiant pouvant candidater à plusieurs). Ratios calculés par moi, non publiés : PASS 219/663 = 33,0 % ; LAS 1 7/60 = 11,7 % ; LAS 2/3 94/226 = 41,6 %. Aucun taux par mineure, par majeure ou par bac trouvé.

### c. Mineures PASS / majeures LAS

Mineures (UE disciplinaire, 66 h, semestre 2) - plaquette 2025-26 et délibération 2025-81 : Sciences sanitaires et sociales (L3S), Sciences infirmières (« n'est pas en lien avec une L.AS »), Économie et gestion, Sciences de la vie, Sciences de la Terre, Physique-Chimie, Portail MPMEI, Portail ISI, LLCER Anglais, Philosophie, STAPS (Brest et Quimper), Biotechnologie et Santé (Brest et Quimper), Mathématiques-Physique (Brest et Quimper). Plaquette, note 4 : « Ces mineures sont dispensées en distanciels par l'UBS. En cas de poursuite en L.AS 2/3, les études se déroulent sur le site de Lorient. » PASS délocalisé à Quimper (cours diffusés en direct, MCCC PASS art. 4).

Majeures L.AS (page « Public concerné », mise à jour 20/04/2026) :
- L.AS 1 permettant une première candidature : UBO : BCG, STAPS ; UBS (Lorient) : Physique, Sciences de la Vie et de la Terre, Sciences des systèmes communicants.
- Liste par site affichée en tête de page : UBO-Brest : AES, Droit, Économie et management, BCG, Physique/chimie, MPEI, ISI, LLCER Anglais, Philosophie, Sciences sanitaires et sociales, STAPS ; UBO-Quimper : Droit, LEA anglais/espagnol, LLCER Anglais, Histoire mention géographie, Histoire de l'art et de l'archéologie ; UBS-Lorient : Sciences de la vie et de la terre, Physique.
- L.AS 2/3 (Brest) : AES, Droit, Économie-Gestion, Philosophie, LLCER Anglais, Mathématiques, Physique-Chimie, Informatique, MIASHS, Sciences pour l'Ingénieur (liste vue jusque-là sur la page ; suite non relevée).
Incohérence interne relevée : la même page dit à la fois que « Toutes les licences compatibles accès santé permettent une candidature en 1ère année » et que « Seules les L.AS 1 suivantes » (BCG, STAPS, UBS) le permettent ; la délibération 2025-81 ouvre pourtant des L1 « option santé 60 ects » dans d'autres mentions.

### d. Rattachement

Sans objet pour l'UBO (faculté de santé). À noter :
- UBS Lorient : les MCCC L.AS 2026-2027 (CFVU 22/09/2026) portent : « Les Licences Accès Santé (L.AS) organisées à l'Université de Bretagne Occidentale et à l'Université de Bretagne Sud (site de Lorient) sont communes aux formations de [MMOP/R] ». Les candidats UBS reçoivent un ENT UBO (page « Candidature et choix UECS - Sélection 2026 »). Texte de convention UBO-UBS : non trouvé.
- UBS Vannes : la page UBS « Filières santé » (non datée) rattache les L.AS de Vannes à l'Université de Rennes (« en partenariat avec l'Université de Rennes ») et indique pour les mineures PASS de Vannes et de Lorient « inscription parallèle à la faculté de médecine de Rennes » (Vannes : SVT 30, Mathématique 10, Droit 20 ; Lorient : Biotechnologie et Santé 26, Physique / Mathématique 10). Contradiction avec la plaquette UBO, qui présente Biotechnologie et Santé et Mathématiques-Physique comme mineures du PASS UBO dispensées par l'UBS : non résolue, à vérifier.
- Pharmacie : MCCC L.AS 2025-2026 et 2026-2027, article 1 : « Pharmacie (RENNES 1) ». Pas de passerelle pharmacie à l'UBO (page Passerelles : « Il n'existe pas de sélection passerelle, pour la filière pharmacie, à l'UBO. »).

### e. Modalités

MCCC PASS 2026-2027 et MCCC L.AS 2026-2027 (« MCCC votées au Conseil d'UFR du 17 septembre 2026 / MCCC votées en CFVU le 22 septembre 2026 ») :
- Nombre de filières : choix « de l'Unité ou des Unités d'Enseignement Compétences Santé (UECS) correspondant à la ou aux formations de leur choix » (PASS art. 6, L.AS art. 4) ; plaquette : « 1 à 5 UE(s) Compétence Santé ». Choix définitif.
- Premier groupe et seuils : PASS : admis directs au-dessus de seuils fixés par le jury, « ne peut excéder 50 % du nombre de places offertes » ; UECS ≤ 5/20 éliminatoire ; UED < 10/20 en session 1 = non classé. L.AS : Z-score de la moyenne du semestre impair, UE Domaine Santé et UE Compétence Santé < 10/20 = non classé, classement UEDS 70 % / UECS 30 %, admis directs ≤ 50 %.
- Second groupe : deux oraux anonymes de 10 min (analyse d'un document, 30 min de préparation ; discussion d'une problématique complexe), coef. 0,5 / 0,5 ; classement final 70 % écrits / 30 % oraux.
- Échec PASS : pas de redoublement ; le « Parcours Disciplinaire » validé (moyenne ≥ 10, UED ≥ 10, MDMS validé) donne l'entrée de droit en L.AS 2 de la mineure ; « Dispositif Seconde Chance » sinon. Les étudiants ayant fait une PACES ou une L.AS ne peuvent pas s'inscrire en PASS.
- L.AS : admission conditionnée à la validation des 60 ECTS ; module de découverte des métiers (MDMS) obligatoire ; redoublement autorisé en L.AS (plaquette). Kinésithérapie et psychomotricité : « admissibles (R) » puis affectation.
- Deux chances : « Tout étudiant peut présenter deux fois sa candidature », 60 ECTS supplémentaires exigés à la seconde ; dérogation pour une troisième dans la limite de 8 % des places. Une seule université par filière et par an.
- Calendrier L.AS sélection 2027 : dossier de candidature avant le vendredi 12 février 2027, 12h00. Passerelles 2026 : dépôt avant le 15 mars 2026, oraux les 10 et 11 juin 2026.

### f. Réforme 2027

Aucune communication de l'UBO trouvée sur la fin du PASS/L.AS à la rentrée 2027. Pages vérifiées : accueil de la faculté (200), actualités de la faculté (200), présentation PASS-L.AS (200, mise à jour 23/09/2026), MCCC PASS et L.AS 2026-2027, cadre légal L.AS (200), moteur de recherche du site UBO (« réforme santé », « PASS 2027 », « licence santé » : 200, aucun résultat pertinent). La délibération du 2 juillet 2026 fixe encore des capacités « PASS / L.AS 1 / L.AS 2/3 » pour la sélection 2027, et les capacités Parcoursup PASS ont été votées pour la rentrée 2026-2027.

### g. Licence / mentions légales

https://www.univ-brest.fr/fr/mentions-legales (200) et https://www.univ-brest.fr/faculte-medecine/fr/node/300 (200, même texte) : « L'ensemble de ce site relève de la législation française et internationale sur le droit d'auteur et la propriété intellectuelle. Tous les droits de reproduction sont réservés, y compris pour les documents téléchargeables et les représentations iconographiques et photographiques. La reproduction de tout ou partie de ce site sur un support électronique quel qu'il soit est formellement interdite sauf autorisation expresse du directeur de la publication. »

### Sources

Dossier : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/brest/`

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| CA-2026-38-capacites-MMOPMR-2027.pdf | https://ged-ubo.univ-brest.fr/nuxeo/nxfile/default/da6be53e-1a1e-4459-99f6-4a2fe0742197/file:content/2026-38%20-%20Capacites_accueil_deuxieme_troisieme_annees_formations_MMOPMR_2027.pdf | CA 02/07/2026 | f8eb1823ccaa980ae8605267732ff0553d8596b284afc679bb9a74abd857132a |
| CA-2025-48-capacites-MMOPMr-2026.pdf (lecture visuelle) | https://ged-ubo.univ-brest.fr/nuxeo/nxfile/default/5eab03e2-5fb0-41c6-90eb-845a2f422583/file:content/2025-48%20-%20Capacit%C3%A9s%20accueil%20MMOPMr%202026.pdf | CA 03/07/2025 | c03946672a506e65107b8d3d97599598aab75649f792784b65d0b49ebb313e3e |
| CA-2025-81-capacites-parcoursup.pdf | https://ged-ubo.univ-brest.fr/nuxeo/nxfile/default/4403fd44-380b-425d-931b-3faaadac17cd/file:content/2025-81%20-%20Capacites_accueil_parcoursup.pdf | CA 11/12/2025 | 9ae3b155dde4ee9c8e68a0050edba34eb727aad14e5f92dc74ca672a219a4ea9 |
| MCCC-PASS-2026-2027.pdf | https://www.univ-brest.fr/faculte-medecine/sites/faculte-medecine.www.univ-brest.fr/files/2026-10/MCCC-PASS-2026-2027.pdf | CFVU 22/09/2026 | f059687f59217265852e0b4997b7318f643afbddaf36de4ceb80756861b28c17 |
| MCCC-PASS-MR-2026-2027.pdf | https://www.univ-brest.fr/faculte-medecine/sites/faculte-medecine.www.univ-brest.fr/files/2026-10/MCCC-PASS-MR-2026-2027.pdf | 2026-2027 | ff2c265a086a2008d3191fcf8ad5fb2cf741a8d6b233be35491843ee7f00b68c |
| MCCC-LAS-2026-2027.pdf | https://www.univ-brest.fr/faculte-medecine/sites/faculte-medecine.www.univ-brest.fr/files/2026-10/MCCC-L.AS-2026-2027.pdf | CFVU 22/09/2026 | f8743cc33cd935f42f733318e9e3991b6a2d1a4be8db3b0ff1a7c9fee8696a73 |
| LAS-MCC-2025-2026-CFVU-23.09.2025.pdf | https://www.univ-brest.fr/faculte-medecine/sites/faculte-medecine.www.univ-brest.fr/files/2025-10/L.AS-UFR-MSS-MCC-2025-2026-Version-CFVU-23.09.2025.pdf | CFVU 23/09/2025 | 597a3604e2dc53865233a28f6e390a8d7ee8cf4a7810689f0c5dc2feec073dbc |
| plaquette-pass-las-2025-26.pdf | https://nouveau.univ-brest.fr/faculte-medecine/sites/faculte-medecine.www.univ-brest.fr/files/2026-09/V2-A5-plaquette-pass-las-2025-26-format-a%27.pdf | créé 13/11/2025 | ae1f68c2d772d499c8f71a3d7331b76f5ff8f570bb6386b3454a3eccaf39c8f1 |
| places-offertes-selection-2026.html | https://www.univ-brest.fr/faculte-medecine/fr/page/places-offertes-selection-2026 | màj 03/09/2025 | 72a92d84c5656e8a41b7209d46c091aa6b117a24abcb17e3972dc8f44148a5d9 |
| places-offertes-selection-2026-0.html | https://www.univ-brest.fr/faculte-medecine/fr/page/places-offertes-selection-2026-0 | màj 03/09/2025 | 9482e4adff2e6ec38e4cf016ae771194efacfc2812c0641c5a21b0143619d955 |
| public-concerne.html | https://www.univ-brest.fr/faculte-medecine/fr/public-concerne | màj 20/04/2026 | 824eb740644b935c6b7f3d1869261988a9b67f87692399c09f13981d932d4fc7 |
| candidature-et-choix-uecs-filieres-mmopr-selection-2026.html | https://www.univ-brest.fr/faculte-medecine/fr/page/candidature-et-choix-uecs-filieres-mmopr-selection-2026 | màj 16/02/2026 | 41af5ce27cc0426b14478c6118deb2c066a2a862bb71b1d82b6c50fc3749e22b |
| dispositif-passerelles.html | https://www.univ-brest.fr/faculte-medecine/fr/page/dispositif-passerelles | màj 03/07/2026 | 3d5f5aa7885e083a964e6180e73e13b943b95865784448af210fe09e5788a504 |
| conditions-dacces-en-pass.html | https://www.univ-brest.fr/faculte-medecine/fr/page/conditions-dacces-en-pass | màj 26/02/2024 | c1864cb52ca0779c85f51fe4f9336057696f65a4579d9370c61bca013e9f95f8 |
| ubs-filieres-sante.html | https://www.univ-ubs.fr/fr/formation-initiale-continue/formation-initiale/filieres-sante.html | non datée | cc8f20a108bc853bd5ff3caa443c1e22391985a376fe5ff379116e2f08eb3821 |
| mentions-legales-ubo.html | https://www.univ-brest.fr/fr/mentions-legales | consulté 10/10/2026 | 9f3ee0c3187e929104337cee4f9db4422ec0e2b753d7c9710450fa9490874728 |
| ca-deliberations-2025-tree.json / ca-deliberations-2026-tree.json | https://intranet.univ-brest.fr/api/nuxeo/tree?uid=...&ged=ged-ubo (index des délibérations CA) | 10/10/2026 | 9a23c01f6c343acaba02be8d6315cdc5cc23b7389ae3991e7da0b0e3df4887fe / 2bfc8c2b151b32223f8b8515c0d495cf020fe9c0cd05cfeaa756ec48e5f23e0a |
| fac-medecine-accueil.html | https://www.univ-brest.fr/faculte-medecine/fr | 10/10/2026 | 5f067a1377799f16f4fcd4ba920cc6132d96da122ba1b7d7ddccc91e5bb297d8 |

### Synthèse
capacités par voie: oui (PASS, LAS 1, LAS 2/3 groupées, passerelles, par filière dont kiné et psychomot ; 2026-27 et 2027-28 votées en CA) | taux: partiel (effectifs candidats/admis 2024-25 par voie et filière, pas de pourcentage publié) | mineures/majeures: oui (avec incohérences internes de liste) | rattachement: partiel (UBS Lorient commune avec l'UBO dans les MCCC, Vannes rattaché à Rennes selon l'UBS, convention non trouvée ; pharmacie L.AS « RENNES 1 ») | modalités: oui | réforme 2027: non (aucune communication trouvée) | licence: oui (reproduction interdite sauf autorisation)
## 02. Université des Antilles (pôles Guadeloupe et Martinique)

**Liens Parcoursup testés** (10/10/2026, curl -L) :
- https://univ-antilles.fr/sites/default/files/medias/deliberation_2023_95_capacites_daccueil_pass-las_de_2024-2025.pdf -> 404 (mort). Le fichier existe toujours sous le nouveau chemin `/sites/default/files/media/downloads/deliberation_2023_95_capacites_daccueil_pass-las_de_2024-2025.pdf` (200) : capacités chiffrées, mais 2024-2025 (périmé).
- https://www.univ-antilles.fr/sites/default/files/medias/deliberation_2023_95_capacites_daccueil_pass-las_de_2024-2025.pdf -> 404 (mort), même remarque.
- https://univ-antilles.fr/sites/default/files/medias/deliberation_2023-57_capacites_daccueil_mmopk_2023_2024.pdf -> 404 (mort) ; nouveau chemin `/media/downloads/` -> 200 (2023-2024, périmé).
- https://www.mmpp.fr/antilles/pass-las/pass-las-universite/ -> 200, site tiers (prépa privée) : pas une source ; il cite « 101 places » en PASS et écrit qu'un tableau de l'université n'aurait « pas [été] publié en 2025-2026 » (faux au vu de la délibération 2025-76 ci-dessous).
- https://dossier.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=26848 -> HTTP 200 mais contenu « Erreur 404! Désolé, il semble que la page que vous demandez n'existe pas. » (mort).
- https://formations.univ-antilles.fr/#/formation/2 -> 200, catalogue en application Angular ; la fiche id 2 est la Licence Mathématiques parcours MAS (page générique, pas de capacités MMOPK).
- http://www.univ-ag.fr/offre-formations/ufr-sante -> code 000 (domaine ne répond pas, mort).
- https://www.univ-antilles.fr/offre-formations/ufr-sante -> 404 (mort).

### a. Capacités d'accueil

**2026-2027** : délibération n°2025-76 du conseil d'administration, séance du 3 juillet 2025, « Capacités d'accueil M1 FLE 2025-2026 et MMOPK 2026-2027 », approuvée à l'unanimité (Pour 27, Contre 0, Abstention 0), vu la délibération n°2025-29 du conseil académique (CAC du 25 juin 2025, avis favorable, 39 pour). Annexe 2 « Validé au Conseil d'UFR, le 22/05/2025 ». PDF scanné : **lecture visuelle** (page 6, agrandie à 150 dpi), tableau « Capacités d'accueil Filières MMOP (...) et Masso-Kinésithérapie Premier Cycle ANTILLES » :

| Filière | PASS | LAS1 | LAS2 | LAS3 | Total LAS | Total PASS/LAS | Passerelle (>= 5%) | Total MMOPK 2026/2027 |
|---|---|---|---|---|---|---|---|---|
| Médecine | 101 | 20 | 40 | 30 | 90 | 191 | 11 | 202 |
| Maïeutique | 9 | 2 | 4 | 3 | 9 | 18 | 3 | 21 |
| Odontologie | 7 | 2 | 3 | 2 | 7 | 14 | (case grisée) | 14 |
| Pharmacie | 4 | 1 | 1 | 1 | 3 | 7 | (case grisée) | 7 |
| Kiné | 8 | 2 | 3 | 3 | 8 | 16 | (case grisée) | 16 |

Remarques : capacités publiées pour « ANTILLES » sans répartition Guadeloupe / Martinique ; pied de page de l'annexe « Capacités d'accueil MMOPK 2025/2026 » (erreur de gabarit, le titre et la délibération disent 2026/2027). Pas de document 2027-2028 trouvé : la liste des délibérations CA 2026 (séances jusqu'au 2 juillet 2026, n°2026-07 à 2026-89) et CAC 2026 (n°2026-01 à 2026-09) ne contient aucun intitulé de capacités MMOPK ; vérifié aussi le contenu de 2026-86 (accréditation infirmier / orthophonie) et 2026-89 (ouverture de DU).

Capacités de 1re année PASS (dernière année publiée trouvée : 2025-2026) : « Proposition de capacités d'accueil PASS et ORTHOPHONIE Année universitaire 2025/2026 » (UFR Santé, PDF scanné, lecture visuelle), publié sur la page des délibérations CA à côté de la délibération 2024-123 :
- Guadeloupe : 101 Informatique 50, 102 Mathématiques 45, 103 Physique Chimie 80, 104 Sciences Vie et Terre 60, 105 Sciences pour la Santé 60, 106 Droit 70, 107 Économie Gestion 60, 108 Sciences Politiques 70, 109 STAPS 60 ; « Total GUADELOUPE 555 ».
- Martinique : 201 Mathématiques 50, 202 Physique Chimie 50, 211 Sciences de la Vie et de la Terre 50, 204 Droit 50, 205 Économie Gestion 50, 206 Sciences Politiques 50, 207 Géographie et aménagement 40, 208 Information communication 21, 209 Sciences de l'éducation 21 ; « Total MARTINIQUE 382 ».
La délibération CA n°2025-105 (3 décembre 2025, « Informations destinées au portail Parcoursup rentrée 2026 ») a été téléchargée : 1 page de vote sans annexe chiffrée publiée.

### b. Taux de réussite

Aucun taux publié trouvé sur le site de l'université. Pages et documents ouverts : https://www.univ-antilles.fr/ (200), /actes-administratifs-et-reglementaires (200), /deliberations (200), /deliberation-du-conseil-dadministration (200, 869 PDF listés), /deliberation-du-conseil-academique (200, 265 PDF listés), /choisir-sa-formation (200), /les-modalites-de-controle-des-connaissances-et-des-competences (200, aucun MCC PASS/LAS en ligne), /actualites (200), /search?keys=PASS (404), catalogue formations.univ-antilles.fr (API publique `controleurs/formation.php`, action recupererlisteformation : 282 fiches ; champ `reussite` = « NaN » pour toutes les fiches PASS et L.AS examinées).

### c. Mineures PASS / majeures LAS

Mineures PASS (catalogue, fiches « Parcours Accès Spécifique Santé (PASS) », version 2024, et document de capacités 2025-2026) :
- Guadeloupe (campus de Fouillole) : Informatique, Mathématiques, Physique-Chimie, Sciences de la Vie et de la Terre, Sciences pour la Santé, Droit, Économie et Gestion, Sciences Politiques, STAPS.
- Martinique (CHU de la Meynard, Fort-de-France) : Mathématiques, Physique-Chimie, Sciences de la Vie et de la Terre, Droit, Économie et Gestion, Sciences Politiques, Géographie et Aménagement, Information-communication (« Informatique et Communication » dans le catalogue), Sciences de l'Éducation.

Majeures L.AS (catalogue, parcours « L.AS ») :
- Guadeloupe : Droit, Économie-gestion, Informatique, Mathématiques, Physique-chimie, STAPS, Science politique, Sciences de la Vie et de la Terre, Sciences pour la Santé.
- Martinique : Droit, Économie-gestion, Géographie et Aménagement, Information-communication, Mathématiques, Physique-chimie, Science politique, Sciences de l'éducation, Sciences de la Vie et de la Terre.
Indications de places L1 L.AS dans le texte de fiches catalogue (non datées, champ « admission ») : Droit Guadeloupe « dont 30 places en LAS et 70 en PASS » ; SPS/SVT Guadeloupe « L1 LAS SPS = 20 + L1 LAS SVT= 20 = 40 ». Non issues d'une délibération.

### d. Rattachement

Université avec UFR Santé (Faculté Hyacinthe Bastaraud) : rattachement des L.AS sans objet. À noter, fiche catalogue PASS (champ « poursuite ») : « Médecine à l'UFR Santé des Antilles Maïeutique (Département de Maïeutique en Martinique) Odontologie (France) Pharmacie (France) Kinésithérapie à l'IFMK de la Martinique. » Les places d'odontologie et de pharmacie sont donc suivies en France hexagonale ; aucune convention ni université partenaire nommée trouvée sur le site. La délibération 2023-95 (2024-2025) portait encore un tableau « ANTILLES et GUYANE » (Guyane : Médecine 25, Maïeutique 6) ; absent du tableau 2026-2027.

### e. Modalités

Source : fiche catalogue PASS (version 2024), seule description en ligne ; aucun MCC PASS/L.AS récent publié (la page des MCC ne liste pas de document PASS/L.AS ; dernier MCC PASS/L.AS repéré dans les délibérations : CAC 2023-41 « modification MCC PASS LAS », non téléchargé).
- Nombre de filières : « Ils peuvent être candidats à plusieurs filières » (cinq : Médecine, Maïeutique, Odontologie, Pharmacie, Kinésithérapie).
- Seuils et premier groupe : admission directe sur « moyenne seuil fixée par le jury pour au maximum 50% des places proposées » ; classement des candidats ayant validé 60 crédits, examens en janvier et avril.
- Second groupe : « épreuves orales (épreuves du deuxième groupe portant sur trois mini entretiens) sur la base d'une moyenne minimale fixée par le jury ».
- Échec PASS : poursuite en L.AS 2e année « associée à l'option suivie et validée dans le PASS » ; « Les étudiants qui n'ont pas validé les 60 crédits ne sont pas autorisés à redoubler et doivent se réorienter obligatoirement via PARCOURSUP. »
- Deux chances : « pourront faire valoir leur deuxième droit à être candidat une fois qu'ils auront validé 120 ou 180 crédits en fin de L2 ou de L3. »
- L.AS (fiche SPS) : candidature MMOPK « en ayant validé au moins 60 ECTS de sa licence, plus des ECTS et un oral du corpus santé ».

### f. Réforme 2027

Aucune communication trouvée sur le site (accueil, actualités, choisir sa formation, listes des délibérations CA et CAC 2026 ; la recherche interne /search renvoie 404). Les seules mentions de « réforme » dans les délibérations 2026 vues concernent la formation des enseignants (CA 2026-68, 2026-89).

### g. Licence / mentions légales

https://www.univ-antilles.fr/mentions-legales (200) : « Les contenus présents sur le Site sont la propriété exclusive de Université des Antilles . En vertu de l'article L.122-4 du Code de la Propriété Intellectuelle, ces éléments sont protégés par le droit d'auteur, toute reproduction est en principe conditionnée à l'accord de Université des Antilles . » Puis : « Conformément au droit public de la propriété intellectuelle et notamment selon l'article L122-5 du Code de la propriété intellectuelle, les « documents officiels » sont librement réutilisables : Les déclarations, Les discours, Les dossiers de presse, Les communiqués. » et « La réutilisation non commerciale est autorisée à la condition de respecter l'intégrité des informations et de n'en altérer ni le sens, ni la portée, ni l'application et d'en préciser l'origine et la date de publication. » (la page contient aussi un second bloc gabarit non rempli : « propriété exclusive de …………… »).

### Sources

Dossier : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/antilles/`

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| deliberation_ndeg_2025-76_capacites_daccueil_m1_fle_et_mmopk.pdf (lecture visuelle p.1 et p.6) | https://www.univ-antilles.fr/sites/default/files/media/downloads/deliberation_ndeg_2025-76_capacites_daccueil_m1_fle_et_mmopk.pdf | CA 03/07/2025 | a11e22ed6efa594c4ed26d43f15a7e36d0bbb697d4f2442362c94359e81b3473 |
| deliberation_2025-29_capacites_daccueil_mmopk_pour_2026-2027-pj.pdf (lecture visuelle) | https://www.univ-antilles.fr/sites/default/files/media/downloads/deliberation_2025-29_capacites_daccueil_mmopk_pour_2026-2027-pj.pdf | CAC 25/06/2025 | 5c17a20a050f4215167fa2de68d6cf2c8267e2a38333923392e1240927831b36 |
| capacites_daccueil_mineures_disciplinaires_pass_et_orthophonie_2025-2026.pdf (lecture visuelle) | https://www.univ-antilles.fr/sites/default/files/media/downloads/capacites_daccueil_mineures_disciplinaires_pass_et_orthophonie_2025-2026.pdf | 2025-2026 (proposition) | 686cc6a34ba6c5b4b89e8a54418f15f5e08187c61315fe58dcd9fd6bca7fed4c |
| deliberation_ndeg2024-123_capacites_daccueil_mmopk_2025-2026-ufr_sante_0.pdf (non exploité) | https://www.univ-antilles.fr/sites/default/files/media/downloads/deliberation_ndeg2024-123_capacites_daccueil_mmopk_2025-2026-ufr_sante_0.pdf | 2025-2026 | 0ee3be0fd3b18e31c073476e37f2ee708ace9b1b1d6dbc1f6beebfb993c411e9 |
| deliberation_2023_95_capacites_daccueil_pass-las_de_2024-2025.pdf | https://www.univ-antilles.fr/sites/default/files/media/downloads/deliberation_2023_95_capacites_daccueil_pass-las_de_2024-2025.pdf | UFR 29/06/2023 | 629f13a52e737ad7ddffd5c437230709b06c002da701beafed469f151720571d |
| deliberation_ca_2025-105_informations_destinees_au_portail_parcoursup_rentree_2026.pdf | https://www.univ-antilles.fr/sites/default/files/media/downloads/deliberation_ca_2025-105_informations_destinees_au_portail_parcoursup_rentree_2026.pdf | CA 03/12/2025 | 8b99a2ae98680e46717b39bd0829b8eb593bd56dc0e7b1642cc9f9b0cd4f235f |
| catalogue-liste.json | POST https://formations.univ-antilles.fr/controleurs/formation.php (action=recupererlisteformation) | 10/10/2026 | c8cdb4942ad02abac89a188875d60b31e8b994a72b21e29666084b778e864a50 |
| catalogue-formation-2.json | POST idem (action=recupererformation&id=2) | 10/10/2026 | d4039b5efd2336a17bd15d0ba85de19b4084719bbdaaf0aa1aa4b279c6e41411 |
| deliberation-du-conseil-dadministration.html | https://www.univ-antilles.fr/deliberation-du-conseil-dadministration | 10/10/2026 | d9996b8bdaa528cfbe32d92be6a447fa25f740ce59e838d923091d24f61d9571 |
| deliberation-du-conseil-academique.html | https://www.univ-antilles.fr/deliberation-du-conseil-academique | 10/10/2026 | 43c4cf37fcf4612416a78398f907e3548637f84876207686b00624555d10282a |
| parcoursup-26848.html | https://dossier.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=26848 | 10/10/2026 (page d'erreur) | ffb880d172e9c8b0dbb1c571f1466490f90206986424b584d80222323795102e |
| mentions-legales.html | https://www.univ-antilles.fr/mentions-legales | 10/10/2026 | a615371e579cdd50d0cdda5774408e74955fcc549a53613bd8d7d19e2361ca06 |
| tiers-mmpp-pass-las.html (tiers, pas une source) | https://www.mmpp.fr/antilles/pass-las/pass-las-universite/ | 10/10/2026 | 13216f5be835a8d85a5be8f20a3e72f896d8f96e65ced71a23e4fab82f73a288 |

### Synthèse
capacités par voie: oui (2026-27 par filière, PASS / LAS1 / LAS2 / LAS3 / passerelle, CA 03/07/2025 ; 2027-28 introuvable ; pas de répartition par pôle) | taux: non (pages listées) | mineures/majeures: oui (par pôle, catalogue version 2024 et capacités mineures 2025-26) | rattachement: sans objet (mais odontologie et pharmacie suivies « (France) », convention non trouvée) | modalités: partiel (fiche catalogue 2024, pas de MCC récent en ligne) | réforme 2027: non | licence: oui (reproduction soumise à accord ; réutilisation non commerciale autorisée avec source)
## 03. Université Grenoble Alpes (UGA)

Preuves : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/grenoble/` (collecte du 10/10/2026).

**Liens Parcoursup testés** :
- https://medecine.univ-grenoble-alpes.fr/pass-las/las-849484.kjsp?RH=1618409620106 -> HTTP 200, URL finale identique. Page « Licence Accès Santé (L.AS) » de l'UFR de médecine (mise à jour le 29/09/2026). Page générique, mais elle porte un lien direct « Capacités MMOP 2026-2027 » (page de téléchargement de 2 PDF chiffrés), le règlement des études LAS 2026 et les MCCC LAS UGA/USMB. Elle porte aussi un chiffre : « 45% des places de 2e année sont réservées aux étudiants ayant validé une L1, L2 ou L3 et ayant validé l'option santé. »

### a. Capacités d'accueil

Document principal : `capacites-mmop-26-27-publiees.pdf` (PDF créé le 07/04/2026, page de téléchargement « Mis à jour le 7 avril 2026 »). Titre recopié : « Capacités d'accueil en 2ème année du 1er cycle de MMOP à la rentrée 2026-2027, conformément à la délibération de la commission formation et vie universitaire du 26/02/2026 ».

| Voie | Médecine | Pharmacie | Maïeutique | Odontologie | Total |
|---|---|---|---|---|---|
| PASS | 149 | 57 | 18 | 11 | 235 |
| LAS 1 | 44 | 19 | 6 | 4 | 73 |
| LAS 2-3 (regroupées) | 86 | 38 | 10 | 7 | 141 |
| Passerelles | 15 | 6 | 2 | - | 23 |
| Formation paramédicales CHUGA | 6 | - | 2 | - | 8 |
| Total | 300 | 120 | 38 | 22 | 480 |

Lignes du document (pdftotext -layout) :
```
  PASS                                     149                    57                    18                    11       235
  LAS 1                                    44                     19                     6                     4        73
  LAS 2-3                                  86                     38                    10                     7       141
  Passerelles                              15                      6                     2                      -       23
  Total                                    300                   120                    38                    22       480
```
LAS 2 et LAS 3 ne sont pas distinguées : un seul contingent « LAS 2-3 » (au moins 120 ECTS).

Kinésithérapie (`capacites-publiees-kine-26-27.pdf`, créé le 07/04/2026), recopié tel quel : « 2026 (sous réserve), reconduction 2025 » ; « PASS UGA -> 20 places » ; « L1 STAPS UGA -> 6 places » ; « L1 STS UGA -> 6 places » ; « L1 STAPS OU STS USMB -> 3 places » ; « LAS 1 UGA et USMB -> 7 places » ; « LAS 2 ou 3 UGA et USMB -> 13 places » ; « SHN -> 2 places » ; « Passerelles -> 3 places ». Le document précise : « C'est le classement médecine qui fait office de classement pour kiné ».

Recoupement : les règlements des études 2026-2027 (`rde-admission-pass-2026-2027.pdf` et `rde-admission-las-2026-2027.pdf`, PDF créés le 29/09/2026), Annexe 1 « Nombre de places octroyées aux groupes de parcours de formation antérieurs en 2026-2027 (à titre provisoire) », donnent les mêmes nombres : PASS 149 / 18 / 57 / 11 / 20 (médecine, maïeutique, pharmacie, odontologie, kiné), LAS1 44 / 6 / 19 / 4* / 7, LAS2-3 86 / 10 / 38 / 7* / 13, avec « * La filière odontologie est accessible uniquement aux étudiants inscrits en licence avec accès santé de l'Université Grenoble Alpes ». Attention : ces RDE sont ceux de l'année 2026-2027, donc des candidats admis à la rentrée 2027 ; leur annexe reprend les nombres 2026-2027 « à titre provisoire ». Aucune capacité 2027-2028 votée n'a été trouvée.

Millésime précédent (pour comparaison), diapositive « Journée du lycéen » du 28/01/2025 (`journee-lyceen-2025-pass-las.pdf`), « Capacités d'accueil en 2ème année du 1er cycle de MMOP à la rentrée 2025-2026 » : PASS 112 / 54 / 18 / 10 / 194 ; LAS 1 32 / 15 / 6 / 4 / 57 ; LAS 2-3 72 / 36 / 10 / 6 / 124 ; Passerelles 12 / 6 / 2 / - / 20 ; Formations paramédicales CHUGA 5 / - / 2 / - / 7 ; Total 233 / 111 / 38 / 20 / 402 (ordre : médecine, pharmacie, maïeutique, odontologie, total).

La délibération CFVU du 26/02/2026 elle-même n'a pas été trouvée (pas de recueil des actes UGA localisé : https://www.univ-grenoble-alpes.fr/universite/gouvernance/ -> 404) : le chiffre repose sur le tableau publié par l'UFR qui la cite.

Places en 1re année (Parcoursup 2025, rapport public joint au catalogue, `rapport-parcoursup-pass-30761.pdf`) : PASS option Droit 60, option Économie et gestion 60, option Sciences 850, option STAPS 60, option Sciences pour la santé 270 (colonne « Nombre de places proposées »).

### b. Taux de réussite

Aucun taux de réussite ou d'admission en 2e année publié par l'UGA n'a été trouvé. Seuls éléments chiffrés publiés :
- « Un très grand nombre de candidats (1300 PASS / 600 LaS) » (diaporama journée du lycéen, 28/01/2025) : effectifs, pas un taux.
- Règle de répartition, pas un taux : « 50% des étudiants admis dans une formation de santé sont recrutés à l'issue des épreuves du premier groupe » (brochure 2024-25 et fiche 2025-2026) et « recrutement par ce biais de 50% des étudiants admis » (catalogue).
- Le catalogue renvoie, pour le « taux de réussite au diplôme », vers https://www.univ-grenoble-alpes.fr/formation/devenir-de-nos-diplomes/ (non ouvert, page générale d'insertion).

Pages ouvertes sans taux : medecine.univ-grenoble-alpes.fr/pass-las/ (200), /pass-las/pass/ (200), /pass-las/las/licence-acces-sante... (200), /pass-las/las/actualites-las... (200), /pass-las/capacites-mmop-2026-27... (200), /pass-las/las/mccc-las... (200), /pass-las/dispositif-de-reorientation... (200), /pass-las/pass/presentations-journee-du-lyceen... (200) et son PDF n°1 (200), fiche-pass-las-2025-2026 PDF (200, sans couche texte, lecture visuelle p. 2), brochure pass-las-24-25 PDF (200), formations.univ-grenoble-alpes.fr catalogue PASS/LAS 2026-2027 (200) et 2027-2028 (200), prose.univ-grenoble-alpes.fr/formations/faq-sur-les-etudes-de-sante/ (404).

### c. Mineures PASS / majeures LAS

PASS : 5 « options disciplinaires » (10 ECTS), RDE PASS 2026-2027 art. 8 et 10 : Sciences et technologies ; STAPS ; Droit ; Économie et gestion ; Sciences pour la santé. Poursuite en L2 correspondante (Droit, Économie-gestion, STAPS, Sciences pour la santé, domaine Sciences et technologies) à l'UGA ou à l'USMB (art. 31). Les « blocs » de filière (BCC médecine, maïeutique, odontologie, pharmacie, 5 ECTS chacun) se choisissent au S2, de 1 à 4.

LAS (RDE LAS 2026-2027, Annexe 2) :
- L1 UGA (20) : Histoire ; Histoire de l'art et archéologie ; Philosophie ; Portail Chimie et Biochimie ; Portail Chimie-Biologie (Valence) ; Sciences pour la santé ; Droit ; Droit (Valence) ; Portail PCMM ; PCMM (Valence) ; Portail IMA ; IMA (Valence) ; Portail Sciences pour l'ingénieur ; MIASHS ; Économie et gestion ; Économie et gestion (Valence) ; Sciences de la vie - Sciences du vivant ; Portail STAPS ; STAPS (Valence) ; Sciences pour la santé - Intelligence artificielle et santé.
- L2 UGA (23) et L3 UGA (22) : Droit, Économie et gestion, Sciences pour la santé, Chimie, Mathématiques, Informatique, Mécanique, EEA, Génie civil, Physique, Sciences de la vie, STAPS, Histoire, Histoire de l'art et archéologie, MIASHS, Musicologie, Philosophie, plus les mentions de Valence ; Sciences de la Terre en L3.
- USMB (14 mentions avec option santé) : Informatique ; Mathématiques (portail MIST) ; Mathématiques (portail MPC) ; Physique-chimie parcours Chimie / Physique / Physique-Chimie ; Sciences de la terre ; Sciences de la vie ; Sciences de la vie et de la Terre ; STAPS ; Sciences et technologies parcours TRI ; parcours ESET ; Géographie et aménagement ; Psychologie.
- Option santé : 10 ECTS, validée à 10/20 de moyenne, sans compensation avec le reste de la licence pour l'admission (art. 5). Deux groupes de L1 : option incluse dans les 60 ECTS, ou non incluse (60 + 10 ECTS).

### d. Rattachement

L'UGA a une faculté de santé (médecine, pharmacie, maïeutique ; kiné via l'IFMK du CHU Grenoble Alpes). Deux rattachements publiés :
- Odontologie : pas d'odontologie à l'UGA. RDE art. 2 : « L'UFR d'odontologie de l'Université de Lyon accueille en 2ème année des études d'odontologie » les candidats PASS et LAS de l'UGA. Réservé aux LAS de l'UGA (pas USMB).
- USMB (Chambéry, Le Bourget-du-Lac) : LAS « en partenariat avec l'UGA » (catalogue UGA, page 2027-2028 : « LAS (option santé incluse) sont également proposées à l'Université Savoie Mont-Blanc, en partenariat avec l'UGA » ; brochure : « dans le cadre d'un partenariat conventionnel avec l'Université Grenoble Alpes »). Le catalogue UGA indique « Établissement(s) co-accrédité(s) : Université Savoie Mont Blanc ». L'option santé USMB est organisée par les UFR de médecine et pharmacie de l'UGA (RDE LAS art. 5 et Annexe 5) ; les candidats USMB sont classés avec ceux de l'UGA dans les contingents LAS1 et LAS2-3 (pas de quota par mention, art. 4) ; l'option santé validée ailleurs qu'à l'UGA ou l'USMB ne permet pas de candidater (art. 9). Page USMB (`usmb-licence-acces-sante.html`) : « En collaboration avec l'Université Grenoble Alpes (UGA), l'Université Savoie Mont Blanc (USMB) propose des parcours option Santé dans 11 mentions de licences » et « près de 110 places » en L1 LAS ; places affichées (millésime non daté sur la page) : Chimie 20, Géographie et aménagement 5, Informatique 5, Mathématiques 7, Physique 2, Physique-Chimie 2, Psychologie 20, Sciences de la Terre 4, Sciences de la Vie 20, Sciences pour l'ingénieur 4, STAPS 20. La même page porte des quotas kiné périmés (2020-2021, 2021-2022). Le PASS n'est pas proposé à l'USMB (« non proposé à l'USMB »).
- Texte de la convention UGA-USMB lui-même : non trouvé (recherche sur univ-smb.fr/juridique : aucune délibération santé trouvée).

### e. Modalités

- Candidatures : PASS, 1 à 4 filières (« Un étudiant peut s'inscrire à 1, 2, 3 ou 4 concours ») + kiné via le classement médecine ; LAS : candidature unique décomptée quel que soit le nombre de filières (RDE LAS art. 7), dossier en avril via E-Candidat.
- Deux groupes d'épreuves : 1er groupe = notes (PASS : S1+S2 ; LAS : semestre impair de l'année + option santé) avec admission directe ; 2nd groupe = oraux, « deux entretiens du candidat avec au moins deux examinateurs, dont un est extérieur à l'université. La durée totale des épreuves orales est de 20 minutes. » Note finale : 70% 1er groupe, 30% 2nd groupe (RDE PASS art. 27, RDE LAS art. 14).
- Seuils : fixés par le jury (seuil I d'admission directe, seuil II d'accès aux oraux, brochure 2024-25) ; option santé et PASS à valider à 10/20.
- Deux chances : « Un candidat peut présenter deux fois sa candidature [...] sous réserve d'avoir validé au moins 60 crédits ECTS supplémentaires » ; dérogations dans la limite de « 8% du nombre total de places ». Pas de redoublement du PASS ; la césure en PASS « décompte une candidature » (RDE PASS art. 34).
- Échec : PASS validé + option à 10/20 -> L2 de la mention correspondante (UGA ou USMB, art. 31) ; PASS non validé -> Parcoursup, sans possibilité de choisir une LAS (brochure) ; LAS -> poursuite en L2/L3 de la licence avec nouvelle candidature possible.
- Accès supplémentaire : PASS option Sciences pour la santé -> manipulateur en électroradiologie médicale via le classement médecine (art. 17-18).

### f. Réforme 2027

Aucune communication explicite de l'UGA sur la fin du PASS/LAS trouvée sur les pages de l'UFR de médecine (les mentions de « réforme » renvoient à celle de 2020). Seul signal publié : le catalogue de formation 2027-2028 renomme la fiche « Licence Portail Santé (LPS) » (même code IBS1WDA1, https://formations.univ-grenoble-alpes.fr/fr/offre-de-formation/diplome-de-sante-12/licence-portail-sante-lps-IBS1WDA1.html, HTTP 200), avec l'avertissement : « Les programmes pour l'année 2027-2028 sont en cours de mise à jour et peuvent évoluer jusqu'au 28 novembre 2026. » Le contenu de la fiche décrit encore PASS et LAS et joint les RDE 2025-26. Aucune capacité 2027-2028 publiée.

### g. Licence / mentions légales

Site de la faculté (https://medecine.univ-grenoble-alpes.fr/mentions-legales/, HTTP 200, mis à jour le 8 octobre 2025), phrases exactes :
« Toute utilisation par reproduction, modification, téléchargement, transmission ou autre procédé existant présent ou futur est soumise à une autorisation écrite préalable (courrier, courriel, fax). Seules les copies à usage privé et non-commercial sont autorisées sous réserve des droits de propriété intellectuelle dont il est fait mention. »
et : « Seules les copies à usage privé et non-commercial sont autorisées sous réserve du respect des trois conditions suivantes : Gratuité de la diffusion ; Respect de l'intégrité des documents reproduits : pas de modification ni altération d'aucune sorte ; Ajout de façon claire et lisible de la source (URL du document original en ligne sur le site) et de la mention suivante : © Université Grenoble Alpes - Droits réservés. » (le texte source porte un demi-cadratin entre « Alpes » et « Droits », normalisé ici en tiret simple)
La même page interdit le lien profond vers des documents pdf : « De ne pas utiliser la technique du lien profond dit "deep linking" pour pointer notamment vers [...] tout autre document texte (format txt, doc, rtf, pdf, etc.) ».
USMB (https://www.univ-smb.fr/universite/mentions-legales/, HTTP 200) : « Les reproductions, les transmissions, les modifications, les réutilisations à des fins publicitaires, commerciales, ou d'information, de tout ou partie du site, sont totalement interdites. »

### Sources
| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| parcoursup-las.html | https://medecine.univ-grenoble-alpes.fr/pass-las/las-849484.kjsp?RH=1618409620106 | maj 29/09/2026 | e03851694a4644e88e2dbdde42c049bb29222e8ef6158a7ace7c49c3c94245ee |
| capacites-mmop-2026-27.html | https://medecine.univ-grenoble-alpes.fr/pass-las/capacites-mmop-2026-27-1322714.kjsp?RH=1618410795033 | maj 07/04/2026 | 9d2ff1a7e7e9a38990d030b5f37ae7979e3b0aca4a0b3dff734c75971f61fc6d |
| capacites-mmop-26-27-publiees.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/capacites-mmop-26-27-publiees_1775549781755-pdf | CFVU 26/02/2026, PDF 07/04/2026 | db7e2167fb3eb657af3a3ca1e7861ad4cc7768c89a9184c8f07a89ed8c42272a |
| capacites-publiees-kine-26-27.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/capacites-publiees-kine-26-27_1775553221606-pdf | 07/04/2026 | 1aa06c2247626ed27a02caa04aa28cc9f2b27430760a5a72d2b413bfe688d6f6 |
| rde-admission-pass-2026-2027.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/rde-admission-pass-2026-2027_1790672763559-pdf?INLINE=FALSE | 29/09/2026 | afea6b0067ee5a5aadd1f518e989a9c003eac33184441199c2973d2e8b97f30f |
| rde-admission-las-2026-2027.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/rde-admission-las-2026-2027_1790673137993-pdf?INLINE=FALSE | 29/09/2026 | 56a97cbe0e89266c79976240b76b4d9b2edeffb8d9fa9a10289006180473fcbd |
| mcc-option-sante-uga-2026-2027.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/tableau-mcc-option-sante-uga-2026-2027_1790673259895-pdf | 2026-2027 | fab04e3dd0b3fda5ceb7ff2eaf766abb0ea46ecaddc41b5e25e599b2c86ff854 |
| mcc-option-sante-usmb-2026-2027.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/tableau-mcc-option-sante-usmb-2026-2027_1790673281213-pdf | 2026-2027 | 2ce40a7922418ae4ea2975a8ad74eb6d65c797ea9406e215f7601b02548440d4 |
| mccc-las.html | https://medecine.univ-grenoble-alpes.fr/pass-las/las/mccc-las-891492.kjsp?RH=1618410795033 | maj 29/09/2026 | bb5fe40036c5e91ee46a84c2245bd90e8eb80773104ff68492d6bbc85f571edb |
| pass.html | https://medecine.univ-grenoble-alpes.fr/pass-las/pass/ | maj 29/09/2026 | 56b0f50369b89fa69f89aa347525b6bdabee326db5e31f06edb48c913785eb43 |
| pass-las.html | https://medecine.univ-grenoble-alpes.fr/pass-las/ | non daté | 63bf0279b80f187cb94d319e2ec76042b9cf8fd4236aa8bfb13c46d8b940ab6d |
| actualites-las.html | https://medecine.univ-grenoble-alpes.fr/pass-las/las/actualites-las-885436.kjsp?RH=1618410795033 | maj 17/07/2026 | 9ceaea4486b63cf8e1ea5f91117488ce7aaf5e3a21e8d23ce6b9294395e70bb3 |
| options-disciplinaires.html | https://medecine.univ-grenoble-alpes.fr/pass-las/pass/les-options-disciplinaires-874388.kjsp?RH=1618410774945 | contenu 2021-2022 | 6cbbcdb15eddf986fd37d0d8b7b0b828ad801f9a810889f5bd5de584cdb1f5b3 |
| dispositif-reorientation.html | https://medecine.univ-grenoble-alpes.fr/pass-las/dispositif-de-reorientation-885987.kjsp?RH=1618410774945 | maj 08/10/2026 | 3f5681ed7014ee07c52b441cf327bd24fa20d98d63d9eeec6b9ab223d3221907 |
| journee-lyceen.html | https://medecine.univ-grenoble-alpes.fr/pass-las/pass/presentations-journee-du-lyceen-1197145.kjsp | 28/01/2025 | ed3841cde289da3f7fd73f2f34aaa6bba46e777a5a13bdc0e40766c1315a1bb8 |
| journee-lyceen-2025-pass-las.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/1-journee-du-lyceen-2025-pass-las_1738223579755-pdf | 30/01/2025 | ef66f246b40ab177d1c546c8db9c934e178790c4df33648422f2a4fda83794fd |
| fiche-pass-las-2025-2026.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/fiche-pass-las-2025-2026_1738224332290-pdf?INLINE=FALSE | PDF 07/11/2024, sans couche texte (lecture visuelle p. 2) | ca853c2735cd58b6305d771c621376eeed963e624b0778a57de6761f4ddafdb5 |
| brochure-pass-las-24-25.pdf | https://medecine.univ-grenoble-alpes.fr/medias/fichier/pass-las-24-25_1706093454777-pdf?INLINE=FALSE | octobre 2023 | 8c5898acc7daab6b92e2f932d9c79a8007dc1a51c89e12755f8a1760e94c012d |
| catalogue-pass.html | https://formations.univ-grenoble-alpes.fr/fr/catalogue-2021/diplome-de-sante-12/parcours-d-acces-specifique-sante-pass-IBS1WDA1.html (finale : .../acces-aux-etudes-de-sante-pass-las-IBS1WDA1.html) | programme 2026-2027 | 37ab84d5e02ce8b086afe29a36f459754865511e08a9a19f50150e14a3dc1d2c |
| catalogue-licence-portail-sante-2027-2028.html | https://formations.univ-grenoble-alpes.fr/fr/offre-de-formation/diplome-de-sante-12/licence-portail-sante-lps-IBS1WDA1.html | programme 2027-2028 (modifiable jusqu'au 28/11/2026) | 3f506676567d5f58041e68c44b8d50de1dedbd5ba79d836a4542e0cdbabd7094 |
| rapport-parcoursup-pass-30761.pdf | pièce jointe du catalogue (attachments[8], « Rapport parcoursup 2025 PASS ») | session 2025 | f6f8d4e779e4bd5214585455ad2a1e7a8f0757f8d24d798f2166141b8b8485f8 |
| rapport-cev-pass.pdf | pièce jointe du catalogue (attachments[5]), contenu : rapport public Parcoursup session 2023 | session 2023 | f1a8a812aa043f37d341e5a9912ccdedd5b04f795ed60a7841e462abafb16cd9 |
| mentions-legales-medecine.html | https://medecine.univ-grenoble-alpes.fr/mentions-legales/ | maj 08/10/2025 | 69aff5756682612c6d2a577fd49b17544fbf27b6c8451ddf32efad04f0f7e36a |
| usmb-licence-acces-sante.html | https://www.univ-smb.fr/formation/inscription-candidature/licence-acces-sante/ | non daté | 1f7791023a135089816d7312617d65f3f198d68b5ed1ec303a87d32fc9a28263 |
| usmb-mentions-legales.html | https://www.univ-smb.fr/universite/mentions-legales/ | non daté | 01500c278f01018c77869ffa767df8e2f6e38e0f9fc4aed22c2931c1c58988e8 |

### Synthèse
capacités par voie: oui (2026-27 par filière et par voie PASS / LAS1 / LAS2-3 regroupées / passerelles / paramédicaux, + kiné ; 2027-28 non publié) | taux: non (effectifs 1300 PASS / 600 LAS seulement) | mineures/majeures: oui | rattachement: partiel (odontologie à Lyon et LAS USMB documentées, texte de convention non trouvé) | modalités: oui | réforme 2027: partiel (fiche catalogue 2027-28 renommée « Licence Portail Santé », sans autre communication) | licence: oui (reproduction soumise à autorisation écrite, copies privées non commerciales seulement)
## 04. Université de Strasbourg

Preuves : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/strasbourg/` (collecte du 10/10/2026).

**Liens Parcoursup testés** :
- https://acces-etudes-sante.unistra.fr/ -> HTTP 301 vers https://acces-etudes-sante.unistra.fr/fr, puis 301 vers https://www.unistra.fr/fr (page d'accueil générale, HTTP 200). Le lien Parcoursup tombe donc sur l'accueil de l'université : page générique, aucun chiffre. La vraie page existe sous le même sous-domaine : https://acces-etudes-sante.unistra.fr/fr/formation/sinformer/acceder-aux-etudes-sante (HTTP 200, `acceder-aux-etudes-sante.html`), liée depuis l'accueil.

**Dispositif propre, établi sur source** : ni PASS ni LAS au sens habituel. Faculté de médecine (https://med.unistra.fr/formations/acces-aux-etudes-de-sante, HTTP 200) : « À retenir : à Strasbourg il n'y aura pas de PASS, ni de licences disciplinaires avec mineure santé. La seule voie d'accès aux études de santé pour les néo-bacheliers sera la Licence Sciences pour la Santé ». Page université : « l'accès aux études de santé (médecine, maïeutique, odontologie, pharmacie) se fait par le biais d'une licence unique, mention Sciences pour la santé ». La licence SpS (L1 SpS) a 11 parcours, ce qui correspond aux 11 fiches « LAS » de Parcoursup. La 2e chance passe par une L2 ou L3 « parcours santé ».

### a. Capacités d'accueil

**2026-2027 (entrée en 2e année en septembre 2026)** : délibération du CA n° 70-2026, séance du 28 avril 2026, point 5.11.5, « Capacités d'accueil en 2ème année de 1er cycle MMOP pour l'année universitaire 2026/2027 » ; CFVU du 17 mars 2026 « par 32 voix pour » ; CA : 26 pour, 0 contre, 7 abstentions. Fichier `ca-2026-04-28-point-5.11.05-capacites-MMOP-2026-2027.pdf`, PDF scanné sans couche texte : **lecture visuelle** de la page 1 (tableau « Capacité d'accueil en DFG ouverte pour septembre 2026 ») :

| Voie | Médecine | Maïeutique | Odontologie | Pharmacie | Total |
|---|---|---|---|---|---|
| L1 SpS (voie « PASS/LAS 1 » locale, 60 ECTS) | 189 | 22 | 48 | 86 | 345 |
| L2 parcours santé et SpS * | 88 | 11 | 22 | 40 | 161 |
| L3 parcours santé et SpS * | 11 | 1 | 4 | 5 | 21 |
| Autres passerelles (>=300 ECTS ou diplômes paramédicaux) | 15 | 2 | 5 | 9 | 31 |
| Étrangers hors UE (à comptabiliser dans les contingents 60, 120 ou > 180 ECTS) | 0 | 0 | 0 | 0 | 0 |
| Capacité en DFG (hors convention) | 303 | 36 | 79 | 140 | 558 |
| Luxembourgeois | 12 | 0 | 2 | 0 | 14 |
| Convention autre faculté (Antilles) | 0 | 0 | 2 | 0 | 2 |
| Capacité en DFG - Total | 315 | 36 | 83 | 140 | 574 |

« * Au moins 30 % des places sont réservées à des étudiants ayant validé au moins 120 crédits ECTS ». « Si des places prévues pour les L2 (après 120 ECTS) ou pour les L3 (après 180 ECTS) ne sont pas pourvues après les choix définitifs des contingents concernés, elles seront reversées pour les étudiants de la L1SpS de façon à ne perdre aucune place. »

**Rentrée 2027 (entrée en 2e année en septembre 2027)** : délibération du CA n° 188-2026, séance du 29 septembre 2026, point 4.8.5, « Capacités d'accueil en 2ème année de 1er cycle MMOP et modalités d'admission en formation de santé pour l'année universitaire 2026/2027 » (CFVU du 22 septembre 2026 « avec 29 voix pour » ; CA : 27 pour, 0 contre, 2 abstentions ; fait le 30 septembre 2026). Fichier `ca-2026-09-29-point-4.08.5-capacites-MMOP-modalites-admission.pdf`, pages 1-2 scannées (**lecture visuelle**), tableau intitulé « Capacité d'accueil en DFG ouverte pour septembre 2027 » : **nombres identiques** à ceux de septembre 2026 ligne par ligne (L1 SpS 189 / 22 / 48 / 86 / 345 ; L2 88 / 11 / 22 / 40 / 161 ; L3 11 / 1 / 4 / 5 / 21 ; passerelles 15 / 2 / 5 / 9 / 31 ; hors convention 303 / 36 / 79 / 140 / 558 ; Luxembourgeois 12 / 0 / 2 / 0 / 14 ; Antilles 0 / 0 / 2 / 0 / 2 ; total 315 / 36 / 83 / 140 / 574). Ambiguïté de libellé à signaler : les deux délibérations disent « année universitaire 2026/2027 », l'une pour septembre 2026, l'autre pour septembre 2027 (la seconde vise les étudiants inscrits en L1 SpS en 2026/2027).

Millésime antérieur (CA, vote électronique du 25 septembre 2024, délibération n° 164-2024, « pour l'année universitaire 2025/2026 », tableau image titré « ouverte pour septembre 2024 », lecture visuelle) : L1 SPS 189 / 22 / 48 / 86 / 345 ; L2 88 / 11 / 22 / 40 / 161 ; L3 11 / 1 / 4 / 5 / 21 ; passerelles 15 / 2 / 5 / 9 / 31 ; hors convention 303 / 36 / 79 / 140 / 558 ; Luxembourgeois 10 / 0 / 2 / 0 / 12 ; Antilles 0 / 0 / 2 / 0 / 2 ; total 313 / 36 / 83 / 140 / 572. C'est encore ce document que la faculté de médecine publie en lien (« Capacités d'accueil [...] pour l'année universitaire 2025/2026 ») : la page de la faculté n'est pas à jour.

Kinésithérapie : aucun nombre 2026-2027 trouvé. Page université : « Le nombre de places disponibles est déterminé par l'accord entre l'Université de Strasbourg et l'Institut de formation en masso-kinésithérapie. » Seul chiffre publié trouvé : « Pour 2023 550 places MMOP et 80 places K - dont 65% environ pour L1SpS » (présentation L1SpS du 09/02/2023, faculté de médecine).

Places en L1 SpS (Parcoursup), délibération du CA n° 241-2025 du 16 décembre 2025, point 4.13.13 (`ca-2025-12-16-point-4.13.13-capacites-1er-cycle-2026-2027.pdf`, 585 p.), ligne « Capacité d'accueil Parcoursup à adopter pour 2026/2027 » par parcours : Chimie et santé 150 ; Droit et santé 80 ; Économie et gestion et santé 120 ; Mathématiques et santé 120 ; Physique et santé 115 (2025/2026 : 120) ; Plurisciences et santé 80 ; Psychologie et santé 120 (2025/2026 : 100) ; Sciences de la terre et de l'univers et santé 40 ; Sciences de la vie et santé 400 ; Sciences du sport et santé 120 ; Sciences sociales et santé 80. Somme calculée par moi : 1425 (non publiée telle quelle).

### b. Taux de réussite

Aucun taux de réussite ou d'admission publié par l'université trouvé. Éléments publiés qui ne sont pas des taux mesurés mais des règles :
- « Environ 10 % des meilleurs étudiants de chacun des 11 parcours de la 1re année de licence (L1) sont admis directement en études de santé. Les 30 % suivants environ sont admissibles par ordre de mérite et passent les épreuves orales d'admission. » (page acceder-aux-etudes-sante).
- « Pour 2023 550 places MMOP et 80 places K - dont 65% environ pour L1SpS » (présentation 2023).

Pages ouvertes sans taux : acces-etudes-sante.unistra.fr/fr/formation/sinformer/acceder-aux-etudes-sante (200) ; med.unistra.fr/formations/acces-aux-etudes-de-sante (200) ; formations.unistra.fr/.../licence-sciences-pour-la-sante-ME287.html (200) ; présentation L1SPS 2023 PDF (200) ; www.unistra.fr/fr/universite/documents/actes-reglementaires (200, 22 séances CA/CFVU de sept. 2025 à sept. 2026 parcourues) ; la page « Enquêtes et statistiques sur le parcours et le devenir des étudiants » n'a pas été atteinte (lien testé renvoyant à l'accueil www.unistra.fr/fr, HTTP 200).

### c. Mineures PASS / majeures LAS

Sans objet au sens PASS/LAS. Les 11 parcours de la L1 SpS (page université) : Chimie et santé ; Droit et santé ; Mathématiques et santé ; Physique et santé ; Plurisciences et santé ; Psychologie et santé ; Sciences économiques et de gestion et santé ; Sciences de la Terre et santé ; Sciences de la vie et santé ; Sciences du sport et santé ; Sciences sociales et santé. Trois blocs : « santé » (biologie, mathématiques, physique, chimie), « transversal », « discipline hors santé » (21 ECTS d'après le catalogue).
L2 « parcours santé » ouvrant la 2e candidature (modalités 2026/2027, chapitre 2) : SpS parcours Plurisciences et santé ; Sciences sociales ; Chimie ; Droit ; Économie et gestion ; Psychologie ; Physique ; Sciences de la Terre ; STAPS - Activité physique adaptée et santé ; Sciences de la Vie et santé ; Sciences pour l'ingénieur ; Mathématiques.

### d. Rattachement

Sans objet pour l'accès (l'université a ses facultés de médecine-maïeutique, chirurgie dentaire et pharmacie). Conventions publiées dans les capacités : places réservées aux « Luxembourgeois » (12 en médecine et 2 en odontologie pour 2026 et 2027) et « Convention autre faculté (Antilles) » (2 en odontologie). La délibération 2024-2025 (CA du 19/12/2023) mentionne aussi que les capacités d'odontologie intégraient celles de l'université de Franche-Comté « jusqu'à création d'une formation en odontologie à Besançon », puis « Plus de convention avec Besançon qui a ouvert sa formation ». À l'inverse, une PASS ou LAS validée ailleurs ne donne pas accès : « À Strasbourg, il n'est pas possible d'intégrer la 2e année [...] après avoir validé une Licence accès santé (LAS) ou un Parcours d'accès spécifique santé (PASS) dans une autre université. »

### e. Modalités

Source : « Admission en formation de santé à l'Université de Strasbourg, Année universitaire 2026/2027 », annexe de la délibération CA n° 188-2026 (texte natif), identique dans sa structure à la délibération CFVU n° 113-2025 du 23/09/2025 (millésime 2025/2026).
- Candidature : formulaire en ligne avec priorisation obligatoire des 5 filières MMOP et K, « au plus tard le 1er mai ». Une candidature vaut pour toutes les filières.
- Deux chances : « Tout candidat peut présenter deux fois sa candidature [...] sous réserve d'avoir validé au moins 60 crédits ECTS supplémentaires lors de sa seconde candidature » ; une candidature non recevable n'est pas décomptée ; 3e candidature par dérogation de la présidente.
- Admission directe (1er groupe) : au plus 50 % des places ; « A minima, pour chaque parcours, le décile supérieur des candidats inscrits dans le parcours » ; seuil par parcours fixé par le jury à un pourcentage identique pour tous les parcours, puis interclassement sur les seules UE santé et transversales.
- Oraux (2nd groupe) : « deux épreuves orales par candidat, de 10 minutes chacune » (analyse d'images en santé ; texte d'actualité en santé) ; classement final : moyenne UE santé et transversales coef. 4, oraux coef. 2.
- Échec : la L1 SpS « ne peut pas être redoublée » ; si validée, poursuite en L2 SpS Plurisciences et santé ou L2 « parcours santé » (2e chance), ou en L2 de la mention disciplinaire si le bloc disciplinaire est validé ; si le bloc santé est validé, accès possible aux formations d'auxiliaire médical (sauf kiné) avec dispenses. Si la L1 n'est pas validée : nouvelle L1 via Parcoursup puis L2 « parcours santé ».
- L2 (120 ECTS) et L3 (180 ECTS) : mêmes deux voies (50 % maximum en admission directe), réservées aux anciens inscrits en L1 SpS de Strasbourg.

### f. Réforme 2027

Aucune communication de l'Université de Strasbourg sur la réforme nationale de la rentrée 2027 trouvée sur les pages ouvertes (page université d'accès aux études de santé, page de la faculté de médecine, actes réglementaires de sept. 2025 à sept. 2026). Constat factuel : le CA du 29/09/2026 a voté des capacités « pour septembre 2027 » et des modalités d'admission 2026/2027 dans le cadre inchangé de la L1 SpS. Le mot « réforme » sur la page de la faculté désigne celle de 2020.

### g. Licence / mentions légales

https://www.unistra.fr/fr/credits-et-mentions-legales (HTTP 200), section « Propriété », phrase exacte : « Toute extraction, par transfert permanent ou temporaire, de la totalité ou d'une partie qualitativement ou quantitativement substantielle du contenu du site sur un autre support, par tout moyen ou sous toute forme que ce soit, ainsi que la réutilisation, par la mise à disposition du public de la totalité ou d'une partie qualitativement ou quantitativement substantielle du contenu du site, quelle qu'en soit la forme, est illicite. »

### Sources
| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| parcoursup-acces-etudes-sante.html | https://acces-etudes-sante.unistra.fr/ (finale https://www.unistra.fr/fr) | 10/10/2026 | a347bb2f985a47f50bf734a72c78bed82c582a112c019fd7317752f31e953187 |
| acceder-aux-etudes-sante.html | https://acces-etudes-sante.unistra.fr/fr/formation/sinformer/acceder-aux-etudes-sante | non daté | 1ab7cd49d36c4604a910db878e1e1ce1af707cd1846f89524371c1a382163138 |
| med-acces-etudes-sante.html | https://med.unistra.fr/formations/acces-aux-etudes-de-sante | non daté | 09063038ed890ce0fc195e6e81f1f7940ba8a0d5f7e770a439233629396a7a04 |
| catalogue-licence-sps.html | https://formations.unistra.fr/fr/formations/licence-LIG/licence-sciences-pour-la-sante-ME287.html | 2026-2027 | 41912f0ca99064e282b403812e8d679644ba5ba24cdef9a78d3d3d283a60e0ce |
| ca-2026-04-28-point-5.11.05-capacites-MMOP-2026-2027.pdf | https://www.unistra.fr/sites/default/files/2026-05/Point%205.11.05.%20Capacites%20MMOP%202026-2027.pdf | CA 28/04/2026 (scan, lecture visuelle) | 00f83abe5d6e25d79818c496de0b56e8647a228b02c9444693a036bfa046f233 |
| ca-2026-09-29-point-4.08.5-capacites-MMOP-modalites-admission.pdf | https://www.unistra.fr/sites/default/files/2026-10/Point%204.08.5%20-%20Capacites%20d%E2%80%99accueil%20MMOP%20et%20modalites%20d%E2%80%99admission%20formation%20sante.pdf | CA 29/09/2026 (p. 1-2 scan, annexe texte) | 91998dbbf799422443e5587399deaae382ec24d32579ef4cf8c39c881dfb0c8f |
| delib-vote-electronique-capacites-MMOP-25-26.pdf | https://handicap-dev.unistra.fr/sites/default/files/2025-10/Deliberation_-_Vote_electronique_-_Capacites_d_accueil_MMOP_25-26.pdf (la faculté lie la même délibération n° 164-2024 sous https://med.unistra.fr/websites/med/medecine/Formations/Formation_Initiale/Deliberation_-_Vote_electronique_-_Capacites_d_accueil_MMOP_25-26-1-1-1.pdf, HTTP 200, octets différents, non conservé) | CA 25/09/2024 (tableau image) | 76dccf264356f3504a42172e5a1be83b243e35dadab9b341201880bdf8e16af7 |
| capacites-MMOP-2024-2025.pdf | https://pharmacie.unistra.fr/websites/med/medecine/Formations/Formation_Initiale/Capacites_d_accueil_MMOP_2024-2025.pdf | CA 19/12/2023 | 87d757fb978094ade1e4a45b3664a148de2e6a495e4c7961d1f9697db877a1c4 |
| delib-113-2025-modalites-admission-MMOP.pdf | https://www.unistra.fr/sites/default/files/2026-01/D%C3%A9lib%20113-2025%20-%20Modalit%C3%A9s%20d%27admission%20MMOP.pdf | CFVU 23/09/2025 | dc4661d9d2573d7c0d515131ad85b598871594b4d8a5f0fb6677e5163ea98c12 |
| cfvu-2026-09-22-delib-073-2026-MCC-licence-SPS.pdf | https://www.unistra.fr/sites/default/files/2026-10/D%C3%A9lib%20073-2026%20-%20MCC%202026-2027%20-%20Licence%20SPS.pdf | CFVU 22/09/2026 | 0cfb226a7dad2fafae39c8bb958f99214c79b54d20400386616b300f771c272d |
| ca-2025-12-16-point-4.13.13-capacites-1er-cycle-2026-2027.pdf | https://www.unistra.fr/sites/default/files/2026-09/Point%204.13.13%20-%20Capacit%C3%A9s%20d%27accueil%2C%20attendus%201er%20cycle%202026-2027_0.pdf | CA 16/12/2025 | 62ec6f6a73e8d2e5ce7ca9a0c1536c19db1b7e319a37a2867a3866ac137694d2 |
| presentation-L1SPS-2023-02-09.pdf | https://med.unistra.fr/websites/med/medecine/Formations/Formation_Initiale/Presentation_L1SPS_2023_02_09.pdf | 09/02/2023 | 8f5288adc88bb4c9c6cd3431a09295da03a849fc9356ca13972207ace4a652a7 |
| instances-deliberatives.html | https://www.unistra.fr/fr/universite/organisation/instances-deliberatives-et-consultatives | non daté | 34c73e4eeb55341e5947453f582141ad342c5e51baa54c031bb25c47e3a95d17 |
| credits-mentions-legales.html | https://www.unistra.fr/fr/credits-et-mentions-legales | non daté | e9ae5f5f68e3310ddec005b2339a0d5142386024038fe1636850ff423a74a2eb |

### Synthèse
capacités par voie: oui (2026-27 et septembre 2027 votées, par filière et par voie L1 SpS / L2 / L3 / passerelles / conventions ; kiné non chiffré) | taux: non (règle « environ 10 % / 30 % suivants » seulement) | mineures/majeures: sans objet (11 parcours de L1 SpS listés) | rattachement: sans objet (conventions Luxembourg et Antilles publiées) | modalités: oui | réforme 2027: non (aucune communication ; capacités septembre 2027 votées dans le cadre actuel) | licence: oui (réutilisation substantielle déclarée illicite)
## 05. Université de Poitiers

Pas de PASS : uniquement des LAS. UFR santé, page « Accès aux études de santé » : « L'université a fait le choix de ne pas créer un portail spécifique santé pour intégrer ce type d'études. » Odontologie enseignée à Bordeaux, kiné à Poitiers et Angoulême.

**Liens Parcoursup testés** (10/10/2026, curl -L) :
- https://www.univ-poitiers.fr/espace-lyceen-ne/que-faire-apres-le-bac/licences-avec-acces-sante-las/ (14 fiches) -> 200, **capacités chiffrées** : 2026-2027, par filière, LAS 1 contre LAS 2 et 3, et par groupe A/B/C. Sauvée : `las-lyceens.html`.
- https://www.univ-poitiers.fr/espace-lyceen-ne/que-faire-apres-le-bac/licences-avec-acces-sante-las (1 fiche, La Rochelle) -> 200 après redirection vers la même URL avec `/` final : même page, mêmes chiffres.

### a. Capacités d'accueil

**2026-2027, par voie** (page lycéens `las-lyceens.html`, HTML lu ; titre : « Répartition des capacités d'accueil en santé pour l'année 2026-2027 pour les étudiants inscrits en licence accès santé en 2025-2026 ») :

| Filière | LAS 1 | LAS 2 et 3 | Passerelles (page UFR) | Total délibération CA |
|---|---|---|---|---|
| Médecine | 132 | 92 | 40 | 264 |
| Maïeutique | 13 | 10 | 3 | 26 |
| Odontologie (à Bordeaux) | 23 | 13 | pas de passerelle à Poitiers | 36 |
| Pharmacie | 36 | 28 | 16 | 80 |
| Masso-kinésithérapie (Poitiers et Angoulême) | 45 | 20 | non publié | hors délibération (« hors paraméd ») |
| Total | 249 | 163 | | 406 (hors paraméd) |

Pas de PASS, donc pas de colonne PASS. LAS 2 et LAS 3 ne sont pas séparées. La somme LAS 1 + LAS 2-3 + passerelles redonne exactement le total voté par le CA pour M, M et P (calcul de ma part : 132+92+40 = 264 ; 13+10+3 = 26 ; 36+28+16 = 80 ; odontologie 23+13 = 36).

Répartition par groupe (même page) : LAS 1 groupe A / B / C : Médecine 37 / 40 / 55 ; Maïeutique 4 / 4 / 5 ; Odontologie 6 / 7 / 10 ; Pharmacie 10 / 11 / 15 ; Kiné 13 / 13 / 19 ; Total 70 / 75 / 104. LAS 2 et 3, groupe A / B / C : Médecine 44 / 21 / 27 ; Maïeutique 5 / 2 / 3 ; Odontologie 6 / 3 / 4 ; Pharmacie 13 / 7 / 8 ; Kiné 9 / 5 / 6 ; Total 77 / 38 / 48. Groupes : A = Sciences de la vie, STAPS (et les LAS de La Rochelle) ; B = Chimie, Physique, Sciences de la terre, SPI, Mathématiques ; C = Droit, Économie-gestion, LLCER, Sciences du langage, Lettres.

**Délibération n° CA-26-09-2025-07** (séance du 26 septembre 2025, « Capacité des formations de maïeutique, de médecine, d'odontologie et de pharmacie pour l'année universitaire 2026-2027 », adoptée à l'unanimité ; page 1 en image, lecture visuelle ; l'annexe a une couche texte) :
```
                                   Capacités MMOP - 2026-2027
Médecine                                                        264
Maïeutique                                                      26
Pharmacie                                                       80
Odontologie (sous condition de signature de la
                                                                36
convention avec UB)
Total (hors paraméd)                                            406
```

**Passerelles 2026-2027** (page UFR santé, `ufrsante-passerelles.html`) : « Le nombre de places pour l'accès direct en 2ème ou 3ème année des études de Santé au titre de l'année universitaire 2026-2027 a été fixé comme suit : Maïeutique : 3 / Médecine : 40 / Pharmacie : 16 » ; « attention : pas de passerelle pour odontologie à Poitiers ».

**2027-2028 (vote de l'automne 2026)** : délibération n° CA-25-09-2026-10 (séance du 25 septembre 2026, adoptée par 22 voix pour et 2 contre ; transmise au recteur le 02/10/2026), précédée de l'avis n° CFVU-24-09-2026-05 du 24/09/2026 (24 pour, 3 contre). Les pages des délibérations sont des scans, lus visuellement. L'annexe a une couche texte :
```
                                   Capacités MMOP - 2027-2028
Médecine                                                               280
Maïeutique                                                              27
Pharmacie                                                               92
Odontologie (sous condition de signature de la
                                                                        36
convention avec UB)
Total (hors paraméd)                                                   435
```
Il n'y a pas de ventilation par voie pour 2027-2028 : c'est l'année d'admission des inscrits en LAS 2026-2027, mais le document ne la ventile pas. La kiné n'y figure pas.

### b. Taux de réussite
Aucun taux d'admission en 2e année MMOPK n'est publié (ni par voie, ni par groupe, ni par bac). L'université publie seulement des taux de **validation de la 1re année de LAS**, et elle les dit explicitement distincts : « Les données présentées ci-dessous portent sur la validation de la première année de LAS du groupe X et ne concernent pas la réussite pour l'accès aux études de santé (MMOPK) ». Millésime 2024-25, néo-bacheliers (PDF `LAS-gp-A/B/C.pdf`, déposés en 12/2025) :
- Groupe A : « 212 néo-bacheliers se sont inscrits », « 211 se sont présentés aux examens », « 195 ont validé leur 1ère année universitaire ». Taux de validation : 92 % des inscrits, 92 % des présents.
- Groupe B : « 199 néo-bacheliers se sont inscrits », « 190 se sont présentés », « 135 ont validé » ; 68 % des inscrits, 71 % des présents.
- Groupe C : « 281 néo-bacheliers se sont inscrits », « 276 se sont présentés », « 162 ont validé » ; 58 % des inscrits, 59 % des présents.

Le même document existe pour 2023-24 (`PARCOURSUP2324_LAS-A.pdf`, sans couche texte, lecture visuelle de la page 1 : groupe A, 220 inscrits, 217 présents, 179 ont validé).

Pages ouvertes sans y trouver de taux MMOPK : `las-lyceens.html` (200), UFR santé « Accès aux études de santé » https://ufrsante.univ-poitiers.fr/accueil/formations/acces-aux-etudes-de-sante/ (200 ; elle ne porte que des listes d'admis datées de 2021-2022), fiche formations K527SKI7 (200), recherche WordPress www et ufrsante sur « réussite », « admis », « jury » (0 résultat pertinent).

### c. Mineures PASS / majeures LAS
Pas de PASS. LAS (page lycéens) : Groupe A : Sciences de la vie (Université de Poitiers et La Rochelle Université), STAPS (Poitiers), Sciences pour la santé (La Rochelle Université). Groupe B : Chimie, Mathématiques, Physique, Sciences de la terre, Sciences pour l'ingénieur. Groupe C : LLCER anglais, LLCER espagnol, Lettres, Sciences du langage, Économie et gestion, Droit.

Incohérence de comptage sur les pages officielles : la page lycéens annonce « l'une des 13 L.AS », la page UFR dit « 14 licences », la liste Poitiers contient 13 mentions (plus 2 à La Rochelle). Le PDF du groupe B (2024-25) cite aussi « Informatique » parmi ses 6 mentions, alors qu'elle est absente de la liste 2026.

### d. Rattachement
- **La Rochelle Université** (LAS Sciences de la vie et Sciences pour la santé), selon la page lycéens de Poitiers : « Par convention avec La Rochelle Université (LRU), 2 mentions de licence accès santé permettent également d'accéder aux études de santé ». Ces étudiants sont classés dans le groupe A. La fiche LRU (`larochelle-licence-sps-acces-sante-detail.pdf`, « Dernière mise à jour le 22 septembre 2026 ») indique que les enseignements santé sont « donnés par les enseignants de l'Université de Poitiers, suivis à La Rochelle en visio dans une salle dédiée », avec une « inscription administrative obligatoire auprès de La Rochelle Université et de l'Université de Poitiers », et des « UE communes aux LAS des universités de Poitiers et de La Rochelle ». Le dossier de presse de rentrée 2024 de LRU donne l'ouverture en septembre 2024 (« En partenariat avec l'Université de Poitiers »), avec 20 places par LAS (« Licence Sciences de la vie Accès Santé (20 places) », « Licence Sciences pour la santé Accès Santé (20 places) »). Le texte de la convention lui-même n'est pas publié (non trouvé). Aucune place réservée à LRU dans le tableau des capacités.
- **Odontologie à Bordeaux** : la délibération de Poitiers porte « Odontologie (sous condition de signature de la convention avec UB) 36 ». Côté Bordeaux, l'avis CFVU 2025-05 (20/02/2025) et la délibération CA modificative 2026-37 (9/04/2026, annexe paginée « Délibération n°2026-38 ») portent, sous Odontologie, la ligne « LAS 60 ECTS Université de Poitiers 36 36 » (2025-2026, 2026-2027). Le libellé bordelais dit « LAS 60 ECTS », alors que Poitiers ventile ces 36 places en 23 LAS 1 et 13 LAS 2-3. Le tableau bordelais est titré par erreur « Pacifique sud » (copie de l'en-tête précédent, lecture visuelle).

### e. Modalités
Page lycéens :
- « Chaque étudiant∙e dispose de deux candidatures pour accéder aux études de santé » ; « Si vous ne postulez pas en L.AS1, vous pouvez postuler en L.AS2 et en L.AS3 » ; « L'inscription administrative en LAS ne décompte pas automatiquement de candidature contrairement à une inscription en PASS ».
- Recevabilité : avoir « validé leur 1ère année de L.AS (60 ECTS) en session 1 (sans passer par le rattrapage) », et sans compensation entre blocs : « une moyenne au bloc « enseignements de santé » ≥ 10/20 », « une moyenne au bloc disciplinaire ≥ 10/20 » et « la validation de l'UE 6 (PPPE) ».
- Jury : « admis direct », autorisation à passer les « épreuves orales d'admission », ou « non admis ». Le tutorat parle d'« oraux (épreuves du second groupe) ». Classement à l'intérieur de son groupe : « Les places disponibles sont ventilées entre les 3 groupes de L.AS ».
- Échec : si la LAS 1 est validée mais l'admission échoue, on peut « poursuivre dans l'année supérieure de licence accès santé et tenter de nouveau ». Si la LAS 1 n'est pas validée : « ne peuvent pas redoubler en L.A.S. », réorientation en L1 disciplinaire, puis inscription en L2 accès santé.
- Nombre de filières auxquelles on peut candidater : non précisé sur les pages lues.
- Page datée en partie : « Vous candidatez via Parcoursup du 15 janvier au 13 mars 2025 » (date non mise à jour).

### f. Réforme 2027
Aucune communication propre à Poitiers sur la fin de PASS/LAS trouvée. Seule mention : page « Que faire après le bac », « Informations à jour au 1er septembre 2026 - Une version actualisée pour l'année universitaire 2027-2028 sera prochainement disponible ». Cherché « 2027 », « réforme », « voie unique » dans `las-lyceens.html`, `que-faire-apres-bac.html`, la page UFR accès, la fiche K527SKI7, ainsi que dans les recherches WordPress www et ufrsante (0 résultat). La délibération CA du 25/09/2026 fixe des capacités MMOP 2027-2028 sans évoquer la réforme.

### g. Licence / mentions légales
https://www.univ-poitiers.fr/mentions-legales/ -> 200. Phrase exacte : « Les éléments textuels et graphiques de ce site sont la propriété de l'Université de Poitiers. Toute reproduction est soumise à autorisation écrite préalable. Adresser la demande à : communication@univ-poitiers.fr »

### Sources
Dossier : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/poitiers/`

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| las-lyceens.html | https://www.univ-poitiers.fr/espace-lyceen-ne/que-faire-apres-le-bac/licences-avec-acces-sante-las/ | capacités 2026-2027 (lu 10/10/2026) | 1d2b89368343df637b3eba6466e15ceab55fe991aa2861901f96c98b458cbf07 |
| CA-26-09-2025-07-Capacites-MMOP-2026-2027.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2025/10/Deliberation-n°CA-26-09-2025-07-Capacites-MMOP-2026-2027.pdf | CA 26/09/2025 | 5f3d5dc1609072c687d3fe9439e083bc57cc3651ef901e13e1f55e4969fa80a4 |
| CA-25-09-2026-10-Capacites-MMOP-2027-2028.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2026/09/Deliberation-n°-CA-25-09-2026-10-Capacites-MMOP-2027-2028.pdf | CA 25/09/2026, CFVU 24/09/2026 | fe1263d0651a2b7890fa67b42f992e987f05ff6fe72dd1341d3f639a4faed87d |
| ufrsante-passerelles.html | https://ufrsante.univ-poitiers.fr/passerelles-pour-les-filieres-maieutique-medecine-et-pharmacie/ | passerelles 2026-2027 | fd86ff77c381787a18f67499496fcc74c884c659a07f700d28eb07f714d6ef37 |
| ufrsante-acces.html | https://ufrsante.univ-poitiers.fr/accueil/formations/acces-aux-etudes-de-sante/ | non daté | 926d3f07fda425ecf390395cb73c817502610cba5153f2c3bc1c6c7e65f17353 |
| formations-acces-mmopk.html | https://formations.univ-poitiers.fr/fr/index/diplome-national-de-sante-1er-cycle-S1/diplome-national-de-sante-1er-cycle-S1/acces-aux-etudes-de-sante-medecine-maieutique-odontologie-pharmacie-et-kinesitherapie-mmopk-licence-acces-sante-las-K527SKI7.html | non daté | 9454cfcef065104ea80f563a43696969b5695e7f3498a3a05ac26c31f228e6d0 |
| LAS-gp-A.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2025/12/LAS-gp-A.pdf | 2024-25 (déposé 12/2025) | 96f8ca4b5638ce368c58179409cfa4e7634105b2f7525bf8a5165988ee0031b0 |
| LAS-gp-B.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2025/12/LAS-gp-B.pdf | 2024-25 | d2d2a6ce101d9eae0f0b0ebc4f70c9878d1fdd83fb2fd4b9bce6cd5f16917d61 |
| LAS-gp-C.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2025/12/LAS-gp-C.pdf | 2024-25 | 99f12a8749bb29a3501286bd7fe56eee0481caac064edfbca36ee8782342c2c8 |
| PARCOURSUP2324_LAS-A.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2025/01/PARCOURSUP2324_parcoursup_23_24_LAS-A.pdf | 2023-24 | 57d7646314f1b831693afc250b620b1dfbda372eea8271dad9e0e18179f53585 |
| LAS-2024.pdf | https://www.univ-poitiers.fr/wp-content/uploads/sites/10/2022/11/LAS-2024.pdf | schéma du parcours | e7baea702a2fbd2e4869e034d7495ca5aa36cdb68f50b7334efe12aabfdf8ad5 |
| que-faire-apres-bac.html | https://www.univ-poitiers.fr/espace-lyceen-ne/que-faire-apres-le-bac/ | « à jour au 1er septembre 2026 » | 981a7ffe869e973194800dbd20878f67bed4d268a324725acb4195387b84dcd6 |
| raa.html | https://www.univ-poitiers.fr/choisir-luniversite/recueil-des-actes-administratifs/ | lu 10/10/2026 | 5d205b2b8adef9caa73535c0bfb276dd087b8d07c6dcfa9b15aea5db85b0302f |
| mentions-legales.html | https://www.univ-poitiers.fr/mentions-legales/ | lu 10/10/2026 | c2f3efc072ff2bc67758547275fd1f4e04d002c7424f9af9d8b04e0fee1b5de3 |
| larochelle-licence-sps-acces-sante-detail.pdf | https://formations.univ-larochelle.fr/IMG/pdf/licence-sciences-sante-parcours-acces-sante-detail.pdf | 22/09/2026 | 464078f8154f2b5b61a04fd05dbbdf4891ad2ade07115e313017b26faf45c2ab |
| larochelle-DP-Rentree-2024.pdf | https://univ-larochelle.fr/wp-content/uploads/DP-Rentree-2024_LRUniv.pdf | rentrée 2024 | dd07d9688c995cb24731c40c9ec0877ef2fb0006bf672d70eb7a0de9d0c70c69 |
| bordeaux-2025-05-AvisCFVU-capacites-MMOP.pdf | https://nuxeo.u-bordeaux.fr/nuxeo/nxfile/default/f6834a0d-3aaf-4ae5-9512-bdc5070ecebb/file:content/2025-05_AvisCFVU_Capacit%C3%A9s_accueil_MMOP.pdf | CFVU Bordeaux 20/02/2025 | 15afa8ac0fb93359a68eb465ef08a7aa9961d48dc682101b71a6702f296e3121 |
| bordeaux-2026-37-delib-modif-capacites-MMOP.pdf | https://nuxeo.u-bordeaux.fr/nuxeo/nxfile/default/e092a945-415c-4b6c-aec2-be591dc4caa7/file:content/2026-37_D%C3%A9lib%C3%A9ration%20modificative%20capacit%C3%A9s%20d'accueil%20MMOP%20sign%C3%A9.pdf | CA Bordeaux 09/04/2026 | 5fd2518140916c9cc5a89d9edde902187cd75f0031949f13d830827e6c1f9860 |

Comment la délibération a été trouvée : l'API WordPress des médias (`/wp-json/wp/v2/media?search=capacit`) donne le PDF de 2025. La fiche RAA « deliberations-du-ca-du-25-septembre-2026 » donne celui de 2027-2028.

### Synthèse
capacités par voie: oui (2026-2027 : LAS 1 / LAS 2-3 / passerelles par filière, et par groupe ; 2027-2028 : total par filière seulement) | taux: non (seulement des taux de validation de L1 LAS par groupe, explicitement « ne concernent pas » MMOPK) | mineures/majeures: oui (pas de PASS ; 13 LAS Poitiers + 2 La Rochelle, comptage incohérent 13/14) | rattachement: partiel (La Rochelle : convention annoncée, modalités publiées, texte non publié ; odontologie : convention avec Bordeaux, 36 places dans les deux délibérations) | modalités: oui | réforme 2027: non | licence: oui (reproduction soumise à autorisation écrite préalable)
## 06. Université d'Angers

Le PASS d'Angers s'appelle PluriPASS. Il est suivi à Angers, au Mans ou à Laval (« Sur Parcoursup, il faut sélectionner PluriPASS (PASS) Angers »). Les L.AS sont ouvertes dans les licences de trois établissements : Université d'Angers (UA), Le Mans Université (LMU) et Facultés libres de l'Ouest (FLO-UCO, privé). L'odontologie se fait à Nantes, la kiné à l'IFMK du CH de Laval.

**Liens Parcoursup testés** (10/10/2026, curl -L) :
- https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/las.html (20 fiches) -> 200. Page L.AS **à un clic des capacités chiffrées** (PDF « Répartition des places en filières de santé par les différentes voies d'accès pour 2026-2027, Mise à jour du 16/12/2025 »). Sauvée : `las.html`.
- https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/pluripass.html (1 fiche) -> 200. Page PluriPASS, même PDF à un clic (fichier identique, même sha256). Sauvée : `pluripass.html`.
- https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/ua-pass/las.html (1, UCO) -> **404, mort**.
- https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/ua-pass.html (1, UCO) -> **404, mort**.
- https://angers.uco.fr/fr/etudes-de-sante-nouvelles-modalites-d-acces (3, UCO) -> curl : erreur 60, « SSL certificate problem: unable to get local issuer certificate ». Le serveur n'envoie pas le certificat intermédiaire (« Verify return code: 21 »), et WebFetch échoue pareil (« unable to verify the first certificate »). J'ai ajouté l'intermédiaire officiel HARICA « GEANT TLS RSA 1 », lu dans le champ AIA du certificat. La vérification TLS reste active. Résultat : 301 vers https://www.uco.fr/fr/, donc **page d'accueil générique, la page visée n'existe plus**.

### a. Capacités d'accueil
Les tableaux portent sur la 2e année MMOP et sur la kiné. Ventilation : PluriPASS (PASS), L1 L.AS, L2/L3 L.AS, IFSI et paramédical, passerelles, hors UE.

**Rentrée en 2e année septembre 2026 (année 2026-2027)** : délibération CA021-2025, CA du 13 mars 2025, unanimité 28 voix (après CFVU du 10/03/2025). Tableau en couche texte :
```
                         Répartition des places en filières de santé pour une rentrée
                                   en deuxième année en septembre 2026
                                         Médecine   Maïeut   Odonto    Pharma   Kiné   Total
          PluriPASS                          109      14       10        39      13     185
     IFSI 49/72/53 et formations paramédicales °  5   2        1         1       1      10
            L1 L.AS                            39       5        4        13       5      66
         L2/L3 L.AS                            68       9        7        25       9     118
        Sous-TOTAL                           221      30       22        78      28     379
         Passerelles                           11       2        0         8       0      21
  Etudiants hors UE*                            3       0        0         3       0       6
        TOTAL avec passerelles               235      32       22        89      28     406
```
(Alignement des colonnes recomposé à partir de l'extrait pdftotext ; nombres inchangés.)

**Rentrée en 2e année septembre 2027 (inscrits PASS/LAS en 2026-2027)** : délibération CFVU_089-2025 du 8 décembre 2025 (24 pour, 5 contre), puis délibération CA098-2025 du 11 décembre 2025 (unanimité, 28 voix), « Affiché et mis en ligne le : 17 décembre 2025 ». C'est aussi le PDF des pages L.AS et PluriPASS, « validé en CFVU 08/12/2025 - CA le 11/12/2025 ».

| Voie | Médecine | Maïeutique | Odontologie | Pharmacie | Kiné | Total |
|---|---|---|---|---|---|---|
| PluriPASS | 110 | 14 | 10 | 39 | 13 | 186 |
| IFSI 49/72/53 et formations paramédicales | 5 | 2 | 1 | 1 | 1 | 10 |
| L1 L.AS | 39 | 5 | 4 | 13 | 5 | 66 |
| L2/L3 L.AS | 69 | 9 | 7 | 25 | 9 | 119 |
| Sous-total | 223 | 30 | 22 | 78 | 28 | 381 |
| Passerelles | 11 | 2 | 0 | 8 | 0 | 21 |
| Étudiants hors UE | 3 | 0 | 0 | 3 | 0 | 6 |
| Total avec passerelles | 237 | 32 | 22 | 89 | 28 | 408 |

Ligne citée (`places-filieres-sante-2026-2027.pdf`) : « L1 L.AS 39 5 4 13 5 66 » ; « L2/L3 L.AS 69 9 7 25 9 119 ». La délibération montre aussi l'étape intermédiaire « PluriPASS 109+1 », « L2/L3 L.AS 68+1 », « TOTAL avec passerelles 235+2 ... 406+2 ». Il s'agit donc de +2 places en médecine par rapport à septembre 2026.

Libellé ambigu : les pages web disent « pour 2026-2027 » (année de PASS/LAS), alors que le PDF dit « rentrée en deuxième année en septembre 2027 ».

Places de L1 L.AS sur Parcoursup 2026 (présentation de rentrée L.AS 2026-2027, diapo 10, lecture visuelle) : « Places proposées sur Parcoursup en 2026 : 403 », dont Université d'Angers « 220 places 18 licences », Le Mans Université « 122 places 13 licences », UCO « 61 places 8 licences ». Pour l'UCO, la délibération CA096-2025 (11/12/2025, 22 pour, 5 contre) détaille les « Option LAS » de la colonne « capacité d'accueil Parcoursup 2026 » (colonne repérée par lecture visuelle) : Histoire 3, LEA anglais/espagnol 6, LEA anglais/allemand 5, LLCER Anglais 5, LLCER Anglais/Allemand-Anglais/Espagnol 4, Lettres 3, Psychologie 15, SVT 20. Total calculé : 61, cohérent avec la diapo.

### b. Taux de réussite
Aucun taux d'admission en 2e année MMOPK publié trouvé (ni par voie, ni par licence, ni par bac).
- La fiche ODF PluriPASS (`odf-pluripass-page.html`, et le PDF « Dernière mise à jour le 06 mars 2025 ») annonce « Retrouver les taux de réussite de ce diplôme ICI ». Ce lien mène à https://www.univ-angers.fr/fr/formations/etudier-a-l-ua/enquetes-et-statistiques.html (200), qui ne donne qu'un taux global (« En 2023-2024, le taux de réussite s'élève à 84,1% en L3 et à 88,2% en M2. »). Il renvoie ensuite vers un outil interactif Tableau Public de suivi de cohortes (https://public.tableau.com/app/profile/at.ua/viz/Suividecohortes-SITEUA/LICENCE), non lisible sans JavaScript : **non vérifié** s'il contient PluriPASS ou les L.AS.
- Pages ouvertes sans taux : `las.html` (200), `pluripass.html` (200), `pass-et-l-as.html` (200), actualités de la faculté de santé (200), livrets L.AS et PluriPASS 2026-2027, présentation de rentrée L.AS (aucune occurrence de « taux » hors pondérations ; le seul « réussite » est générique).

### c. Mineures PASS / majeures LAS
- PluriPASS : pas de mineure disciplinaire. C'est un tronc commun sur « trois grands champs disciplinaires que sont les sciences de la vie, les sciences de l'ingénieur (mathématiques, physique, chimie) et les sciences humaines et sociales », avec des UE optionnelles (« 1 étudiant choisit 1 UEO au semestre 1 et 2 UEO au semestre 2 »). La page cite des poursuites de licence (UA : Droit, Sciences économiques et de gestion, Psychologie, Informatique, Mathématiques, Sciences chimiques et physiques, Sciences du vivant et géosciences... ; LMU : Science de la vie, Physique-Chimie, Droit, Économie et Gestion, Mathématiques...).
- L.AS : règle d'exclusion plutôt que liste. « Pour les L.AS [...] les licences de l'Université d'Angers (UA) et de Le Mans Université (LMU) sont toutes possibles à l'exception : des BUT, des DEUST, des doubles licences et bivalentes, des Licences professionnelles, des remises à niveau, STAPS (Le Mans Université) possible à partir de la L2 seulement, des Licences : Culture, patrimoine et tourisme (Saumur). Animation sociale, éducative, culturelle et des loisirs (Angers) (Cholet) et Tourisme sportif, équestre et d'aventure (Saumur) ». L1 L.AS : 18 licences UA, 13 LMU, 8 UCO (diapo 10). La liste nominative des 18 licences UA n'est pas publiée sur les pages lues.
- UCO (livret L.AS) : « Histoire, LEA Anglais-Allemand, LEA Anglais-Espagnol, LLCER Anglais, LLCER Anglais-Allemand, LLCER Anglais-Espagnol, Lettres, Psychologie, Sciences de la Vie et de la Terre ».
- Sont aussi admis à candidater : CPGE de lycées conventionnés, IFSI 49/72/53 en 2e et 3e année, DTS IMRT du lycée Mongazon.

### d. Rattachement (UCO, Le Mans)
- **Convention UA / Facultés libres de l'Ouest - UCO, « relative à l'organisation des dispositifs d'accès aux études de santé, Licences accès Santé »** : texte publié en annexe de la délibération CFVU-017-2024, approuvée le 21 mai 2024 « à la majorité avec 21 voix pour, 8 voix contre et 5 abstentions ». Elle avait été **rejetée** le 8 avril 2024 (CFVU-014-2024 : « rejetée à la majorité avec 14 voix contre, 11 voix pour et 9 abstentions »).
- Contenu de la convention :
  - double inscription : « les étudiants bénéficient tous d'une double inscription aux Facultés libres de l'Ouest - UCO et à l'Université d'Angers » ;
  - modules Accès santé et Projet santé « dispensés à distance, via la plateforme Moodle de l'Université d'Angers » ;
  - information annuelle : l'UCO communique « le nombre de places proposé dans ses parcours accès santé sur Parcoursup », l'UA « le nombre de places par filières selon les différentes voies d'accès » ;
  - durée : « à compter de la rentrée universitaire 2023 et jusqu'à la fin de l'année universitaire 2027-2028 (participation aux modules LAS en 2027-2028 pour une poursuite d'études en Santé à la rentrée 2028) ».
- **Places réservées : aucune.** Ni la convention ni les délibérations de capacités n'ont de ligne UCO. Les étudiants UCO sont interclassés dans les pools communs L1 L.AS (66) et L2/L3 L.AS (119), avec ceux de l'UA et de LMU.
- Le Mans Université : ses L.AS sont rattachées à Angers (pools communs, examen « au Mans pour les étudiants du Mans et de Laval »). Pas de convention LMU lue ici (hors périmètre, slug le-mans).
- La brochure UCO de 2020 (`uco-etudes-sante-2020.pdf`) dit « en convention avec l'Université d'Angers ». Elle contient une phrase périmée et inexacte au regard des chiffres actuels : « 50 % des places sont attribuées aux étudiants issus d'une licence L.AS ». En 2027, L1 + L2/L3 L.AS = 185 sur 381 places du sous-total (calcul de ma part).
- Autres conventions vues dans les actes, non lues en détail : CFVU_107-2025 (8/12/2025), « Convention organisation des dispositifs d'accès aux études de santé LAS_IFSI » (téléchargée) ; CFVU_075-2025, « Convention partenariat Santé-Mongazon - LAS DTS Imagerie Médicale » (non téléchargée).

### e. Modalités
- Deux candidatures : « le nombre de candidatures pour les filières de santé est limité à deux sur l'ensemble du cursus LMD » ; « Deux candidatures en filière ne peuvent pas être déposées au même niveau de licence » ; « L'inscription en LAS ne vaut pas dépôt de candidature ». Une candidature n'est décomptée que si l'étudiant « DEPOSE UN DOSSIER FIN MAI 2027 ».
- Filières : « Vous pourrez prioriser de une à cinq filières de santé contingentées ».
- Deux groupes d'épreuves : « 50% des places de chaque filière seront pourvues à l'issue du 1er groupe d'épreuves (admis directs) », le reste « à l'issue du 2e groupe d'épreuves (admis après oraux) ». L.AS, 1er groupe : Accès santé (coef 2, moyenne ≥ 10/20, aucune note < 6/20 ; 5 modules sur 10 en 1re candidature, 7 en 2nde), dossier académique (coef 7, ou 9 sans modules ; moyenne 0,25 et rang 0,75 du semestre impair) et Projet santé (coef 1). 2nd groupe : « 3 Mini Entrevues Multiples (M.E.M) de 10 minutes chacune ». Classement final : « Note de l'Ecrit prise en compte pour 65 % et note des Oraux pour 35 % ». La licence doit être validée en session 1.
- PluriPASS : validation à 600 points sur 1320, compensation intégrale, « Il n'y a pas de note éliminatoire ». « le redoublement n'est pas possible ». Si la L1 n'est pas validée, entrée en santé possible seulement « à la fin d'une L2 ou L3 dans une autre composante en L2 LAS ou L3 LAS ».
- Réorientation (règles de novembre 2025, citant le décret n° 2024-747 du 5 juillet 2024) : PluriPASS non validé, pas de redoublement ni de L1 LAS, L1 sans accès santé autorisée. L1 LAS, « un redoublement ou une réorientation en L1 (sans accès santé) sont autorisés », mais pas d'autre L1 LAS ni de PluriPASS.
- Échec en santé : poursuite en L2/L3 L.AS de sa licence ou en LMD (diapo « Voies d'accès »).

### f. Réforme 2027
Une seule mention institutionnelle trouvée, sans détail. Présentation de rentrée L.AS 2026-2027, diapo 4 (texte et lecture visuelle) : « A partir de l'année 2027-2028 : Réforme des voies d'accès ». Rien sur les pages web L.AS, PluriPASS ou PASS et L.AS, ni dans les actualités de la faculté, ni dans les livrets (recherche « 2027 », « réforme », « voie unique »). La convention UCO court jusqu'à 2027-2028 « pour une poursuite d'études en Santé à la rentrée 2028 », ce qui suppose une dernière cohorte LAS en 2027-2028 (c'est le texte de la convention, pas une annonce de réforme).

### g. Licence / mentions légales
- **Université d'Angers**, page « Crédits » du pied de page, https://www.univ-angers.fr/fr/lien-de-bas-de-page/credits.html -> 200 : « L'ensemble de ce site relève de la législation française et internationale sur le droit d'auteur et la propriété intellectuelle. Tous les droits de reproduction sont réservés, y compris pour les documents téléchargeables et les représentations iconographiques et photographiques. La reproduction de tout ou partie de ce site sur un support électronique quel qu'il soit est formellement interdite sauf autorisation expresse du directeur de la publication. »
- **UCO** : https://angers.uco.fr/fr/mentions-legales -> **403**. Le site angers.uco.fr redirige vers www.uco.fr, dont https://www.uco.fr/fr/mentions-legales-uco -> 200 (chaîne TLS complétée comme ci-dessus) : « En application de la loi du 11 mars 1957 (art. 41) et du code de la propriété intellectuelle du 1er juillet 1992, toute reproduction, divulgation, distribution, représentation, traduction, diffusion, modification, transcription, partielle ou totale, de ce site pour un usage autre que celui privé, est interdite sans l'autorisation préalable, expresse et écrite du directeur de publication. »

### Sources
Dossier : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/angers/` (URL complète de chaque délibération dans le fichier `<nom>.pdf.url` voisin).

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| las.html | https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/las.html | lu 10/10/2026 | b36b4b10e1e7a9d14f88088dabce67ddf80edffca7daecb65c839e403833b5c5 |
| pluripass.html | https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/pluripass.html | lu 10/10/2026 | f45657ff8dbd403ea83136a6ca9d87c8b401a5019a6bfff3be1160be0aabc497 |
| pass-et-l-as.html | https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as.html | lu 10/10/2026 | 8c3bde167c5efa3e40d40e4aef382acccbf5f63c15b8eb26cad5ebb460b8b4f6 |
| places-filieres-sante-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-535-2/2026-2027%20Places%20en%20Filieres%20Sante.pdf?download=true | MAJ 16/12/2025 (CFVU 08/12, CA 11/12/2025) | 11ec9b7cb411c09c89d733b62a184868bd1de5f022733d0f7d7fd9d25757d355 |
| places-filieres-sante-2026-2027-pluripass.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-428/2026-2027%20Places%20en%20Filieres%20Sante.pdf?download=true | idem (identique) | 11ec9b7cb411c09c89d733b62a184868bd1de5f022733d0f7d7fd9d25757d355 |
| CA_098-2025_places-sante-sept2027.pdf | actes CA 2025_12_11, CA_098-2025 (voir .url) | CA 11/12/2025 | 605c31b4f1aabc1268fd862fd77fcf4268764b61cacf69e1a499dcbbc265d264 |
| CFVU_089-2025_places-sante-sept2027.pdf | actes CFVU 2025_12_08, CFVU_089 (voir .url) | CFVU 08/12/2025 | aed2a60849ab17afef9f656351c15b604b9f1ebbaf7a04cd30a3ebf760e8ca1b |
| CA_021-2025_places-sante-sept2026.pdf | actes CA 2025_03_13, CA_021-2025 (voir .url) | CA 13/03/2025 | fb68996db7585d5fe59519cf6eca1b812b67def36658222d8a6f62c2b9ec7aee |
| CA_096-2025_parcoursup-capacites-FLO.pdf | actes CA 2025_12_11, CA_096-2025 (voir .url) | CA 11/12/2025 | 9da77fccea7f9cdab6f7b5875af5946e1f9e09f734f6bbe5bfa9bbeb657459fa |
| CFVU_017-2024_convention-UA-FLO-LAS.pdf | actes CFVU 2024_05_21, CFVU_017 (voir .url) | CFVU 21/05/2024 | ff4186018e00f7a419faaa5b157b559dec7b3256c98f72035f413ee3a8dd163b |
| CFVU_014-2024_convention-UA-FLO-LAS.pdf | https://www.univ-angers.fr/_shared-resource/all/Actes%20administratifs%20des%20conseils%20centraux/Commission%20de%20la%20formation%20et%20de%20la%20vie%20universitaire/Actes%20administratifs%20et%20relev%C3%A9s%20de%20d%C3%A9cisions%20de%20la%20CFVU/D%C3%A9lib%C3%A9rations/D%C3%A9lib%C3%A9rations%202024/CFVU_2024_04_08/CFVU_014_Convention%20UA%20-%20FLO%20-%20LAS_AL.pdf?download=true | CFVU 08/04/2024 (rejet) | b586e81fcfdd24a07060e45879cb67b2078a4fdf76141fa1eeaab41f64f1b17a |
| CFVU_107-2025_convention-acces-sante-LAS-IFSI.pdf | actes CFVU 2025_12_08, CFVU_107 (voir .url) | CFVU 08/12/2025 | 0d1bc9f792712dbf0f26843c72b754c11eb8316db9f19104e89d39c0b68ad54a |
| rentree-LAS-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouveau-contenu-simple-1990/Rentr%C3%A9e%20L.AS%2026-27%20+%202atp%20VF.pdf?download=true | rentrée 2026 | 55a238110addafecdcea8196938474e629f0e88813d6e60d544b27adaeefb948 |
| livret-LAS-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-1075/Livret%20etudiant%20Lience%20Acc%C3%A8s%20Sant%C3%A9%202026-2027.pdf?download=true | 2026-2027 | 31994e02a641ef7a00294df0c72de417f737ea42921ee3418c9f900586103b3a |
| livret-PluriPASS-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouveau-contenu-simple-44/Livret%20etudiant%20PluriPASS%202026-2027.pdf?download=true | 2026-2027 | e7329fb2a8c0899e22f2dc38830215f1a012fe91be5f208b394081ebf028ccc3 |
| regles-reorientation-PASS-LAS-2026.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-1158/2026%20Regles%20reorientation%20PASS%20LAS.pdf?download=true | novembre 2025 | b2a5e2912a084bf4fc72792f3c6951bd69c4112d61dd11ace5a108d39efac25a |
| odf-pluripass.pdf | https://formations.univ-angers.fr/plugins/odf-web/odf/_content/program-paces-3-2/PluriPASS.pdf | MAJ 06/03/2025 | aafab1990757854eef54ff19f15583d3197ba179024c3e00981d3de1864232e5 |
| odf-pluripass-page.html | https://formations.univ-angers.fr/fr/offre-de-formation/docteur-d-etat-sante-DDES/sciences-technologies-sante-STS/pluripass-BOO8BOHD.html | lu 10/10/2026 | fa3f6a41b0dd8797345dd0a323226feaffd46b9a47fbf13fc577268f73940d05 |
| ua-enquetes-statistiques.html | https://www.univ-angers.fr/fr/formations/etudier-a-l-ua/enquetes-et-statistiques.html | lu 10/10/2026 | 56b50bbf44a7e6dad443c4da237acc877b9872472d30d3fb6224a564e9b1af16 |
| ua-actes.html | https://www.univ-angers.fr/fr/lien-de-bas-de-page/actes-et-infos-publiques.html | lu 10/10/2026 | 2063852988ff6f98673c004a363404ec8c1043a43084237eb1997313b987299e |
| ua-actes-conseils.html | https://www.univ-angers.fr/fr/lien-de-bas-de-page/actes-et-infos-publiques/actes-administratifs-des-conseils-centraux.html | lu 10/10/2026 | f20ceb6f58e69e8c1a58f9718c858cb46639efafebe39f7303bb0f141ca2602d |
| ua-credits.html | https://www.univ-angers.fr/fr/lien-de-bas-de-page/credits.html | lu 10/10/2026 | be7f6e42a79b98e39e0909a53eb99f3d609defcb0af19be7a12ca456db83ffc2 |
| uco-etudes-sante.html | https://angers.uco.fr/fr/etudes-de-sante-nouvelles-modalites-d-acces (-> https://www.uco.fr/fr) | lu 10/10/2026 | 9ed51638322546ad560e9f4f1dabaa46983ba09ae37b8238f949510eea64c311 |
| uco-etudes-sante-2020.pdf | https://angers.uco.fr/sites/default/files/2020-02/etudes-sante.pdf | rentrée 2020 | d6e9500672e934ec82d3c878acc4dec3259f2c16f814552386ee793ac143d50f |
| uco-mentions-legales.html | https://www.uco.fr/fr/mentions-legales-uco | lu 10/10/2026 | 08b9dddd44f430a5731f89274f96de1bf72c89bf7e3cf2bef4a54f9e839135e9 |

Note d'outillage : le lien du recueil libellé « CFVU_014 » de 2023 (CFVU_2023_01_23) est une autre convention (département de sciences de la réadaptation, Laval) ; il ne faut pas le confondre avec CFVU_014-2024.

### Synthèse
capacités par voie: oui (sept. 2026 et sept. 2027, filière x PluriPASS / L1 L.AS / L2-L3 L.AS / IFSI-paraméd. / passerelles / hors UE, délibérations CA et CFVU) | taux: non (renvoi vers un outil Tableau Public non lu ; aucun taux MMOPK lu) | mineures/majeures: partiel (PluriPASS sans mineure ; L.AS définies par exclusion, liste nominative seulement pour l'UCO) | rattachement: oui (convention UA-FLO-UCO publiée, double inscription, pas de places réservées ; 61 places L1 LAS UCO sur Parcoursup 2026) | modalités: oui | réforme 2027: partiel (une ligne sur une diapo de rentrée) | licence: oui (UA : reproduction interdite sauf autorisation ; UCO : idem, page angers.uco.fr en 403, lue sur www.uco.fr)
## 07. Sorbonne Université

**Liens Parcoursup testés** (10/10/2026) :
- https://sante.sorbonne-universite.fr/formations/etudes-medicales/pass-et-las -> 200, pas de redirection / **capacités chiffrées** (tableaux par filière et par voie, médecine, maïeutique, odontologie, pharmacie), liste des mineures PASS et des 15 LAS, lien vers le PDF MCC PASS-LAS 2026-2027. Page "Publié le 18/02/2020 - Mis à jour le 29/09/2026".
- https://sante.sorbonne-universite.fr/ -> 200, pas de redirection / **page générique** (accueil de la Faculté de santé, aucun chiffre PASS/LAS).

Note de cohérence Parcoursup : le lien PASS-et-LAS porte 10 fiches (2 options PASS + 8 LAS Lettres), l'accueil 7 fiches (= les 7 LAS Sciences). Les 15 LAS listées par l'université = 7 Sciences + 8 Lettres.

### a. Capacités d'accueil

Source : page HTML pass-et-las (mise à jour 29/09/2026). Libellé exact des tableaux : « Capacité d'accueil en médecine et maïeutique 2026-2027 pour la rentrée 2027-2028 » et « Capacité d'accueil en Odontologie et pharmacie 2026-2027 pour la rentrée 2027-2028 ». Lecture : places pour les étudiants inscrits en PASS/LAS en 2026-2027, entrée en 2e année en 2027-2028.

| Voie | Médecine | Maïeutique | Odontologie | Pharmacie | Kiné |
|---|---|---|---|---|---|
| PASS | 215 | 13 | 15 | 57 | non publié |
| LAS 1 | 3 | 2 | 2 | 14 | non publié |
| LAS 2 - LAS 3 | 212 | 11 | 13 | 44 | non publié |
| Passerelles | non publié | non publié | non publié | non publié | - |
| (somme calculée, pas publiée) | 430 | 26 | 30 | 115 | |

Lignes du document (extrait texte de pass-et-las.html, une cellule par ligne) :
```
Capacité d'accueil en médecine et maïeutique 2026-2027 pour la rentrée 2027-2028
Parcours / Médecine / Maïeutique
PASS (Parcours Accès Spécifique Santé)  215  13
LAS1 (éligibles les étudiant(e)s ayant validé 60 ECTS de licence et 10 ECTS de l'option santé)  3  2
LAS2- LAS3 (éligibles les étudiant(e)s ayant validé au moins 120 ECTS ( 2ème et 3ème année de Licence) et au moins 10 ECTS de l'option santé)  212  11
Capacité d'accueil en Odontologie et pharmacie 2026-2027 pour la rentrée 2027-2028
Parcours / Odontologie / Pharmacie
PASS  15  57
LAS1  2  14
LAS2- LAS3  13  44
```
Odontologie et pharmacie ne sont pas formées à Sorbonne : admission à l'UFR d'odontologie de l'Université Paris Cité et à la Faculté de pharmacie Paris-Saclay (Châtenay-Malabry), par convention. **Recoupement** : la délibération C-FAC 2026-46 de la Faculté de santé de Paris Cité (17/09/2026, voir section 08) liste pour l'odontologie « SU : PASS/L1SpS 15, L.AS 1 2, L.AS 2/3/Master 13, Total 30 » (lecture visuelle), identique à la page Sorbonne.

Kinésithérapie (EKP ou IFMK AP-HP) et ergothérapie (ADERE) : conventions citées, nombre de places non publié sur les pages ouvertes.
Délibération CA ou CFVU portant ces nombres : **non trouvée**. Le PDF MCC 2026-2027 (avis CFVU du 24/09/2026) ne contient pas les nombres ; il dit seulement que la faculté « conventionnera avec les universités proposant les formations d'odontologie et pharmacie en indiquant le nombre de places proposées pour chacun des parcours ». Capacités pour la rentrée 2026-2027 (cohorte 2025-2026) : non relevées sur le site officiel (la page n'affiche plus que 2027-2028).

Règle LAS (MCC p. 15-16) : « la capacité d'accueil via les LAS pourra ne pas être pourvue dans sa totalité. Celle-ci doit être considérée comme une capacité globale sans répartition entre LAS2 et LAS3 à laquelle s'ajoute celle des LAS1. »

### b. Taux de réussite
Aucun taux publié trouvé. Pages ouvertes :
- https://sante.sorbonne-universite.fr/formations/etudes-medicales/pass-et-las -> 200 (aucun taux)
- https://sante.sorbonne-universite.fr/ -> 200 (aucun taux)
- https://sante.sorbonne-universite.fr/sites/default/files/media/2026-09/DFS_MCC_PASS-LAS%2026-27.pdf -> 200 (aucun taux)
- https://sante.sorbonne-universite.fr/formations/inscription-et-acces-aux-ressources/inscriptions-pass -> 200 (aucun taux)
- https://www.sorbonne-universite.fr/formation-et-vie-etudiante/candidater-et-sinscrire/candidature-en-licence-1 -> 200 (aucun taux)
- https://www.sorbonne-universite.fr/formation-et-vie-etudiante/candidater-et-sinscrire/inscription-en-formation-medicale-et -> 200 (aucun taux)
- Recherche web site:sorbonne-universite.fr : aucun résultat officiel (seulement des sites tiers, non retenus).

### c. Mineures PASS / majeures LAS
PASS, 2 mineures (page et MCC p. 1) : « Option disciplinaire sciences : Biologie-Chimie-Physique » ; « Option disciplinaire lettres : Sciences du langage - Lettres, Édition, Scénario et Médias (LESEM) ».
LAS, 15 pour la rentrée 2026-2027 (MCC p. 1) :
- Faculté des sciences et d'ingénierie (7) : Portail Sciences de la Vie-Chimie-Sciences de la Terre ; Portail Chimie-Sciences de la Terre-Mécanique ; Portail Physique-Chimie ; Portail Sciences de l'ingénieur : Électronique-Mécanique ; Portail Électronique-Informatique ; Portail Mathématiques-Physique-Mécanique ; Portail Mathématiques-Informatique (tous « Mineure Santé »).
- Faculté des lettres (8) : Histoire ; LESEM ; Lettres Sciences du langage ; Philosophie ; LLCER Anglais ; LLCER Allemand ; LLCER Espagnol ; LLCER Italien (tous « module santé »).
Note : la page HTML dit encore « quinze L.AS pour la rentrée universitaire 2025-2026 », le MCC dit « pour la rentrée 2026-2027 quinze (15) LAS ».

### d. Rattachement
Sans objet pour les LAS (Sorbonne a une faculté de santé). À noter : Sorbonne ne forme que médecine et maïeutique ; odontologie -> Université Paris Cité, pharmacie -> Université Paris-Saclay, kiné -> EKP ou IFMK AP-HP, ergothérapie -> ADERE, soins infirmiers -> 10 IFSI partenaires (page et MCC p. 10).

### e. Modalités (MCC PASS-LAS 2026-2027, avis CFVU 24/09/2026)
- Nombre de filières : pas de limite chiffrée. LAS : candidature par e-mail avec « Une lettre de motivation en indiquant leur choix de filières ainsi que l'ordre de préférence ». Choix final en « amphithéâtre de garnison » selon le rang, « dans la limite des places offertes ».
- Deux groupes d'épreuves. PASS : 1er groupe = écrits ; « Le pourcentage des admis à l'issue du premier groupe d'épreuves ne peut excéder 50% du nombre de places offertes pour chaque filière ». Note finale après oraux : « 2/3 pour la moyenne du bloc santé et 1/3 pour la moyenne des épreuves orales ».
- LAS : 1er groupe = examen du dossier, coefficients LAS1 « Moyennes BAC : coeff 1 / Moyenne L1 S1 (hors UEs santé) : coeff 2 / Moyenne UE santé : coeff 5 » ; LAS2 total 16 (UE santé coeff 10) ; LAS3 total 25 (UE santé coeff 15). Oraux : « deux épreuves de 10 minutes chacune » ; classement final « 2/3 pour la note du dossier et 1/3 pour la note finale des épreuves orales ».
- Seuils : notes seuils fixées par le jury (admission directe, admissibilité aux oraux, admission par filière), non chiffrées. Validation obligatoire de 60 ECTS (PASS : bloc santé et mineure non compensables entre eux, moyenne au moins 10/20 chacun) ; LAS : « La validation des 10 ECTS de l'option santé est obligatoire pour une candidature ».
- Échec PASS : « Un étudiant ayant validé 60 ECTS en PASS sans être admis dans une de ces filières peut candidater pour une inscription en LAS2 afin de tenter sa 2ème chance qu'il pourra présenter au cours de sa LAS2 ou de sa LAS3. » PASS non validé : retour Parcoursup en L1 (« Il ne pourra s'inscrire en LAS2 l'année suivante que s'il valide sa première année de Licence »). Le MCC ne prévoit pas de redoublement du PASS (déduit de l'absence de disposition, non énoncé tel quel).
- Deux chances : « Tout candidat peut présenter deux fois sa candidature ... sous réserve d'avoir validé au moins 60 crédits ECTS supplémentaires lors de sa seconde candidature. » Dérogation 3e candidature « dans la limite de 8 % du nombre total de places ». « l'inscription en PASS épuise une des possibilités de candidature ».
- Admission avec rattrapage : 60 ECTS validés en seconde session = accès L2 sans admissibilité santé (sauf places kiné/ergo non pourvues).

### f. Réforme 2027
Aucune communication de Sorbonne Université trouvée sur la fin du PASS/LAS en 2027. Pages ouvertes : les 6 pages listées en b (toutes 200, aucune mention de la réforme 2027) ; le MCC 2026-2027 ne mentionne pas la réforme. Recherche web site:sorbonne-universite.fr « réforme accès santé 2027 » : aucun résultat officiel.

### g. Licence / mentions légales
- https://sante.sorbonne-universite.fr/mentions-legales -> 200 : « La reproduction de tout ou partie de ce site sur un support électronique est autorisée pour un usage privé sous réserve d'en indiquer la source et en mentionnant "Droits réservés". » (précédée de « Ce site est la propriété exclusive de Sorbonne Université. »)
- https://www.sorbonne-universite.fr/mentions-legales -> 200 : phrase identique.
Pas de licence ouverte : usage privé seulement.

### Sources
| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| sorbonne/pass-et-las.html | https://sante.sorbonne-universite.fr/formations/etudes-medicales/pass-et-las | mise à jour 29/09/2026 | 74cb517455e417d5eacb93a517b6fd1b214fe1ae98fd94d191c0d383ad7540cc |
| sorbonne/DFS_MCC_PASS-LAS_26-27.pdf | https://sante.sorbonne-universite.fr/sites/default/files/media/2026-09/DFS_MCC_PASS-LAS%2026-27.pdf | conseil UFR 15/09/2026, CFVU 24/09/2026 (PDF modifié 29/09/2026) | dbc06a32849f160db3d69343e4791b24130d16bbb4e0a4202c2c28b31334cd78 |
| sorbonne/accueil-sante.html | https://sante.sorbonne-universite.fr/ | relevé 10/10/2026 | 84f03acca0f90cfdc193a0fd9dbe84a70a2b523cce70427b56b1722dc065951e |
| sorbonne/sante.sorbonne-universite.fr_formations_inscription-et-acces-aux-ressources_inscriptions-pass.html | https://sante.sorbonne-universite.fr/formations/inscription-et-acces-aux-ressources/inscriptions-pass | mise à jour 24/08/2026 | e8083ba2100527bd7874e325ad883baeb7f8f79273ea4b66c3a61cd21d8c22d5 |
| sorbonne/su-candidature-en-licence-1.html | https://www.sorbonne-universite.fr/formation-et-vie-etudiante/candidater-et-sinscrire/candidature-en-licence-1 | relevé 10/10/2026 | 13053222869d5c804f95e553820577cd5912da5b8629385cd5471719bdbdb18b |
| sorbonne/su-inscription-en-formation-medicale-et.html | https://www.sorbonne-universite.fr/formation-et-vie-etudiante/candidater-et-sinscrire/inscription-en-formation-medicale-et | relevé 10/10/2026 | 85b73a1e1cc968cb95ff18b86088f27ea0cfb41ad7ebafc50e07d41db3db335f |
| sorbonne/sante.sorbonne-universite.fr_mentions-legales.html | https://sante.sorbonne-universite.fr/mentions-legales | relevé 10/10/2026 | 1cefe387a998af065e4dbc8208bdeafb96dc80514247dae9487a6bd68e721325 |
| sorbonne/www.sorbonne-universite.fr_mentions-legales.html | https://www.sorbonne-universite.fr/mentions-legales | relevé 10/10/2026 | d4357d20260057341880617bd0604a3e00f9ecc11fefa661df8bf45cd408f04a |
| inalco/D-CFAC-SANTE-2026.46-capacite-accueil-2027-2028.pdf (recoupement odontologie) | https://u-paris.fr/sante/wp-content/uploads/sites/19/2026/10/D-CFAC-SANTE-n2026.46-capacite%CC%81-accueil-2027-2028.pdf | 17/09/2026, publié 24/09/2026 | c1985dc55fcb9bc953f559c23353ee4ddd981a565f76a5995ea11285d0f7d4c5 |

Racine : ~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/

### Synthèse
capacités par voie: oui pour MMOP (PASS / LAS1 / LAS2-3, rentrée 2027-2028, page HTML 29/09/2026), non pour kiné et passerelles, délibération CA/CFVU non trouvée | taux: non | mineures/majeures: oui (2 mineures, 15 LAS) | rattachement: sans objet (odonto -> Paris Cité, pharma -> Paris-Saclay par convention) | modalités: oui (MCC 2026-2027) | réforme 2027: non | licence: oui (usage privé, « Droits réservés »)
## 08. INALCO (Institut national des langues et civilisations orientales)

**Liens Parcoursup testés** (10/10/2026) :
- https://u-paris.fr/sante/l-as-licence-acces-sante/ (37 fiches, établissements INALCO et Université Paris Cité) -> 200, pas de redirection / **page générique de Paris Cité avec lien vers capacités chiffrées** : la page HTML ne porte pas de nombre de places, mais renvoie (« Capacités accueil Accès Santé 2027/2028 ») vers la délibération PDF C-FAC 2026-46, qui porte les nombres par filière, voie et groupe de licences. Elle cite « Licences INALCO (partenaire de l'université) » et « 17 LLCER Inalco » dans le groupe Langues. Page modifiée le 08/10/2026 (API WordPress).
- Le lien Parcoursup des fiches INALCO ne pointe vers aucune page de l'INALCO.

### a. Capacités d'accueil

**Aucun nombre de places MMOPK propre à l'INALCO n'est publié.** Les LAS de l'INALCO sont classées dans le « Groupe Langues » de Paris Cité, avec des licences de Paris Cité (LEA Anglais-Allemand, LEA Anglais-Espagnol, LLCER Études anglophones, LLCER coréen en LAS2-3, LLCER chinois/vietnamien). Les places de ce groupe sont communes.

Document : délibération n° C-FAC 2026-46, Conseil de faculté de la Faculté de santé Université Paris Cité, séance du 17/09/2026, « Point n° 5.c : Point Formation - Capacité d'accueil Accès santé 2027-2028 - vote pour approbation » (Pour 21, Contre 0, Abstention 7), « Publié le : 24 SEP. 2026 ». PDF scanné sans couche texte : **lecture visuelle** (pdftoppm 100 dpi), pages 1 à 5.

Page 5, « Capacités en MMOP pour rentrée en filières 27-28 » (LAS de Paris Cité et de l'INALCO, par groupe) :

| Voie / groupe | Médecine | Pharmacie | Odontologie | Maïeutique | Total publié |
|---|---|---|---|---|---|
| L.AS 1 (capacité totale) | 64 | 21 | 10 | 3 | 98 |
| dont Gpe Sciences | 40 | 19 | 8 | 1 | |
| dont Gpe SH | 17 | 1 | 1 | 1 | |
| **dont Gpe Langues (contient les 17 LAS INALCO)** | **7** | **1** | **1** | **1** | |
| L.AS 2 / 3 / Master (capacité totale) | 263 | 88 | 27 | 17 | 395 |
| dont Gpe Sciences | 227 | 75 | 19 | 8 | |
| dont Gpe SH | 28 | 8 | 6 | 6 | |
| **dont Gpe Langues** | **8** | **5** | **2** | **3** | |
| Total des capacités | 327 | 109 | 37 | 20 | 493 |

Page 2, « Accès aux filières de santé - capacités TOTALES et répartition, Pour la rentrée universitaire en filières 2027-2028 » (Paris Cité + places venant d'universités émettrices) :

| Voie | Médecine | Pharmacie | Odontologie | Maïeutique | Total |
|---|---|---|---|---|---|
| PASS / L1SpS | 377 | 125+2+28=155 | 37+22+7=66 | 26+5=31 | 629 |
| L.AS 1 | 64 | 21+1+10=32 | 10+25+3=38 | 3+2=5 | 139 |
| L.AS 2 / 3 | 263 | 88+1+20=109 | 27+29+5=61 | 17+3=20 | 453 |
| Passerelles | 40 | 30 | 17 | 7 | 94 |
| Accès direct hors UE | 10 | 5 | 4 | 1 | 20 |
| Etudiants UE | 5 | 7 | 0 | 0 | 12 |
| Total | 759 | 338 | 186 | 64 | 1347 |

Ligne sous le tableau : « Capacité totale, toutes filières confondues hors Kiné, de 1347 places en tenant compte des universités émettrices ». Page 3 détaille les universités émettrices (Corte pharmacie 2/1/1 ; SPN odonto 7/3/5, pharma 28/10/20, maïeutique 5/2/3 ; odontologie : SU 15/2/13, Paris-Saclay 7/3/5, UPEC -/10/6, UVSQ -/10/5, total 22/25/29). Page 4 : places de maïeutique reversées à l'UVSQ : PASS 11, L.AS 1 0, L.AS 2/3/M 12, total 23.

Kinésithérapie : non incluse dans la délibération. Capacités kiné publiées seulement pour la rentrée 2026-2027, sans répartition par groupe, dans la présentation JPO du 07/02/2026 (p. 29, extrait pdftotext) :
```
Nom IFMK       statut    Places PASS   Places L.A.S
EFOM           privé        8              4
EKP (ADERF)    privé        8              8
ASSAS          privé        4              7
ENKRE          public       12             4
APHP           public       5              1
TOTAL                      37            24
```
Capacités MMOP pour la rentrée 2026-2027 (même JPO, p. 28) : « PASS 375 125 37 26 563 / L.AS 1 64 21 10 3 98 / L.AS 2/3, Master 263 88 27 17 395 / Total 702 234 74 46 1056 », sans répartition par groupe.

Capacité d'accueil en L1 (places en licence, PAS des places MMOPK) : page INALCO « 17 licences L.AS sont ouvertes avec de 10 à 15 places par langue (une langue = une licence) » ; flyer 2024 « La capacité d'accueil a été fixée à 195 places. » ; communiqué 2020 « La capacité d'accueil a été fixée à 160 places, 15 licences sont ouvertes ».

Reversement des places non pourvues (livret MCCC LAS 2026-2027, p. 14) : « Les places non pourvues dans le groupe Langues niveau L1 seront reportées dans le groupe SH niveau L1. » et « Les places non pourvues dans le groupe Langues niveau L2+L3 seront reportées dans le groupe SH niveau L2+L3+Master. »

### b. Taux de réussite
Aucun taux publié trouvé (ni INALCO ni Paris Cité). Pages ouvertes :
- https://u-paris.fr/sante/l-as-licence-acces-sante/ -> 200
- https://u-paris.fr/sante/pass-parcours-dacces-specifique-sante/ -> 200
- https://u-paris.fr/sante/faq-acces-sante/ -> 200
- https://u-paris.fr/sante/rentree-2026-2027/ -> 200
- Présentation JPO 07/02/2026 (PDF, 28 p.) -> 200, aucun taux
- Livret MCCC LAS 2026-2027 (PDF) -> 200, aucun taux
- https://www.inalco.fr/formations/licence-las -> 200, aucun taux
- Recherche API WordPress u-paris.fr/sante (« 2027 », « réforme ») : aucun article de résultats

### c. Mineures PASS / majeures LAS
L'INALCO n'a pas de PASS. LAS INALCO (livret 2026-2027, annexe p. 15) : « L.AS de l'Inalco (Albanais, Arabe Maghrébin, Arabe Littéral, Arménien, Berbère, Grec, Haoussa, Hébreu, Khmer, Malgache, Polonais, Roumain, Russe, Swahili, Tamoul, Turc, Wolof) », soit 17 licences LLCER. Mineure santé : Paris Cité, 12 ECTS, 4 UE de 3 ECTS (UE1 Chimie, Biophysique ; UE2 Biochimie, Biologie cellulaire ; UE3 Histologie-Embryologie-Anatomie, Médicament ; UE4 SHS et Santé publique), en distanciel pour l'INALCO.

### d. Rattachement
- Université de rattachement : **Université Paris Cité** (Faculté de santé). INALCO : « L'Inalco, en collaboration avec Université Paris Cité, propose des licences Accès Santé (L.AS) dans 17 langues « orientales ». » ; « l'étudiant suivra des enseignements de la Mineure santé dispensés par Université Paris Cité (12 ECTS) en distanciel » ; candidature « aux filières santé d'Université Paris Cité ».
- Paris Cité : liste « Licences INALCO (partenaire de l'université) » ; livret : « Le présent document détaille les modalités d'admission en filière de santé pour les étudiants inscrits à l'Accès Santé en Licence de l'université Paris Cité et de l'Inalco. »
- Texte de la convention INALCO / Paris Cité : **non publié** sur les pages ouvertes (non trouvé).
- Places MMOPK réservées à l'INALCO : **non publiées** ; seulement le groupe Langues (L1 : 7/1/1/1 ; L2-3-Master : 8/5/2/3 en médecine/pharmacie/odontologie/maïeutique, rentrée 2027-2028), partagé avec des licences de Paris Cité.
- Tutorat : INALCO (service R.E.V.E) pour la langue, A2SUP (Association pour l'Accès Santé Université Paris Cité) pour la santé.
- La page INALCO est datée : elle parle des « Langues ouvertes à la rentrée 2024 », de « En 2024-2025, 17 langues » et renvoie au livret LAS 2024-2025 (« validé en Commission Formation ... le 14 octobre 2024 »), pas au livret 2026-2027.

### e. Modalités (livret MCCC LAS Paris Cité 2026-2027, « Validée en Commission formation Faculté de Santé le : 14/09/2026 »)
- Nombre de filières : pas de limite ; choix « en fonction des vœux formulés, de leur classement et de la capacité restante dans chaque filière ». Kiné : instituts classés « par ordre de préférence » ; une admission en kiné après les écrits empêche d'aller aux oraux des autres filières. Maïeutique : affectation Paris Cité ou UVSQ selon préférence.
- Classement : par sous-groupe (6 sous-groupes : L1 / L2-L3-Master-Doctorat x Langues / SH / Sciences). Les étudiants INALCO ne sont classés qu'avec le groupe Langues. Note de rang = moyenne du bloc fondamental de la licence (L1 : S1 ; L2/L3 : moyenne N et N-1).
- Oraux (second groupe) : 2 épreuves notées sur 20 (mise en situation, analyse de figure). Classement final « (0.35xrangoral + 0.65xrangécrit) ». « L'admission à une filière de santé au titre du premier groupe d'épreuves (Grand Admis) vaudra renoncement à se présenter au second groupe d'épreuves ». Schéma JPO : 50 % grands admis, 50 % après oral (présentation, non chiffré dans le livret).
- Seuils : validation des 60 ECTS en session 1 et des 12 ECTS de la mineure obligatoires ; pas de note seuil chiffrée.
- Deux chances : « Tout étudiant peut présenter deux fois sa candidature à l'Accès Santé, dont une première fois obligatoirement au cours du 1er cycle. » LAS1 : « Pas de 2ème candidature possible » ; 2e candidature avec « 60 ECTS de plus que lors de la 1ère candidature » ; ex-PASS/PACES : une seule candidature, à partir de la LAS 2. Master/Doctorat : « 1ere candidature interdite ».
- Condition propre : « Avoir validé un niveau L1 à UPCité (ou à l'Inalco) » pour candidater en LAS2.
- Échec : le livret ne traite pas la poursuite (l'étudiant reste inscrit dans sa licence, déduit du dispositif, non énoncé) ; « Un étudiant admis dans une filière de santé ne peut pas demander un transfert pour une autre filière de santé. »

### f. Réforme 2027
Aucune communication trouvée, ni de l'INALCO ni de la Faculté de santé de Paris Cité, sur la fin du PASS/LAS en 2027. Pages ouvertes : https://www.inalco.fr/formations/licence-las (200) ; https://u-paris.fr/sante/l-as-licence-acces-sante/ (200) ; https://u-paris.fr/sante/pass-parcours-dacces-specifique-sante/ (200) ; https://u-paris.fr/sante/faq-acces-sante/ (200, parle de « la réforme de l'accès aux études de santé » de 2020 seulement) ; https://u-paris.fr/sante/rentree-2026-2027/ (200) ; recherche WordPress « 2027 » et « réforme » sur u-paris.fr/sante ; recherche web inalco.fr : rien. Fait notable : Paris Cité a voté le 17/09/2026 des capacités PASS / L.AS pour la rentrée 2027-2028, donc pour la cohorte 2026-2027.

### g. Licence / mentions légales
- INALCO, https://www.inalco.fr/mentions-legales -> 200 : « - Droits de propriété intellectuelle : tous les droits de reproduction sont réservés. Sauf indication contraire, toutes les photographies, textes et dessins sont la propriété de l'Inalco. Toute copie partielle ou intégrale doit faire l'objet d'une autorisation du directeur de la publication. »
- Paris Cité : https://u-paris.fr/mentions-legales/ -> 404 et https://u-paris.fr/sante/mentions-legales/ -> 404. Page réelle (titre « Mentions légales ») : https://u-paris.fr/sante/politique-de-confidentialite/ -> 200 : « La réutilisation non commerciale est autorisée à la condition de respecter l'intégrité des informations et de n'en altérer ni le sens, ni la portée, ni l'application et d'en préciser l'origine et la date de publication. » Avant cette phrase : « Tous les autres contenus présents sur le site https://u-paris.fr/sante/ sont couverts par le droit d'auteur. Toute reprise est dès lors conditionnée à l'accord de l'auteur en vertu de l'article L.122-4 du Code de la Propriété intellectuelle. » Les « documents officiels » (circulaires, directives et autres documents règlementaires) sont dits « librement réutilisables » (art. L122-5 CPI).

### Sources
| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| inalco/D-CFAC-SANTE-2026.46-capacite-accueil-2027-2028.pdf | https://u-paris.fr/sante/wp-content/uploads/sites/19/2026/10/D-CFAC-SANTE-n2026.46-capacite%CC%81-accueil-2027-2028.pdf (accent en NFD, la forme NFC rend 404) | séance 17/09/2026, publié 24/09/2026 | c1985dc55fcb9bc953f559c23353ee4ddd981a565f76a5995ea11285d0f7d4c5 |
| inalco/LIVRET-MCCC-LAS-2026-2027-VDEF.pdf | https://u-paris.fr/sante/wp-content/uploads/sites/19/2026/09/LIVRET-MCCC-LAS-2026-2027-VDEF.pdf | commission formation 14/09/2026 | 372e29d2a51a761e1df4398c09e6797e4e0e513e1f1c726b43d4dda40d31290b |
| inalco/Acces-Sante-PASS-JPO-7-fevrier-2026.pdf | https://u-paris.fr/sante/wp-content/uploads/sites/19/2026/02/Acce%CC%80s-Sante%CC%81-PASS-JPO-7-fe%CC%81vrier-2026-1.pdf | 07/02/2026 | 34fd8dad7296a65c9ec6b7f31a1eaf2686e05127556f5e75c6049375e2c6e9e1 |
| inalco/upc-las.html | https://u-paris.fr/sante/l-as-licence-acces-sante/ | modifiée 08/10/2026 | d01edb6f15f6ce2b2130031c44b62091c9bed0b2e10c74bd0986ab8809ca8d04 |
| inalco/www.inalco.fr_formations_licence-las.html | https://www.inalco.fr/formations/licence-las | non daté (contenu 2024-2025) | 57144bf02cd246e3bf66d376dc7d563aa595124cc29fffb5b39c809fcd4a0626 |
| inalco/flyer_L-LAS_maj_2024.pdf | https://www.inalco.fr/sites/default/files/2024-07/flyer_L-LAS_m%C3%A0j%202024.pdf | PDF modifié 23/07/2024 | bb883547b9d6b4c4869c72b31ff077cb9362b2327c87398b82a57e860fd43d2d |
| inalco/cp_l.as_.docx | https://www.inalco.fr/sites/default/files/asset/document/cp_l.as_.docx | communiqué rentrée 2020 | 79617654da194478b7cc9bb8fc961cec58da16f88c0cd09e214a6e5ded7a7c36 |
| inalco/upc-pass-parcours-dacces-specifique-sante.html | https://u-paris.fr/sante/pass-parcours-dacces-specifique-sante/ | modifiée 08/10/2026 | d7eb5a502efac1383bb89d126a8c030a9faeff961b977c911f0158707c390236 |
| inalco/upc-faq-acces-sante.html | https://u-paris.fr/sante/faq-acces-sante/ | modifiée 22/09/2025 | 59d9a9ee2e92feac797be7fc24fd0d521c824138fa61e6b5dbc83089568956cf |
| inalco/upc-rentree-2026-2027.html | https://u-paris.fr/sante/rentree-2026-2027/ | 03/07/2026 | 76924d60ed67e2bda4143cab9d87e363cc8f17f7aead7e1332373c0b25760b8e |
| inalco/www.inalco.fr_mentions-legales.html | https://www.inalco.fr/mentions-legales | relevé 10/10/2026 | 673044f286997860663dee4c4db24a728227e3d5c20716c8e56f797c915058c8 |
| inalco/upc-sante-mentions-legales.html | https://u-paris.fr/sante/politique-de-confidentialite/ | relevé 10/10/2026 | 6f61477cee5fc6b8a6f4a9c25089d76430d55e213a1c1736589e1c8c9f034a43 |

Racine : ~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/

### Synthèse
capacités par voie: partiel (pas de places propres à l'INALCO ; groupe Langues partagé L1 7/1/1/1 et L2-3 8/5/2/3 pour la rentrée 2027-2028, délibération C-FAC 2026-46 en lecture visuelle ; kiné 2026-27 sans groupe) | taux: non | mineures/majeures: oui (17 LLCER INALCO, mineure santé Paris Cité) | rattachement: oui (Université Paris Cité ; texte de convention non publié) | modalités: oui (livret Paris Cité 2026-2027) | réforme 2027: non | licence: oui (INALCO droits réservés ; Paris Cité réutilisation non commerciale autorisée)
## 09. Le Mans Université

**Liens Parcoursup testés** :
- https://www.univ-lemans.fr/fr/formation/catalogue-des-formations/licence-lmd-LILMD/sciences-technologies-sante-0004/acces-aux-etudes-de-sante-K5S8MK1A//licence-acces-sante-las-K5S8T1Z0.html -> 200 (URL finale identique). Page catalogue « Licence Accès Santé (LAS) » de l'UFR Sciences et Techniques : liste des licences avec option, règles d'inscription, et un tableau de places chiffré **sans millésime ni date** (agrégé pour toutes les LAS Angers + Le Mans + UCO, pas de quota propre au Mans). Donc : capacités chiffrées mais non datées.

Constat structurant (établi sur source) : Le Mans Université n'a pas de faculté de santé. Ses LAS (Le Mans et Laval) sont rattachées à l'**Université d'Angers** ; le PASS du secteur est le PluriPASS (UA-PASS) de l'Université d'Angers, délocalisé sur les campus du Mans et de Laval. Les capacités officielles sont donc votées par l'Université d'Angers (CFVU/CA d'Angers), et c'est dans ses documents qu'il faut les lire.

### a. Capacités d'accueil

**1) Document officiel le plus récent (Université d'Angers, vaut pour les LAS du Mans)** : « Répartition des places en filières de santé pour une rentrée en deuxième année en septembre 2027 », PDF daté 16/12/2025, pied de page « validé en CFVU 08/12/2025 - CA le 11/12/2025 ». Lié depuis la page LAS d'Angers sous le titre « Répartition des places en filières de santé par les différentes voies d'accès pour 2026-2027, Mise à jour du 16/12/2025 ». Il s'applique donc aux étudiants inscrits en 1re année en 2026-2027 (admission en 2e année en septembre 2027). Périmètre : toutes les LAS conventionnées UA (Université d'Angers, Le Mans Université, UCO), sans ventilation par établissement.

| Voie | Médecine | Maïeutique | Odontologie | Pharmacie | Kiné | Total |
|---|---|---|---|---|---|---|
| PluriPASS | 110 | 14 | 10 | 39 | 13 | 186 |
| IFSI 49/72/53 et formations paramédicales | 5 | 2 | 1 | 1 | 1 | 10 |
| L1 L.AS | 39 | 5 | 4 | 13 | 5 | 66 |
| L2/L3 L.AS | 69 | 9 | 7 | 25 | 9 | 119 |
| Sous-total | 223 | 30 | 22 | 78 | 28 | 381 |
| Passerelles | 11 | 2 | 0 | 8 | 0 | 21 |
| Étudiants hors UE | 3 | 0 | 0 | 3 | 0 | 6 |
| Total avec passerelles | 237 | 32 | 22 | 89 | 28 | 408 |

Lignes citées (pdftotext -layout, angers-places-filieres-sante-2026-2027.pdf) :
```
Répartition des places en filières de santé pour une rentrée
          en deuxième année en septembre 2027
        L1 L.AS                     39                  5                  4                   13                  5                 66
     L2/L3 L.AS                     69                  9                  7                   25                  9                119
° Formations paramédicales autorisées et conventionnées UA ou LMU                                 validé en CFVU 08/12/2025 - CA le 11/12/2025
```
Le même tableau figure page 4 de la présentation de rentrée L.AS 2026-2027 d'Angers (angers-rentree-las-2026-2027.pdf).

Places Parcoursup L1 LAS (même présentation, page 10, lecture visuelle) : « Places proposées sur Parcoursup en 2026 : 403 » réparties en Université d'Angers « 220 places, 18 licences », **Le Mans Université « 122 places, 13 licences »**, UCO Angers « 61 places, 8 licences ». Ce sont des places d'entrée en L1 LAS, pas des places en 2e année MMOPK.

**2) Tableau publié sur la page Le Mans Université (lien Parcoursup), millésime non indiqué** :
```
Le nombre de places ouvertes en filière santé pour l'ensemble des LAS de l'université d'Angers, de l'université du Mans et des facultés libres de l'ouest (UCO) (établissements en convention avec l'UA) est au maximum de :
médecine / maïeutique / odontologie / pharmacie / kinésithérapie
L1 LAS        33  5  4  13  5
L2 et L3 LAS  66  8  7  25  9
```
Et sur la page PluriPASS du Mans : « Nombre de places : Médecine Maïeut Odonto Pharma Kiné Total / PluriPASS 102 13 10 39 13 177 ».
Ces chiffres **diffèrent** du document Angers « septembre 2027 » (L1 LAS médecine 33 contre 39, L2/L3 médecine 66 contre 69, maïeutique 8 contre 9, PluriPASS 177 contre 186). La page LMU ne donne ni date ni année de rentrée : elle porte vraisemblablement un millésime antérieur (non établi). La capacité pour une rentrée en 2e année en septembre 2026 n'a pas été trouvée sous forme datée.

### b. Taux de réussite
Aucun taux de réussite ou d'admission en 2e année publié trouvé, ni pour Le Mans ni pour l'ensemble UA. Pages ouvertes (toutes HTTP 200) :
- LMU, page LAS (lien Parcoursup) ; LMU, page « Accès aux études de santé » (…/acces-aux-etudes-de-sante-K5S8MK1A.html) ; LMU, page PluriPASS (…/pluripass-K5S8UIBV.html) ;
- Angers, page LAS https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/las.html ;
- Angers, livret étudiant L.AS 2026-2027 (52 p.) et présentation de rentrée L.AS 2026-2027 (80 p.) : recherche de « % », « réussite », « admis » sans taux publié (seulement « max 50 % » d'admis directs).

### c. Mineures PASS / majeures LAS
- PASS : pas de PASS propre à LMU. Le PluriPASS de l'Université d'Angers est suivi à distance au Mans ou à Laval (« UA-PASS est la formation d'accès aux études de santé de l'Université d'Angers délocalisée aussi à Le Mans Université et accessible sur ses deux campus : Laval et Le Mans »). C'est un parcours pluridisciplinaire, pas un PASS à mineures.
- LAS à Le Mans Université (page LMU) : campus du Mans : Droit (L1, L2, L3), Économie-Gestion (L1-L3), Géographie et aménagement (L1-L3), Histoire (L1-L3), LLCER Allemand ou Espagnol (L1-L3), LLCER Anglais (L1-L3), LEA Anglais/Allemand (L1 uniquement), LEA Anglais/Espagnol (L1 uniquement), Lettres (L1-L3), Mathématiques (L1-L3), Physique/Chimie (L1-L3), Sciences de la vie/Sciences de la Terre (L1-L3), Acoustique (L2, L3 uniquement), STAPS (L2, L3 uniquement), Informatique (L2, L3 uniquement). Campus de Laval : Droit (L1, L2, L3).
- Livret L.AS Angers 2026-2027 : « Pour Le Mans Université (LMU) sont possibles presque toutes les licences. En STAPS, la L.AS n'est possible qu'à partir de la L2. » ; CPGE conventionnées LMU : « Lycées Montesquieu, Gabriel Touchard-Washington, Prytanée National et St Charles Sainte-Croix ».

### d. Rattachement
- Université de rattachement : **Université d'Angers** (Faculté de santé). Sources : page LMU LAS (« établissements en convention avec l'UA ») ; page « Accès aux études de santé » LMU (« UA-PASS … de l'Université d'Angers délocalisée aussi à Le Mans Université ») ; page PluriPASS LMU (« Grâce à un partenariat entre les universités d'Angers et du Mans ») ; page LAS d'Angers (« Les Licences Accès Santé (L.AS) sont ouvertes : aux étudiants de L1, L2, L3 de l'Université d'Angers (UA) ou de Le Mans Université (LMU) »).
- Lieux de poursuite (page LMU LAS) : « Si l'étudiant est admis dans la filière Médecine, Maïeutique et Pharmacie, les études se poursuivent à Angers. Si l'étudiant est admis dans la filière Odontologie, les études se poursuivent à Nantes. Si l'étudiant est admis en filière Masso-Kinésithérapie, les études se poursuivent à LAVAL ».
- Le module « Accès santé » est suivi à distance ; examen écrit des modules en présentiel au Mans pour les étudiants LMU (livret : « l'examen aura lieu dans la salle d'examen à la Faculté des Sciences et Techniques du Mans ») ; oraux (MEM) à la Faculté de santé d'Angers.
- Le texte de la convention UA-LMU lui-même n'a pas été trouvé ni ouvert (non vérifié).

### e. Modalités
- Deux candidatures au plus sur tout le cursus : page LMU « Deux candidatures en filières de santé sont autorisées pendant les 3 années de Licence » ; livret Angers : « il n'est possible de candidater que deux fois tout au long de son parcours universitaire quel que soit le cursus réalisé (PACES, PASS, PluriPASS, AlterPACES, L.AS, Licence SPS …) » ; règles de réorientation Angers (nov. 2025) : « Deux candidatures en filière ne peuvent pas être déposées au même niveau de licence ».
- Conditions : « Seuls les étudiants ayant validés leur licence en 1ère session et les modules pourront candidater aux filières MMOPK » (LMU). 5 modules sur 10 pour une 1re candidature, 7 pour la 2nde ; moyenne des modules Accès santé « minimum 10/20 » (livret Angers) ; Projet Santé obligatoire.
- Premier groupe : Accès santé (coef 2), dossier académique (coef 7, ou 9 sans modules : moyenne coef 0,25 et rang coef 0,75 du semestre impair), Projet Santé (coef 1). « une liste d'étudiants admis directs (max 50% des places), une liste d'étudiants autorisés oral et une liste d'étudiants refusés ».
- Second groupe : 3 Mini Entrevues Multiples de 10 minutes chacune, notées sur 100 ; « Note de l'Ecrit prise en compte pour 65 % et note des Oraux pour 35 % ».
- Nombre de filières auxquelles on peut candidater : non chiffré dans les pages lues (le livret parle de « priorisation des filières » en avril 2027).
- Échec : poursuite dans la licence disciplinaire ; seconde chance en L2 ou L3 LAS. Restrictions LMU : ancien PACES/PASS/PluriPASS ne peut pas s'inscrire en L1 LAS ; « Un candidat déjà inscrit en L1 LAS n'est pas autorisé à s'inscrire en PASS, ni LAS 1 » ; « Un étudiant ayant déjà candidaté en LAS 2 ou LAS 3 ne peut pas s'inscrire en LAS 1 ».

### f. Réforme 2027
- Le Mans Université : aucune communication trouvée sur ses pages santé ouvertes (LAS, Accès aux études de santé, PluriPASS) ; recherche web « site:univ-lemans.fr » sans résultat.
- Université d'Angers (université de rattachement), présentation de rentrée L.AS 2026-2027, page 4 (lecture visuelle) : « A partir de l'année 2027-2028 : Réforme des voies d'accès ». Rien de plus détaillé lu.

### g. Licence / mentions légales
https://www.univ-lemans.fr/fr/pied-de-page/mentions-legales.html -> 200. Phrase exacte :
« Ce site est la propriété de Le Mans Université et relève de la législation française et internationale sur le droit d'auteur et la propriété intellectuelle. Tous les droits de reproduction sont réservés, y compris pour les documents téléchargeables et les représentations iconographiques et photographiques. La reproduction de tout ou partie de ce site sur un support électronique quel qu'il soit est formellement interdite sauf autorisation expresse du directeur de la publication. »
(Les documents chiffrés viennent aussi de univ-angers.fr, dont les mentions légales n'ont pas été relevées ici.)

### Sources
Dossier : ~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/le-mans/

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| parcoursup-las.html | https://www.univ-lemans.fr/fr/formation/catalogue-des-formations/licence-lmd-LILMD/sciences-technologies-sante-0004/acces-aux-etudes-de-sante-K5S8MK1A//licence-acces-sante-las-K5S8T1Z0.html | non datée (relevé 10/10/2026) | 969d8e6ed171aaed5bfa43ca7f6d5606231a66b65f68d900bffd5ddeff227234 |
| acces-etudes-sante.html | https://www.univ-lemans.fr/fr/formation/catalogue-des-formations/licence-lmd-LILMD/sciences-technologies-sante-0004/acces-aux-etudes-de-sante-K5S8MK1A.html | non datée | 4138fe1dadf0d0ede1f65c66bccf7a1091f689fe68131c177035b281614d8cd5 |
| pluripass.html | https://www.univ-lemans.fr/fr/formation/catalogue-des-formations/licence-lmd-LILMD/sciences-technologies-sante-0004/acces-aux-etudes-de-sante-K5S8MK1A/pluripass-K5S8UIBV.html | non datée | c96d702498478db633c86800cebc9969deef2f2f613e0cf7fa5195bbfb9d3907 |
| angers-las.html | https://www.univ-angers.fr/fr/acces-directs/facultes-et-instituts/faculte-de-sante/formations/pass-et-l-as/las.html | mise à jour 16/12/2025 (tableau) | b36b4b10e1e7a9d14f88088dabce67ddf80edffca7daecb65c839e403833b5c5 |
| angers-places-filieres-sante-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-535-2/2026-2027%20Places%20en%20Filieres%20Sante.pdf?download=true | CFVU 08/12/2025, CA 11/12/2025 (PDF 16/12/2025) | 11ec9b7cb411c09c89d733b62a184868bd1de5f022733d0f7d7fd9d25757d355 |
| angers-rentree-las-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouveau-contenu-simple-1990/Rentr%C3%A9e%20L.AS%2026-27%20+%202atp%20VF.pdf?download=true | rentrée 2026-2027 | 55a238110addafecdcea8196938474e629f0e88813d6e60d544b27adaeefb948 |
| angers-livret-las-2026-2027.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-1075/Livret%20etudiant%20Lience%20Acc%C3%A8s%20Sant%C3%A9%202026-2027.pdf?download=true | PDF créé 17/07/2026 | 31994e02a641ef7a00294df0c72de417f737ea42921ee3418c9f900586103b3a |
| angers-regles-reorientation-2026.pdf | https://www.univ-angers.fr/_attachment/nouvel-article-1158/2026%20Regles%20reorientation%20PASS%20LAS.pdf?download=true | novembre 2025 | b2a5e2912a084bf4fc72792f3c6951bd69c4112d61dd11ace5a108d39efac25a |
| mentions-legales.html | https://www.univ-lemans.fr/fr/pied-de-page/mentions-legales.html | relevé 10/10/2026 | cf7419857482ae83f51f8020dce1a9aa1befdbbb40534aa4c7001b843e251c26 |

### Synthèse (une ligne par critère : oui / non / partiel)
capacités par voie: partiel (officiel Angers pour septembre 2027 par voie PluriPASS / L1 LAS / L2-L3 LAS, agrégé UA+LMU+UCO, pas de quota Le Mans ; page LMU non datée et divergente) | taux: non | mineures/majeures: oui (liste LAS LMU ; PluriPASS d'Angers sans mineures) | rattachement: oui (Université d'Angers ; odontologie Nantes, kiné Laval) | modalités: oui | réforme 2027: partiel (rien côté LMU, une ligne côté Angers) | licence: oui (reproduction interdite sauf autorisation)
## 10. Université de Tours (avec Université d'Orléans, sites de Bourges et Châteauroux)

**Liens Parcoursup testés** :
- https://acces-sante.univ-tours.fr/version-francaise/organisation-des-parcours/capacites-daccueil-sante-cas -> 200 (URL identique). Site commun Tours/Orléans. Capacités chiffrées **dans une image** (cas-2026-image.png, « Proposition Capacités d'Accueil en Santé (CAS) pour l'entrée en 2e année MMOP-K à la rentrée universitaire 2026 »), pas dans le texte HTML.
- https://www.univ-orleans.fr/fr/sciences-techniques/formation/portail-sciences-licences-sciences-acces-sante/las-cs-chimie-acces -> 200 après redirection vers https://www.univ-orleans.fr/fr/sciences-techniques/formation/1ere-annee-de-licence-portail-sciences/las-cs-chimie-acces-sante. Page générique de la LAS Chimie d'Orléans (présentation, pas de chiffres).

### a. Capacités d'accueil

**Rentrée 2026 (entrée en 2e année en septembre 2026)**, lecture visuelle de l'image de la page CAS (fichier image téléversé le 10/12/2025 d'après son horodatage) et du flyer PASS/L.AS 2026-2027 (PDF du 23/01/2026, page 2, sous-titre « CAS votées en septembre 2025 ») ; les deux tableaux sont identiques. Vote : CFVU de Tours du 18/09/2025, point 2.4.2 « Capacités d'accueil rentrée 2026 pour l'accès à la deuxième année des filières de santé », « La proposition soumise au vote est validée à l'unanimité » (22 pour, 0 contre, PJ délibération CA 2025-86) ; CA de Tours du 29/09/2025, délibération n°2025-86 approuvant les propositions de la CFVU du 18/09/2025 (30 pour, 0 contre, lecture visuelle du scan). Le tableau chiffré lui-même n'a pas été retrouvé dans les pièces jointes de la délibération ; il est lu sur le site et le flyer.

| CAS 2026 | Méd. Tours | Méd. Orléans | Méd. total | Maïeutique | Odonto Tours | Odonto Nantes | Odonto total | Pharmacie | Total MMOP | Kiné Orléans | Kiné Tours | Kiné total | Total MMOPK |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PASS | 162 | 49 | 211 | 18 | 17 | 5 | 22 | 56 | 307 | 55 | 20 | 75 | 382 |
| LAS 1 | 49 | 16 | 65 | 6 | 7 | 2 | 9 | 22 | 102 | 23 | 6 | 29 | 131 |
| LAS 2/3 | 99 | 30 | 129 | 12 | 12 | 3 | 15 | 38 | 194 | 31 | 8 | 39 | 233 |
| Passerelles | 17 | 5 | 22 | 2 | 3 | 0 | 3 | 8 | 35 | 5 | 2 | 7 | 42 |
| Sportif haut niveau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 3 | 3 |
| Candidats hors UE | 3 | 0 | 3 | 0 | 1 | 0 | 1 | 2 | 6 | 0 | 0 | 0 | 6 |
| Total | 330 | 100 | 430 | 38 | 40 | 10 | 50 | 126 | 644 | 115 | 38 | 153 | 797 |

Kinésithérapie est marquée « Pour information » dans le tableau. Les sommes de lignes et de colonnes ont été recontrôlées (toutes cohérentes).

**Rentrée 2027 (entrée en 2e année en septembre 2027)**, voté à l'automne 2026 : CFVU de Tours du 17/09/2026, point 2.3.3 « Capacités d'accueil rentrée 2027 pour l'accès à la deuxième année des filières de santé » (18 pour, 0 contre ; la phrase de proposition d'avis dit « rentrée 2026 », coquille du document, le titre et l'exposé disent 2027) ; CA de Tours du 28/09/2026, délibération n°2026-80 (30 pour, 0 contre). Tableau en page 28 de la pièce jointe (ca-delib-2026-80-pj.pdf), page image sans couche texte : lecture visuelle à 300 dpi, titre « Capacités d'Accueil en Santé (CAS) pour l'entrée en 2e année santé à la rentrée universitaire 2027 ».

| CAS 2027 | Méd. Tours | Méd. Orléans | Méd. total | Maïeutique | Odontologie | Pharmacie | Total MMOP | Kiné Orléans | Kiné Tours | Kiné total | Total MMOPK |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PASS | 163 | 74 | 237 | 19 | 22 | 58 | 336 | 55 | 20 | 75 | 411 |
| LAS 1 | 48 | 22 | 70 | 7 | 9 | 22 | 108 | 23 | 6 | 29 | 137 |
| LAS 2/3 | 99 | 46 | 145 | 12 | 15 | 38 | 210 | 31 | 8 | 39 | 249 |
| Passerelles | 17 | 8 | 25 | 2 | 3 | 8 | 38 | 5 | 2 | 7 | 45 |
| Sportif haut niveau | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 3 | 3 |
| Candidats hors UE | 3 | 0 | 3 | 0 | 1 | 2 | 6 | 0 | 0 | 0 | 6 |
| Total | 330 | 150 | 480 | 40 | 50 | 128 | 698 | 115 | 38 | 153 | 851 |

En 2027 l'odontologie n'est plus ventilée Tours/Nantes. Les en-têtes portent des astérisques (« Médecine* », « Kiné** ») dont les notes ne figurent pas sur la page. Médecine Orléans passe de 100 à 150 places (lu, sommes cohérentes).

**Répartition Tours / Orléans** : publiée pour médecine et kinésithérapie seulement (tableaux ci-dessus). Maïeutique et pharmacie ne s'étudient qu'à Tours (convention : « Pour maïeutique et pharmacie, ils ne peuvent s'inscrire qu'à l'Université de Tours. Pour odontologie, les étudiants peuvent présenter leur candidature à Tours ou à Nantes. »). Pas de quota par université d'origine : « Tous les groupes de parcours sont constitués d'étudiants des universités de Tours et d'Orléans » (flyer).

**Autres chiffres publiés** :
- Places restantes après admission directe (image places-restantes-apres-addi.png, « mis à jour le 26/06/2026 », lecture visuelle) : PASS : médecine Tours 124, Orléans 46, total 170 ; maïeutique 11 ; odontologie Tours 7, Nantes 5, total 12 ; pharmacie 33 ; kiné Orléans 47, Tours 13, total 60. L.AS 1 : médecine 39 / 13 / 52 ; maïeutique 5 ; odontologie 3 / 2 / 5 ; pharmacie 11 ; kiné 12 / 5 / 17. L.AS 2/3 : médecine 79 / 22 / 101 ; maïeutique 9 ; odontologie 6 / 2 / 8 ; pharmacie 24 ; kiné 19 / 6 / 25.
- Capacités d'entrée en 1re année 2026 (image cal-2026-parcoursup.png, page Parcoursup du site, lecture visuelle), Tours : PASS Sciences de la vie 300, Chimie 155, Physique 80, Mathématiques 90, Économie 80, STAPS 70, total 775 ; L.AS Économie 70, Chimie 50, Mathématiques 20, Sciences de la vie 160, total 300.

### b. Taux de réussite
Pas de taux de réussite en 2e année publié en accès libre. Publié à la place :
- Profil des admis : image « Répartition par mention au bac des candidats admis en PASS à Tours » (lecture visuelle) : Sans mention 1.3%, Assez bien 15.1%, Bien 46.5%, Très bien 33.3% ; un cinquième secteur (environ 3,8 % par différence) n'a pas d'étiquette. Flyer 2026-2027 : « Analyse de la répartition des mentions obtenues au BAC par les admis 2025-2026 (exemple avec la mention Sciences de la Vie) : En L.AS1 Sciences de la Vie: 15% mentions TB, 41% mentions B ; En PASS Sciences de la Vie : 39% mentions TB, 46,5% mentions B ».
- Bilan Parcoursup 2025 (entrée en 1re année, pas en 2e année) : page Parcoursup : « 5177 candidats ont formulé 16884 sous-voeux pour les différentes options disciplinaires de PASS en 2025 » ; Genially intégré « PASS ... PARCOURSUP 2025 4953 candidats uniques 13 619 voeux » (chiffres différents de la page, les deux sont publiés tels quels) ; « Moyenne au bac dernier admis: STAPS > 13 ; SV > 12 » ; L.AS : « 4 778 voeux émis vers les L.AS de Tours », « Moyenne au bac dernier admis : L.AS SV > 13.5 Autres L.AS = 10 ».
Pages ouvertes : https://acces-sante.univ-tours.fr/version-francaise/resultats (200 : listes nominatives d'admissibilité et d'admission, non téléchargées, pas de taux) ; https://acces-sante.univ-tours.fr/version-francaise/acces-etudiants/acces-etudiants/pass/resultats-pass (200 mais page de connexion CAS : « statistiques du semestre » réservées aux étudiants) ; page Parcoursup du site (200) ; page CAS (200).

### c. Mineures PASS / majeures LAS
- PASS (Tours, cours à Tours, retransmis à Orléans) : options Chimie, Économie, Mathématiques, Physique, Sciences de la vie, STAPS. Fiche PASS : « A savoir, pour les options : STAPS et Physique : site d'Orléans. »
- L.AS 1 à Tours : Chimie, Économie, Mathématiques, Sciences de la vie.
- L.AS 1 à Orléans (page L.AS/PASS du site commun) : Mathématiques, Physique, Chimie, Sciences de la vie, STAPS (Orléans), STAPS (Bourges), Droit (Bourges), Économie Gestion (Châteauroux), Géographie.
- L.AS 2 et 3 (convention, délibération CA 2025-88) : Tours : Chimie, Mathématiques, Économie (L3 parcours économie d'entreprise ou économie et finance), Sciences de la vie ; Orléans : Sciences de la vie (BBS en L2, BBS-BBM ou BBS-PN en L3), Chimie, Physique, Mathématiques, Droit, Économie, STAPS (APAS, management du sport, éducation-motricité, entraînement sportif), Géographie.

### d. Rattachement
Orléans a ses propres études de médecine et de kinésithérapie, mais pas de pharmacie, maïeutique ni odontologie. Sources :
- Convention de coopération Tours-Orléans PASS/L.AS (PJ de la délibération CA Tours 2025-88 du 29/09/2025, rétroactive au 1er septembre 2025, durée un an ; CFVU Tours 18/09/2025 point 4.1.2 validé à l'unanimité) : « entre l'université de Tours proposant des formations de médecine, pharmacie, odontologie et maïeutique et l'université d'Orléans proposant des formations de médecine et kinésithérapie ». Article 7 : « Le nombre de places proposé (Capacités d'Accueil Santé : CAS) est voté chaque année dans les Conseils d'administration des deux universités par filière et par groupe de parcours, après accord de l'ARS. » La gestion administrative est assurée par la scolarité de la faculté de médecine de Tours (inscription secondaire des étudiants d'Orléans).
- Site d'Orléans : « L'Université d'Orléans propose ces deux parcours en 1ère année dès la rentrée 2022. Après cette première année, les étudiants pourront s'inscrire à Orléans, selon leurs résultats et leurs choix, en étude de médecine, de kinésithérapeute [...]. Pour ceux qui souhaiteront poursuivre en pharmacie, maïeutique et odontologie, il leur faudra alors poursuivre à l'Université de Tours. »
- Sur la question « faculté de médecine depuis 2022 » : l'intitulé officiel lu est « UFR Santé » avec un « Département de Formation Médicale » ; la convention cite « le directeur du Département de la Formation Médicale de l'Université d'Orléans ». L'expression « faculté de médecine » n'a pas été lue sur les pages d'Orléans ouvertes. L'année 2022 est établie pour l'ouverture du PASS et des L.AS à Orléans (citation ci-dessus), pas pour la création de la structure.
- Odontologie : une partie des places est à Nantes (10 en 2026 : 5 PASS, 2 L.AS 1, 3 L.AS 2/3).
- Bourges et Châteauroux sont des sites de l'Université d'Orléans pour des L.AS (STAPS et Droit à Bourges, Économie Gestion à Châteauroux) ; aucun chiffre propre à ces sites.

### e. Modalités
(M3C 2026-2027, délibération CFVU Tours n°2026-006 du 17/09/2026 et annexes de la PJ CA 2026-80 ; fiches PASS/L.AS et flyer 2026)
- Nombre de filières : « choix de filière(s) à une ou maximum deux filières MMOP et/ou à la filière kinésithérapie entre le 05 janvier et le 28 février » (PASS et L.AS). « Ce choix est définitif. »
- Admissibilité PASS : valider l'année en 1re session et l'EP de la filière candidatée ; score sur 700 (modules santé ramenés sur 500 + rang dans l'option disciplinaire sur 200).
- Admissibilité L.AS : valider la L.AS en 1re session, l'EP de filière, et « 10 ECTS au minimum dans les modules santé (M3 et M7) ».
- Admission directe : « le pourcentage d'admis directs à l'issue du 1er groupe d'épreuves ne pourra excéder 50% du nombre de places offertes par groupe de parcours et pour chacune des formations MMOP et K ». Score minimal fixé par le jury par filière ; en dessous, le candidat est « NACL ».
- Second groupe : « deux épreuves orales différentes d'une durée totale de 20 minutes » ; score final sur 1000 = 700 (écrit) + 300 (oraux) ; annexe M3C : oraux coefficient 0.3, écrits 0.7. Un candidat inscrit à plusieurs filières ne passe les oraux qu'une fois.
- Deux chances : « Chaque étudiant a droit à deux tentatives pour accéder à la 2ème année des études de santé » (fiches) ; seconde candidature subordonnée à « 60 crédits ECTS supplémentaires » ; troisième candidature seulement par dérogation du président.
- Échec : PASS non validé : « le redoublement n'est pas possible, ni en PASS, ni en L.AS » ; réorientation via Parcoursup. PASS validé non admis : L2 (L.AS) de la mineure, à Tours ou Orléans selon la mineure. L.AS 1 validée non admise : L.AS 2 de la même discipline. Modification des M3C L.AS votée à la CFVU du 18/09/2025 (intitulé « Modification M3C LAS 2024-205 », sic) : « En LAS 2/3 : Suppression des 2e session pour les L.AS 2/3 ».
- Restrictions (site commun) : « Un candidat déjà inscrit en LAS.1 n'est pas autorisé à s'inscrire en PASS, ni en LAS.1 quelle que soit la mention de licence choisie. »

### f. Réforme 2027
- CFVU de Tours du 18/06/2026 (compte rendu), point 2.8 : « Du fait des incertitudes liées à la mise en place de la réforme des études de santé, il a été décidé de suspendre la possibilité de césure pour les étudiantes et étudiants s'inscrivant dans les filières de première année de santé (PASS et L.AS) pour la rentrée universitaire 2026/2027. En effet, il n'est pas possible actuellement de pouvoir permettre aux étudiants une réintégration dans un nouveau diplôme et à quelles conditions. »
- Sur le site acces-sante.univ-tours.fr (pages accueil, L.AS/PASS, Parcoursup, CAS, résultats) : aucune page sur la réforme 2027 trouvée. Les CAS 2027 votées en septembre 2026 gardent les voies PASS / LAS 1 / LAS 2/3, ce qui est logique : elles concernent les étudiants déjà en 1re année en 2026-2027.
- Orléans : rien trouvé sur les pages UFR Santé ouvertes.

### g. Licence / mentions légales
- https://www.univ-tours.fr/mentions-legales -> 200. Phrase exacte : « En application de la loi du 11 mars 1957 (art. 41) et du code de la propriété intellectuelle du 1er juillet 1992, toute reproduction partielle ou totale à usage collectif est strictement interdite sans autorisation de l'université de Tours. » (Phrase identique sur https://acces-sante.univ-tours.fr/version-francaise/mentions-legales -> 200.)
- https://www.univ-orleans.fr/fr/mentions-legales -> 200 (l'URL https://www.univ-orleans.fr/fr/univ/mentions-legales testée d'abord rendait 404). Phrase exacte sur la réutilisation électronique : « La reproduction de tout ou partie de ce site sur un support électronique est autorisée pour un usage privé sous réserve de l'ajout de façon claire et lisible de la source (https://www.univ-orleans.fr) et de la mention "Droits réservés". Les informations utilisées ne doivent l'être qu'à des fins personnelles, associatives ou professionnelles ; toute utilisation à des fins commerciales ou publicitaires est exclue. La mise à disposition sur un serveur est interdite. » Support papier : « A l'exception de l'iconographie, la reproduction des pages de ce site sur un support papier est autorisée, sous réserve du respect des trois conditions suivantes : - gratuité de la diffusion, - respect de l'intégrité des documents reproduits (aucune modification, ni altération d'aucune sorte) - citation explicite du site https://www.univ-orleans.fr comme source et mention que les droits de reproduction sont réservés et strictement limités. »

### Sources
Dossier : ~/projets/_orientai-ref/sources-pass-las-2026-10-10/univ/tours/

| fichier local | URL | date doc | sha256 |
|---|---|---|---|
| capacites-cas.html | https://acces-sante.univ-tours.fr/version-francaise/organisation-des-parcours/capacites-daccueil-sante-cas | relevé 10/10/2026 | 87c6bbf9f43e8dd8b9d9aa529b2993072e895c8fa624a1f2a7a4d39fb285648c |
| cas-2026-image.png | https://acces-sante.univ-tours.fr/medias/photo/accueil-pass-2026_1765351192055-png?ID_FICHE=422839 | téléversée 10/12/2025 | 15c045f985b6c3081dfb84506b319b8e658a99a5192197c88c110db689d50fd6 |
| flyer-pass-las-2026-2027.pdf | https://acces-sante.univ-tours.fr/medias/fichier/flyer-pass-las-2026-2027_1770109392925-pdf?ID_FICHE=412641&INLINE=FALSE | 23/01/2026 (« CAS votées en septembre 2025 ») | 31c1712a6106fa6011bd8c681cf114238cc6c696f86885f9de51d60b5ad295c2 |
| cfvu-2025-09-18-cr.pdf | https://www.univ-tours.fr/medias/fichier/compte-rendu-cfvu-18092025_1760943505047-pdf?ID_FICHE=469979&INLINE=FALSE | CFVU 18/09/2025 | 426f3786ef4f09848f973bb8ae4c60d2a95507b0f08bbdb515114d50be85fba9 |
| ca-delib-2025-86.pdf | https://www.univ-tours.fr/medias/fichier/deliberation-2025-86_1759477506715-pdf?ID_FICHE=16144&INLINE=FALSE | CA 29/09/2025 (scan, lecture visuelle) | 0c8ea11852c1eba100bf62ae45f851e8b3673eb8728815917edf602ab24f9790 |
| ca-delib-2025-86-pj.pdf | https://www.univ-tours.fr/medias/fichier/deliberation-2025-86-pieces_1759477925531-pdf?ID_FICHE=16144&INLINE=FALSE | avis CFVU 18/09/2025 | 459a1e5551bfb2d175290c8b8e06c60b236a5f891abef0655cad45829b0b86a7 |
| ca-delib-2025-88.pdf | https://www.univ-tours.fr/medias/fichier/deliberation-2025-88_1759477532497-pdf?ID_FICHE=16144&INLINE=FALSE | CA 29/09/2025 (scan) | 1679d88a3fcadcc2e01d6ace22ef93df957dbdbf451be9e53a35ae6a3576206e |
| ca-delib-2025-88-pj.pdf | https://www.univ-tours.fr/medias/fichier/deliberation-2025-88-pieces_1759477939080-pdf?ID_FICHE=16144&INLINE=FALSE | convention Tours-Orléans, effet 01/09/2025 | 3c3581d4076f572bd5a51d2148ac24821660ec4c39e328a6a4b61349baa35010 |
| ca-delib-2026-80.pdf | https://www.univ-tours.fr/medias/fichier/7-deliberation-2026-80-signe_1790846254878-pdf?ID_FICHE=16299&INLINE=FALSE | CA 28/09/2026 | ed9fcb9c06d0f21548ed4f78b2a042ecede4ced61988264ce90cef5e99d146cc |
| ca-delib-2026-80-pj.pdf | https://www.univ-tours.fr/medias/fichier/deliberation-2026-80-pieces_1790846525874-pdf?ID_FICHE=16299&INLINE=FALSE | CFVU 17/09/2026 (CAS 2027 p. 28, lecture visuelle) | a68f3f0b9d579f1d766fa044eaafab37d80af374438fa3b95d1355c12df92ab0 |
| cfvu-delib-2026-006.pdf | https://www.univ-tours.fr/medias/fichier/daj-2026-0989-deliberation-n-2026-006-pedagogie-avec-pj-signe_1790665838103-pdf?ID_FICHE=591784&INLINE=FALSE | CFVU 17/09/2026 (M3C 2026-2027) | 96ad69f15ad4a41186040fe0f62d70b47d74369e74bcd4cfdd54bca79de1535f |
| cfvu-delib-2025-005.pdf | https://www.univ-tours.fr/medias/fichier/daj-2025-1118-deliberation-n-2025-005-pedagogie-v3_1760694452369-pdf?ID_FICHE=562177&INLINE=FALSE | CFVU 18/09/2025 (M3C 2025-2026) | 2b336943df092d8052fb0fff8262bdb2c90803b26c4d768cf30d777d9c795792 |
| cfvu-delib-2025-005-pj.pdf | https://www.univ-tours.fr/medias/fichier/daj-2025-1118-deliberation-n-2025-005-pedagogie-pj_1758612464246-pdf?ID_FICHE=562177&INLINE=FALSE | CFVU 18/09/2025 | b927045c505bd3a9c898d2d675f5bfde66c07d3e999ad7a05e22cb961ff26485 |
| cfvu-2026-06-18-cr.pdf | https://www.univ-tours.fr/medias/fichier/cr-cfvu-18-06-2026-vf_1788776112300-pdf?ID_FICHE=469979&INLINE=FALSE | CFVU 18/06/2026 | 4e1a9a5466deaf4fde413f2423e5d0eaeff56f56d57b6edd89e03c7342b64070 |
| places-restantes-apres-addi.png | https://acces-sante.univ-tours.fr/medias/photo/places-restantes-apres-addi_1782477443850-png?ID_FICHE=605308&INLINE=FALSE | 26/06/2026 | cd200c10e66cd65a38e48aead92088ca7735b10dd4ecf08da0d3c92f18289d29 |
| cal-2026-parcoursup.png | https://acces-sante.univ-tours.fr/medias/photo/cal_1768488232662-png?ID_FICHE=412640 | téléversée 15/01/2026 | 7b49d1f91804805d3a6403d2046d9a2309300f0ddf357e81e7f77febdb16f45d |
| mention-bac-admis-pass-2025.png | https://acces-sante.univ-tours.fr/medias/photo/mention-au-bac-admis-pass-parcoursup-2025a_1768489145574-png?ID_FICHE=412640 | Parcoursup 2025 | abe755f9c617cfdd92dfbedb29b844077553d474bb159bbdcf24d2a59f030673 |
| genially-bilan-parcoursup-2025-pass.html | https://view.genially.com/6968e8d5fbf55651092d2991 (intégré à la page Parcoursup) | Parcoursup 2025 | 7d060a642263dc120dde6e5f19438d4a155ffae849819f842107a13c040121eb |
| genially-bilan-parcoursup-2025-las.html | https://view.genially.com/68d12ba871a5e176fcf89182 | Parcoursup 2025 | 85a0b84d440d38320f56f37c82c30ffd7ff70d30f2ea6a377063ac73960b752e |
| rapport-public-parcoursup-pass.pdf | https://acces-sante.univ-tours.fr/medias/fichier/licence-parcours-d-acces-specifique-sante-pass-_1768488814811-pdf?ID_FICHE=412640&INLINE=FALSE | session 2025 (entrée en 1re année) | 60d2121236fcdc2a2e0f292e86d2f48ecef822ad7304b6c4e73eecad26da5f31 |
| fiche-pass-2026.pdf | https://acces-sante.univ-tours.fr/medias/fichier/fiche-pass-2026_1770109194685-pdf?ID_FICHE=412641&INLINE=FALSE | 2026 | 397be0f8b44fc9ce68a0d87e01c5e0bdc587dcef94a235bb584fffd40dbff55d |
| fiche-las-2026.pdf | https://acces-sante.univ-tours.fr/medias/fichier/fiche-las-2026_1770109138966-pdf?ID_FICHE=412641&INLINE=FALSE | 2026 | 3dded4d21efca00907574532292325ee7edbd1b41e866e720997e145fa25b510 |
| as-organisation-des-parcours_l-as-pass.html | https://acces-sante.univ-tours.fr/version-francaise/organisation-des-parcours/l-as-pass | relevé 10/10/2026 | be5e676a66c556ca8d2107ddd3b2e81d1fc4a2d613bbc7f4985d6933eb4a3db1 |
| as-organisation-des-parcours_parcoursup.html | https://acces-sante.univ-tours.fr/version-francaise/organisation-des-parcours/parcoursup | relevé 10/10/2026 | e71b51c6f8b699b8408fdce856cf5643cce2b38baf952b910c14109c48ee8b1c |
| as-resultats.html | https://acces-sante.univ-tours.fr/version-francaise/resultats | relevé 10/10/2026 | 46fa686a97e70db4cb590108c1eddf1dd06619c96704d90ddcbae6cd0c7f142d |
| as-modalites-de-controle.html | https://acces-sante.univ-tours.fr/version-francaise/modalites-de-controle | relevé 10/10/2026 | fa1ee2be7db0d033fe7adc4a3e4f0221a8cbeef0763d9bfb1aac7945a0b10761 |
| as-version-francaise.html | https://acces-sante.univ-tours.fr/version-francaise | relevé 10/10/2026 | 47e2fabac24f2eb30e6493ffbe3a6d827b6b040ea237a87b318089e1bec6f306 |
| ca-29-septembre-2025.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/conseil-dadministration-du-29-septembre-2025 | relevé 10/10/2026 | e41931d5e03e3c8df5cfb015768bee5ed32ff7e2d9f809a2aa6b70cd623e3b00 |
| ca-28-septembre-2026.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/conseil-dadministration-du-28-septembre-2026 | relevé 10/10/2026 | ea5230cbdf4991d163801a8f1f42ba388bddbeec9369bfa34cccc1e7817a7fd2 |
| cfvu-deliberations-2025.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/deliberations/deliberations-de-la-cfvu-annee-2025 | relevé 10/10/2026 | 1603847dedd6c2d26e7409aeaf5d2dc5079a080018415f950635e284d7d2541a |
| cfvu-deliberations-2026.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/deliberations/deliberations-de-la-cfvu-annee-2026 | relevé 10/10/2026 | 14541af76330b3580d151aac660152db490c0ec284d1b69b420dcecdca0ef073 |
| recueil-deliberations.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/deliberations | relevé 10/10/2026 | a9d8b13c04f7d9b2963d12f39480a51f340f4efd7c15d87206f28ca87f1c2bb0 |
| recueil-actes-pass-las.html | https://www.univ-tours.fr/l-universite/recueil-des-actes/decisions/pass-l-as | relevé 10/10/2026 | 79eca354ce227a2ebaf5e35aee5c48b91da9201b6b32991fb2113fb572ac1a3f |
| orleans-las-chimie.html | https://www.univ-orleans.fr/fr/sciences-techniques/formation/1ere-annee-de-licence-portail-sciences/las-cs-chimie-acces-sante | relevé 10/10/2026 | 3c5535cc1b190c22d2fede6c79f908d17eac4f6f14ded0a8eed911d4300e936e |
| orleans-ufrsante-comment-acceder-aux-etudes-de-sante.html | https://www.univ-orleans.fr/fr/ufr-sante/formations/comment-acceder-aux-etudes-de-sante | relevé 10/10/2026 | 68a5152406a67cc1cea914ac750c0ee090a27aa0285feb8599c7f89b32c83629 |
| orleans-ufrsante-departement-de-formation-medicale.html | https://www.univ-orleans.fr/fr/ufr-sante/decouvrir/departement-de-formation-medicale | relevé 10/10/2026 | 9d6641f00b8a1e233cec015f0437bcb895ab04b7ec755b297cbd77dfc5eff788 |
| orleans-fr_ufr-sante.html | https://www.univ-orleans.fr/fr/ufr-sante | relevé 10/10/2026 | cbad1d71a375a17f28bde2a57e62eff22a6658f8346f20199621ca86446144d2 |
| orleans-ufrsante-acces-sante.html | https://www.univ-orleans.fr/fr/ufr-sante/formations/acces-sante | relevé 10/10/2026 (aucun contenu propre) | 7789a179fc6322723bb5b09eb616f4a7a6b14dfe2bd593232f34e4d207b67cc1 |
| orleans-ufrsante-presentation.html | https://www.univ-orleans.fr/fr/ufr-sante/presentation | relevé 10/10/2026 (aucun contenu propre) | ecff93d288ed8f9cc37ffc529589ee7a0c77f05196d4d5b49c6bc183caa0745b |
| univ-tours-mentions-legales.html | https://www.univ-tours.fr/mentions-legales | relevé 10/10/2026 | 3f5b00530ed00337cf1d6a7b9bea283cd90948e8d7f603f835d0f530c38a149e |
| as-mentions-legales.html | https://acces-sante.univ-tours.fr/version-francaise/mentions-legales | relevé 10/10/2026 | 39a53ce387243a2b15758f65ab739df26bfa861057689deaebcf95cdc3af38a6 |
| orleans-mentions-legales.html | https://www.univ-orleans.fr/fr/mentions-legales | relevé 10/10/2026 | 3db7a4285121fe210587361726252b314d645819096b329b9c510fbf6d73547e |

### Synthèse (une ligne par critère : oui / non / partiel)
capacités par voie: oui (CAS 2026 et CAS 2027 par filière x voie x site Tours/Orléans, votées CFVU/CA sept. 2025 et sept. 2026 ; tableaux en image, lecture visuelle) | taux: non (profil des admis par mention et bilan Parcoursup seulement ; stats semestrielles derrière authentification) | mineures/majeures: oui | rattachement: oui (convention Tours-Orléans ; Orléans forme en médecine et kiné, pharmacie/maïeutique à Tours, odontologie Tours ou Nantes) | modalités: oui | réforme 2027: partiel (suspension de la césure PASS/L.AS 2026-2027, CFVU 18/06/2026) | licence: oui (Tours : reproduction à usage collectif interdite sans autorisation ; Orléans : usage privé avec source, pas d'usage commercial, pas de mise sur serveur)
## Synthèse : ce qui est publié

Lecture : **oui** = publié et lu sur source officielle ; **partiel** = publié de façon incomplète ou indirecte ; **non** = cherché et non trouvé (pages listées dans la section) ; **s.o.** = sans objet.

| Université | Capacités par voie | Taux de réussite | Mineures / majeures | Rattachement | Modalités | Réforme 2027 | Licence (mentions légales) |
|---|---|---|---|---|---|---|---|
| 01 Brest (UBO) | oui (sélection 2026 et 2027, CA 2025-48 et 2026-38, PASS / LAS 1 / LAS 2-3 / passerelles, kiné inclus) | partiel (effectifs inscrits / admis 2024-25 par voie, aucun %) | oui | partiel (UBS Lorient commune, Vannes vers Rennes, convention non trouvée) | oui | non | oui : reproduction interdite sauf autorisation |
| 02 Antilles | oui (2026-27, CA 2025-76, PASS / LAS1 / LAS2 / LAS3 / passerelles ; 2027-28 introuvable ; pas de répartition par pôle) | non | oui | s.o. (odonto et pharma « (France) », sans convention publiée) | partiel (fiche 2024) | non | oui : reproduction soumise à accord, réutilisation non commerciale avec source |
| 03 Grenoble (UGA) | oui (2026-27, PASS / LAS1 / LAS 2-3 / passerelles + kiné ; délibération citée non trouvée ; 2027-28 non publié) | non | oui | partiel (LAS USMB : « partenariat conventionnel », texte non trouvé) | oui | partiel (fiche 2027-28 renommée « Licence Portail Santé ») | oui : reproduction soumise à autorisation écrite |
| 04 Strasbourg | oui (2026-27 et sept. 2027, CA 70-2026 et 188-2026, L1 SpS / L2 / L3 / passerelles ; kiné non chiffré) | non (règle « environ 10 % / 30 % » seulement) | s.o. (ni PASS ni LAS : L1 Sciences pour la santé, 11 parcours) | s.o. | oui | non | oui : réutilisation substantielle « illicite » |
| 05 Poitiers | oui (2026-27 LAS 1 / LAS 2-3 / passerelles par filière ; 2027-28 totaux seulement) | non (taux de validation de L1, hors accès santé) | oui (pas de PASS) | partiel (La Rochelle : convention annoncée, non publiée ; odonto via Bordeaux) | oui | non | oui : reproduction soumise à autorisation écrite préalable |
| 06 Angers | oui (sept. 2026 et sept. 2027, PluriPASS / L1 LAS / L2-L3 LAS / passerelles / hors UE, kiné inclus) | non (outil Tableau Public non lisible sans JS, non vérifié) | partiel | oui (convention UA-FLO-UCO publiée, pas de places réservées) | oui | partiel (une ligne de diapo) | oui : reproduction interdite sauf autorisation (UA et UCO) |
| 07 Sorbonne Université | oui pour MMOP (PASS / LAS1 / LAS 2-3, rentrée 2027-28, page HTML) ; non pour kiné et passerelles ; délibération non trouvée | non | oui (2 mineures, 15 LAS) | s.o. | oui (MCC 2026-27) | non | oui : usage privé, « Droits réservés » |
| 08 INALCO | partiel (aucune place propre ; groupe « Langues » de Paris Cité, rentrée 2027-28) | non | oui (17 LLCER) | oui (Université Paris Cité ; convention non publiée) | oui (livret Paris Cité) | non | oui : INALCO droits réservés ; Paris Cité réutilisation non commerciale autorisée |
| 09 Le Mans | partiel (chiffres officiels votés par Angers, agrégés UA + Le Mans + UCO ; page Le Mans non datée et divergente) | non | oui | oui (Université d'Angers ; odonto Nantes, kiné Laval) | oui | partiel (côté Angers seulement) | oui : reproduction interdite sauf autorisation |
| 10 Tours (+ Orléans) | oui (rentrée 2026 et 2027, filière x voie x site, CA 2025-86 et 2026-80, tableaux en image) | non (profil des admis seulement ; statistiques sous authentification) | oui | oui (convention Tours-Orléans, CA 2025-88) | oui | partiel (césure suspendue en 2026-27 « au regard » de la réforme) | oui : Tours usage collectif interdit ; Orléans usage privé avec source |

**Comptes sur 10 universités**
- Capacités par voie : oui 8, partiel 2.
- Taux de réussite : 0 oui, 1 partiel, 9 non.
  - Brest est le seul cas partiel : des effectifs, aucun pourcentage.
  - Hors échantillon, l'Institut catholique de Lille affiche sur fmms.fr un « taux de réussite » de 23 % (« minimum à la fin de la Licence 1 »).
- Mineures et majeures : oui 7, partiel 1, sans objet 1. La ligne INALCO est comptée oui.
- Réforme 2027 : aucune université ne publie de communication de fond.
  - Partiel 4 (Grenoble, Angers, Le Mans, Tours) : une ligne ou un indice.
  - Non 6.
  - Plusieurs universités ont voté en 2025-2026 les capacités de septembre 2027 dans le cadre PASS/LAS actuel : Brest, Strasbourg, Angers, Tours, Poitiers, Sorbonne, Paris Cité ; hors échantillon, Lille, Rennes et Montpellier.
- Licence : 10 sur 10 ont des mentions légales lisibles.
  - Aucune ne publie sous Licence Ouverte.
  - 2 autorisent une réutilisation non commerciale avec source : Antilles et Paris Cité. Orléans n'autorise qu'un usage privé.
  - Les autres réservent ou interdisent la reproduction sans autorisation.

## Estimation : part des 94 liens qui mènent à des capacités chiffrées

**Classement**
- **chiffres** : capacités MMOPK chiffrées sur la page visée ou à un clic depuis elle ;
- **chiffres à 2 clics** : compté à part ;
- **générique** : la page répond mais ne porte pas de capacités MMOPK chiffrées ;
- **mort** : 404, domaine muet, page d'erreur, ou redirection hors sujet.

| Ensemble | Liens | Chiffres (≤ 1 clic) | Chiffres à 2 clics | Générique | Mort |
|---|---|---|---|---|---|
| Sondage aléatoire hors échantillon (annexe) | 22 | 8 | 1 | 9 | 4 |
| Liens des 10 universités de l'échantillon | 25 | 9 | 0 | 6 | 10 |
| Total | 47 | 17 | 1 | 15 | 14 |

**Détail des 25 liens de l'échantillon** (numéros = rang dans `liens_places.json`)
- Chiffres : 0 (Paris Cité / INALCO), 5 (UGA), 6 (Tours, en image), 10 et 73 (Angers), 16 et 89 (Poitiers), 19 (Le Mans, non daté), 26 (Sorbonne).
- Générique :
  - 3 (accueil de la faculté de Brest) ;
  - 24 (Strasbourg, redirigé vers l'accueil de l'université) ;
  - 38 (accueil santé Sorbonne) ;
  - 56 (site tiers, prépa) ;
  - 84 (catalogue des Antilles, fiche sans rapport) ;
  - 86 (LAS Chimie d'Orléans).
- Mort :
  - 55 (Brest, 404, page renommée) ;
  - 11, 34, 46 (Antilles, PDF en 404 : le chemin `/medias/` est devenu `/media/downloads/`, et les délibérations visées sont de toute façon de 2023-24 et 2024-25) ;
  - 71 (fiche Parcoursup qui affiche une page d'erreur) ;
  - 85 (univ-ag.fr ne répond pas) ;
  - 88 (Antilles, 404) ;
  - 74 et 77 (Angers ua-pass, 404) ;
  - 52 (angers.uco.fr : certificat TLS incomplet, puis redirection vers l'accueil de uco.fr).

**Estimation**
- Le sondage aléatoire de 22 liens est la seule base sans biais de choix. L'échantillon des 10 universités a été choisi contrasté et surpondère les Antilles, avec 8 liens dont 6 morts.
- Sur ce sondage :
  - 8 liens sur 22 mènent à des capacités chiffrées en un clic au plus, soit 36 % (intervalle de Wilson à 95 % : 20 à 57 %). Ramené aux 94 liens : **environ 34 liens, dans une fourchette de 19 à 54**.
  - 9 sur 22 (41 %) en comptant le lien à 2 clics.
  - 9 sur 22 (41 %) sont des pages génériques.
  - 4 sur 22 (18 %, intervalle 7 à 39 %) sont morts.
- L'ensemble des 47 liens ouverts donne la même proportion de chiffres : 17 sur 47, 36 % (intervalle 24 à 50 %).
- **Pondéré par les fiches, le tableau change.**
  - Les gros liens (beaucoup de fiches) sont mieux tenus : dans le sondage, 93 fiches sur 155 (60 %) pointent vers des chiffres à un clic au plus, et 17 fiches sur 155 (11 %) vers un lien mort.
  - Pour un lycéen qui clique depuis une fiche, la probabilité d'arriver à des chiffres est donc plus proche de 60 % que de 36 %.
- **Millésime** : un lien qui mène à des chiffres ne mène pas forcément aux chiffres du bon millésime. Sur les 17 liens « chiffres » :
  - 13 portent le millésime courant (rentrée 2026 ou 2027) ;
  - 1 est périmé (Limoges, 2025-2026) ;
  - 3 ne sont pas datés (Le Mans, les deux liens de l'ICL).
  - De plus, les trois PDF morts des Antilles visaient des délibérations périmées.
- **Pour OrientAI** :
  - Le lien « Nombre de places offertes en MMOP » de Parcoursup ne suffit pas comme source de capacités.
  - La source fiable est la délibération du CA ou de la CFVU de l'université qui porte la faculté de santé. Elle est souvent hors du site de l'UFR : recueil des actes, GED, API de médias.
  - Dans l'échantillon, elle n'est lisible qu'en image (scan ou tableau image) dans 5 universités sur 10 : Brest, Antilles, Strasbourg, Tours et Paris Cité pour l'INALCO.

## Annexe : sondage de 22 liens hors échantillon

Tirage : 22 liens parmi les 69 qui n'appartiennent à aucune des 10 universités de l'échantillon (`random.seed(20261010)`, `random.sample`). Liens ouverts le 10/10/2026 avec curl (-L, user-agent navigateur). Fichiers dans `univ/_echantillon-liens/` (empreintes : `_echantillon-liens/SHA256SUMS`).

Règle de classement :
- **chiffres** : le lien porte lui-même les capacités MMOPK chiffrées, ou y mène en un clic depuis l'endroit visé (ancre, section) ;
- **chiffres à 2 clics** : compté à part ;
- **générique** : la page répond mais ne porte pas de capacités MMOPK chiffrées du millésime (présentation, accueil, procédure) ;
- **mort** : 404, erreur, ou redirection vers une autre page sans rapport.

| # | lien (fiches) | HTTP | classement | ce qui est publié (lu) |
|---|---|---|---|---|
| 1 | facmedecine.umontpellier.fr/futurs-etudiants/#capacite-daccueil-mmop-k-i (36) | 200 | chiffres (1 clic) | section « Capacités d'accueil MMOP-K-I » -> `MMOP-Capacites-dAccueil-Minimum.pdf` (créé 16/09/2026) : « Médecine 196 44 128 » (PASS UM / LAS1 / LAS 2 et LAS 3), Maïeutique 35 7 23, Odontologie 29 9 19, Pharmacie 108 32 67 ; places minimales pour les inscrits PASS/LAS 2026-2027 admis en 2027-2028. La page annonce : « Une réforme des études de santé est attendue pour la rentrée 2027-2028. » |
| 9 | acces-sante.univ-rennes.fr/repartition-des-places-sur-les-filieres-de-sante (20) | 200 | chiffres (1 clic) | 3 PDF : Numerus Apertus 2025-2026, 2026-2027, 2027-2028. 2026-2027 (« Vote CA Université de Rennes du 17 Décembre 2024 ») : « Médecine 110 60 5 85 15 275 » (PASS / L.AS1 / L1 SPS SI / L.AS 2-3 / Passerelles / Total) |
| 17 | ufr3s.univ-lille.fr/.../2027-28-numerus-apertus.pdf (13) | 200 | chiffres (direct) | scan sans couche texte, **lecture visuelle** : délibération CUFR3S-2025-104 du 18/09/2025, approuvée CFVU 27/11/2025, numerus apertus MMOPK 2027-2028 : Médecine total 560, PASS 276, L-AS 1 69, L-AS 2 et 3 175, passerelles 34 ; ligne ICL (Institut catholique de Lille) : pharmacie 15, kiné 15 |
| 18 | unilim.fr/.../Deliberation-n°-500-2024-FVE-...-2025.pdf (12) | 200 | chiffres (direct, périmé) | tableaux en image, **lecture visuelle** : CA 25/10/2024, capacités 2025-2026 (pas 2026-2027) ; PASS médecine 92, L.AS1 total médecine 26, L2-L3 total 54, total général médecine 181 |
| 25 | medecine.univ-cotedazur.fr/etudes/medecine/licence-acces-sante (10) | 200 | chiffres à 2 clics (périmé) | lien -> page « Capacités d'accueil en deuxième année » -> délib. CA 2024-082 du 22/10/2024, capacités LAS 2025-2026, tableau en image (lecture visuelle : médecine LAS1 176, LAS2/3 78, total 254) |
| 28 | www.univ-reims.fr/acces_sante (10) | 000 puis 200 avec -k | générique | erreur de certificat TLS (« unable to get local issuer certificate ») ; page lue avec `-k` : places de L1 par parcours (ex. « Sciences appliquées à la santé (à Reims) : 263 places »), pas de capacités MMOPK ; la note PDF dit « La date à laquelle la capacité d'accueil sera déterminée pour l'année 2025-2026 n'est pas encore connue » |
| 30 | ufr3s.univ-lille.fr/.../2026-27-numerus-apertus.pdf (9) | 200 | chiffres (direct) | « TOTAL dont : 560 53 90 220 230 » ; « PASS 276 25 44 108 62 » ; « L-AS 1 69 6 11 30 99 » ; « L-AS 2/3 175 16 28 66 69 » (Lille, 1er octobre 2024) |
| 32 | medecine-pharmacie.umlp.fr/.../reformes-etudes-de-sante (8) | 200 | générique | page « Réformes études de santé », aucun nombre de places |
| 36 | ecole-universitaire-paris-saclay.fr/formation/sante/licence-acces-sante-las (7) | 200 après redirection | générique | redirigé vers la page générale de l'École universitaire de premier cycle Paris-Saclay ; aucune capacité |
| 40 | medecine-pharmacie.univ-rouen.fr/licences-option-acces-sante-l-as--655671.kjsp (5) | 404 | mort | |
| 41 | medecine-pharmacie.univ-rouen.fr/parcours-specifique-acces-sante-pass--655664.kjsp (5) | 404 | mort | |
| 44 | même page Rouen avec paramètres RH/RF (4) | 404 | mort | |
| 49 | univ-rennes2.fr/.../licences-acces-sante-rennes-2 (3) | 200 | générique | places de L1 sur Parcoursup (« 40 places », « 30 places sont proposées à Rennes et 25 places à Saint-Brieuc »), « 30 places en kinésithérapie » via L1 STAPS M2R ; capacités MMOPK renvoyées à une convention, citées pour 2023-2024 seulement (« 60 places en médecine pour les L1 L.AS ») |
| 54 | cytech.cyu.fr/.../licences-acces-sante-las (3) | 404 | mort | |
| 58 | acces-sante.univ-rennes.fr/ (2) | 200 | générique | page d'accueil ; menu « Numerus Apertus » mène aux PDF du lien 9 |
| 60 | sante.u-bordeaux.fr/Espace-etudiant/.../PASS-... (2) | 200 après redirection | générique | redirigé vers « PASS / L.AS / MMOPK » (MAJ 30/09/2026) : la puce « Capacités d'accueil pour MMOP - maj » est **sans lien ni date** (annoncée, non publiée au 10/10/2026) |
| 64 | umlp.fr/deliberations-2025-...-cfvu (1) | 302 vers CAS puis 200 | chiffres (1 clic) | redirection CAS « gateway » (passe avec cookies) ; avis CFVU 2025-2026_012 (11/12/2025) : capacité 2e année 2026-2027 « 382 places » ; « PASS 123 ... 35 ... 18 ... 13 ... 189 » (médecine, pharmacie, odontologie, maïeutique, total), « LAS 1 36 », « LAS 2-3 74 », « Passerelles 12 », « TOTAL 245 ... 74 ... 36 ... 27 ... 382 » |
| 66 | www.univ-fcomte.fr (1) | 200 (umlp.fr) | générique | page d'accueil de l'université |
| 67 | univ-fcomte.fr (1) | 200 (umlp.fr) | générique | idem |
| 82 | fmms.fr/.../licence-sciences-pour-la-sante-...-mineures-disciplinaires-las (1) | 200 après redirection | chiffres (sur la page, non daté) | redirigé vers la LAS SPS mineure sanitaire et social ; compteurs animés (valeurs dans le HTML, `data-to-value`) : « 50 places en Médecine », 10 sage-femme, 5 pharmacie, 5 kiné (« uniquement les places après la 1re année de licence »), lien vers « Numerus apertus pour la rentrée 2025-26 » ; publie aussi un « taux de réussite en médecine* » de 23 % (« *Taux de réussite minimum à la fin de la Licence 1 ») et 32 % toutes filières |
| 90 | fmms.fr/.../licence-pluridisciplinaire-...-sciences-pour-lingenieur-et-la-sante-acces-sante (1) | 200 | chiffres (sur la page, non daté) | compteurs : « 10 places en Médecine », 1 sage-femme ; taux de réussite 23 % / 27 % ; lien NA 2025-26 |
| 92 | smpm.univ-amu.fr/fr/formations/acces-etudes-sante/las (1) | 200 | générique | procédures, calendriers et plans d'amphithéâtre 2025-2026 ; aucune capacité |

**Comptes (22 liens)** : chiffres directs ou à 1 clic = 8 (1, 9, 17, 18, 30, 64, 82, 90), dont 1 d'un millésime périmé (18 : 2025-2026) et 2 non datés (82, 90) ; chiffres à 2 clics = 1 (25, périmé) ; générique = 9 (28, 32, 36, 49, 58, 60, 66, 67, 92) ; mort = 4 (40, 41, 44, 54).
Pondéré par le nombre de fiches Parcoursup qui y renvoient (155 fiches au total sur ces 22 liens) : chiffres 1 clic = 36+20+13+12+9+1+1+1 = 93 fiches ; 2 clics = 10 ; générique = 10+8+7+3+2+2+1+1+1 = 35 ; mort = 5+5+4+3 = 17.
