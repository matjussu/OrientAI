# Train « vérité » : rapport (ordre 2026-11-30-2035, nuit du 30/11 au 01/12)

Claudette 1. Branche `train/verite-2026-12-01` partie de `main` 71c8bdff (code servi depuis le 30/11 à 19h24), un commit
par item, poussée. Cadrage : `clairiere/ref/passe-verite-2026-11-30/PASSE-VERITE.md` et `LOT-VERITE-1.md` (Claudette 2).
Toutes les mesures portent sur la base servie 9956b97769a3 et sont rejouées hors réseau (`unshare -rn`), avec les
outils de la version servie, sur le code de la prod (export `git archive` de 71c8bdff) puis sur le code du train.
Traces : `clairiere/ref/train-verite-2026-12-01/bruts/`. Aucun appel payant, aucun geste de prod.

## 0. État

| Item | Commit | Statut |
|---|---|---|
| B765 | 2c3d4701 | fait, mesuré |
| B711 | e4041743 | fait, mesuré |
| B490, B577 | f60a6865 | fait, mesuré |
| B496, B543 | b1417b1d | fait, mesuré (texte retenu par Jarvis) |
| Taux d'accès | 0b79d2c0 | fait, mesuré ; **phrase master à valider par Matteo** |
| B510 | 64a2a70b | fait, mesuré sur la base neuve (8 fiches) |
| B647 | 38b8f4fd | fait, mesuré sur la base neuve (5 fiches) |
| Base neuve | lanceur b3d9b3e3, 5df9cac3 | construite le 30/11 à 21h17 : 06178b961537 / ca11f5e2d50d (section 9) |
| C6 | 8b16ec43 | fait |
| Rendu vérité 2 (Claudette 2) | fusion b0cec8dc | B771, B38, B772, B780 ; **B780 à valider par Matteo** (section 11) |
| Consigne v12 et B418 (Claudette 2) | fusion 8cc336a3 ; texte validé reporté de 25aa692c (b45fc3e7) | **VALIDÉE par Matteo le 01/12** (4e8134864012 ; la proposition était b426e2d6aa04) ; version v2x (sections 11 et 13) |
| Suite complète | | **verte** sur la tête assemblée 2acd03af : 352 unités, 6 968 tests verts, 89 sautés, 0 échec (section 11) |
| Variante b (ordre 2026-12-01-0110) | branche `train/verite-2026-12-01-b`, fusion 4debd465, C6 e6b2ed9a | le train plus B794 et B795 (Claudette 2) ; **suite complète verte** : 353 unités, 6 972 verts, 89 sautés, 0 échec ; `src_v2_sha` 065efc7eb2ae (section 12) |

`src_v2_sha` de la tête assemblée 8cc336a3 : a1db3e94d7d1 (`git archive`, calcul de `src/api/v2.py:sha_src_v2` ; le
même calcul redonne cc1b698171e1 sur 71c8bdff, la prod ; fdb1268abb43 sur le train seul, b3d9b3e3). Prompt v12
b426e2d6aa04, corpus inchangé, base 06178b961537.

## 1. B765 : une ligne du document sur deux pages, dite deux fois

**Cause** (`src/v2/rendu_v3b.py`, `ligne_places`) : les lignes du document se comptaient par (page, n) puis se filtraient
par n. La ligne 7 de Clermont School of Business court sur les pages 3 et 4 : « 2 lignes », chacune avec toutes les places.
**Correctif** : une ligne du document est un n ; une ligne sur plusieurs pages se dit « Ligne des pages 3 et 4 » quand le
programme a d'autres lignes. Levier `ligne_par_page`.
**Ampleur** : 1 fiche sur les 346 qui ont des places 2026 (univ:ef185526a77) a un n sur deux pages. Rendu des 346
avant/après : seule celle-là change.

Avant :
> Places offertes en 2026 (ministère), le document donnant ce programme sur 2 lignes sans dire en quoi elles diffèrent :
> Ligne de la page 3 : après une prépa, BCE (campus Clermont) : 40 places ; […] Admissions internationales : 190 places […].
> Ligne de la page 4 : après une prépa, BCE (campus Clermont) : 40 places ; […] (les mêmes)

