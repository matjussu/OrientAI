# Rangement des formations par domaine : plan court (ordre 2026-10-03-1255, recadré 11290, 11292)

Statut : PLAN, à relire par Jarvis puis Matteo. Rien n'est codé. Mesures du 03/10/2026 sur la base de prod
`c84404ba22aa` et les bruts du dépôt, sauf mention contraire. [V] = vérifié sur source primaire ou par script sur nos
fichiers ; [NV] = non vérifié, à ne pas prendre comme établi.

## 1. Mesure des nomenclatures d'ancrage

### 1.1 Ce que nos sources portent déjà (par script, 03/10)

| Source du dépôt | Code de nomenclature porté | Types couverts |
|---|---|---|
| InserSup (`insersup_diplomes_ensemble_2023_2024.csv`) | SISE : `dom`/`dom_lib` (4 domaines de licence + agrégat), `discipli`/`discipli_lib` (15 + agrégat), `sectdis`/`sectdis_lib` (52 + agrégat), mention en `libelle_diplome` [V] | licence générale, LP, master, BUT, diplômes d'ingénieurs, diplômes visés [V] |
| MonMaster (`monmaster_2025.json`) | SISE : `discipline`/`disci_lib` (13), `secteur_disci`/`secteur_disci_lib` (46) [V] ; libellés différents d'InserSup pour un même code [V, recherche] : joindre par code | masters (nos 480 fiches `mm:`) |
| InserJeunes (`inserjeunes_lycee_pro_bts.csv`) | NSF : groupe à 3 chiffres lu en positions 7 à 9 du `code_formation_mefstat11` [V sur 4 BTS : SIO 326, opticien 331, immobilier 313, CIEL 201] ; règle de lecture [NV] tant qu'une source ne la décrit pas | BTS |
| Parcoursup, cartographie | aucun code de discipline ni NSF [V] ; seulement `fili` (11 filières) et le domaine de licence dans `form_lib_voe_acc` [V, recherche] | tous nos types |
| Onisep (`onisep/ideo_actions_es.csv`) | domaines Onisep : 20 domaines, 130 sous-domaines distincts dans notre fichier (132 annoncés) ; 62 % des actions ont plusieurs indexations [V] ; licence ODbL [V] | tous types |

Pour les licences, le passage mention -> secteur SISE se lit dans InserSup : 27 des 29 mentions de nos licences y
tombent sur un secteur unique une fois les lignes agrégées « Toutes disciplines » écartées ; les 2 autres (STAPS,
Information-communication) y sont sous un libellé voisin (« STAPS : ENTRAINEMENT SPORTIF », « INFORMATION-COMMUNICATION »)
[V]. Le passage n'est publié nulle part comme référentiel [V, recherche] : on le reconstruit par script depuis la
donnée officielle, jamais à la main.

### 1.2 Les quatre nomenclatures (rapport de recherche du 03/10, sources dans le message d'ordre)

| | Niveaux | Couverture de nos types | Licence de réutilisation | Limite |
|---|---|---|---|---|
| **SISE** (MESR) | grand domaine, discipline, secteur [V] | licence, BUT, master, ingénieurs publics ; ni BTS, ni IFSI, ni titres pro ; CPGE marginal [V] | Licence Ouverte 2.0 sur les jeux [V] ; licence de la BCN [NV] | pas de BTS ni de paramédical |
| **NSF** (INSEE, décret 94-522) | 4 domaines, 17 sous-domaines, 93 groupes [V] | tous les types en principe ; portée par le RNCP et Onisep [V] | Licence Ouverte 2.0 sur une copie data.gouv dont le producteur n'est pas l'INSEE [V] ; texte INSEE [NV] | découpage production/services, pas orientation : l'informatique est sous « Communication et information » (32), CIEL sous les transformations industrielles (201) ; aucune table officielle mention de licence -> NSF dans nos sources |
| **Onisep** | 20 domaines, 132 sous-domaines [V] | tous types | **ODbL**, partage à l'identique pour une base dérivée publiée [V] ; portée exacte pour nous [NV, avis juridique] | indexation éditoriale, multiple, non réglementaire |
| Domaines de licence (arrêté du 22/01/2014) | 4 domaines [V] | licence, LP, master seulement | texte légal | trop grossier (Informatique, Maths et Santé tous dans « Sciences, technologies, santé ») |

