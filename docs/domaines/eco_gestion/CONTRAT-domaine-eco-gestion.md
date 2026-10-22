# Domaine économie-gestion : contrat (ordre 2026-10-22-1440)

Statut : CONTRAT, à décider par Matteo. **Rien n'est codé, la base n'est pas touchée, rien en prod.** Décisions
d'origine : l'économie-gestion comme prochain domaine (Matteo, Telegram 13178, 16/10) ; éco et gestion maintenant, le
droit au domaine suivant (13362, 22/10).

**Corrections du 22/10 (ordre 2026-10-22-1450, lot 1), trouvées en écrivant le code, validées par Jarvis** :
- l'oracle `classer_psup` manquait 4 doubles licences dont l'intitulé finit par « - » (psup:42878, 23907, 28662,
  47499) : motif corrigé, coeur 2 800 (et non 2 799), doubles « autre » 30, doubles avec le droit 18 ;
- « apprentissage : 0 ligne » était faux (instrument aveugle : le jeu apprentissage code sa filière « 2_BUT »,
  « 6_DCG »... et suffixe « - en apprentissage ») : 5 766 lignes éco, aucune commune avec le fichier principal, dont 175
  dans le lot 1 (BUT 59, DCG 104, licence Gestion 7, écoles 5), qui entrent par la table A comme en informatique ;
- « aucune fiche déjà en base ne change de domaine » était faux pour 2 fiches au domaine hérité du corpus v1
  (`anterieur`) : psup:47248 (double Sciences biomédicales / Économie et gestion, santé) et psup:10451 (AES, data_ia)
  passent en éco-gestion (décision de Jarvis du 22/10, reco suivie ; T-ECO-RECOUVREMENT les nomme).

Convention de la règle 13 : [V] = mesuré, la trace est citée ; [NV] = non vérifié, à ne pas prendre comme établi ;
[E] = estimation.

**Référence de toutes les mesures** : la copie de la base C du 14/10
(`~/projets/OrientIA-wt-v2m/data/processed/base_etape_c.sqlite`), empreinte fichier `8f1827b322de`, celle que
`docs/prod/empreintes_attendues.json` attend en prod (v2l) [V]. Aucun commit sur `src/collect` ni `data/reference`
depuis le 13/10 sur `origin/main` (`git log --since=2026-10-13`, 22/10) [V]. Bruts : `data/raw/` du dépôt principal
(hors git), sha au manifeste `data/reference/sources_officielles.json`.

Scripts et sorties, tous en lecture seule :
- `mesures/mesurer_perimetre.py` -> `mesures/perimetre_2026-10-22.json` (volumes, recouvrement avec la base, Dauphine,
  annexe licence vers master, InserSup) ;
- `mesures/acces_avant.py` -> `mesures/acces_avant_2026-10-22.md` (test d'accès « avant », METHODE.md règle 1, joué
  sur la base de prod, aucun modèle).

## 0. Résumé pour décider

- **Aujourd'hui, un élève qui demande une formation d'éco-gestion reçoit autre chose, pas un « je ne sais pas »** [V,
  `acces_avant_2026-10-22.md`] : « licence d'économie » rend 20 fiches dont 12 de santé (des LAS à majeure éco) et 0
  licence d'économie ; « prépa ECG » est lu comme `types = cpge` et rend 508 prépas **scientifiques** ; « BUT GEA »,
  « BTS MCO », « master finance » rendent des fiches d'informatique ou de maths ; « DCG » rend 0. Le prompt v7.1 dit
  bien que l'éco n'est pas couverte en détail (`docs/cerveau/v2/prompt_conseiller_v7_1.txt`, l. 58-59), mais les
  outils rendent quand même des fiches voisines.
- **Périmètre proposé (coeur)** : 2 799 fiches Parcoursup 2025 et 1 127 parcours de master MonMaster 2025 [V], plus 90
  masters « Monnaie, banque, finance, assurance » sous réserve d'une décision (Q3). La base passe de 3 945 à environ
  8 000 fiches [E, somme des mesures].