Après :
> Places offertes en 2026 (ministère) : après une prépa, BCE (campus Clermont) : 40 places ; admission sur titres :
> Concours propre AST 1 : 40 places en 1re année du programme (entrée après un bac+2) ; Admissions internationales :
> 10 places en 1re année du programme (entrée après un bac+2) ; Concours propre AST 2 : 400 places en 2e année du
> programme (entrée après un bac+3) ; Admissions internationales : 190 places en 2e année du programme (entrée après un
> bac+3). Claire ne connaît ni les épreuves ni les dates (voir l'école ou le concours commun BCE).

Les places de Marrakech ne sont pas dans la base pour cette fiche (relu : les 5 entrées de la valeur sont toutes de
Clermont).

## 2. B711 : « Public » en tête d'un programme délivré par une autre école

**Correctif** : quand `ecole_delivre_par` est rempli, l'en-tête de `lire_fiche` tait le statut, qui est celui de
l'établissement du LIEU. On ne dit pas « privé » à la place : le statut du délivreur n'est pas en base (B697). La ligne
« Diplôme délivré par … » suit déjà. Levier `statut_du_lieu_garde`.
**Ampleur** : 8 fiches (2 « Public », 6 « Privé », dont HEC pour un diplôme de l'École polytechnique). Seule la ligne
d'en-tête change, en vue courte et détaillée.

| Fiche | Avant (fin de l'en-tête) | Après |
|---|---|---|
| psup:43298 UTC, diplôme EDHEC | … Compiègne (Oise) \| Public \| formation sélective | … Compiègne (Oise) \| formation sélective |
| univ:e14290640b8 EFREI Villejuif, diplôme ISIT | … Villejuif (Val-de-Marne) \| Privé | … Villejuif (Val-de-Marne) |
| univ:e3844ceff85 CentraleSupélec, diplôme ESCP | … Gif-sur-Yvette (Essonne) \| Public | … Gif-sur-Yvette (Essonne) |
| univ:e3bd9db5c24 Besign, diplôme École de design Nantes Atlantique | … Cagnes-sur-Mer (Alpes-Maritimes) \| Privé | … Cagnes-sur-Mer (Alpes-Maritimes) |
| univ:eb64b8ab2bc Sports Management School, diplôme EDC | … Paris (Paris) \| Privé | … Paris (Paris) |
| univ:ebb1200083c HEC, diplôme École polytechnique | … Jouy-en-Josas (Yvelines) \| Privé | … Jouy-en-Josas (Yvelines) |
| univ:ed5eaf24a90 Notre-Dame des Minimes, diplôme GEM | … Lyon (Rhône) \| Privé | … Lyon (Rhône) |
| univ:edf61619255 Sports Management School, diplôme EDC | … Paris (Paris) \| Privé | … Paris (Paris) |

## 3. B490, B577 : parts d'une formation à moins de 10 admis

**Correctif** : en vue détaillée, une ligne précède la première part « parmi les admis » (les 10 parts de la mesure M8),
texte de Matteo (16137) au mot près, N = `admis_bilan_final` de 2025, seuil strictement moins de 10 :
> Ces parts portent sur 3 admis en 2025 : sur un si petit nombre, une part ne décrit pas la formation.

Levier `parts_sans_effectif`.
**Ampleur** : 1 501 fiches reçoivent la ligne = le compte M8 (Parcoursup, 1 à 9 admis, au moins une part 2025).
**Écarté en route** : 82 fiches à 0 admis en 2025 n'ont que des parts de 2023 ou 2024 ; ma première version leur donnait
« Ces parts portent sur 0 admis en 2025 » au-dessus de parts d'autres années, ce qui était faux. Sans part 2025, pas de
ligne (test dédié). Reste ouvert : les parts de 2023 et 2024 n'ont pas leur effectif (ligne de backlog, F1).

## 4. B496, B543 : deux lignes InserJeunes de même libellé

**Correctif** : une ligne suit les deux, texte retenu par Jarvis le 30/11 (sans « Claire » à la troisième personne) :
> La source (InserJeunes) publie deux lignes pour ce BTS en voie scolaire dans cet établissement, sous deux codes de
> formation qu'elle ne nomme pas, avec des chiffres différents (les deux lignes ci-dessus) : rien ne dit ce qui les
> distingue.

Elle ne sort que sous la forme mesurée (InserJeunes, BTS, exactement deux lignes de même libellé l'une sous l'autre, deux
codes différents, chiffres différents). Levier `insertion_deux_lignes_muette`.
**Ampleur** : 66 fiches, 68 groupes (34 en voie scolaire sous deux MEFSTAT11, 34 en apprentissage sous deux codes
apprentissage ; 2 fiches ont les deux régimes). `lire_fiche` sur les 13 668 fiches à insertion : 66 fiches, 68 lignes,
chacune sous ses deux lignes, aucune ailleurs. Ce qui distingue les deux codes n'est toujours pas établi.

## 5. Taux d'accès

**Inventaire** (où l'explication est écrite ou rendue) :
- Base : `data/reference/champs_etape_c.csv:2` (définition du champ `taux_acces`, table `champ`), une seule définition
  pour Parcoursup et master.
- Rendu à Claire : `lire_fiche` seul (`src/v2/outils.py`, via `src/eval/format_d.py:_definition_courte`, texte après
  « En clair : »). La route du panneau `src/api/fiches.py` n'envoie pas la définition.
- Consigne v11, ligne 24 (« la part des candidats qui ont reçu une proposition ») : chez Claudette 2, non touchée.
- Champ distinct `rang_dernier_appele` (masters, libellé « Rang du dernier appelé lors de la campagne précédente ») :
  non touché (décision de Jarvis), ligne F3.
- Hors service : `src/rag/texte_parcoursup.py:29` et `src/eval/donnee/controles.py:48` (corpus v1).
- Site (5e0bf94, lecture seule, textes propres) : `src/components/clairiere/fiche/Fiche.tsx:227` (aria-label « {taux} %
  des candidats ont reçu une proposition ») et `:232` (« des candidats ont reçu une proposition »),
  `src/lib/clairiere/cartes.ts:19` (« ont reçu une proposition »), `src/lib/clairiere/possibilites.ts:80` (« {taux} % ont
  reçu une proposition »). Petit lot site, sur décision de Matteo.

**Correctif** : `lire_fiche` donne la définition de l'espace de la fiche, N remplacé par la valeur de la session la plus
récente qui en a une (arbitrage de Jarvis : jamais « N % » littéral, une définition par espace, rien sans valeur). La
table des champs porte les deux phrases après « En clair : » ; le libellé officiel reste avant (non rendu). Levier
`taux_acces_definition_avant`. Le test M9 (`tests/test_relecture_prod_base.py`), qui figeait l'ancienne explication, est
mis à jour par décision de Matteo.

Parcoursup (Matteo, 16149, au mot près) :
> Sur tous les candidats qui ont postulé à cette formation, 44 % ont reçu une proposition d'admission, ou en auraient
> reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée.

**Master : PROPOSITION de Claudette 1, acceptée comme proposition par Jarvis, À VALIDER PAR MATTEO** (constante
`TAUX_ACCES_MASTER`, `src/v2/outils.py`, et la table des champs, que le test compare). MonMaster calcule le rang du
dernier appelé rapporté aux candidatures, d'où « candidatures » :
> Sur toutes les candidatures reçues par cette formation, 56 % ont reçu une proposition d'admission, ou en auraient reçu
> une si le candidat n'était pas déjà parti ailleurs. Certains l'ont acceptée, d'autres l'ont refusée.

**Ampleur** : `lire_fiche` sur les 22 261 fiches qui portent le champ : 13 197 Parcoursup et 6 877 masters avec la phrase
de leur espace, 0 espace faux, 0 « dernier appelé », 0 « N % » ; 897 + 1 290 fiches sans aucune valeur, sans phrase.
Les 27 fiches dont la session 2025 manque reçoivent la valeur de 2024 (rejouées une à une, 27 sur 27 justes ; mon
premier comparateur prenait la première valeur écrite, « non disponible », et les signalait à tort).

## 6. B510 : « par an » limité à des années nommées

**Correctif** (`src/collect/couts.py`, étape B du corpus) : quand la proposition qui suit le premier « par an » le limite à
des années nommées (« en 1re et 2e années », « les 3 premières années », « de la 1re à la 3e », « en 4e et 5e année »),
`scolarite_annuel_eur` reste vide ; total et texte de la source restent. Levier
`ORIENTIA_SABOTAGE_COUTS=par_an_restreint_garde`.
**Mesure sur la source** (sha 8be533eb71b0) : 4 667 textes, 2 103 avec un « par an » lu, 88 ne le sont plus, relus un par
un (`bruts/b510_textes.out`). Trois faux positifs d'une première version (un second « par an » restreint plus loin)
corrigés et gardés en contre-exemples. Trois textes où le « par an » couvre en fait tout le cursus perdent le champ
structuré sans rien dire de faux (ligne F3).
**Base neuve** : 8 fiches perdent `cout.scolarite_annuel_eur` (et leur compte de détails du coût baisse de 1) :
SKEMA psup:31191, 31192, 31193, ESIEA psup:30818, et psup:29429, 31886, 31891, 47995 ; corpus du train : ces 8 fiches
sur 64 767 changent, sur ce champ seul. Après, `lire_fiche psup:31191 detail` :
> - Frais de scolarité selon l'Onisep, période non précisée par ce chiffre : 37000 euros (2026, S4). […]
> - Texte publié par la source : 37000 euros en 2026 (11000 euros par an en 1re année et en 2e années, 15000 euros en
>   3e année) (2026, S4). […]

Avant : « Frais de scolarité par an : 11000 euros (2026, S4) ». Plus aucun « par an » seul.

## 7. B647 : devenir pris aux sœurs du même RNCP

Sur les 9 fiches relevées, la phrase de LOT-VERITE (« diplôme RNCP42260, toutes écoles qui le délivrent ») aurait été
fausse : InserSup publie par établissement (UAI + code diplôme), pas par RNCP.
**Correctif** (`src/collect/ecoles_v3b.py`, `controles_v3b.py`) : une fiche d'école SANS ligne InserSup relue reçoit
celle de ses sœurs du même RNCP si elles en portent une seule, publiée, et qu'aucune n'est délivrée par une autre école
(D6). La règle B523 déjà validée s'applique (« chiffres de l'école, tous campus confondus » si l'UAI diffère). Rien de
neuf à l'écran (arbitrage de Jarvis). Provenance en base, contrôlée par `t_emploi` (rouge si fausse ou absente). Levier
`ORIENTIA_SABOTAGE_C=devenir_soeur_ignore`.

| Fiche | Sort |
|---|---|
| EM Normandie Caen psup:26107, Clichy psup:26109 | reçoivent 0760168V (51,8 % en emploi salarié), mention tous campus |
| EMLV psup:26110, psup:35224 | reçoivent 0922369A, leur propre UAI : sans mention |
| NEOMA Reims psup:26128 | reçoit 0760167U (59,6 %), mention tous campus |
| ESRA Rennes psup:44606 | écartée : deux sœurs, deux lignes différentes (Paris 39,3 %, Nice 20,6 %) |
| UTC psup:43298, Sports Management School univ:eb64b8ab2bc | écartées : D6 (diplômes EDHEC et EDC) |
| BSB Lyon univ:e1acb0f8fb1 | écartée : SA ligne est relue et InserSup ne la publie pas (effectif sous 20, même cumulé) |

5 fiches, et non 6 comme annoncé à Jarvis avant d'avoir vu BSB Lyon. **Base neuve** : exactement ces 5 fiches gagnent
`ecole_devenir_12m`, rien d'autre. Après, `lire_fiche psup:26128` (NEOMA Reims), au lieu de « Insertion
professionnelle : non disponible (aucune statistique d'insertion publiée n'est rattachée à cette formation) » :
> - Que deviennent les 57 diplômés suivis (InserSup, promotion 2024 ; chiffres de l'école, tous campus confondus), 12
>   mois après : 60 % ont un emploi salarié en France ; 10 % continuent leurs études en France ; 30 % sont dans une autre
>   situation que la source ne détaille pas. Salaire net mensuel médian des salariés en France : 2 640 euros (promotion
>   2022, la plus récente publiée).

EMLV psup:26110 : la même phrase, 848 diplômés, sans mention (même UAI que le lieu).

## 8. Ce que Claire affiche après, par type de fiche

Sur la base servie (les items de base B510 et B647 attendent la base neuve). Lignes qui changent, recopiées de
`bruts/relecture_apres.out` ; tout le reste des sorties est identique à l'octet (diff contre `relecture_avant.out`).

**Petit effectif, psup:30821** (ISEN Méditerranée, bachelor, 3 admis en 2025), vue détaillée :
> - Ces parts portent sur 3 admis en 2025 : sur un si petit nombre, une part ne décrit pas la formation.
> - Part des admis dès l'ouverture de la phase principale : 100 % (session 2025, S2). […]
> - Taux d'accès : 81 % (session 2025, S2) ; 91 % (session 2024, S6) ; 78 % (session 2023, S7). Définition : Sur tous
>   les candidats qui ont postulé à cette formation, 81 % ont reçu une proposition d'admission, ou en auraient reçu une
>   s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. Ne dit pas : La chance
>   d'un candidat en particulier, ni les places divisées par les vœux

**Licence, psup:10224** :
> - Taux d'accès : 90 % (session 2025, S1) ; 99 % (session 2024, S3) ; 100 % (session 2023, S4). Définition : Sur tous
>   les candidats qui ont postulé à cette formation, 90 % ont reçu une proposition d'admission, ou en auraient reçu une
>   s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. […]

**Master, mm:0900816NWNGL** (Physique fondamentale, Université Paris Cité) :
> - Taux d'accès : 56 % (session 2025 ; données ouvertes 2025 (campagne 2025 de MonMaster), calculées avec la règle de la
>   page, S2). Définition : Sur toutes les candidatures reçues par cette formation, 56 % ont reçu une proposition
>   d'admission, ou en auraient reçu une si le candidat n'était pas déjà parti ailleurs. Certains l'ont acceptée,
>   d'autres l'ont refusée. […]

**École, univ:ef185526a77** (Clermont School of Business) : la ligne des places de la section 1. **École délivrée par
une autre, psup:43298** (UTC, diplôme EDHEC) : en-tête sans « Public » (section 2), et la phrase du taux (29 %).

**BTS, psup:10270** (BTS opticien lunetier, Lycée Anne Veaute) :
> - Insertion (InserJeunes, promotion cumul 2023-2024, BTS opticien lunetier, Lycée professionnel Anne Veaute […], S5) :
>   poursuite d'études 84 %
> - Insertion (InserJeunes, promotion cumul 2023-2024, BTS opticien lunetier, Lycée professionnel Anne Veaute […], S5) :
>   taux d'emploi à 6 mois 82 % ; taux d'emploi à 12 mois 94 % ; poursuite d'études 69 %
> - La source (InserJeunes) publie deux lignes pour ce BTS en voie scolaire dans cet établissement, sous deux codes de
>   formation qu'elle ne nomme pas, avec des chiffres différents (les deux lignes ci-dessus) : rien ne dit ce qui les
>   distingue.
> - Taux d'accès : 33 % (session 2025, S4) ; […] Définition : Sur tous les candidats qui ont postulé à cette formation,
>   33 % ont reçu une proposition d'admission, ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. […]

## 9. Base neuve

Le corpus d'entrée de 9956b97769a3 (b2.json, 4c4e1dd5) n'existait plus (brouillon de session supprimé) : chaîne entière,
A, B, B2, C, par `construire.sh`, sous le verrou et la garde de la construction V3b, après le ménage du disque fait par
Jarvis sur l'accord de Matteo (16159). Bruts : `ref/v3b-construction-2026-11-19/code/data/raw`, conformes au verrou ET au
manifeste de 9956b97769a3 (vérifié fichier par fichier). Comparateurs vérifiés sur données jetables avant usage.

| Étape | Résultat |
|---|---|
| Témoin (code 71c8bdff) | catalogue d1d1264f et corpus b2 4c4e1dd5 redonnés à l'octet (a.json f799e727, comme le 29/11) : l'instrument tient |
| Corpus du train | 64 767 fiches de chaque côté, mêmes noms aux mêmes positions ; 8 différentes, `scolarite_annuel_eur` seul (B510) |
| Étape C | 417 s, pic 3,0 Go ; mémoire jamais sous 531 Mo, C: jamais sous 18 077 Mo |
| Contrôles | verts ; base promue en lecture seule : fichier 06178b961537, empreinte canonique ca11f5e2d50d |
| Écarts avec 9956b97769a3 | `champ` 1 ligne (définition du taux d'accès) ; `valeur` 16 avant, 13 après (B510 : 8 × `cout.scolarite_annuel_eur` retiré et 8 × compte du coût baissé de 1 ; B647 : 5 × `ecole_devenir_12m`) ; `meta` 2 lignes (empreintes d'entrée : corpus, table des champs, chemins de travail ; compte des valeurs d'école 3 656 → 3 661) ; 15 tables identiques |

Traces : `clairiere/ref/train-verite-2026-12-01/base/` (base, manifeste, `base_sha.txt`, journaux, `ecarts_*.txt`).
Défaut de mon lanceur, vu après coup : la copie des journaux du témoin écrasait le `sha.txt` de la base ; corrigé
(préfixe `prod_`), et le fichier mal nommé renommé `corpus_prod_sha.txt`, l'empreinte de la base recalculée sur le
fichier.

## 10. Tests

Ciblés, verts sur la tête (fichier par fichier, réseau coupé) : `test_train_verite.py` (32, les témoins sur la base
servie et les tests de construction), `test_fiches_justes.py`, `test_rendu_v3b.py`, `test_relecture_prod_base.py`,
`test_controles_v3b.py`, `test_ecoles_v3b.py`, `test_etape_b1.py`, `test_format_d.py`, `test_relecture_v3b.py`,
`test_b733_noms_parcoursup.py`, `test_ecoles_moteur.py`, `test_relecture_prod_moteur.py`. Pourquoi eux : lecteurs de
`ligne_places`, de l'en-tête, des parts, de l'insertion, de la définition du champ, de `couts.py` et du devenir d'école.
Chaque test de correctif a été joué rouge sur la version fautive avant le correctif.

`tests/api/test_image_outils_servis.py` : vert avec la base hors du dépôt (`ORIENTIA_BASE_C_PATH` sur `ref/`). Rouge
quand la base est liée dans `data/processed/` du worktree : la sonde compte alors la base et son manifeste comme lus hors
de l'image ; ce sont les seuls fichiers signalés, et toute version du service les ouvre. Montage, pas code (ligne F4).

Après le C6, sur la base neuve (réseau coupé) : les tests d'empreintes, du canary et de l'image
(`test_v2_route.py`, `test_mode_verificateur.py`, `test_v2g_instance.py`, `test_fiches_c5_base.py`, `test_limite_tour.py`,
`test_comptes_l1.py`, `test_image_outils_servis.py`, `relecture/test_empreintes_relecture.py`, `test_classement.py`,
`test_jouer_v05.py`, `test_ab_appels_v05.py`, `test_relecture_prod_base.py`) : 300 réussis, 6 sautés ; `test_metiers.py`,
`test_train_verite.py`, `api/test_fiche_ecole_b.py` : 157 réussis. Deux préalables d'environnement pour `test_metiers.py`,
le même échec qu'on aurait sur main : les bruts métiers et la cartographie Parcoursup liés en lecture dans `data/raw` du
worktree depuis `ref/`. Deux fichiers épinglés à l'ancienne base régénérés par leur script (`fiche_ecole_ref.json`,
`vecteurs.json`) : seule l'empreinte de la base change dans chacun.

Pas encore jouée : la suite complète (une seule, sous le verrou, sur la tête finale) : Jarvis dit si la consigne v12
rejoint le train ; dans ce cas, elle se joue après, sur le train avec la consigne.

## 11. Assemblage du train (décision de Jarvis du 30/11 au soir)

Pour que Matteo juge demain un train complet, testé et essayé, deux branches de Claudette 2 entrent dans le train comme
PROPOSITIONS (fusions, pas de rebase) :

1. `feat/rendu-verite-2` (81299a5d), fusion b0cec8dc, sans conflit : B771 (une ligne d'école à plusieurs lignes dit
   qu'elle n'est pas le total), B38 (libellé de 2e année avec la condition des art. 4 et 18), B772 (réserve sur un coût non
   disponible), B780 (définition de « formation sélective », phrase de tête en constante, **à valider par Matteo**). Le
   registre des leviers fusionné porte les deux séries (146, aucun en double). Rapport : `results/demo/2026-12-01-rendu-verite-2/`.
   Un témoin cassé par mon B510, pas par ce lot : M7 comparait à SKEMA « 11 000 euros par an » ; remplacé par psup:12503
   (« 4620 euros par an », entier), rejoué vrai sans levier et faux sous `comparer_cout_sans_objet` (e2e347ec).
2. `feat/consigne-v12` (a654649b), fusion 8cc336a3 : consigne v12 b426e2d6aa04 (lignes 7, 24 et 47 ; ligne 24 :
   « Explique-le avec la phrase que sa fiche te donne, telle quelle, avec son chiffre. », qui renvoie à la phrase du taux
   d'accès de ce train), B418 dans la consigne du résumé, version v2x. **PROPOSITION à valider par Matteo.** Deux
   conflits : `src/api/v2.py` (ATTENDU_V2W reste la prod, comme l'exigent les tests de la consigne ; ATTENDU_V2X porte la
   consigne, la base neuve et le `src_v2_sha` de l'arbre final) ; `docs/prod/empreintes_attendues.json` (la note garde les
   deux ajouts ; bloc v2 = v2x et ces empreintes). Aucune empreinte recopiée d'une branche. Le prompt v12 est dans l'image
   (`Dockerfile`, `.dockerignore`).

Passe de contrôle sur l'arbre assemblé, avant la suite complète (base neuve) : tests de la consigne
(`test_consigne_v12.py`, `test_lot3_retrait_v1.py`, `test_v2_route.py`, `test_v2g_instance.py`,
`memoire/test_memoire_m3_court.py`, `test_metiers.py`), de l'image (`test_image_prompts.py`, `test_image_fichiers.py`,
`test_image_outils_servis.py`), des deux rendus, M7, fiche école, vérificateur : 375 réussis.

Si Matteo change un mot de la consigne : constante dans le script de Claudette 2 (`v12_depuis_v11.py`), script relancé,
sha reporté dans `prompt.py`, ATTENDU_V2X et `empreintes_attendues.json`, puis tests de consigne et d'empreinte rejoués.

### Suite complète (30/11, 22h18-23h50)

Par le lanceur du dépôt (`docs/catalogue/v3b/construction/suite_locale.sh` : un fichier par processus, garde 10 240 Mo
et 1 Go, `test_eco_gestion_lot1.py` test par test, `test_v2_lotC.py` en dernier), sous le verrou, base 06178b961537,
catalogue 2026 de la construction. **352 unités sur 352, 6 968 tests verts, 89 sautés, 0 échec au dernier passage de
chaque fichier.** `test_v2_lotC.py` : 22 verts en 26 min 25 ; mémoire jamais sous 3 216 Mo, C: jamais sous 17 706 Mo.
Traces : `clairiere/ref/train-verite-2026-12-01/suite/`.

Trois segments, deux arrêts expliqués :
1. 127 fichiers verts, puis arrêt sur `tests/test_fumee_v2.py` (4 `httpx.ConnectError`) : je jouais la suite dans
   `unshare -rn`, où l'interface locale est éteinte, et ce test parle à un serveur local. Le même fichier : 5 sur 5 hors de
   l'espace coupé, 4 rouges dedans. Montage, pas code ; la suite reprise sans `unshare` (hors ligne par défaut,
   `test_hors_ligne.py` le garde).
2. 165 fichiers verts, puis arrêt sur `tests/api/test_forme_route.py` (6 échecs) : les vecteurs SSE figés
   (`docs/prod/vecteurs_sse_v2.json`) portaient « v2w » ; la consigne sert la v2x. Champ version seul, en texte, comme
   1ba885c6 pour la v2t (75064612) ; ensuite `test_forme_route.py` et `test_v2_route.py` : 55 sur 55.
3. Les 60 unités restantes, sur la tête finale 2acd03af : vertes. Seuls `test_v2_route.py` et `test_forme_route.py` lisent
   les vecteurs changés entre les segments, et ils sont dans ce dernier.

Avant le lanceur, un premier essai en un seul processus avait été coupé par la garde (mémoire 979 Mo à 37 %, le processus
grossit en accumulant outils et bases), avec 8 échecs non nommés (résumé non écrit). Le passage complet par le lanceur,
qui joue chaque fichier, en tient lieu ; leur cause n'est pas établie (hypothèse : le catalogue 2026 non posé).

## 12. Variante b : le train plus le rendu vérité 3 (ordre 2026-12-01-0110, nuit du 01/12)

Seconde option pour Matteo, à côté du train, qui reste l'option sûre et n'est pas modifié (`origin/train/verite-2026-12-01`
toujours 099e6ff8). L'éclaireur du train (Claudette 2, 13 tours) a montré que B771 et B772 ne passent pas devant le
modèle ; elle les a repris sur `feat/rendu-verite-3` (13458d39, partie de 099e6ff8), rapport
`results/demo/2026-12-01-rendu-verite-3/RAPPORT.md` :

- B794 (e03aa446), rendu de `suites` : la voie d'une ligne de SCEI entre dans son nom (« ECOLE POLYTECHNIQUE, voie
  Info. : 89 »), toutes les lignes en « nom : N » ; la marque de B771 est retirée.
- B795 (b6696b6f), rendu de `lire_fiche` : une raison « pas encore repris ici » dit que le chiffre est publié à la source
  (« à lire sur la page officielle de la formation (session N) : le chiffre y est publié, c'est nous qui ne l'avons pas
  encore repris »).

Branche `train/verite-2026-12-01-b` (poussée, sans PR), worktree `clairiere/worktrees/moteur-train-verite-b` (données
copiées du worktree du train, base liée sur `ref/train-verite-2026-12-01/base/`) :

1. Fusion 4debd465 de `origin/feat/rendu-verite-3` dans 099e6ff8, sans conflit. 13458d39 descend de 099e6ff8 : l'arbre de
   la fusion est celui de 13458d39 (`git diff 13458d39 4debd465` vide). Fichiers de code : `src/v2/prepas.py`,
   `src/v2/outils.py`. Tests touchés par la reprise : `test_p5_detail_garde_la_session` de `test_relecture_v3b.py`
   (forme figée de la raison, adaptée) et `test_rendu_verite_2.py`, dont les deux tests de la marque de B771 sont retirés
   et remplacés dans `tests/test_rendu_verite_3.py` (nouveau, 6 tests).
2. C6 (e6b2ed9a) : `src_v2_sha` 065efc7eb2ae, calcul de `sha_src_v2` sur un `git archive` de 4debd465 ; témoin : le même
   calcul sur un `git archive` de 099e6ff8 rend a1db3e94d7d1, l'empreinte du train. Posé dans `ATTENDU_V2X`
   (`src/api/v2.py`) et `docs/prod/empreintes_attendues.json`. Consigne v12 b426e2d6aa04, base 06178b961537 /
   ca11f5e2d50d et corpus 1c66a8112920 inchangés, version v2x inchangée. Contrôle d'image et tests d'empreinte
   (`test_image_*`, `test_garde_version`, `test_v2_route`, `test_v2g_instance`, `test_fiches_c5_base`,
   `test_limite_tour`, `test_mode_verificateur`, `test_rendu_verite_3`) : 10 fichiers, 93 verts. Témoin négatif : sur un
   export de 4debd465 (sans le C6), `test_v2_route.py` rougit sur l'empreinte (2 échecs) ; le contrôle discrimine.

### Suite complète de la variante (01/12, 01h10-02h46)

Même montage que la suite du train (section 11) : `suite_locale.sh`, un fichier par processus, sous le verrou
`/tmp/clairiere-lourd.lock` et la garde, sans `unshare`, base 06178b961537, catalogue 2026 de la construction du 30/11.
Tête e6b2ed9a. **353 unités sur 353, 6 972 tests verts, 89 sautés, 0 échec, d'un seul passage.**
`test_v2_lotC.py` : 22 verts en 27 min 14. Point bas de mémoire disponible : 1 795 Mo (`test_visite_de_la_base.py`,
garde à 1 024 Mo) ; C: jamais sous 13 899 Mo (`test_domaines.py`, garde à 10 240 Mo).
Traces : `clairiere/ref/train-verite-2026-12-01/suite-b/` (journal, liste des unités, comparateur et sa sortie).

Ce qui diffère du train, fichier par fichier (comparateur `comparer_au_train.py`, dernier passage de chaque fichier
dans les trois segments du train ; il s'arrête si l'une des deux lectures rend moins de 300 unités) :

| Fichier | Train | Variante b |
|---|---|---|
| `tests/test_rendu_verite_2.py` | 11 verts | 9 verts (les deux tests de B771 déplacés) |
| `tests/test_rendu_verite_3.py` | absent | 6 verts |

Aucune autre unité ne change de compte ni de code de sortie : +6 - 2 = les 4 tests verts de plus (6 968 contre 6 972),
sautés 89 des deux côtés. Rien dans les résultats ne distingue la variante du train hors des deux reprises.

Reste ouvert : l'effet de B794 et B795 devant le modèle. Claudette 2 rejoue deux tours sur la variante (ordre de
Jarvis) ; la suite ne mesure que le rendu des outils, pas sa lecture par le modèle.

## 13. Assemblage final (ordre 2026-12-01-0832, matin du 01/12)

Branche `train/verite-2026-12-01-final`, partie de la variante b 1ce978da (procédure, section 6).

- 0f883dcc : `DEFINITION_SELECTIVE_TETE_SIMPLE` servie (choix de Matteo) ; le test de B780 fige la tête servie mot pour
  mot. Témoin : le test neuf rougit sur 1ce978da (copie `git archive` hors de l'arbre), vert ici.
- b45fc3e7 : consigne v12 validée, six fichiers repris de 25aa692c (Claudette 2), identiques sur 1ce978da et sur
  25aa692c~1 (diff vide). `v12_depuis_v11.py --verifier-validee` sur la note d'ordre 2026-12-01-0825 : « présente » ;
  ligne 24 trouvée mot pour mot dans la note (`grep -F`) ; lignes changées contre la v11 de 71c8bdff : 7, 24, 47.
- f14ff948 : C6, `src_v2_sha` b9a222bd037c (`git archive` de b45fc3e7 ; témoin : e6b2ed9a rend 065efc7eb2ae),
  `prompt_fichier_sha` 4e8134864012, `ATTENDU_V2X` et `docs/prod/empreintes_attendues.json`. Base, corpus et version
  inchangés ; vecteurs SSE déjà en v2x.
- Depuis e6b2ed9a, en `src` : la valeur par défaut de `definition_selective` et son commentaire, `ATTENDU_V2X` et son
  commentaire, le sha256 de la v12 et la docstring de `src/v2/prompt.py`. Rien d'autre.
