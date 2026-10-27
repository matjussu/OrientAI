# Lot L3 de la couverture totale : licences, BUT, CPGE littéraires (rapport du 27/10/2026)

Ordre 2026-10-27-1345. 0 USD, aucun banc. Branche `feat/couverture-l3-licences-but`, empilée sur
`feat/couverture-l2-masters`. Relectures des lots L1 et L2 validées par Matteo (13645) recopiées dans ce lot. Règle 13 :
chaque chiffre cite sa mesure.

## 0. En bref

- **Base L3** :
  - 30 043 formations (P1 : 24 975), dont 2 479 licences et 535 BUT entrés par leur mention, 136 CPGE littéraires ;
  - empreinte canonique d85f7f1d4d0c, fichier 53587eaf2615, 363 Mo ;
  - tous les contrôles bloquants verts ; les 37 160 faits de P1 et les 9 245 de la v2p inchangés (0 absent, 0 changé) ;
  - première construction en 2 min 37, 2,70 Go de pic (`/usr/bin/time -v`, passe refusée par la dérive).
- **Règle** :
  - une licence ou un BUT entre au domaine de la clé d'affichage du secteur SISE de sa mention (InserSup, alias relu
    pour une licence) ; secteur absent ou multiple : dehors, compté (76 formations, B210) ;
  - les CPGE littéraires entrent par trois règles de la table A (A/L 99, B/L 31, Saint-Cyr lettres et Chartes 6),
    domaine et rangement proposés.
- **Domaines des fiches neuves** (base L3) :
  - licences : lettres et communication 1 101, sciences humaines 527, droit 288, vie 135, physique-chimie 130, arts
    128, sport 82, ingénieur 57, maths 22, éco-gestion 9 ;
  - BUT : ingénieur 278, lettres et communication 81, vie 72, physique-chimie 55, éco-gestion 32, droit 17.
- **B182, doubles diplômes** : la construction ne s'arrête plus. 258 doubles neufs sont rangés en « proposé » :
  - 137 « double licence », lus par le script de la table ;
  - 121 « à relire ».
- **Relectures 13645 recopiées** (341e7e06) :
  - BTS : 99 groupes, R1 appliquée (128 métiers retirés) ;
  - masters : insertion de 9 domaines neufs, MEEF en domaine neuf « Enseignement et éducation », AEI en droit, 144
    mentions et leurs métiers (4 retirés par R1).
- **Défaut trouvé par le test d'accès** (B212, `src/v2`) : une CPGE littéraire reçoit la chaîne des voies
  scientifiques. Rien d'exposé en prod : aucune CPGE littéraire dans la base v2p.

## 1. Ce que le lot change

| Endroit | Changement | Commit |
|---|---|---|
| tables de relecture | recopie de 13645 : `bts_nsf.csv`, `affiche_comme.csv`, `affichage.csv` (clé `enseignement`), `correspondance_for_lot4.csv`, `relecture_mentions.csv`, `liens_metiers_decides.csv`, `regles_relues_fil.csv`, `inclusion.csv` (AEI, 4 lignes MEEF) ; script `recopier_relectures_13645.py` | 341e7e06 |
| `inclusion.csv`, `inclusion.py`, `base_etape_c.py` | lignes `fili` Licence et BUT en mode « mention » ; une ligne `secteur_mention` peut inclure ; CPGE L10 à L12 | 341e7e06, c9c211fc |
| `domaines_parcoursup.csv`, `regles_par_type.csv` | règles L01 à L03 de la table A, rangements CL-AL, CL-BL, CL-SC, CL-CH (proposés) | c9c211fc |
| `graphe_domaines.py` | poste par ligne de mention de master (MEEF, AEI) sous sa discipline SISE ; double non classé rangé en « propose » (règle `domaine_double_a_relire`) ; deux mentions d'un même secteur, un rangement | c9c211fc |
| `doubles_licences.csv` | 258 lignes neuves (script `docs/domaines/doubles_licences.py`), 120 relues inchangées | c9c211fc |
| `controles_lots.csv`, `controles_domaine.py` | lot L3 par fiche (`l3_perimetre.csv`, 3 150 fiches), témoin `l3_mauvais_domaine` ; T-X-METIER lit un lien ajouté par `statut_ajout` | c9c211fc |
| `graphe_metiers.py` | T-LOT4-RELEVE accepte les deux graphies Parcoursup d'une spécialité (espace insécable) | c9c211fc |
| `correspondance_lot4.py`, `correspondance_for_lot4.csv` | 18 lignes BTS nouvellement rangés ; BUT entrés par leur mention (`*MENTION`), 54 lignes, 23 filières, 535 fiches, proposées | c9c211fc, 81d0de28 |