Formacode (thésaurus de la formation continue) est écarté comme ancrage.

### 1.3 Recommandation

Aucune nomenclature ne couvre seule tous nos types. **Ancrage : SISE pour les diplômes universitaires, NSF pour le
reste**, chacune lue dans la source qui la porte, sans conversion de l'une dans l'autre :
- SISE est la nomenclature de nos FAITS : InserSup et MonMaster sont classés en SISE, et `compatibilite_domaine` (axe
  domaine du contrat) est déjà indexée sur les secteurs InserSup. Ancrer les formations ailleurs obligerait à convertir
  à chaque comparaison avec un fait.
- NSF couvre BTS, paramédical et titres pro, que SISE ignore.
- Onisep n'est pas retenu comme ancrage (ODbL, indexation multiple non réglementaire). La recherche recommandait la NSF
  seule ; je m'en écarte pour la raison ci-dessus (nos faits sont en SISE), c'est à trancher.

## 2. Modèle

### 2.1 Noeuds

- `type_noeud = 'domaine'` (nouveau type, liste fermée du contrat, section 2.3 : amendement nécessaire, voir 3).
- Nomenclatures officielles, chargées **en entier** depuis leur source (pas seulement les postes utilisés) : un
  élargissement du périmètre n'ajoutera que des liens, jamais de noeuds. Identifiants : `dom:sise:dom:<code>`,
  `dom:sise:disc:<code>`, `dom:sise:sect:<code>`, `dom:nsf:dom:<1 chiffre>`, `dom:nsf:sous:<2>`, `dom:nsf:grp:<3>`.
  Attributs : nomenclature, niveau, code, libellé officiel, source.
- Couche d'affichage (P12) : `dom:aff:<cle>`, un libellé en langage d'élève, relu par Matteo. C'est la seule couche
  inventée par nous, et elle est marquée comme telle.

### 2.2 Liens

| Nature | De -> vers | Rôle |
|---|---|---|
| `sous_domaine_de` | poste officiel -> poste parent de la même nomenclature | hiérarchie officielle, sans exception |
| `affiche_comme` | poste officiel (secteur SISE, groupe NSF) -> `dom:aff:*` | table relue par Matteo (P12) ; plusieurs postes vers un même libellé |
| `rangee_dans` | formation -> poste officiel le plus fin connu | colonnes `role` (`principal` / `secondaire`) et `ordre` (rang) ; `regle_id`, `statut`, `relu_par` comme les liens existants |

- **Principal** : la mention, la spécialité ou le diplôme. Une seule par formation, sauf double licence.
- **Double licence** : deux liens `principal`, tous deux d'`ordre` 1, et la marque `double_diplome` sur la formation.
  Une « licence + DU » ou « licence + diplôme d'école » n'est PAS une double licence : un principal (la mention), et
  l'autre diplôme en secondaire.
- **Secondaire** : parcours, option, mineure, majeure de LAS. Il n'est jamais seul : une formation sans principal fait
  échouer la construction.
- **Raison d'inclusion** : reste `formation.domaine` et `domaine_regle`, sans changement. C'est elle qui définit le
  périmètre (3 945 fiches), elle n'est plus lue pour afficher.

### 2.3 D'où vient chaque lien, par type (mesuré sur nos 3 945 fiches)

