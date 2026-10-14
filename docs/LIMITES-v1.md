# OrientAI v1 « corpus restreint » : ce qu'elle couvre, ce qu'elle ne couvre pas, règle de gel

Noms (décision de Matteo 12236, 13/10) : Clairière = la plateforme ; Claire = l'IA qui répond.

Gel décidé par Matteo (12233), ordre 2026-10-13-0937. Écrit le 13/10/2026 par Claudette. Étiquette git
**`v1-corpus-restreint`**, posée sur **b515c7a5** (merge de #264), le commit que sert la prod (déploiement Railway
`3864cfd6`, SUCCESS le 13/10 à 09h12 ; les merges qui suivent ne touchent pas `src/` et n'ont rien redéployé).

Chaque chiffre porte sa trace. Abréviations des traces : **MESURE** = `docs/couverture/MESURE-2026-10-12.md` (base de
prod 9b47dad5f5e5, PR #260) ; **RECETTE** = `results/multiversion/2026-10-12_recette_v2i/RAPPORT.md` (PR #262) ;
**B72** = `docs/couverture/b72/` (PR #264, #265) ; **BACKLOG** = `docs/couverture/BACKLOG.md`.

> **Erratum du 13/10/2026** (décision de Matteo 12324, ordre 2026-10-13-1305) : ce document disait « 3 408
> formations ». C'est la somme des trois domaines (559 + 1 409 + 1 440) ; or 63 masters sont rangés en principal à la
> fois en maths et en informatique, et y comptaient deux fois. Les formations distinctes sont **3 345** (même base
> 9b47dad5f5e5, vue `rangement_lu` ; mesure : `docs/v2/mesures/compte_fiche.txt` de la branche du lot v2). Le défaut a
> été trouvé par le test qui confronte la fiche « Comment je fonctionne » de Claire à la base servie (Matteo 12283).
> Rien d'autre ne change dans ce document.

## 1. Version courte (pour un lycéen ou un jury)

1. Claire, l'IA de la plateforme Clairière, aide à s'orienter dans trois domaines : les maths, l'informatique et la santé.
2. Elle connaît 3 345 formations de ces domaines, tirées de Parcoursup et de MonMaster, avec leurs chiffres publics (places, taux d'accès, insertion), surtout de 2023 à 2025.
3. Ses chiffres viennent de sources officielles, qu'elle cite ; elle est conçue pour dire quand une donnée manque plutôt que de l'inventer, mais il lui arrive encore de généraliser sans appui.
4. Pour une formation, elle cherche la suite d'études, au moins un métier et un chiffre d'insertion quand il en existe un : c'est réuni pour 88 % des formations de maths, 60 % en informatique et 93 % en santé.
5. Les manques viennent surtout de données publiques absentes : aucun chiffre d'insertion publié pour 415 BTS d'informatique, pas d'information « accès santé » sur 80 fiches PASS et LAS.
6. Les bachelors et certaines écoles sont peu renseignés, les formations hors de ces trois domaines ne sont pas couvertes, la kinésithérapie manque, et le lien entre écoles d'ingénieurs et métiers n'est pas encore fait.
7. La réforme de l'accès aux études de santé annoncée pour 2027 n'avait pas de texte officiel à notre dernière lecture : Claire présente PASS et LAS, en signalant que cela doit changer.
8. Qualité mesurée sur 79 questions de lycéens, d'étudiants et de parents : 1 erreur de fait sur 59 tours comptés, note moyenne 4,2 sur 5 ; sur 34 questions communes, 1 erreur et 4,2 pour Claire, 2 erreurs et 4,5 pour ChatGPT avec recherche web.
9. Ce test a ses limites : un seul passage, un correcteur automatique, des questions écrites par l'équipe.
10. Claire aide à trouver et à comparer des formations ; elle ne remplace pas un conseiller, et le choix reste le tien.

## 2. Version complète

### 2.1 Ce que la v1 couvre

- **Domaines** : maths, informatique, santé, par le rangement principal de chaque fiche. **3 345 fiches distinctes** :
  maths 559, info 1 409, santé 1 440 (MESURE, section 3), dont 63 masters rangés en principal à la fois en maths et en
  info (voir l'erratum du 13/10 ci-dessous). La base en compte 3 945 en tout (Parcoursup 2 939, Parcoursup
  apprentissage 526, MonMaster 480 ; comptées sur la base 9b47dad5f5e5 le 13/10) ; les autres sont hors des trois domaines.
- **Fiche complète** (définition du 07/10, `~/projets/_orientai-ref/couverture-2026-10-07/LOTS-et-definition.md`) :
  **S** au moins une suite sourcée (exigée pour CPGE, CUPGE, PASS, LAS, licences) ; **M** au moins un métier atteint
  par l'outil `metiers` ; **I** au moins un taux d'insertion quand un dispositif officiel couvre le type (InserSup :
  licence, master, BUT, ingénieur ; InserJeunes : BTS). Lecture officielle retenue par Matteo (12174) : « lots,
  national » (M non exigé pour les prépas, qui mènent aux écoles ; le chiffre national InserSup de la mention compte
  comme insertion).
- **Fiches complètes** dans cette lecture : maths 489 / 559 (**87,5 %**), info 850 / 1 409 (**60,3 %**), santé
  1 338 / 1 440 (**92,9 %**). Lecture la plus stricte, publiée à côté : 24,9 / 50,0 / 92,9 % (MESURE, section 3).
- **Ce que Claire fait d'une fiche** : chiffres d'admission (places, candidats, taux d'accès, profil des admis),
  insertion, coût quand il est publié, suites, métiers, chacun avec sa source ; recherche par intitulé, par lieu et
  rayon, par type ; procédures officielles (corpus `data/procedures`, 95 fichiers dans git).

### 2.2 Ce qu'elle ne couvre pas, et pourquoi

| Manque | Ampleur | Pourquoi | Trace |
|---|---|---|---|
| Insertion des BTS d'informatique | **415 BTS** (345 en apprentissage, 70 en voie scolaire) | aucune ligne publique d'insertion (InserJeunes) pour eux ; pas de nouveau lot de données (décision 12174) | MESURE, section 5 |
| Bloc « Accès santé » des PASS et LAS | **80 fiches** (LAS 64, PASS 16) | la fiche Parcoursup n'a pas de bloc « Accès santé » (80 sur 80) | MESURE, section 5 |
| Insertion des doubles licences | **66 fiches** (maths 44, info 22) | jamais de chiffre national pour une double licence (décision 11277) | MESURE, section 5 |
| Écoles, bachelors, « autre » | maths 15, info 108 (lot 8) | hors périmètre de la v1 ; aucun métier relié | MESURE, section 5 ; BACKLOG, lot 8 |
| Écoles d'ingénieurs vers métiers | toute la chaîne | lien absent ; au 09/10, le modèle citait des métiers sans source 18 fois sur 18 ; candidat n° 1 après le gel | décision du 12/10 au QG (Matteo 12174) |
| D.E de masseur-kinésithérapeute | **0 fiche** en base | absent des données ; « kinésithérapie » ne trouve que des licences d'accès (STAPS, portail santé) | B72, `PHASE1-enrichissement.md` ; compte du 13/10 |
| « radiologie » vers le D.E de manipulateur en électroradiologie | 28 fiches | aucune de nos sources ne porte ce mot pour ce diplôme ; la recherche le rate (les 36 DTS « imagerie médicale et radiologie » sortent) | B72, `MESURE-B72.md` ; BACKLOG B73 |
| Autres manques dans le périmètre | maths 11, info 15, santé 22 | insertion : 9 masters de maths et 13 d'info (sans ligne ou ligne non diffusée), 1 licence simple de maths ; 1 licence d'info sans métier ; 1 CUPGE sans suite (psup:6330, page Parcoursup vide, comptée en maths et en info) ; 22 BTS de santé sans ligne d'insertion | MESURE, section 5 |

### 2.3 Réforme de l'accès aux études de santé (rentrée 2027)

Annoncée le 17/04/2026 (fin de PASS et LAS, voie unique) ; proposition de loi adoptée en première lecture au Sénat le
20/10/2025, sans autre étape à l'Assemblée ; **aucun décret ni arrêté publié au Journal officiel au 23/09/2026**, date de
notre dernière lecture (fiche concept `reforme_sante_2027` de la base, sources citées dans la fiche). Le relevé de Jarvis
du 12/10 dit « sans texte au JO » (QG, décision « Validation du modèle/data avant gel ») ; nous ne l'avons pas relu
nous-mêmes depuis. Ce que la v1 en dit : pour une entrée à la rentrée 2026, PASS et LAS restent la règle ; leurs chiffres
décrivent ce système et deviendront historiques. **La v1 n'est pas à jour pour un bachelier 2027** : à relire dès qu'un
texte paraît.

### 2.4 Millésimes des données (base 9b47dad5f5e5, relevé du 13/10)

| Source | Millésime | Licence |
|---|---|---|
| Parcoursup, données ouvertes (MESR-SIES) | sessions 2023, 2024, 2025 | Licence Ouverte |
| Parcoursup, fiches publiques | session 2025 (places de la session 2026), relevées le 25/09/2026 | etalab-2.0 |
| Parcoursup apprentissage | session 2025 | Licence Ouverte |
| MonMaster (MESR-SIES, fiches publiques) | session 2025 (et 2026 sur les fiches), relevé le 25/09/2026 | Licence Ouverte, etalab-2.0 |
| InserSup (MESR-SIES) | promotions 2023 et 2024 | Licence Ouverte |
| InserJeunes BTS, lycée et CFA (DEPP-DARES) | cumul 2023-2024 | Licence Ouverte |
| SCEI (concours des prépas, `src/v2/prepas_scei_2025.json`) | 2025 | utilisé en citant la source (décision 11998) |
| Onisep Idéo-Fiches métiers | XML du 15/09/2026 | ODbL |
| Onisep Idéo-Actions (enseignement supérieur) | collecte du 23/09/2026 | ODbL |
| France Travail ROME 4.0 | v61, publiée le 15/06/2026 | Licence Ouverte |
| France compétences, export RNCP (Formacode, B72) | 04/10/2026 | Licence Ouverte ; usage des libellés Formacode comme mots de recherche internes accepté par Matteo (12227) |
| Capacités MMOPK des universités | rentrées 2024 à 2026 selon l'université | documents publics |

### 2.5 Défauts connus, ouverts au BACKLOG, qu'un utilisateur peut voir

- **B71** : « je craque » dans une question d'orientation déclenche une réponse de crise (numéros d'écoute) sans aucun
  contenu d'orientation ; vu sur V-MAT-07.0, présent depuis le 26/09 au moins (RECETTE, P4).
- **B70** : ponctuation doublée après « etc. » quand une citation suit (« etc. . ») ; 4 tours sur 1 925 archivés.
- **B69** : libellé brut d'une ligne d'insertion de prédécesseur recopié (juste mais illisible) ; recopié dans 12 tours sur
  74 où il était servi.
- **B65** : raison interne du coût des masters (« l'étape B-1 ») ; servie dans 39 tours, recopiée 0 fois au 12/10.
- **B21** : identifiant de formation collé, non désigné : rien de faux pour l'élève, mais pas de carte de la fiche.
- **B62, B63, B66** : lectures ou généralisations sans appui dans les sorties d'outils (« prêt pour l'emploi »,
  « environ la moitié des apprentis »), observées une fois chacune, sans correctif de prompt (décision 11833).

### 2.6 Qualité mesurée, portée et limites

- **Banc de recette du 12-13/10** (RECETTE) : 79 tours du banc vertical (57 conversations : 44 de lycéens, 8 d'étudiants,
  5 de parents ; fichier du 23/09), juge Opus 5.5 effort low, une passe, réponses jugées sur les cartes de fiches du 26/09.
  **G1 : 1 erreur de fait sur 59 tours** hors recouvrement, lecture prudente (IC95 0,3 à 9,0 %) ; **G2 : note 4,21**
  sur 79 tours. Contrôle du juge : le lot C du 26/09, rejugé dans la même passe, retrouve 4/59 et 3,98 (seuils de
  dérive non atteints). Repère : sur les 34 mêmes tours, v2i 1/34 et 4,24 ; ChatGPT avec recherche, rejugé, 2/34 et 4,47.
- **Portée** : une seule génération et une seule passe de juge ; un juge LLM, qui ne compte une erreur de fait que s'il
  en est sûr ; des questions écrites par l'équipe ; « le corrigé » est l'état des fiches au 26/09 (cartes figées), pas une
  vérité indépendante. La seule erreur relevée (V-SAN-06.0, orthophonie à Montpellier) est corrigée en prod depuis
  (B72, témoin réel du 13/10). L'effet des lots postérieurs au banc n'est pas re-mesuré par un banc.

## 3. Règle de gel

- **Peut encore changer dans la v1** : le correctif d'un défaut mesuré, sans nouvelle donnée ni changement de prompt ou
  de modèle, prouvé par rejeu des archives (à l'octet hors du changement attendu) et par ses témoins (falsification,
  image, tours réels plafonnés), sur go de Matteo. Chaque correctif change `src_v2_sha` ; l'étiquette reste sur le commit
  du gel, le correctif reçoit la sienne (`v1.1-...`). Exemples : B70, B71, B65, B69.
- **Ouvre une v2** : une nouvelle donnée (nouveau jeu, nouveau millésime, nouvelle base), un nouveau domaine, un
  changement de prompt, de modèle ou de filtre. Une v2 suppose un banc de recette complet, règle écrite avant le run,
  avant toute mise en prod.

## 4. Retrouver et reconstruire la v1

- **Code, prompt, corpus** : dans git, étiquette `v1-corpus-restreint` (b515c7a5). Empreintes : `src_v2_sha`
  027528e40667, prompt v6 733f41e451a5 (`docs/cerveau/metiers/prompt_conseiller_v6.txt`), corpus fd3d2ac321f1
  (`data/procedures/sections.jsonl`, avec ses index `.npz`). Modèle zai-glm-5-3, filtre mistral-small-2603, point d'accès
  Mistral UE. Railway construit l'image depuis git (`Dockerfile`).
- **Base** (hors git) : 9b47dad5f5e5, empreinte canonique 5b35c7eeebe1. En prod sur le volume `orientia-api-volume`,
  `/base_c_20261012_insertion/` (variable `ORIENTIA_BASE_C_PATH`). Copie hors dépôt vérifiée le 13/10 :
  `~/sauvegardes/clairiere-v1-2026-10-13/` (sha256 complet égal à `ATTENDU["base_sha256"]`, `SHA256SUMS`).
- **Volume au 13/10** : 1 613,7 Mo occupés sur 5 000 ; 11 dossiers `base_c_*` (du 02/10 au 12/10), plus les fichiers du
  v1 retiré (`formations.index` et voisins), gardés jusqu'au 31/10 (CLAUDE.md du dépôt). Rien supprimé.
- **Reconstruire la base depuis les données brutes** : `python -m src.collect.pipeline_donnee` ; le manifeste liste ses
  entrées et leurs empreintes. Les données brutes ne sont pas dans git ; leur présence complète hors dépôt **n'est pas
  vérifiée** par ce document.
- **Retour arrière depuis un correctif postérieur** : revert de son merge, rien d'autre (base et variable inchangées).