- **Beaucoup se réutilise** : les nomenclatures SISE et NSF du domaine sont déjà en base, le libellé « Économie et
  gestion » est déjà validé (Matteo 11302), le front le connaît déjà, l'annexe licence vers master couvre déjà les
  licences d'éco, et l'outil `metiers` répond déjà sur « licence Économie » (section 4).
- **Dauphine** : la base en a 7 fiches aujourd'hui, elle en aurait 16 avec ce domaine (5 « Sciences des
  organisations » en Parcoursup, 4 masters d'éco-gestion en MonMaster, sous l'UAI de PSL). InserSup connaît 31 lignes
  d'éco-gestion de Dauphine : le test du site montrera surtout ce que les sources nationales n'ont pas (section 6).
- **Coût de la phase code** [E] : environ 10 USD de bancs (plafond proposé) et 3 à 4 jours de travail, en deux lots ;
  le BTS (1 722 fiches, 62 % du coeur Parcoursup) en second lot (Q1). C'est un lot « v2 » au sens du gel
  (`docs/couverture/BACKLOG.md`, en-tête) : nouveau domaine, nouveau prompt, banc de recette exigé.

## 1. Périmètre proposé, volumes mesurés

Règles proposées dans `mesurer_perimetre.py` (fonctions `classer_psup`, ensembles `*_COEUR` / `*_LIMITES`). Elles
reprennent la forme de `data/reference/domaines_parcoursup.csv` (filière exacte Parcoursup, jamais un mot isolé de
l'intitulé) : « gestion » seul attraperait « Gestion forestière » ou « Gestion et maîtrise de l'eau » (BTS, 20 et 27
lignes dans Parcoursup 2025) [V, relevé des BTS au 22/10].

### 1.1 Parcoursup 2025 (14 252 lignes, sha `5bb0e6604c7d`) [V, `perimetre_2026-10-22.json`]

| Type | Règle proposée (filière `fil_lib_voe_acc` exacte) | Coeur | Déjà en base |
|---|---|---|---|
| Licence Économie | `Licence`, Economie | 24 | 1 (sciences_fondamentales) |
| Licence Gestion | `Licence`, Gestion | 44 | 0 |
| Licence Économie et gestion | `Licence`, Economie et gestion | 93 | 3 (data_ia, informatique, cyber) |
| Doubles licences éco ou gestion + autre que droit et maths | intitulé `Double licence - A / B`, un côté éco | 30 (corrigé le 22/10, était 29) | 2 |
| BUT | Techniques de commercialisation (86), GEA (81), GACO (22) | 189 | 0 |
| BTS | MCO 350, CG 336, GPME 277, NDRC 250, SAM 234, CI 169, Banque 61, Assurance 45 | 1 722 | 0 |
| CPGE | ECG (4 combinaisons, 276), ECT (48), ENS Cachan D2 (17) | 341 | 0 |
| Écoles de commerce | `Ecole de Commerce` : bac+3 150, bac+5 68, bac+4 38 | 256 | 2 (data_ia) |
| DCG | `Autre formation`, Diplôme de Comptabilité et de Gestion | 96 | 0 |
| Grade de licence Dauphine | « Sciences des Organisations » (Paris classique, talents, franco-allemand, Madrid, Londres) | 5 | 0 |
| **Total coeur** | | **2 800** (corrigé le 22/10) | **8** |

**Lire les lignes « Licence » avec les doubles** (rapprochement demandé par Jarvis le 22/10) : Parcoursup range une
double licence sous la filière de sa première mention. Les lignes `fili = Licence` dont `fil_lib_voe_acc` vaut
Economie, Gestion ou Economie et gestion sont 177 ; 161 sont des licences simples (24 + 44 + 93) et 16 sont des
doubles (intitulé `Double licence - A / B`), comptées dans leur ligne de double : 9 en « autre que droit et maths », 6
en doubles maths ou MIASHS (cas limite, déjà en base), 1 avec le droit (cas limite) [V, `classer_psup` rejoué sur les
177 lignes, cod_aff_form listés dans l'échange avec Jarvis]. Aucune ligne n'est perdue.

Les 8 fiches déjà en base gardent leur raison d'inclusion actuelle (la première règle de la table gagne,
`src/collect/domaines.py`) : aucune fiche n'est dupliquée ni déplacée [V pour le compte, règle lue dans le code].

~~Le fichier apprentissage 2025 n'ajoute aucune ligne éco absente du fichier principal [V, `apprentissage_2025.total` = 0].~~ **Faux, corrigé le 22/10** : 5 766 lignes éco, toutes absentes du fichier principal (0 `cod_aff_form` commun), dont 4 121 BTS du coeur (lot 2) et, pour le lot 1, BUT 59, DCG 104, licence Gestion 7, écoles 5 [V, `apprentissage_2025` du JSON rejoué].

### 1.2 MonMaster 2025 (8 167 parcours, sha `1c82acd573e8`) [V]

| Secteur SISE (`secteur_disci_lib`) | Parcours | Statut |
|---|---|---|
| Sciences de gestion | 790 | coeur |
| Sciences économiques | 300 | coeur |
| Pluridisciplinaire sciences économiques et gestion | 37 | coeur |
| Pluridisciplinaire droit, sciences économiques, AES : mention MBFA | 90 | cas limite, reco inclure (Q3) |
| Pluridisciplinaire droit, sciences économiques, AES : mention AEI | 10 | cas limite, reco exclure |
| Administration économique et sociale | 20 | cas limite, reco inclure |

1 127 parcours au coeur, 42 mentions distinctes ; **aucun n'est en base aujourd'hui** (les 1 247 du périmètre élargi
sont tous absents) [V].

### 1.3 Cas limites et recommandation

| Cas | Mesure | Reco | Raison |
|---|---|---|---|
| MIASHS (licences seules) | 31 lignes, toutes déjà en base en `informatique` (règle I10) [V] | **Laisser** | déjà servies ; rangées sous leur secteur SISE ; les changer de domaine changerait la prod d'informatique |
| AES | 58 licences + 20 masters [V] | **Inclure** | discipline SISE 03 déjà affichée « Économie et gestion », ligne validée par Matteo (11302) dans `data/reference/domaines/affiche_comme.csv` [V] |
| AEI (administration et échanges internationaux) | 8 licences + 10 masters [V] | **Exclure**, à rouvrir avec le droit | sa discipline SISE 31 n'a qu'un affichage `propose`, non relu [V, `affiche_comme.csv`] |
| Éco-maths | 11 lignes (10 doubles maths ou MIASHS / éco, 1 licence « Economie, Mathématiques »), **toutes déjà en base** : 7 en sciences_fondamentales, 4 en informatique [V] | **Laisser** | elles ont déjà deux principaux, dont le secteur 62 (éco-gestion) : ex. psup:15246, `dom:sise:sect:01` + `dom:sise:sect:62` [V, table `lien`] |
| Doubles licences avec le droit | 18 [V, corrigé le 22/10 : 15 avant] | **Inclure** par la moitié éco | deux principaux (droit et éco) ; le droit pur reste hors base, et la phrase de périmètre doit le dire (section 7, R3) |
| LAS à majeure éco | 37, déjà en base en `sante` (S02) [V] : 32 sur Économie, Gestion, Économie et gestion (25 + 6 + 1), et 5 sur AES (4) et AEI (1), que la règle compte aussi | **Laisser** | raison d'inclusion santé, majeure en secondaire (décision M2) |
| ENS Rennes D1 (droit-éco-management) | 19 [V] | **Inclure** avec D2 | voie de prépa ENS en éco ; même public que D2 |
| Prépas éco hors CPGE (CPES, prépas aux concours d'écoles de commerce, CUPGE commerce) | 9 [V] | **Inclure** en type `autre` | petites, mais ce sont les réponses à « prépa école de commerce » |
| BUT Management de la logistique et des transports | 24 [V] | **Exclure** | logistique, pas gestion d'entreprise |
| BTS voisins | 624 : Tourisme 118, CCST 112, Communication 91, MHR 82, Immobilier 62, GTLA 60, Notariat 57, Économie de la construction 42 [V] | **Exclure** du premier passage | autres secteurs (tourisme, BTP, communication) ; notariat = droit |
| DSCG | absent de Parcoursup et de MonMaster, 10 lignes InserSup [V] | **Pas de fiche** ; étape après le DCG | aucune source d'admission ; l'Onisep le cite comme formation minimale de 7 métiers [V, section 3] |

## 2. Sources nationales

| Source | Fichier, sha | Licence | Millésime | Champs utiles au domaine |
|---|---|---|---|---|
| Parcoursup (MESR-SIES) | `parcoursup_2025.csv`, `5bb0e6604c7d` | Licence Ouverte 2.0 | session 2025 (2023 et 2024 aussi au dépôt) | `cod_aff_form` (id), `cod_uai`, `fili`, `form_lib_voe_acc`, `fil_lib_voe_acc`, `lib_for_voe_ins`, capacités, vœux, taux d'accès, profils d'admis |
| Parcoursup apprentissage | `parcoursup_apprentissage_2025.csv`, `f62883510741` | Licence Ouverte 2.0 | 2025 | mêmes clés ; 0 ligne éco en plus [V] |
| Cartographie Parcoursup | `cartographie_parcoursup_2025.csv`, `d148d0301831` | Licence Ouverte 2.0 | 2025 | identifiant Paysage (jointure InserSup, règle `paysage_etablissement`) |
| MonMaster (MESR-SIES) | `monmaster_2025.json`, `1c82acd573e8` | Licence Ouverte 2.0 | session 2025 | `ifc` (id), `eta_uai`, `mention`, `parcours`, `discipline`/`disci_lib`, `secteur_disci`/`secteur_disci_lib`, `lieux`, candidatures et admissions |
| InserSup (MESR-SIES) | `insersup_diplomes_ensemble_2023_2024.csv`, `4845bf468226` | Licence Ouverte 2.0 | promos 2023 et 2024 (salaires masters : promo 2022) | `etablissement` (UAI), `id_paysage`, `type_diplome`, `dom`/`discipli`/`sectdis`, `libelle_diplome`, taux d'emploi et salaires ; lignes éco-gestion : Master LMD 1 099, LP 1 050, licence générale 256, grade master 161, BUT 147 [V] |
| InserJeunes BTS (DEPP-DARES) | `inserjeunes_lycee_pro_bts.csv`, sha au manifeste | Licence Ouverte 2.0 | jeu téléchargé le 23/09 | `uai`, `code_formation_mefstat11`, `libelle_formation` ; 10 222 lignes pour les 8 BTS du coeur [V] |
| Annexe licence vers master | `data/reference/debouches/sources/compat_licence_master_2026.csv` (BO ESR n°29 de 2026), sha fichier `7dff2c8b7fb4` | texte officiel, réutilisation libre | arrêté publié en 2026 | licence, master compatible, page, rang |
| Arrêtés licence (Légifrance) | `legifrance_JORFTEXT000028543633_annexe.txt`, `..._028543525_domaines.txt` | texte officiel | version relevée le 02/10/2026 | 50 mentions de licence ; 4 domaines |
| Onisep Idéo-fiches métiers | `onisep_ideo_fiches_metiers.zip`, `b4cf7f20c11a` | **ODbL** | XML du 15/09/2026 | `formations_min_requise`, niveau d'accès, codes ROME v3 |
| Onisep Idéo-actions ES | `onisep/ideo_actions_es.csv`, `8be533eb71b0` | **ODbL** | collecte du 23/09 | FOR et RNCP des mentions |
| ROME 4.0 (France Travail) | `rome_RefRomeCsv_v61.zip` | Licence Ouverte | v61, 15/06/2026 | compétences (gardées en base, non montrées, R2 du contrat Métiers) |
| RNCP (France compétences) | export du 05/10/2026 | Licence Ouverte 2.0 | 05/10/2026 | codes ROME des fiches, lien `rncp_vise` jamais lu |

Sha et licences relus dans `sources_officielles.json` le 22/10, sauf l'annexe (sha calculé par le script) [V].

## 3. Liens licence vers master vers métier

**Ce qui existe déjà** [V] :
- Annexe licence vers master : Économie 69 masters compatibles, Économie et gestion 80, Gestion 50, AES 55, Économie
  mathématiques 62, MIASHS 21. Après normalisation (casse, accents, ponctuation), 90 % environ de ces mentions existent
  dans MonMaster 2025 (Économie 62 sur 69, Économie et gestion 71 sur 80, Gestion 43 sur 50, AES 51 sur 55)
  [V, `perimetre_2026-10-22.json`, `annexe_licence_master`, champs `dont_mention_trouvee_normee` et
  `absentes_normees`].
- Le graphe porte déjà les noeuds `dn:licence:ECONOMIE`, `ECONOMIE ET GESTION`, `GESTION`, `ECONOMIE MATHEMATIQUES`
  et des dizaines de mentions de master éco ou gestion (`dn:master:FINANCE`, `COMPTABILITE CONTROLE AUDIT`...)
  [V, table `noeud` : 60 noeuds `diplome_national` dont le libellé contient économie, gestion, finance, management,
  administration, comptabilité ou marketing, quelques-uns hors domaine comme deux parcours de BUT informatique]. C'est ce qui permet à `metiers` de répondre sur « licence Économie » :
  métiers Onisep dont elle est la formation minimale, et « 69 masters compatibles » [V, `acces_avant_2026-10-22.md`].
- Métiers Onisep dont la formation minimale est une formation du domaine (fiches du 15/09) [V] : licences éco, gestion,
  éco-gestion 10 métiers ; AES 7 ; BUT GEA, TC, GACO 39 (13 libellés de parcours) ; BTS du coeur 38 ; DCG 3 ; DSCG 7 ;
  mentions de master éco-gestion 110 (30 libellés, motif large, quelques faux positifs comme « gestion de
  l'environnement ») ; écoles de commerce 77 (46 libellés, un par programme d'école).

**Ce qui manque** [V] :
- **Les fiches elles-mêmes** : aucun des 1 127 masters du coeur n'est en base ; `metiers` sur « master Finance » répond
  « je n'ai pas encore relié cette formation à des métiers ».
- Mentions de l'annexe 2026 absentes de MonMaster 2025 (millésime) : « Analyse et politique économiques », « Économie
  industrielle et des réseaux », « Master intégré franco-allemand en management », les mentions M2E. Elles restent
  sans fiche ; l'outil `suites` doit le dire, pas les omettre.
- BUT, BTS et DCG vers poursuite d'études : aucune source réglementaire comparable à l'annexe ; seul InserJeunes donne
  une part en poursuite d'études, sans la destination.
- Écoles de commerce : les métiers Onisep sont attachés au programme d'une école nommée, pas à un diplôme national. Pas
  de clé fermée générique : lien école par école, par libellé exact (R1 du contrat Métiers), sinon rien.
- Variantes de libellé InserJeunes à aliaser et relire : « commerce international à référentiel commun européen »,
  « banque, conseiller de clientèle (particuliers) », l'ancien « négociation et relation client » [V, 10 premiers
  libellés relevés].

## 4. Réutilisé et nouveau

| Réutilisé tel quel [V sauf mention] | Nouveau |
|---|---|
| Nomenclatures en base : `dom:sise:disc:02` et `03`, secteurs 38, 39, 40, 62, 63 ; NSF 122, 310, 312, 314, 315 | règles de la table A (`domaines_parcoursup.csv`) pour le coeur, valeur `eco_gestion` de `formation.domaine` |
| Libellé d'affichage « Économie et gestion » (`affichage.csv`, clé `eco_gestion`, Matteo 11302) et lignes `affiche_comme` des disciplines 02 et 03 et du sous-domaine NSF 31, validées | ligne `affiche_comme` de la discipline 31 (MBFA) à valider ; NSF 122 à valider (`propose`) |
| Front : `eco_gestion` est déjà une clé connue de `src/lib/panneau/domaines.ts` (OrientAI_Platform, `origin/main`) | à vérifier : le rendu d'une fiche sans bloc `domaines` dont le champ `domaine` vaut `eco_gestion` [NV] |
| Filtre `domaines` de `chercher_formations` : clés d'affichage, dont `eco_gestion` (`src/v2/outils.py`, l. 289-305) | |
| Mécanique de rangement M1/M2 (principal, secondaire, doubles), contrôles T-PRINCIPAL, T-HIERARCHIE | table mention de licence -> secteur pour Économie, Gestion, AES (lue dans InserSup comme pour les 29 mentions déjà rangées) |
| Attache InserSup (`paysage_etablissement`), chiffre national InserSup par mention (lot insertion), attache InserJeunes (`uai_specialite`) | alias de libellés BTS (section 3), relus |
| Annexe licence vers master et outil `suites` | insertion en base des masters éco (comme les 172 masters du fil des maths) |
| Contrat Métiers v0.6 : noeud métier, `accessible_avec` relu, C5 | relecture par Matteo des métiers de chaque nouvelle mention (R4) ; liens des écoles de commerce école par école |
| Chaîne d'une prépa (lot prépas : 2e année, banques, écoles SCEI) | données ECG/ECT/D1/D2 de la chaîne (banques BCE, Ecricome) [NV : contenu de `prepas_scei_2025.json` pour l'éco non relu] |
| Sigles tirés de la base (`src/v2/sigles_base.json`, B75) | sigles neufs à vérifier : GEA, TC, GACO, MCO, NDRC, GPME, SAM, CG, DCG, ECG, ECT, AES, MBFA |
| | **Phrase de périmètre** : prompt v7.1 l. 58-59 et `PERIMETRE_VIDE` (`src/v2/outils.py`, l. 106) disent « maths, informatique, numérique, santé » : les changer change le prompt et `src_v2_sha`, donc nouvelle version et banc de recette |
| | correctif de lecture : « prépa ECG » lu comme `types = cpge` sans filtre de voie (section 0) |