| Type (fiches) | Principal | Statut |
|---|---|---|
| licence (284) | secteur SISE de la mention, par la table mention -> secteur tirée d'InserSup | `exact_code` ; les 2 libellés voisins (STAPS, info-com) en `valide` après relecture |
| licence, doubles (58 par l'intitulé, dont environ 49 vraies doubles) | les deux mentions : 39 lisibles par script (« Double licence - A / B », deux mentions nationales) ; les autres listés pour relecture | `valide` après relecture |
| master (480) | `secteur_disci` MonMaster, par la fiche | `exact_code` |
| BUT (131) | secteur SISE de la spécialité, depuis InserSup | `exact_code` si présent, sinon relecture |
| BTS (985) | groupe NSF du MEFSTAT11 quand la fiche a un noeud InserJeunes ; sinon table spécialité -> NSF | `exact_code` / `propose` puis relecture |
| PASS (287), LAS (513), IFSI (344), diplômes d'État (185) | table par type (QUESTION 3) ; LAS : principal Santé, majeure en secondaire (reco confirmée) | `valide` après relecture |
| CPGE (485), CUPGE (14) | table par voie (MPSI, MP2I, BCPST...) | `valide` après relecture |
| écoles d'ingénieurs (40), titres pro (57), autres (140) | ingénieurs : secteur InserSup quand lié ; titres pro : NSF de la fiche RNCP (source à ajouter, licence à vérifier) ; autres : relecture | à mesurer |
| secondaires | règle d'intitulé de la table A appliquée au **parcours** seulement (I08 à I11) | `propose` puis relecture |

### 2.4 Articulation avec l'axe domaine du contrat (P1, P1 bis, A3)

Aujourd'hui, T-DOMAINE compare `formation.domaine` (raison d'inclusion, 5 valeurs) à la discipline de la source, via
`compatibilite_domaine`. Avec le modèle :
- M1 ne change rien : rien ne lit les nouveaux liens.
- **Proposition d'amendement**, non décidée, à faire valider avant M3 : l'étage large de l'axe domaine lit les liens
  `principal`. Un fait de secteur SISE S concorde avec une fiche si S est son secteur principal ou un ancêtre de
  celui-ci. Un secondaire ne suffit jamais. C'est A3 dit en données : « les stats de la licence en général », c'est la
  mention, donc le principal. Comme fait et fiche sont dans la même nomenclature, le test devient une égalité ou une
  inclusion dans la hiérarchie, au lieu d'une table de compatibilité écrite à la main.
- Doubles licences : un fait ne les atteint que s'il porte sur la double licence elle-même. Les 15 doubles diplômes
  rejetés à l'étape 3 restent rejetés.

## 3. Marche M1 : AJOUT (rien ne lit)

**Contenu**
- Amendement du contrat v1.3, validé avant le code : `type_noeud = domaine` et les natures `sous_domaine_de`,
  `affiche_comme`, `rangee_dans` (avec `role` et `ordre`).
