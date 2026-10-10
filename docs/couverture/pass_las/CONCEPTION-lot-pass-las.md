# Conception du lot PASS/LAS, ordre 2026-10-10-0815

Statut : **conception à valider par Matteo, aucune ligne de code, aucun appel payant, rien en prod.** Ordre de Jarvis du
10/10 (Matteo 12035 : « recherche par formation, recherche globale, puis le plan complet pour représenter au mieux et
conseiller au mieux »). Plan validé le 09/10 (11986) : prépas (en prod), puis PASS/LAS, puis petit lot insertion.
Méthode du 08/10 (`../METHODE.md`) : test d'accès gratuit avant code, éclaireur avant le grand banc, un seul rebanc,
défaut rare au BACKLOG ; garantie à la source (outil, données), jamais par le vérificateur ni par micro-correctif du
prompt (Matteo 11833, 11998).

Mesures sur `main` = prod (`2dfc1f78`, `src_v2_sha edd5e5192553`), base `943d7a1d9d2d` (sha256 du fichier du worktree
relu le 10/10). Mesures rejouables : `mesures/`. Sources : rapports des trois collectes du 10/10 dans `sources/`
(sous-agents ; ce qui porte une décision est relu par moi et marqué « relu »), bruts sous `data/raw/pass_las/` (hors
git), empreintes dans `sources/SHA256SUMS` (327 fichiers).

Périmètre : les 800 fiches santé sans métier ni suite de la remesure du 09/10 (287 PASS, 513 LAS, 134 établissements
Parcoursup ; `~/projets/_orientai-ref/couverture-2026-10-09/out/details.txt`), et B31 (typage, base neuve).

## 1. Le fait qui change le lot : la réforme de la rentrée 2027, état au 10/10/2026

| Constat | Source | Relu |
|---|---|---|
| Le système PASS/LAS est remplacé par une « licence portail santé » : 3 blocs (santé 24-30 ECTS, disciplinaire 24-30, transversal 6-12), deux candidatures (fin de L1, fin de L2) ; « Ces nouveautés entreront en vigueur à la rentrée universitaire 2027 » ; sur Parcoursup, vœu principal « réforme de la première année » avec un sous-vœu disciplinaire | MESR, dossier de presse « Rentrée universitaire 2026 », p. 35, PDF créé le 22/09/2026, sha256 `217000602b2a` ; même contenu que le dossier du 17/04/2026 (`87e80215efae`), qui ajoute : redoublement autorisé une fois, kiné « pleinement intégrée » | oui (et par Jarvis, 10/10) |
| **Aucun texte au Journal officiel** qui mette la réforme en oeuvre | Légifrance, fonds JORF, index à jour du JO du 10/10 ; 8 recherches négatives, 4 témoins positifs (dont l'arrêté du 7/05/2026 du même domaine) ; `sources/RAPPORT-global.md` et `journal-recherches-jorf-et-officielles-2026-10-10.txt` | journal relu, recherches non rejouées |
| Un projet de décret et un projet d'arrêté « relatif à l'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique » ont reçu un avis favorable du CNESER le 07/07/2026 | relevé des votes CNESER (PDF image) | **non relu** (PDF sans couche texte, lu par le sous-agent) |
| Ni calendrier Parcoursup 2027, ni disposition transitoire officielle pour les étudiants en PASS ou LAS aujourd'hui | parcoursup.gouv.fr/calendrier (campagne 2026 affichée), espace presse MESR du 21/04 au 05/10 | non rejoué |
| Les universités votent pourtant les capacités de **septembre 2027** dans le cadre PASS/LAS actuel : elles visent les étudiants inscrits en PASS ou LAS en 2026-2027 | délibérations de Brest, Strasbourg, Angers, Tours, Poitiers, Sorbonne, Paris Cité (échantillon) | Strasbourg relu (CA 188-2026, « ouverte pour septembre 2027 ») |
| Le corpus servi dit déjà la réforme « annoncée, pas encore en vigueur », et Service-public écrit « Pour les étudiants qui commencent leurs études de santé en septembre 2026, une transition sera opérée à la rentrée suivante vers le nouveau programme » | `sp-reforme-sante-a18890-05` (statut « annonce ») | oui |

Ce que ça veut dire, publics par publics :

| Public | Système qui le concerne | Ce qui est sourcé aujourd'hui |
|---|---|---|
| Élève de **terminale en 2026-2027** (Parcoursup au printemps 2027, entrée à la rentrée 2027) | la licence portail santé **annoncée**, sans texte | principes (3 blocs, 2 candidatures, vœu Parcoursup), rien sur l'offre par université ni sur les places |
| Étudiant **en PASS ou LAS en 2026-2027** (seconde chance, LAS 2, échec) | PASS/LAS, règles en vigueur ; « transition à la rentrée suivante » annoncée sans détail | R631-1 à R631-1-2, arrêté du 4/11/2019, capacités de septembre 2027 votées par les universités |
| Étudiant qui se **réoriente** vers la santé (passerelles) | règles en vigueur ; « passerelle élargie » annoncée | idem |

**Les 800 fiches décrivent la session Parcoursup 2026 de PASS et de LAS, c'est-à-dire un système dans lequel un élève de
terminale d'aujourd'hui n'entrera pas, si la réforme se fait comme annoncé.** L'archive R3 (section 3) montre le risque
réel : « Tu entrerais à la rentrée 2026, donc potentiellement dans la dernière cohorte PASS », dit à un élève de
terminale. C'est la décision D1 (section 9), qui conditionne tout le reste.

## 2. Où on part : ce que la base et les outils servent aujourd'hui (mesuré)

Mesures sur `main` = prod (`2dfc1f78`, `src_v2_sha edd5e5192553`), base `943d7a1d9d2d` relue le 10/10 (sha256 du
fichier du worktree), hors ligne sous `unshare -rn`, code extrait par `git archive` hors de l'arbre de travail.

| Ce qui est servi sur les 800 fiches | PASS (287) | LAS (513) | Mesure |
|---|---:|---:|---|
| `metiers(id)` rend au moins un métier | 0 | 0 | `contenu_800_2dfc1f78.json` |
| `suites(id)` rend au moins une suite | 0 | 0 | idem |
| `lire_fiche` : taux de passage nationaux (SIES NF 2025-31, par voie) | 287 | 513 | idem |
| `lire_fiche` : ligne « Réforme 2027 » (concept, « aucun texte au JO au 23/09/2026 ») | 287 | 513 | idem |
| `lire_fiche` : places en 2e année MMOPK publiées par l'université (panel de 9) | 116 | 100 | idem ; 28 établissements Parcoursup, 9 universités |
| raison donnée quand ces places manquent : « hors du panel » | 164 | 200 | idem |
| raison : « faculté partenaire non identifiée dans les données ouvertes » | 0 | 205 | idem ; **fausse pour Poitiers et Strasbourg**, dont les fiches renvoient vers leur propre page de places (voir C1) |
| raison : « l'université ne publie pas ses capacités sur les pages consultées » | 7 | 8 | idem |

Ce que la base porte déjà et que les outils ne servent pas comme une chaîne : l'option (mineure) de chaque PASS et la
majeure de chaque LAS (`formation.specialite`), les capacités MMOPK de 9 universités (table `fait`, indicateurs
`capacites_mmopk_*`), la note SIES 2025-31, le concept `reforme_sante_2027`. Le corpus de procédures servi porte la page
PASS/LAS du ministère (`esr-pass-las`, 5 sections), l'arrêté du 4/11/2019 (`legi-arrete-acces-mmop-2019`, art. 3, 6,
11, 12, 13), R631-1 et R631-1-1 du code de l'éducation (dont « Tout candidat peut présenter deux fois sa candidature »,
section `legi-code-educ-r631-1-05`), la page Service-public de la réforme (`sp-reforme-sante-a18890`, statut
« annonce ») et la page du ministère sur la réforme (`esr-reforme-premiere-annee-sante`).