## 5. Clés d'identification (communes avec l'ordre Dauphine 2026-10-22-1435)

| Source | Clé de fiche | Clé d'établissement | Piège mesuré |
|---|---|---|---|
| Parcoursup | `psup:<cod_aff_form>` | `cod_uai` | Dauphine a **trois UAI** : 0750736T (Paris), 1340045W (campus de Madrid), 1320021F (campus de Londres) [V]. Le motif « dauphine » attrape aussi le Lycée du Dauphiné de Romans-sur-Isère (0260023J, écrit « Dauphine » dans le jeu) : joindre par UAI, jamais par nom [V, corrigé dans le script] |
| MonMaster | `mm:<ifc>` | `eta_uai` | les masters de Dauphine sont sous l'UAI de **PSL, 0756036D** ; Dauphine ne se lit que dans `lieux` (18 parcours sur 43 PSL) [V] |
| InserSup | ligne (pas de fiche) | `etablissement` (UAI) + `id_paysage` | Dauphine en 0750736T, 59 lignes [V] |
| Onisep | `FOR.<n>`, `MET.<n>` | | ODbL |

Pour l'échange avec Claudette 1 (par Jarvis) : je lui demande la liste des formations Dauphine absentes de la base avec,
pour chacune, sa clé ci-dessus si elle en a une, ou « aucune clé nationale » ; je la croise avec `perimetre_2026-10-22.json`.