- Références : `data/reference/domaines/` (nomenclatures extraites par script de leur source, table mention ->
  secteur générée depuis InserSup, tables par type relues, couche d'affichage relue).
- Construction : noeuds et liens dans la base C, colonne `role` ajoutée à `lien`.

**Contrôles de construction**, chacun avec son témoin rouge :
- T-PRINCIPAL : toute fiche a au moins un principal ; `double_diplome` si et seulement si 2 principaux.
- T-HIERARCHIE : tout poste officiel remonte jusqu'à sa racine ; aucun cycle.
- T-AFFICHAGE : tout poste qui porte un principal a un libellé `dom:aff`.
- T-SECONDAIRE : aucun secondaire égal à un principal de la même fiche.
- Une mention, une spécialité ou un code sans ligne fait échouer la construction, jamais de repli silencieux. Le témoin
  existe déjà dans `liste_par_mention.py`.

**Preuve, méthode de l'étape 3**
- Ancien et nouveau code sur les 27 711 sorties des outils : identiques à l'octet, attendu 0 écart.
- 3 945 fiches des deux côtés.
- Empreinte canonique : nouvelle, mais un diff par `CLES` ne montre que les tables et lignes ajoutées.
- T-REJEU depuis une copie jetable ; image construite (Dockerfile) ; témoin d'instrument.

**Prod** : base neuve sur le volume, variable, merge, témoins. C'est la séquence de l'étape 3, parce que l'épingle
`base_sha256` change même si aucune sortie ne change. Retour arrière : la variable remise, puis revert.

## 4. M2 et M3 (estimés, non codés)

**M2 AFFICHAGE** (cerveau inchangé, `src_v2_sha` identique)
- Back : `src/api/fiches.py` et `src/api/forme.py` (trame v1.3 : `domaines` = principaux et secondaires avec
  libellés, `double_diplome` ; le champ `domaine` est gardé pour les messages déjà stockés), `src/base_c/outils.py`
  (lecture).
- Front : `src/lib/panneau/domaines.ts` (les domaines viennent de l'API, plus d'union figée), `frise.ts`,
  `MesPossibilites.tsx`, `FriseOrdi.tsx`, `FriseTelephone.tsx`, `PanneauFiche.tsx` (badges principal et secondaire).
  Teintes par domaine affiché.
- Contrat du panneau amendé (trame v1.3).
- Mise en prod : front d'abord ; /verify-web complet ; captures avant/après soumises à Matteo.
- Estimation : environ 1 jour back, 1,5 jour front [estimation].

**M3 RECHERCHE**
- `src/base_c/outils.py` : `chercher_formations` reçoit un filtre `domaines`, avec un tri principal avant secondaire ;
  `lister_valeurs` reçoit un champ `domaine`.
- `src/v2/outils.py` : le schéma de `ChercherFormations` est lu par le modèle. Il change `src_v2_sha`, donc un re-banc
  est obligatoire, sur budget à demander à Matteo.
- Jeu de questions ciblées : licence de maths, licence d'info, maths et info, droit et info, double licence, LAS droit,
  BTS informatique.
- Prod seulement si au moins aussi bon.
- Avant de coder M3, une mesure préalable : comment « licence d'info » est servie aujourd'hui (filtre `filieres` ou
  `intitule_contient`). Je ne l'ai pas encore mesurée.

## 5. Questions pour Matteo (avec reco)

1. **Ancrage** : SISE pour les diplômes universitaires et NSF pour le reste (reco), ou NSF seule (reco de la
   recherche) ?
2. **Niveau affiché dans la frise et les filtres** : les 4 grands domaines SISE sont trop grossiers. Reco : une couche
   d'affichage d'une douzaine de libellés, posée sur les secteurs et les groupes, et relue par lui. Par exemple :
   Informatique ; Maths ; Physique-chimie ; Sciences de l'ingénieur ; Sciences de la vie ; Santé ; Sport ; Économie et
   gestion ; Droit ; Lettres, langues et communication ; Sciences humaines.
3. **Santé hors SISE** (IFSI, diplômes d'État paramédicaux) : reco, le groupe NSF 331 « Santé », par la table de type.
   PASS : discipline SISE Médecine, ou NSF 331 (à trancher).
4. **LAS** : principal Santé (accès santé), majeure en secondaire. C'est la reco ; confirmer qu'une LAS Droit doit
   remonter APRÈS les licences de droit pour « licence de droit ».
5. **Doubles licences dans la frise** : reco, la formation dans chacun de ses deux couloirs avec la mention « double
   licence », comptée une seule fois dans les totaux.
6. **Licence + autre diplôme** (environ 9 fiches, ex. psup:35875 « Licence Mathématiques - DU Parcours Spéciaux ») :
   ce n'est pas une double licence. Principal = la mention, l'autre diplôme en secondaire. À confirmer.
7. **Libellés d'élève** de la couche d'affichage (P12) : liste complète soumise avant M2.
8. **Onisep ODbL** : un brut Onisep est déjà dans le dépôt (`ideo_actions_es.csv`). Il est hors du présent ancrage ;
   à garder ou non, sous réserve d'un avis juridique si la base est un jour publiée.