## 2. Témoins

| Mesure | Résultat |
|---|---|
| Faits d'avant, passe 1 (attendu commité avant, b89de29c) | contre P1 : 37 160 faits, 0 absent, 0 changé, 3 564 neufs ; contre la v2p : 9 245, 0 absent, 0 changé |
| Passe 2, métiers des BTS nouvellement rangés (b2a3100f) | contre la passe 1 : 40 724, 0 absent, 0 changé, 60 neufs |
| Passe 3, métiers des BUT (3149796d) | contre la passe 2 : 40 784, 0 absent, 0 changé, 28 neufs ; base finale contre P1 et v2p : 0 absent, 0 changé |
| Référence de dérive | +3 652 lignes, 0 retirée (`git diff --numstat`, trois passes) |
| Témoin rouge `ORIENTIA_SABOTAGE_C=l3_mauvais_domaine` | une licence de droit rangée en sciences humaines : construction refusée, T-L3-PERIMETRE (psup:10223) |
| Contrôle d'affichage du lot | refus vu sur deux doubles licences « Chimie, Sciences de la vie » marquées validées par la liste : la liste prend désormais le statut de la ligne du double |
| Tests ciblés, un par un, basetemp mesuré puis vidé | `test_inclusion_l0` 14, `test_controles_domaine` 3, `test_relecture_couverture` 2, `test_prompt_inclusion` 23, `test_couverture_lot4` 31, `test_fil_maths` 21, `test_domaines` 30, `test_couverture_b16_b17` 42, `test_derive_couverture` 2, `test_socle_debouches` (le test des liens à relire) ; comptes remesurés, chacun avec sa mesure (b75b4cf9) |

## 3. Complétude des fiches neuves

`mesures/completude_l3.json`, définition du 07/10 : S exigée pour la licence et la CPGE, I pour la licence et le BUT ; M
mesuré pour tous.

| Groupe | Fiches | S construit / exposé | M direct construit / exposé | M par les masters (07/10) | I construit / exposé |
|---|---|---|---|---|---|
| Licences | 2 479 | 1 650 / 1 650 | 1 527 / 1 028 | 1 650 / 1 650 | 1 372 / 1 208 |
| BUT | 535 | non exigée | 535 / 0 | 535 / 0 | 156 / 156 |
| CPGE littéraires | 136 | 0 / 0 | 0 / 0 | 0 / 0 | non exigée |

- **Licences sans suite (829)** :
  - 259 doubles diplômes, hors du fil tant que leur rangement n'est pas relu ;
  - 570 licences simples dont la mention n'a pas la graphie de l'annexe 2026 (LLCER 444, STAPS 80, information-communication 42, « Lettres, langues » 4) : alias à décider (relecture, section 4 ; B213).
- **Licences sans insertion montrée (1 271)** :
  - 658 sans taux diffusé (effectif trop faible) ;
  - 245 dont l'établissement n'est pas identifié dans la cartographie Parcoursup ;
  - 204 absentes d'InserSup pour l'établissement ;
  - 164 doubles en relecture (B217).
- **BUT** : métiers construits pour les 535 par la table du lot 4 étendue, montrés après la relecture (section 5).
- **CPGE littéraires** : aucune suite en base (B211).

## 4. Test d'accès

`spec_acces_l3.json` : 13 types en quatre formulations et 7 filtres par domaine, joués sous `unshare -rn` sans le
périmètre (B180) sur P1 puis sur L3 (`mesures/ACCES-l3.md`). 85 cas : 58 verts, 10 rouges, 17 pré-existants.
- Verts :
  - recherche par nom complet de chaque type ;
  - fiche de chaque témoin ;
  - filtres par domaine (licences en droit, lettres et communication, sciences humaines, sport, arts ; BUT en ingénieur, vie).
