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
| B510 | 64a2a70b | code fait ; **effet en fiches à mesurer sur la base neuve** |
| B647 | 38b8f4fd | code fait ; **effet à mesurer sur la base neuve** |
| Base neuve | lanceur b3d9b3e3 | **NON CONSTRUITE** : disque et mémoire insuffisants (section 9) |
| C6, suite complète | | après la base |

`src_v2_sha` de la tête b3d9b3e3 : fdb1268abb43 (`git archive`, calcul de `src/api/v2.py:sha_src_v2` ; le même calcul
redonne cc1b698171e1 sur 71c8bdff, la prod). Prompt et corpus inchangés.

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
structuré sans rien dire de faux (ligne F3). **Compte en fiches : à la construction.**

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

5 fiches, et non 6 comme annoncé à Jarvis avant d'avoir vu BSB Lyon. **Effet : à mesurer sur la base neuve.**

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

## 9. Base neuve : pourquoi elle n'est pas construite

Le corpus d'entrée de 9956b97769a3 (b2.json, 4c4e1dd5) n'existe plus (brouillon de session supprimé) : il faut la chaîne
entière, A, B, B2, C, avec d'abord un témoin d'instrument (le code de la prod doit redonner ce corpus à l'octet). Lanceur
prêt : `construire.sh` (étapes prep, temoin, corpus, reelle, controles, ecarts), même verrou et même garde que la
construction V3b ; comparateurs `ecarts_corpus.py` et `ecarts_base.py`, vérifiés sur données jetables (un écart vu,
l'identique silencieux, une lecture à zéro fiche arrêtée). Les 7 bruts absents de `moteur/data/raw` sont dans
`ref/v3b-construction-2026-11-19/code/data/raw`, conformes au verrou ET au manifeste de 9956b97769a3 (vérifié fichier
par fichier).

Relevé du 30/11 vers 20h40 : C: 11 223 Mo libres, mémoire disponible 2 153 Mo. La chaîne demande ~1,3 Go de disque au
pic (bruts liés, pas copiés) et ~3 Go de mémoire à l'étape C ; la garde coupe à 10 752 Mo et 300 Mo. Non lancée, Jarvis
prévenu. Le ménage de mes deux worktrees finis (2,7 Go) a été refusé par le classifieur de mon harnais ; non contourné.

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

Pas encore joués : la suite complète (sous le verrou, sur la tête finale, après la base et le C6 ; message à Jarvis avant).
`test_v2_route.py` (empreintes) rougira tant que le C6 n'est pas fait : `ATTENDU_V2W` épingle encore cc1b698171e1.