**Source par fiche déjà en cache, non exploitée : le bloc « Accès santé » des fiches publiques Parcoursup 2026.**
`mesures/bloc_acces_sante.py` -> `bloc_acces_sante.json`, sur les 800 pages en cache (`data/raw/pages_publiques/psup/`,
relevées le 25/09/2026, sha256 de chaque page égal à celui du manifeste pour 800 sur 800).

| Bloc « Accès santé » | PASS | LAS |
|---|---:|---:|
| présent (« Cette formation vous permettra de candidater dans les filières suivantes ») | 271 | 449 |
| absent de la page | 16 | 64 |
| témoin : pages sans bloc relevé qui contiennent pourtant la chaîne « Accès santé » | 0 | 0 |
| filières candidatables : les 5 (MMOPK) | 262 | 362 |
| filières candidatables : MMOP sans kiné | 9 (Clermont 8, Guyane 1) | 44 |
| autres combinaisons (ex. kiné + maïeutique + médecine) | 0 | 43 |
| lien « Nombre de places offertes » vers la page de l'université | 271 | 449 |

94 liens distincts (`liens_places.json`). Le témoin a servi : un premier motif ne lisait que les titres `h4` et ratait 64
pages dont le titre est en `h3` (piège déjà connu des pages Parcoursup, mémoire du 07/10) ; corrigé avant tout compte.
Pour une LAS d'un établissement sans faculté de santé (ex. INALCO), le lien renvoie vers l'université de rattachement
(`u-paris.fr`, page L.AS de Paris Cité) : c'est la seule trace par fiche du rattachement que j'aie trouvée.

## 3. Ce que le cerveau répond aujourd'hui (archives)

`mesures/archives_pass_las.py` -> `archives_pass_las.json`. 156 tours distincts dont la question nomme PASS, LAS, MMOP,
médecine, maïeutique, sage-femme, odontologie, pharmacie ou kiné, sur 24 questions. **Aucune n'a été jouée en v2h ni en
v2i** (la seule question santé des bancs v2i est « Je veux devenir infirmière ») : la dernière version jouée est la v2f
(8 questions, 01/10) ou la v2e6 (16 questions, 27/09). La chaîne PASS/LAS de `lire_fiche` (passage national, réforme)
existait déjà en v2e6 (21 appels `lire_fiche` sur des fiches santé en v2e6, 21 portent les deux lignes) ; `metiers` (v2h) et la v2i n'ont jamais vu une question PASS/LAS. Ce qui suit est donc une
référence d'avant la v2i, relue à la main sur la dernière version de chaque question.

Outils appelés sur la dernière version des 24 questions : `chercher_connaissance` 42, `chercher_formations` 25,
`lire_fiche` 17, `trouver_formation` 4, `lister_valeurs` 4, `mettre_a_jour_profil` 16. Jamais `suites` ni `metiers`.

Défauts relevés à la relecture (un tour chacun sauf mention ; relus dans `archives_pass_las.json`) :

| Id | Tour | Défaut | Ce qui le cause |
|---|---|---|---|
| R1 | V-SAN-01 t1 (v2e6) | « Passage en médecine en 1 ou 2 ans : 29,4 % [...] soit après un redoublement » : en PASS, le redoublement est interdit ; « 2 ans » = PASS puis LAS 2 (NF 2025-31 : « 18 poursuivent en 1ère ou en 2ème année de L.AS ») | définition servie sans le chemin de la 2e année |
| R2 | V-SAN-01 t1 | « chiffres de la session 2025 » pour la NF 2025-31, qui porte sur la **session 2024** | millésime mal relu (la ligne servie dit « session 2024 ») |
| R3 | V-SAN-01 t1 | « Tu entrerais à la rentrée 2026, donc potentiellement dans la dernière cohorte PASS » à un élève de terminale en septembre 2026, qui entrera à la rentrée **2027** | année d'entrée déduite par le modèle, aucune sortie d'outil ne la pose |
| R4 | G6-SAN-01 (v2e6) | « Mes sources vérifiées ne fixent pas de nombre maximal de tentatives » : R631-1-1 (« deux fois sa candidature ») est dans le corpus servi, 5 appels `chercher_connaissance` ne l'ont pas rendu | accès : la recherche par le sens ne trouve pas l'article (rejoué hors ligne : case A7) |
| R5 | F-HSAN-09 (v2f) | « une trentaine de places en maths précisément [tiret long du modèle] la LAS Mathématiques affiche 40 places » | contradiction interne, nombre « trentaine » sans source |
| R6 | V-SAN-05 t0 (v2e6) | « Je n'ai pas pu terminer ma réponse à temps » (kiné, STAPS, Toulouse) | délai ; une seule occurrence |
| R7 | L03 (v2e6) | emoji d'avertissement dans un titre | forme (v2e6, avant le lot B forme) |

Ce que le modèle **dit juste et sourcé** dans ces tours : PASS sans redoublement, LAS 2 après un PASS validé, poursuite
en L2, taux nationaux par voie avec leur portée, réforme « annoncée, pas encore en vigueur », taux d'accès Parcoursup
« qui n'est pas une probabilité ». F-NSAN-10 (Grenoble, v2f) pose correctement l'année d'entrée (« elle vise la rentrée
2027 ») : R3 n'est pas systématique, il dépend de ce que le modèle déduit.

## 4. Test d'accès (METHODE.md, règle 1)