## 6. Dauphine dans les sources nationales [V, `perimetre_2026-10-22.json`, section `dauphine`]

- En base aujourd'hui : 3 fiches Dauphine (psup:25821 et 25822 maths-info, psup:35697 double IA et sciences des
  organisations) et 4 masters PSL, tous les quatre avec Dauphine dans `lieux` (maths appliquées, informatique IDD,
  2 MIAGE). C'est le « 7 Dauphine/PSL » de l'ordre.
- Parcoursup 2025 : 8 formations Dauphine, toutes des grades de licence ; ce domaine ajoute les 5 « Sciences des
  organisations ».
- MonMaster 2025 : 4 parcours d'éco-gestion de Dauphine (comptabilité-contrôle-audit x2, économie et gestion de la
  santé, management de l'innovation).
- InserSup : 31 lignes d'éco-gestion pour Dauphine, dont des « Diplômes de Paris-Dauphine » valant grade de master
  (ex. « mention Économie et finance ») qui ne passent pas par MonMaster.

Conséquence : avec ce domaine, la base aurait 16 fiches Dauphine (8 Parcoursup, 8 MonMaster), sur 18 parcours
MonMaster localisés à Dauphine et 8 formations Parcoursup. L'essentiel de l'offre éco-gestion de
Dauphine (masters d'établissement grade master) n'a pas de source nationale d'admission. Le test « le site d'une
université enrichit-il la base » portera donc là-dessus, et il demande une règle à décider : une fiche peut-elle naître
d'un site d'établissement sans clé nationale ? (Q6.)

## 7. Contrôles avant intégration et formations témoins

**Avant tout code** (gratuit, METHODE.md règle 1) : rejouer `acces_avant.py` sur la base construite, avec le
tableau type x outil x formulation (nom complet, sigle, « c'est quoi X », « X ça mène où ») pour chaque type du lot.
Une case rouge bloque.

**Contrôles de construction**, chacun avec son témoin rouge (règle 9) :
- T-ECO-PERIMETRE : chaque ligne du coeur entre, aucune ligne des cas exclus n'entre (compte égal à la mesure du
  22/10, à la ligne près, sur les mêmes bruts).
- T-ECO-RECOUVREMENT : les fiches déjà en base gardent leur domaine, sauf psup:47248 et psup:10451 (domaine hérité du
  corpus v1, corrigé le 22/10), nommées dans un fichier de référence ; une 3e fiche qui change fait échouer.
- T-ECO-ANCIENNES : sortie des outils identique à l'octet pour toutes les questions d'informatique, maths et santé
  (méthode de l'étape 3 : 27 711 sorties), seuls des ajouts ailleurs.
- T-PRINCIPAL, T-HIERARCHIE, T-AFFICHAGE étendus aux nouvelles fiches (une fiche sans principal fait échouer).
- T-ECO-METIER : aucune mention éco sans relecture n'atteint l'élève (R4 du contrat Métiers).
- Empreintes : base neuve, diff table par table (`docs/v2/mesures/diff_bases.py`) depuis le corpus d'entrée du
  manifeste (CLAUDE.md, section 4).

**Formations témoins** (vecteurs) :

| Vecteur | Id | Attendu |
|---|---|---|
| Sciences des organisations, Dauphine Paris | psup:25813 | trouvée par « Dauphine », « sciences des organisations » ; domaine affiché Économie et gestion |
| idem, campus de Londres | psup:25819 | UAI 1320021F, ville Londres |
| Double IA et sciences des organisations | psup:35697 | inchangée (data_ia), principaux inchangés |
| Master CCA Dauphine (PSL) | mm:1900171MXSQE | entre ; établissement PSL, lieu Dauphine |
| Master management de l'innovation Dauphine | mm:1900205YCLQU | entre |
| Double maths / éco-gestion | psup:15246 | inchangée (sciences_fondamentales), deux principaux |
| LAS majeure éco | une des 37 | reste santé |
| MIASHS | une des 31 | reste informatique |
| « prépa ECG » | requête | ne rend plus de prépa scientifique |
| « licence d'économie à Lyon » | requête | rend des licences d'économie, pas de LAS en tête |
| « DCG » | requête | rend des DCG (aujourd'hui 0) |
| « licence de droit » | requête | 0 licence de droit pure ; la phrase de périmètre dit que le droit n'est pas couvert |
| BTS CG d'un lycée avec InserJeunes | à tirer par script dans la construction | taux InserJeunes attaché |

Les ids de fiches sont tirés du JSON de mesure, pas tapés (règle 13 iii de Claudette).

## 8. Coût, durée, risques de la phase code

**Découpage proposé** [E] :
- Lot 1 (universitaire, prépas, écoles, DCG, Dauphine) : 1 077 fiches Parcoursup (2 799 moins les 1 722 BTS) et
  1 127 masters. Table A, rangements, insertion des masters, métiers à relire, phrase de périmètre (prompt v8),
  correctif « prépa ECG ». 2 à 2,5 jours.
- Lot 2 (BTS) : 1 722 fiches, alias InserJeunes relus, NSF. 1 à 1,5 jour.

Repères mesurés pour l'estimation : le lot PASS/LAS a pris de l'ordre 2026-10-10-0815 à la prod du 12/10 à 10h08
(CLAUDE.md, section 1) ; les lots 1 et 2 de couverture, de l'ordre du 07/10 à 16h11 à la prod du même jour à 20h03.

**Budget des bancs** [E, sur repères mesurés] :
- Test d'accès : 0.
- Éclaireur (environ 15 tours) : environ 1 USD ; repère : éclaireur PASS/LAS, 13 tours, 0,907182 USD
  (`docs/couverture/pass_las/POINT-ETAPE-code.md`).
- Banc de recette (le gel l'exige pour un nouveau domaine) : environ 6 à 7 USD ; repère : banc v2l, 5,97 USD sur un
  plafond de 7,00 (`docs/couverture/BACKLOG.md`, B92).
- Tours réels en prod : environ 0,3 USD ; repère : 4 tours, 0,2874 USD (`docs/couverture/PROCEDURE-prod-prepas.md`, l. 33).
- **Plafond proposé : 10 USD par lot**, aucun banc sans go de Matteo.

**Temps de Matteo** [E] : relecture des métiers par mention (environ 45 mentions de master, 4 de licence, 3 BUT, 8 BTS,
DCG), des alias BTS, des lignes d'affichage MBFA et NSF 122, et de la phrase de périmètre. C'est le goulot probable.

**Risques** :
- R1, taille de la base doublée (3 945 -> environ 8 000 fiches) : bruit dans `chercher_formations` (« gestion »,
  « management » apparaissent dans l'informatique : MIAGE, BUT info parcours « management du SI ») ; mémoire de
  construction (5,9 Go, une construction à la fois : mémoire `feedback_une_construction_de_base_a_la_fois`) ; taille
  du volume Railway [NV, non mesurée].
- R2, faux positifs de mots : « gestion », « commerce », « Dauphine » (lycée de la Drôme) ; d'où des règles par
  filière exacte et des jointures par UAI.
- R3, droit : les doubles droit-éco entrent sans le droit pur ; une question de droit trouvera des doubles et risque de
  conclure à tort. La phrase de périmètre doit nommer le droit comme non couvert.
- R4, écoles de commerce : diplômes d'établissement, insertion hétérogène, visa et grade non portés par Parcoursup
  [NV : champ de visa/grade non cherché] ; métiers seulement école par école.
- R5, millésimes : annexe licence vers master 2026 contre MonMaster 2025 (mentions sans fiche, section 3).
- R6, ODbL de l'Onisep : déjà en usage pour les métiers ; inchangé pour une base non publiée [NV, avis juridique
  jamais pris].
- R7, Dauphine : l'objectif « enrichir par le site » bute sur l'absence de clé nationale (section 6).

## 9. Questions pour Matteo (avec reco)

1. **Découpage** : lot 1 sans les BTS, puis lot 2 BTS (reco), ou tout d'un coup ?
2. **Cas limites** (section 1.3) : valider les recos ligne à ligne, en particulier AES inclus, AEI exclu, D1 inclus,
   doubles avec le droit inclus par la moitié éco.
3. **MBFA** (90 masters, discipline SISE 31 « pluridisciplinaire droit, éco, AES ») : inclure (reco) et valider la
   ligne d'affichage de la discipline 31 vers « Économie et gestion », aujourd'hui `propose`.
4. **BTS voisins** (624 : tourisme, communication, immobilier, hôtellerie...) : hors du premier passage (reco).
5. **DSCG** : pas de fiche, une étape après le DCG sourcée par l'Onisep (reco).
6. **Fiche sans clé nationale** (masters d'établissement de Dauphine, connus d'InserSup seulement) : à trancher avec le
   résultat de l'ordre Dauphine. Reco : pas de fiche née d'un site seul dans ce lot ; le site enrichit une fiche qui a
   une clé nationale.
7. **Budget** : 10 USD de plafond par lot, éclaireur puis banc de recette, sur go.
