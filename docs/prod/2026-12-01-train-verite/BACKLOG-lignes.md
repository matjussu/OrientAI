# Train « vérité » : lignes de backlog (ordre 2026-11-30-2035)

Pour BACKLOG.md (tenu par Claudette 2, PR #366). Familles : F1 vérité, F2 donnée manquante, F3 confort, F4 interne.
Les numéros des lignes neuves sont à poser par Claudette 2 (« B? » ici).

## Items du train (statut à reporter)

| # | Famille | Statut | Ligne |
|---|---|---|---|
| B765 | F1 | CORRIGÉ dans le train (2c3d4701) | Une ligne du document sur deux pages est dite une fois. 1 fiche sur 346 (univ:ef185526a77). |
| B711 | F1 | CORRIGÉ dans le train (e4041743) | En-tête sans statut du lieu quand une autre école délivre. 8 fiches (2 « Public », 6 « Privé »). |
| B490, B577 | F1 | CORRIGÉ dans le train (f60a6865) | « Ces parts portent sur N admis en 2025… » en tête des parts. 1 501 fiches. |
| B496, B543 | F1 | CORRIGÉ dans le train (b1417b1d), cause non établie | Les deux lignes InserJeunes de même libellé sont dites. 66 fiches, 68 groupes. Ce qui distingue les deux codes reste à lire dans la nomenclature MEFSTAT (vrai correctif, base). |
| B484 (définition) | F1 | CORRIGÉ dans le train (0b79d2c0), phrase master À VALIDER par Matteo | Taux d'accès expliqué par la phrase de Matteo (16149) ; une définition par espace. La consigne v11, ligne 24, reste chez Claudette 2. |
| B510 | F1 | CORRIGÉ dans le train (64a2a70b), base neuve 06178b961537 | « Par an » limité à des années nommées non lu comme coût annuel. 88 textes Onisep sur 4 667 ; 8 fiches de la base (SKEMA x3, ESIEA, psup:29429, 31886, 31891, 47995). |
| B647 | F2 | CORRIGÉ dans le train (38b8f4fd), base neuve 06178b961537 | Devenir unique des sœurs du même RNCP. 5 fiches sur les 9 relevées, mesurées dans la base ; 4 écartées, lignes ci-dessous. |

## Lignes neuves

| # | Famille | Ligne |
|---|---|---|
| B? | F2 | ESRA Rennes (psup:44606) sans devenir : ses deux sœurs du même RNCP (ESRA Paris 39,3 %, ESRA Nice 20,6 %) portent deux lignes InserSup différentes ; en choisir une serait inventer. À rouvrir si InserSup publie le diplôme à Rennes, ou une ligne de l'école tous campus. |
| B? | décision tenue | UTC psup:43298 (diplôme EDHEC) et Sports Management School univ:eb64b8ab2bc (diplôme EDC) restent sans devenir : D6, jamais le devenir de l'école délivrante sur un lieu partenaire (contrôle t_emploi). Pas un défaut. |
| B? | décision tenue | BSB Lyon univ:e1acb0f8fb1 reste sans devenir : sa propre ligne InserSup est relue et non publiée (« effectif sous 20, même cumulé ») ; on ne la remplace pas par celle de Dijon. Pas un défaut. |
| B? | F1 | Parts de 2023 et 2024 sur un petit effectif, sans effectif dit : la ligne de B490 ne parle que de 2025 (admis_bilan_final 2025). 82 fiches à 0 admis en 2025 n'ont que des parts de 2023 ou 2024, sans ligne ; et toute fiche garde ses parts de 2023 et 2024 sans leur effectif. Il faudrait le nombre d'admis de ces sessions. |
| B? | F3 | `rang_dernier_appele` des masters (8 167 valeurs, montré au modèle) : libellé technique « Rang du dernier appelé lors de la campagne précédente ». Pas changé (décision de Jarvis du 30/11). |
| B? | F3 | B510 : 3 textes où le « par an » couvre en fait tout le cursus (« en 1re, 2e et 3e années du cycle ingénieur » x2, « de la 1re à la 3e année ») perdent le champ structuré ; aucun texte faux, le texte de la source reste. |
| B? | F2 | Site : textes propres du taux d'accès, hors moteur (`Fiche.tsx:227` aria-label et `:232`, `cartes.ts:19`, `possibilites.ts:80`, « ont reçu une proposition »). Petit lot site, sur décision de Matteo. |
| B? | F4 | `tests/api/test_image_outils_servis.py` rougit quand la base est liée sous la racine du dépôt (`data/processed/`) : la sonde compte la base et son manifeste comme « lus hors image ». Vert avec `ORIENTIA_BASE_C_PATH` hors du dépôt (relevé du 30/11). L'instrument dépend du montage local. |
| B? | F4 | Le corpus d'entrée de la base servie 9956b97769a3 (b2.json, 4c4e1dd5) a vécu dans un brouillon de session et n'existe plus : toute reconstruction doit refaire la chaîne A, B, B2 et la prouver contre le manifeste. Garder le corpus d'une base servie dans `ref/`. |
| B? | F4 | `docs/v2/mesures/diff_bases.py` charge les tables entières en mémoire (1,19 million de lignes de `valeur` par base) : trop pour la machine quand un autre agent tourne. Remplacé pour ce train par `docs/prod/2026-12-01-train-verite/ecarts_base.py` (SQL). |
| B? | F4 | Les 7 bruts de la base qui manquent dans `moteur/data/raw` (InserJeunes CFA, SISE, InserSup 2022, Onisep fiches, trois zips métiers) ne vivent que dans `ref/v3b-construction-2026-11-19/code/data/raw` et des worktrees : la règle « moteur = prod » ne couvre pas les bruts. |