- Rouges :
  - « pas encore relié » pour les métiers des licences et BUT neufs (8) : levés par la relecture ;
  - les deux CPGE littéraires reçoivent la chaîne des voies scientifiques (B212).
- Pré-existants : sigles (« BUT GEII », « hypokhâgne »..., B194), mentions inconnues de `metiers`.

## 5. Base L3 : taille et latence

`mesures/recherches_base_l3.json` (script `mesurer_recherches.py`, mêmes appels que la mesure de P1, médiane de 5) :
- domaine éco des licences à Paris 333,7 ms (P1 : 275,3) ;
- santé en Bretagne 256,1 ms (204,7) ;
- `trouver_formation` « BTS management commercial opérationnel » 171,6 ms (57,1) ;
- licences à Lyon 3,6 ms (2,2).
Le coût des recherches par domaine est dans `src/v2` (B195). Celui de `trouver_formation` est à mesurer avant la recette
(B218).

## 6. Livrables

| Livrable | Où |
|---|---|
| Licences (mentions), BUT (spécialités), CPGE littéraires rangés par la mécanique L0 ; B182 traité et chiffré | sections 0 et 1, `l3_perimetre.csv` |
| Suites, métiers, insertion : complétude mesurée | section 3 |
| Base construite, contrôles verts avec témoin rouge, dérive par le geste avec attendus avant, faits de P1 et de la v2p inchangés | sections 0 et 2, `attendus_derive_l3.json` |
| Test d'accès, questions de recette | `mesures/ACCES-l3.md`, `QUESTIONS-recette-p1-l3.md` |
| Relecture groupée | `RELECTURE-l3.md`, `relecture/*.csv` |
| BACKLOG | B210 à B219 |

Pour la version P1 de `src/v2` :
- B212 : chaîne des prépas réservée aux voies scientifiques ;
- B215 : lignes de `perimetre.json` et phrase « Enseignement et éducation » ;
- avec B180, B194, B195.

## 7. Recopie de 13645 : les groupes choisis

Matteo a donné le domaine des 27 spécialités ; le groupe NSF est choisi dans `recopier_relectures_13645.py`
(`GROUPES_DONNES`, raison par ligne). Deux lignes où aucun groupe ne colle tout à fait :
- **Analyses biologiques (ANABIOTEC)** : 112 (chimie-biologie, biochimie). Aucun groupe du sous-domaine 21 (agriculture)
  ne décrit l'analyse biologique.
- **Développement et animation de projets territoriaux** : 332 (travail social, lu par InserJeunes). Le groupe 341
  (aménagement du territoire), plus proche, n'a aucune ligne d'affichage.

## 8. Écarts de ma main

- **Registre des contrôles** : `test_controles_domaine` attendait encore deux lots depuis L2. Il est ignoré en CI (base
  absente) et n'avait pas été rejoué en local après l'ajout du lot des masters. Vu ici, corrigé (B219).
- **Recopie de 13645, premier passage** : le script écrivait fichier par fichier, et `regles.csv` (texte libre, 4 à 7
  champs par ligne) a été vidé par l'écriture CSV. Les fichiers déjà écrits ont été remis à leur état d'avant par
  `git checkout` (tous inchangés depuis HEAD avant le script). Le script retient maintenant toutes ses écritures jusqu'à
  la fin, et vérifie les colonnes avant d'écrire ; `regles.csv` est édité à la ligne.
- **Tests sur la base, après la première CI** : deux tests de recopie (`test_couverture_lots12`, `test_metiers`)
  attendaient l'état d'avant 13645 ; la CI de #293 les a montrés rouges, je ne les avais pas rejoués (ils lisent les
  tables par les modules, pas par le nom de fichier, et mon inventaire cherchait les noms). Corrigés, puis tous les tests
  qui lisent ces tables rejoués un par un en local. Huit tests du rendu de `src/v2` restent rouges sur la base L3 et
  verts sur la v2p : non modifiés, inscrits en B219 pour la version P1.
- **Disque** : `test_domaines` et `test_socle_debouches` écrivent 6,5 et 7,1 Go de basetemp. Lancés un par un et
  vidés aussitôt ; le disque est descendu à 13 Go juste après la suppression, puis remonté à 20 Go (la place se libère
  avec retard).