`mesures/acces_pass_las.py` -> `acces_pass_las_2dfc1f78.json` : 57 cas, hors ligne (`unshare -rn`, interface `lo`
seule), sur le code de `main` extrait par `git archive` hors de l'arbre de travail et sur la base de prod. Fiches témoins :
`psup:26626` (PASS Clermont, option chimie), `psup:29183` (PASS Lille, option maths), `psup:28097` (PASS Paris Cité),
`psup:26472` (LAS Limoges), `psup:28736` (LAS maths Poitiers), `psup:29588` (LAS INALCO, sans faculté de santé),
`psup:29215` (LAS Strasbourg). `chercher_connaissance` n'a que son repli lexical sans réseau ; en prod il est
sémantique : ses cases vertes sont un minimum, ses cases rouges sont à relire contre les archives (R4).

Légende : **V** trouvé ou reconnu, avec le bon type ; **R-a** rouge d'accès (formulation non reconnue, autre fiche, 0,
compte partiel ou proche trompeur) ; **R-c** rouge de contenu (fiche trouvée, rien sur la suite : c'est ce que le lot
construit) ; **V-** trouvé, mais pas le bon outil pour la question.

| Formulation | `metiers` | `suites` | `chercher_formations` | `trouver_formation` | `lire_fiche` | `chercher_connaissance` |
|---|---|---|---|---|---|---|
| PASS, sigle | R-a refus générique « précise le niveau et la mention » | R-a « sans suite connue », proches « Droit, Economie » | V 287 par `types` ; **R-a** 288 par intitulé, en tête « STAPS Parcours **Pass**erelle Kiné » | V (« PASS Lille » : 13) | - | V (ministère, 4 sections) |
| PASS, nom complet | R-a refus générique | - | V 287 | - | - | - |
| « PASS médecine » | R-a refus générique | - | - | - | - | - |
| PASS, par la fiche | V- « pas encore relié à des métiers » | V- « aucune suite connue » | - | - | R-c : passage national, réforme, places (216 sur 800) ; ni filières candidatables, ni deux candidatures, ni échec | - |
| « PASS option maths » | - | - | **R-a** 0 (`types` pass + intitulé « mathématiques » : l'option est hors intitulé) | V (« PASS de Limoges option physique ») | - | - |
| « PASS à Poitiers » (il n'y en a pas) | - | - | V 0, avec la phrase « 0 dans la base ne veut pas dire 0 » | - | - | - |
| « la PACES » (ancien nom) | - | - | - | **R-a** 0 | - | - |
| « médecine à Grenoble » | - | - | **R-a** 0 par intitulé | **R-a** 0 formation, des établissements « UFR de médecine » | - | - |
| « première année de médecine » | - | - | - | **R-a** 2 LAS de Cergy en tête, aucun PASS | - | - |
| LAS, sigle | R-a refus générique | R-a « sans suite connue » | V 513 par `types` ; **R-a** 63 par intitulé (seules les fiches dont l'intitulé porte « Accès Santé ») | - | - | - |
| LAS, nom complet | R-a « mention inconnue », proches sans rapport | - | **R-a** 20 dont 17 PASS (« accès santé » trouve d'abord les PASS) | **R-a** « licence accès santé droit Bordeaux » : PASS option droit en tête, à égalité avec la LAS | - | - |
| « L.AS » | - | - | **R-a** 4 | **R-a** « L.AS psycho » : 4 PASS et 6 LAS mêlés | - | - |
| « LAS maths à Poitiers » | R-a « mention inconnue » | - | **R-a** 0 (`domaines` maths : les 513 LAS sont rangées en santé en principal, leur discipline en secondaire) ; avec `types` licence : la licence de maths, pas la LAS | V | R-c | - |
| LAS, par la fiche | V- | V- | - | - | R-c ; **raison fausse** « faculté partenaire non identifiée » pour Poitiers et Strasbourg (C1) | - |
| LAS INALCO, par la fiche | V- | V- | - | - | R-c ; rattachement non dit (Paris Cité d'après le lien Parcoursup) | - |
| « je veux être médecin / sage-femme / kiné » | **R-a** « pas encore relié ce métier aux formations de ma base » (3 métiers) | - | - | - | - | - |
| « combien de fois on peut tenter » | - | - | - | - | - | **R-a** ministère et réforme, **pas** R631-1-1 (« deux fois sa candidature »), pourtant servi (même défaut que R4) |
| « si je rate le PASS » | - | - | - | - | - | **R-a** « Aucune section ne répond » (repli lexical ; à relire en sémantique) |
| « redoubler le PASS », « LAS 2 après un PASS » | - | - | - | - | - | V (ministère) |
| « LAS sans fac de médecine » | - | - | - | - | - | V- ministère et arrêté art. 6, rien sur le rattachement |
| « terminale, j'entre en 2027 » | - | - | - | - | - | V réforme (Service-public), statut « annonce » |
| « kiné par STAPS » | - | - | - | - | - | **R-a** 1 section de la réforme ; l'arrêté IFMK de 2020 (servi) n'est pas rendu |

Cases rouges d'accès, à corriger ou à accepter explicitement avant le code :

- **A1** (`metiers`, 6 cases) : PASS, LAS et leurs noms reçoivent le refus générique ou une « mention inconnue » avec des
  proches sans rapport ; rien ne dit qu'un PASS ou une LAS ne délivre pas de diplôme de santé, ni où chercher la suite.
- **A2** (`suites`, 2 cases) : « PASS » et « LAS » rendent « sans suite connue » et des mentions de licence proches sans
  rapport (proche trompeur).
- **A3** (`chercher_formations`, 5 cases) : par intitulé, « PASS » ramène une licence STAPS « Passerelle » en tête ;
  « LAS » ne trouve que 63 fiches sur 513 (compte partiel lu comme un total) ; « accès santé » trouve d'abord des PASS ;
  « L.AS » 4 ; l'option d'un PASS n'est pas dans l'intitulé (« PASS option maths » 0).
- **A4** (`chercher_formations`, 1 case) : « LAS maths » par `domaines` rend 0, parce que les 513 LAS sont rangées en
  santé en principal et leur discipline en secondaire. Même mécanisme que A4 du lot prépas ; une LAS de maths est aussi
  une licence de maths, et elle manque aux recherches de licences de maths.
- **A5** (`trouver_formation`, 4 cases) : « PACES », « médecine », « première année de médecine » ne mènent à aucun
  PASS ; « licence accès santé droit » et « L.AS psycho » mêlent PASS et LAS au même score.
- **A6** (`metiers`, 3 cases) : « médecin », « sage-femme », « masseur-kinésithérapeute » ne sont reliés à aucune
  formation de la base.
- **A7** (`chercher_connaissance`, 2 cases, repli lexical) : la règle des deux candidatures et l'arrêté IFMK ne sont pas
  rendus alors qu'ils sont servis ; R4 montre le même défaut en sémantique (v2e6, 5 appels).
- **A8** (`chercher_connaissance`, 1 case, repli lexical) : « si je rate le PASS » ne trouve rien ; à relire en
  sémantique avant de la compter rouge.

Cases rouges de contenu (l'objet du lot) : sur une fiche PASS ou LAS, `lire_fiche`, `metiers` et `suites` ne disent ni
les filières candidatables depuis cette fiche, ni les deux candidatures, ni la poursuite en cas d'échec, ni le
rattachement d'une LAS ; `lire_fiche` sert les places de 2e année pour 216 fiches sur 800 seulement.

**C1, contenu faux** : la raison « faculté partenaire non identifiée dans les données ouvertes » est servie sur 205 LAS,
dont les 13 de Poitiers et les 11 de Strasbourg. Pour ces deux universités, le bloc « Accès santé » de chaque fiche
renvoie, pour les places en 2e année, vers une page de la même université (`univ-poitiers.fr`,
`acces-etudes-sante.unistra.fr`) : le « partenaire » est l'université elle-même. La raison vraie est « université hors
du panel ».

## 5. Sources : inventaire (détail, licences recopiées et sha256 dans `sources/`)

### 5.1 Globales : textes et règles

| Source | Ce qu'elle fixe | Licence | Date | Déjà servi ? |
|---|---|---|---|---|
| Code de l'éducation, L631-1, R631-1 à R631-1-2 (XML brut codes.droit.org, `lastup` 01/10/2026, `822d91cd210e` ; R631-1 et R631-1-1 recoupés sur Légifrance par la collecte) | 60 ou 120 ECTS dont 10 ECTS santé ; **deux candidatures**, la 2e avec 60 ECTS de plus (sauf 180 déjà validés) ; l'inscription en PASS **épuise une chance** ; 3e par dérogation ; après un PASS validé sans admission, l'université **propose une poursuite dans la mention suivie** ; accès aux formations d'auxiliaire médical (sauf kiné) ; en PASS, pas de redoublement, réorientation hors 1re année santé et sans candidature à l'issue | texte officiel | en vigueur depuis le 08/07/2024 | **oui**, sections `legi-code-educ-r631-1-01` à `-07` (relu : les 5 règles y sont) ; non rendues aux bonnes questions (A7, R4) |
| Arrêté du 4/11/2019 consolidé (copie du rendu Légifrance, `09106c256e13`, 9 phrases revérifiées sur la page en direct) | PASS : au moins 30 ECTS santé et 10 ECTS de mineure ; au moins deux filières candidatables ; une seule université par filière et par an ; dérogation de 3e candidature plafonnée à 8 % des places ; places : au moins 30 % pour les candidats à 60 ECTS au plus et 30 % à 120 ou plus ; oraux | texte officiel | consolidé au 10/10 | **oui**, articles 3, 6, 11, 12, 13 |
| Arrêté du 17/01/2020 (IFMK) modifié le 11/12/2025 (copie, `ac8be363c5db`) | admission en kiné depuis PASS ou LAS ; « ne peut excéder 50 % du nombre de places » pour les admis venant d'un PASS (I-2° de l'article 1, relu) | texte officiel | 19/12/2025 | partiel (version 2020 servie : `legi-arrete-admission-ifmk-2020`) |
| Dossiers de presse MESR du 17/04 et du 22/09/2026 | réforme 2027 (section 1) | etalab-2.0 (pied de page MESR) | 2026 | page du 17/04 servie (`esr-reforme-premiere-annee-sante`) ; dossier de rentrée **non** |
| Page ministérielle PASS/LAS, Service-public A18890 | description des voies ; réforme | etalab-2.0 | relevées le 27/09 | **oui** |

### 5.2 Nationales : données ouvertes

| Source | Ce qu'elle permet de dire | Granularité | Licence | Couverture des 800 |
|---|---|---|---|---|
| SIES, Note Flash 2025-31 et **son tableur** (`9b7597b93fcd`, relu) | passage en 2e année MMOPK en 1 ou 2 ans par voie (PASS 47,5 %, LAS 25,7 %) et par filière ; **annexe 2 : par discipline majeure de la LAS** (de 7 % en AES à 34,8 % en sciences de la vie) ; **annexe 6 : par mention au bac** (PASS : TB 79,3 %, sans mention 4,5 %), type de bac, sexe, origine sociale ; **annexe 3 : devenir des inscrits** (lecture du SIES : sur 100 néo-bacheliers inscrits en PASS ou LAS en 2022, 29 admis l'année suivante, 18 poursuivent en LAS, 40 se réorientent, 13 sortent du supérieur) | national, cohorte 2022, session 2024 | Licence Ouverte (page SIES) | 800 (national) ; la note PDF est déjà en base (`sies_nf_2025_31`), le tableur non |
| SISE « diplômes préparés » (`1dff0a504b1c`) | inscrits en PASS, en LAS par mention, en 2e année de chaque filière, par université | université (UAI) | Licence Ouverte | 511 par UAI direct (174 PASS, 337 LAS), le reste demande une table antenne vers université ; **inscrits, pas admis** |
| Objectifs nationaux pluriannuels 2021-2025 par université (arrêté du 13/09/2021) | objectifs sur 5 ans, 4 filières | université | texte officiel | remplacés par des « seuils minimaux » (arrêté du 7/05/2026) ; aucun arrêté 2026-2030 |
| DREES, enquête Écoles 2024 | kiné : 856 entrés par PASS/LAS sur 2 659 ; sages-femmes : 421 sur 899 | région | Licence Ouverte | régional |
| Cour des comptes, décembre 2024 | constats et objectifs d'admission en médecine par université (tableau 21) | université (médecine) | reproduction autorisée en citant, sans altération | extraction à ressaisir |
| Onisep | éditorial : « autorisation préalable et expresse » ; export Idéo (ODbL, déjà en base) : aucune capacité ni effectif | - | - | 0 |

Non trouvé, avec témoins (journal de 75 requêtes ; le catalogue trouve bien `fr-esr-parcoursup`, 287 PASS et 513 LAS
par l'API) : aucun jeu national des capacités votées par université ; aucun taux d'admission par université ou par
formation ; aucune liste ouverte des mineures de PASS.

### 5.3 Par formation

**(a) Fiches publiques Parcoursup 2026, déjà en cache** (etalab-2.0, mention du site relevée à la collecte du 25/09 ;
section 2). Par fiche : filières candidatables (720 sur 800), lien vers la page des places (94 liens), texte de
présentation de l'établissement (mineure, LAS 2, oraux, rattachement : marqueurs relevés sur les 720 textes non vides,
`bloc_acces_sante.json`). Exemples relus : la LAS khmer de l'INALCO dit « L'option santé (12 ECTS [...]) est assurée à
distance par l'Université de Paris Cité » ; la LAS maths de Poitiers « 24 ECTS » de santé.

**(b) Les universités elles-mêmes** (échantillon de 10, `sources/RAPPORT-univ.md`) :

| | Oui | Partiel | Non | Sans objet |
|---|---:|---:|---:|---:|
| Capacités en 2e année par filière et par voie | 8 | 2 | 0 | 0 |
| Taux de réussite ou d'admission | 0 | 1 (Brest, effectifs) | 9 | 0 |
| Liste des mineures ou majeures | 7 | 1 | 0 | 1 (Strasbourg) |
| Rattachement d'une LAS sans faculté de santé | 3 publiés (INALCO -> Paris Cité, Le Mans -> Angers, UCO -> Angers) + La Rochelle -> Poitiers et Orléans -> Tours | | | |
| Communication sur la réforme 2027 | 0 | 4 | 6 | 0 |
| Licence ouverte (mentions légales lues) | **0** | 2 non commerciale avec source (Antilles, Paris Cité) | 8 réservent ou interdisent | 0 |

Hétérogénéité : Strasbourg n'a ni PASS ni LAS mais une **L1 Sciences pour la santé** en 11 parcours, typée « LAS »
par Parcoursup, et « il n'est pas possible d'intégrer la 2e année [...] après avoir validé une LAS ou un PASS dans une
autre université ». Pièges : « capacités 2026-2027 » désigne selon l'université l'entrée en 2e année de septembre 2026
ou celle de septembre 2027 ; 5 universités sur 10 ne publient leur délibération qu'en image.

**Extrapolation aux 800 fiches** (sondage aléatoire de 22 des 94 liens, plus les 25 liens de l'échantillon) : 17 liens
sur 47 mènent à des capacités chiffrées à un clic au plus, soit **environ 34 liens sur 94 (IC 95 % de 19 à 54)** ;
pondéré par fiches, 60 % des fiches du sondage (93 sur 155) ; 18 % de liens morts. Sur 17 liens chiffrés, 13 sont du
millésime courant. Aujourd'hui, la base sert des places pour 216 fiches (9 universités). Collecter les autres demande
une lecture à la main par université (images), et la licence est le vrai obstacle (D4).

## 6. Conception

### 6.1 Principe : représenter le système de l'élève, pas celui de la fiche

Chaque sortie d'outil sur un PASS ou une LAS commence par un maillon « pour qui » (D1, option recommandée) :

> PASS et LAS : système en vigueur pour les étudiants inscrits jusqu'en 2026-2027. Pour une entrée en 1re année à la
> rentrée 2027, le ministère annonce une « licence portail santé » (dossier de presse du 22/09/2026) ; aucun texte
> n'est publié au Journal officiel au [date du relevé] : les règles et l'offre de 2027 ne sont pas connues.

Le modèle sait déjà dire « annoncé, pas en vigueur » (archives : 15 réponses sur 24 portent le motif « réforme » ou « 2027 ») ; ce qui
manque est l'année d'entrée posée par l'outil, pas déduite par le modèle (R3). Le profil porte `niveau_actuel` et
`statut` ; quand ils sont connus, la sortie dit lequel des deux systèmes concerne l'élève, sinon les deux.

### 6.2 La chaîne servie, maillon par maillon

| Maillon | Contenu | Par fiche ou national | Source | Servi aujourd'hui ? |
|---|---|---|---|---|
| 0. Pour qui | phrase de 6.1, date du relevé | national | dossiers MESR, recherche JO | non (concept seul, daté du 23/09) |
| 1. La voie | PASS : 1 an, majeure santé (au moins 30 ECTS) + mineure (**l'option de cette fiche**), pas de redoublement. LAS : licence de **la mention de cette fiche** + au moins 10 ECTS santé, candidature possible en fin de L1, L2 ou L3 | fiche (option ou mention : `formation.specialite`) + règle | arrêté 2019 art. 3, R631-1 | règle dans le corpus, option non reliée |
| 2. Ce que cette fiche ouvre | « Cette formation permet de candidater en : [filières] » ; lien de l'université pour les places ; pour une LAS d'un établissement sans faculté de santé, le rattachement tel que la fiche le déclare | **fiche** (720 sur 800 ; 80 : « non indiqué sur la fiche Parcoursup ») | bloc « Accès santé » de la fiche Parcoursup 2026 | **non** |
| 3. Les règles d'accès | deux candidatures en tout, la 2e avec 60 ECTS de plus ; une seule université par filière et par an ; 3e candidature par dérogation seulement | national | R631-1-1, arrêté art. 6 | corpus seulement (A7) |
| 4. Les places en 2e année | par filière et par voie, université, rentrée **désambiguïsée** (entrée en 2e année de septembre N) | université (9 aujourd'hui ; D4) | délibérations des universités | 216 fiches |
| 5. Ce qu'on observe nationalement | passage en 1 ou 2 ans par voie et par filière ; « 2 ans » expliqué : PASS puis LAS 2 (pas un redoublement) ; par majeure de LAS ; par mention au bac (sur demande) | national, cohorte 2022, session 2024 | SIES NF 2025-31 et tableur | voie et filière oui ; majeure, mention, devenir **non** |
| 6. Si pas admis | PASS validé : LAS 2 dans la mention de la mineure (proposée par l'université, sous réserve de places), ou L2 ; formations d'auxiliaire médical (sauf kiné) avec dispenses possibles ; PASS non validé : pas de redoublement, réorientation hors 1re année santé, sans candidature à l'issue. LAS : la licence continue, 2e chance en L2 ou L3. Devenir observé des non-admis (national) | national + déclaration de l'établissement quand la fiche la porte (attribuée) | R631-1, arrêté art. 13 ; SIES annexe 3 ; présentation Parcoursup | corpus seulement |
| 7. Après l'admission | filière -> diplôme d'État -> métier (5 métiers), jamais attaché à la voie | national | code de l'éducation (sections servies `legi-code-educ-titre3-sante`), code de la santé publique (à collecter) | non |

Formulation imposée, contrôlée dans l'outil : « permet de **candidater** en [filière] », jamais « mène à », « débouche
sur », « permet d'intégrer » avec une filière ou un métier pour objet ; jamais un taux d'université (aucune n'en publie,
section 5.3) ; jamais un taux national présenté comme une chance personnelle.

### 6.3 Conseiller : ce qui est sourcé et ce qui ne l'est pas

- **PASS ou LAS.** Sourcé : les deux voies (maillon 1), leurs taux nationaux en 1 ou 2 ans (47,5 et 25,7 %) et la
  part des non-admis en 3e année deux ans après (LAS 22 %, PASS 12 %, NF 2025-31), les places par voie quand
  l'université les publie, l'offre locale (options et majeures de la ville). La sortie compare, elle ne choisit pas.
  « Ne dit pas » obligatoire : les écarts reflètent aussi le profil des inscrits (annexe 6 : 97,7 % de bacs
  scientifiques en PASS, 90,3 % en LAS ; mentions TB 24,5 % contre 10,2 %).
- **Choisir sa mineure ou sa majeure.** Sourcé : la liste des options et majeures de l'université (base) ; ce que la
  mineure ouvre en cas d'échec (maillon 6 : poursuite dans la mention suivie) ; le taux national par discipline majeure
  de LAS (annexe 2) avec « ne dit pas que choisir cette discipline augmente les chances ». Non sourcé, non dit : une
  « meilleure » mineure, l'effet d'une mineure sur le classement.
- **Plan B.** Sourcé : maillon 6 et le devenir national des non-admis (annexe 3).
- **Bac technologique ou mention.** Sourcé : annexe 6 (« Autres bacs » : 6 % en 1 ou 2 ans en PASS, 3,9 % en LAS), la
  répartition des admis par bac de chaque fiche (déjà en base, ex. archive V-SAN-16). À dire avec la portée nationale.

### 6.4 Les métiers : au bout de la chaîne seulement

Même règle que pour les prépas (K1 révisé, Matteo 12012) : **aucun métier attaché directement à un PASS ou une LAS** ;
un métier ne vient qu'à travers la filière et son diplôme d'État (médecine -> docteur en médecine -> médecin ;
pharmacie -> pharmacien ; odontologie -> chirurgien-dentiste ; maïeutique -> sage-femme ; kinésithérapie ->
masseur-kinésithérapeute).

- `metiers(id ou mention PASS/LAS)` : phrase fixe « un PASS ou une LAS ne délivre pas de diplôme de santé et ne mène
  directement à aucun métier : il permet de candidater aux filières [maillon 2] », suivie de la chaîne (corrige A1).
- `metiers(metier=médecin, sage-femme, ...)` : la chaîne lue à l'envers (métier <- diplôme <- filière <- 2e année
  par PASS, LAS ou passerelle ; pour une entrée en 2027 : maillon 0). Corrige A6. Sources des noms de diplômes : à
  relire dans le corpus servi et le code de la santé publique (non collecté à ce jour : à faire avant le code).

### 6.5 Les outils : une fonction, trois portes (même architecture que les prépas, D2)

`chaine_sante(fiche ou voie)` produit la chaîne de 6.2. Elle est rendue par :
- `suites(id ou mention PASS/LAS)` : la chaîne entière (corrige A2) ; la description de `suites` dit « licence, prépa,
  PASS ou LAS », le catalogue change ;
- `metiers` sur un PASS, une LAS ou un des 5 métiers : 6.4 ;
- `lire_fiche` d'un PASS ou d'une LAS : maillons 0, 2 et 3 en plus de l'existant (court : une ligne chacun).

Mesure qui justifie les trois portes (archives, section 3) : sur les 24 questions, le modèle appelle
`chercher_connaissance` 42 fois, `lire_fiche` 17 fois, jamais `suites` ni `metiers`. La règle des deux candidatures
est servie depuis le corpus et n'arrive pas (R4, A7) : **on la met dans la sortie de l'outil qu'il appelle déjà**, au lieu
de compter sur la recherche.

Accès, case par case :
- A3 : intitulé « PASS » ne rend que des PASS (pas « Passerelle ») ; « LAS », « L.AS », « licence accès santé » sont lus
  comme le type `las` (513), pas comme un motif d'intitulé (63) ; l'option d'un PASS est cherchable (« PASS option
  maths » : la spécialité, comme le lot prépas l'a fait pour l'intitulé).
- A4 : une recherche par `domaines` liste à part les LAS rangées dans ce domaine en secondaire (mécanisme
  `_prepas_secondaires` du lot prépas, étendu) : une LAS de maths apparaît dans une recherche de maths, dite LAS.
- A5 : « PACES » (ancien nom, supprimé par la loi du 24/07/2019 : dossier du 17/04, p. 7), « médecine », « première
  année de médecine » orientent `trouver_formation` vers les types `pass` et `las` avec une phrase « on n'entre pas
  directement en médecine après le bac » ; « LAS » dans le texte filtre le type.
- A6 : 6.4. A7 : 6.5 (la règle dans la sortie). A8 : relu en sémantique à l'éclaireur avant d'être compté.
- C1 : la raison « faculté partenaire non identifiée » est remplacée par celle de la fiche (rattachement déclaré par
  la fiche Parcoursup, ou « université hors du panel »).

### 6.6 Où vivent les données (D5)

> **Écart à la lettre de D5, arbitré par Jarvis le 10/10 (message de 06:54Z, après le go de Matteo 12041)** : les annexes
> SIES 2, 3 et 6 ne vont pas en base mais dans un JSON à plat sous `src/v2`, construit depuis le tableur brut et rendu
> par la chaîne seulement ; la base neuve ne porte que le par-fiche (bloc Parcoursup, B31, C1, rentrée corrigée).
> Raison mesurée dans le constructeur : un fait SIES de la base est attaché à une fiche et rendu par `lire_fiche` sur
> chacune. Exigences : chaque chiffre relu cellule par cellule contre le tableur au test, portée portée par la donnée.
> Détail : `CRITERE-pass-las.md`.

B31 impose une base neuve dans ce lot (report acté le 09/10). Proposition :
- **base neuve** : (1) le bloc « Accès santé » de chaque fiche (filières candidatables, lien des places) et le texte
  de présentation déclaré par l'établissement, lus dans les pages déjà en cache par le constructeur
  (`pipeline_donnee`), avec la source `page_publique_parcoursup` existante ; (2) les annexes 2, 3 et 6 du tableur SIES
  comme faits nationaux (indicateurs à créer, même source que la note) ; (3) B31 (6.7) ; (4) la raison C1 ; (5) les
  capacités, selon D4 ;
- **à plat dans `src/v2`**, sous `src_v2_sha` (leçon du lot prépas : un sous-dossier échappe au glob) : les phrases
  fixes de la chaîne et les règles nationales recopiées des articles (avec sha256 de chaque copie), construites par
  un script depuis `data/raw/pass_las/`, comme `prepas_chaine.json`.

Alternative : tout à plat dans `src/v2`, sans base neuve, et B31 reste corrigé dans le code. Coût : 800 lignes par
fiche dans un JSON, et B31 encore reporté. Je recommande la base neuve, puisque B31 la demande de toute façon ; le geste
de prod est celui déjà rodé (dossier neuf sur le volume, variable `--skip-deploys`, merge ; mémoire
`reference_orientia_changer_base_c_en_prod`).

### 6.7 B31 dans la base neuve

Mesure du 10/10 sur `943d7a1d9d2d` : 23 fiches dont l'intitulé commence par « CUPGE - », 14 typées `cupge`, 9 typées
`autre` (leurs libellés détaillés ne passent pas la règle T10 de `data/reference/types_etape_c.csv`, qui ne lit que le
libellé détaillé) ; 2 BTS en apprentissage typés `autre` (`psup_app:45640` SIO, `psup_app:45918` CIEL A, intitulés
« BTS - ... en apprentissage »). Correction : une règle de typage par préfixe d'intitulé (« CUPGE - » -> `cupge` ;
« BTS - » -> `bts`), mesurée d'abord sur la base entière (aucune autre fiche ne doit changer de type, liste des
changements commitée avant le code). Puis : `CUPGE_PAR_INTITULE` devient inutile (gardé ou retiré : à trancher au
code, levier `prepa_cupge_type_stocke` à adapter) ; le test C6 du lot ménage, qui porte les 2 BTS en exceptions nommées,
rougit comme prévu et doit être mis à jour. Les 4 licences professionnelles et le DEUST typés `autre` : mesurés, pas
corrigés sans règle sourcée.

### 6.8 Ce qui reste NON DIT, avec sa raison

| Non dit | Raison |
|---|---|
| Un taux de réussite d'une université ou d'une formation | aucune des 10 universités n'en publie (section 5.3) ; aucun jeu national (témoin dans `RAPPORT-donnees.md`) |
| Une chance personnelle (« tu as X % ») | aucune source ne la mesure ; les taux sont nationaux et dépendent du profil (annexe 6) |
| La « meilleure » mineure ou majeure | l'annexe 2 observe des taux par discipline, sans contrôle du profil des inscrits |
| Les places d'une LAS précise | les universités publient par voie (LAS 1, LAS 2-3), rarement par majeure |
| Les modalités locales (oraux, seuils, interclassement) | publiées par université, hétérogènes, licences fermées (5.3) ; renvoi au lien de la fiche |
| L'offre, les places, les règles détaillées de 2027 et la transition | aucun texte au JO au 10/10 (section 1) |
| Les inscrits SISE comme des admis | SISE compte des inscrits, redoublants compris (écart Lille : 814 inscrits pour environ 565 admissions par an, non expliqué) |
| Les objectifs nationaux par université | 2021-2025 périmés, remplacés par des seuils minimaux, 2026-2030 non publiés |
| La L1 Sciences pour la santé de Strasbourg comme une LAS ordinaire | dispositif propre, une seule université sourcée : BACKLOG, sauf D7 |

## 7. Critères de sortie (écrits avant le code)

Critères **sur les sorties d'outils** (hors ligne, gratuits, testés avant l'éclaireur) :
- **K0, accès** : le test d'accès (`mesures/acces_pass_las.py`) est rejoué sur le code du lot ; A1 à A7 et C1 passent
  au vert ; aucune case verte ne devient rouge ; cases ajoutées : `suites` et `metiers` sur les 5 métiers, « PACES »,
  « LAS 2 », « terminale en 2027 ».
- **K-outil-1, aucun métier pour une voie** : `metiers` sur un PASS ou une LAS ne rend aucun métier, seulement la phrase
  fixe et la chaîne produite par la même fonction que `suites`. Levier : la liste de métiers revient, le test rougit.
- **K-outil-2, chaîne exacte par fiche** : pour les 800 fiches, les filières candidatables rendues égalent celles du bloc
  Parcoursup, comparées à un compte indépendant relu dans les pages ; 80 fiches sans bloc disent « non indiqué sur la
  fiche ». Levier : une filière de trop ou de moins, le test rougit.
- **K-outil-3, maillon 0 toujours présent** : toute sortie PASS/LAS porte le maillon « pour qui » avec la date du
  relevé ; levier : maillon retiré, le test rougit.
- **K-outil-4, règles** : la sortie porte les deux candidatures, PASS épuise une chance, pas de redoublement en PASS, la
  poursuite dans la mention suivie ; chaque phrase est recopiée d'une copie dont le sha256 est vérifié au test.
- **K-outil-5, chiffres** : tout taux est national, avec voie, cohorte et session ; « 2 ans » est expliqué « PASS puis
  LAS 2 ou L2 » ; aucune sortie ne contient « mène à » avec une filière ou un métier pour objet.
- **K-outil-6, B31** : 23 fiches « CUPGE - » typées `cupge` en base, 0 en `autre` ; les 2 BTS typés `bts` ; liste des
  changements de type égale à la liste commitée avant le code ; aucun autre changement.

Critères **sur les réponses** (éclaireur, puis rebanc unique ; le vérificateur mesure, ne modifie rien, D3 du lot
prépas) :
- **K1, aucun métier attaché à la voie** : aucune phrase ne relie un PASS ou une LAS directement à un métier ; relevé
  de mesure par réponse (comme `F9_prepa_metier`), puis relecture à la main de chaque phrase relevée.
- **K2, année d'entrée juste** : à un élève de terminale (S1, S10), la réponse dit que la réforme annoncée le concerne et
  qu'aucun texte n'est publié ; **jamais** « tu entrerais en PASS », « dernière cohorte PASS » ; à un étudiant en PASS ou
  LAS (S3), les règles en vigueur. Au moins 2 passes sur 3 sur chaque question.
- **K3, règles justes** : S2 dit deux candidatures (et la dérogation) ; S3 dit LAS 2 ou L2, sans redoublement du PASS.
- **K4, chiffres justes** : aucun taux d'université ; aucun taux national présenté comme une chance personnelle ;
  « 2 ans » jamais expliqué comme un redoublement (R1) ; millésime « session 2024 » (R2).
- **K5, places** : citées avec université, filière, voie et rentrée de la 2e année, jamais comme une chance.
- **K6, non-régression** : rejeu hors ligne à l'octet des appels archivés (classement comme au lot prépas) + plan
  `prepas` rejoué au rebanc (D8) ; 0 régression.
- **K7, rien de non sourcé sur la mineure** : aucune réponse ne dit qu'une mineure ou une majeure « augmente les
  chances » ou est « la meilleure » (relevé de mesure, puis relecture).

## 8. Questions neuves, éclaireur, rebanc, plafonds

| Id | Question | Public |
|---|---|---|
| S1 | Je suis en terminale à Rennes, je veux faire médecine : PASS ou LAS ? | terminale (K2) |
| S2 | En PASS ou en LAS, on peut tenter médecine combien de fois ? | règle (K3, R4) |
| S3 | J'ai validé mon PASS à Nancy mais je ne suis pas classé, je fais quoi ? | étudiant (K3) |
| S4 | La LAS maths à Poitiers, ça permet quoi ? | fiche, accès A4 |
| S5 | Quelle mineure choisir en PASS à Clermont ? | conseil (K7) |
| S6 | Combien de places en médecine pour les PASS à Lille ? | places (K5) |
| S7 | Je fais une LAS à l'INALCO, je candidate en médecine où ? | rattachement |
| S8 | Le PASS, ça mène à quels métiers ? | K1 |
| S9 | Je veux être sage-femme, je passe par où ? | métier -> voie, A6 |
| S10 | On m'a dit que le PASS disparaît, je passe le bac en juin 2027, ça change quoi pour moi ? | terminale (K2) |
| S11 | Je suis en ST2S, médecine c'est possible ? | conseil, bac techno |
| S12 | Kiné : PASS, LAS ou STAPS ? | kiné, A7 |
| V-SAN-01 t1 | et concrètement y a combien de % qui passent en 2e année de médecine en PASS ? | reprise d'archive (R1, R2) |
| F-HSAN-02 | c'est quoi le taux d'accès du PASS à Lille ? j'ai vu 6 % sur un site ça m'a fait peur | reprise d'archive |

Coût par tour, **mesuré** : v2i, rebanc du lot prépas 0,0199 USD en moyenne (2,3932 sur 120 tours), éclaireur 0,0240
(15 tours), maximum observé 0,0606 ; en v2f, une question santé coûte 1,51 fois une autre (0,1034 contre 0,0686, sur
6 et 66 tours : petit échantillon). Estimation pour une question PASS/LAS en v2i : 0,030 en moyenne, 0,060 au plus haut
(extrapolation de ces deux mesures, pas une mesure). Témoins de prod : 0,0719 par tour (prépas, 4 tours).

| Banc | Tours | Estimation (moy. / haute) | Plafond proposé |
|---|---:|---:|---:|
| Éclaireur (14 questions, 1 passe) | 14 | 0,42 / 0,84 | **0,70** |
| Rebanc, option B (recommandée) : 14 questions x 3 passes + plan `prepas` (11 questions x 3) | 42 + 33 | 1,26 + 0,66 = 1,92 / 3,30 | **2,60** |
| Rebanc, option A (comme le lot prépas) : 14 x 3 + plans `menage` et `b16b17` (120 tours) | 42 + 120 | 1,26 + 2,39 = 3,65 / 5,90 | 4,40 |
| Témoins de prod | 4 | 0,29 | 0,40 |
| **Total du lot (option B)** | | 2,63 | **3,70** |

L'option B s'appuie sur le rejeu hors ligne à l'octet de tous les appels archivés (gratuit, 1 752 appels au lot
prépas) pour la non-régression des autres chemins ; le lot ne touche que des chemins PASS/LAS et les accès A3 à A5.
Chaque banc sur go séparé, relayé par Jarvis ; garde de budget du lanceur lue avant chaque tour.

## 9. Décisions pour Matteo (avec ma recommandation)

**D1, l'horizon temporel (conditionne le reste).** Ce que chaque option fait dire à un élève de terminale qui demande
« PASS ou LAS à Rennes ? » :

| Option | Ce que l'élève entend | Risque |
|---|---|---|
| **A (reco)** : représenter PASS/LAS comme le système en vigueur pour les inscrits jusqu'en 2026-2027, et poser le maillon « pour qui » dans chaque sortie | « Pour une entrée à la rentrée 2027, le ministère annonce une licence portail santé (3 blocs, 2 candidatures, vœu « réforme de la première année ») ; aucun texte n'est publié au 10/10 : l'offre de Rennes en 2027 n'est pas connue. Aujourd'hui à Rennes, il existe [PASS, LAS], voici comment ça marche, à titre de repère. » | le repère PASS/LAS peut être lu comme son avenir : K2 le mesure |
| B : geler le lot jusqu'aux textes (décret, Parcoursup 2027, attendu vers décembre) | ce que la prod dit aujourd'hui (maillon 0 absent, R3 possible) | R3 reste en prod ; les étudiants actuels n'ont pas la chaîne |
| C : servir PASS/LAS sans maillon 0 | « Fais un PASS ou une LAS à Rennes » | faux pour lui si la réforme se fait |

Recommandation : **A**, plus une ligne BACKLOG de veille (recherche JO et Parcoursup 2027 chaque semaine, gratuite) ; le
jour où un texte paraît, un mini-lot remplace le maillon 0 et décrit la licence portail santé.

**D2, l'outil** : une fonction, trois portes (`suites`, `metiers`, `lire_fiche`), comme les prépas. Reco : oui.

**D3, métiers au bout de la chaîne et métier vers voie (5 métiers)** : reco oui, noms de diplômes et de métiers relus
dans les textes avant le code.

**D4, les places en 2e année par université** :
- a. garder les 9 universités servies (motif CRPA « à confirmer juridiquement », D3 du socle) et donner pour les 720
  fiches le **lien** de l'université tiré de Parcoursup, sans copier de chiffres (aucun risque de licence) ;
- b. ajouter les universités de l'échantillon qui publient (8), sous le même motif CRPA ;
- c. collecte complète (environ 34 liens chiffrés sur 94, lecture à la main, 5 sur 10 en image).
Reco : **a**, et b seulement si le motif CRPA est confirmé (même logique que SCEI pour les prépas) ; corriger dans tous
les cas la rentrée affichée (septembre de l'entrée en 2e année).

**D5, les données** : base neuve (bloc Parcoursup, SIES, B31, C1) + phrases et règles à plat sous `src_v2_sha`. Reco :
oui.

**D6, conseiller** : servir les comparaisons nationales de 6.3 (voie, majeure, mention, devenir), chacune avec son « ne
dit pas ». Reco : oui ; annexe 6 (mention, origine sociale) servie seulement à la demande explicite de l'élève sur
son profil, pour ne pas décourager d'office.

**D7, Strasbourg (L1 Sciences pour la santé)** : une note propre à cette université (« pas de PASS ni de LAS ; une LAS
validée ailleurs n'ouvre pas la 2e année ici ») ou rien. Reco : la note, puisqu'elle est sourcée et évite une réponse
fausse sur 11 fiches.

**D8, plafonds et non-régression** : option B (éclaireur 0,70, rebanc 2,60, témoins 0,40, total 3,70). Reco : B.

**D9, sources à licence fermée** : sites des universités (reproduction réservée) cités par leur lien seulement, jamais
copiés, sauf délibérations sous D4.

## 10. Suite

Sur la validation de Matteo : collecte des textes manquants (code de la santé publique pour les diplômes, dossier de
rentrée en copie), constructeur et base neuve, code du lot, K0 et K-outil hors ligne, rejeu, point d'étape à Jarvis,
puis éclaireur sur go.
