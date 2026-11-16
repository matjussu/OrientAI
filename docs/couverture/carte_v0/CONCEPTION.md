# Carte de couverture v0 : conception

Ordre 2026-11-16-1135 (Jarvis, décisions de Matteo 15518 et 15527). Claudette 2, 16/11/2026.
Lecture et mesure seulement : aucun geste de prod, aucun tour payant, aucune collecte de site d'établissement.
Règle 13 : chaque chiffre cite le script et l'entrée qui le produisent ; ce qui n'est pas mesuré s'écrit « supposé ».

## 1. Ce qu'on mesure

La base mesurée est celle **servie** : `base_sha_fichier 2e86c1b31161`, relu sur `/health` le 16/11 à 11h40 Paris (v2w)
et recalculé sur le fichier local `data/processed/base_etape_c.sqlite` (sha256 `2e86c1b31161...`, identique).

« Ce que Claire sait » = cette base **plus** les fichiers à plat lus par le moteur (`src/v2/*_chaine.json`,
`prepas_scei_2025.json`, `metiers_*.json`). La base seule sous-estime les chaînes de procédure (prépas, santé, droit,
IEP, écoles d'art, travail social), qui vivent dans ces fichiers.

Questions, une par livrable de l'ordre :

| | Question | Script | Sortie |
|---|---|---|---|
| Q1 | Que sait la base, par famille de formation (insertion, salaire, poursuite, poursuite nommée, métier, métier précis) ? | `mesures/mesure_base.py` | `mesures/mesure_base.json` |
| Q2 | Le supérieur recensé par les sources ouvertes, contre la base, trou par trou | `mesures/compare_onisep.py` (+ RNCP, SISE, listes visa/grade/CTI : section 3) | `mesures/compare_onisep.json` |
| Q3 | Mesure par public (lycéen, licence, master, prépa vers grandes écoles, admissions parallèles, écoles reconnues, alternance) | `mesures/mesure_publics.py` | `mesures/mesure_publics.json` |
| Q4 | Métiers, dans les deux sens, salaires, perspectives | `mesures/mesure_metiers.py` | `mesures/mesure_metiers.json` |
| Q5 | Banc de 30 questions joué à sec | `banc_a_sec/` | `banc_a_sec/RESULTATS.md` |
| Q6 | Règle de collecte des sites d'établissements | | `REGLE-collecte-sites.md` |
| Q7 | Plan chiffré des vagues | | `PLAN-vagues.md` |

## 2. Méthode de rapprochement (Q2) et son témoin

Une action de formation Onisep est « en base » si la base a une fiche de la **même famille** au **même code UAI** ;
pour les licences et masters, à défaut, de la même mention dans le même département. Ce rapprochement **surestime** la
couverture (une fiche suffit pour couvrir toutes les actions de la même famille au même UAI) ; c'est une borne haute
au grain de l'établissement, pas un compte de fiches.

Témoin, mesuré le 16/11 : les familles que la base porte en entier depuis Parcoursup sortent à 94 % (BTS), 95 % (BUT),
97 % (CPGE). Le rapprochement par UAI seul sortait 7 % sur les masters alors que la base porte les 8 167 parcours de
MonMaster : l'UAI d'Onisep est celui de la composante, celui de MonMaster celui de l'université. D'où le second
rapprochement par (département, mention), qui remonte les masters à 78 % et les licences à 79 % (mêmes taux sur la version du 20/10). Le reste mêle des
écarts de nommage et de vrais manques : **à relire sur échantillon** avant d'être écrit comme un manque (section 5).

## 3. Sources

Bruts locaux :

| Source | Fichier | Date | sha256 (12) |
|---|---|---|---|
| Onisep Idéo-actions de formation du supérieur (référence de la carte) | `_orientai-ref/carte-v0-2026-11-16/bruts/ideo_es_2026-10-20.csv` (28 499 actions) | version du 20/10/2026, téléchargée le 16/11 | `a0aa9c8070aa` |
| Onisep, version précédente (relecture d'échantillon seulement) | `~/projets/OrientIA/data/raw/onisep/ideo_actions_es.csv` (28 588 actions) | téléchargé le 23/09/2026 | `8be533eb71b0` |
| Catalogue Parcoursup 2026 | `_orientai-ref/carte-v0-2026-11-16/bruts/carto_2026.csv` | relu par l'API le 16/11 | `72592af36ee4` |
| Onisep Idéo-fiches métiers | `_orientai-ref/metiers/bruts-2026-10-05/onisep_ideo_fiches_metiers.zip` (XML du 15/09/2026) | 05/10 | voir `mesure_metiers.json` |
| RNCP, export France compétences | `.../rncp_export_fiches_csv_2026-10-05.zip` (CSV du 04/10/2026) | 05/10 | idem |
| ROME 4.0 v61 | `.../rome_RefRomeCsv_v61.zip` (publié le 15/06/2026) | 05/10 | idem |

Sources à lire ou télécharger (licence et identifiant relus par l'API avant usage) : SISE (grain diplôme x
établissement x niveau), listes ministère (visa, grade, CTI, EESPIG), CGE, DARES Métiers 2030 (déjà en
`data/processed/`, non branché à la base), InserSup, Céreq, Apec. Résultat de la recherche : section 3 du rapport.

## 4. Publics (Q3)

Définitions écrites avant de compter :

- **lycéen** : fiches Parcoursup (espaces `psup`, `psup_app`), ce que la base sert déjà ;
- **licence L1 à L3** : entrées en L1 (Parcoursup), mais aussi L2, L3 et licence professionnelle (hors Parcoursup) ;
- **master M1 et M2** : M1 (MonMaster) et entrées en M2 (hors MonMaster) ;
- **prépa vers grandes écoles** : CPGE, et ce que la base sait des écoles visées (banques, écoles, places) ;
- **admissions parallèles** : écoles de commerce et d'ingénieurs après bac+2 ou bac+3 (AST, passerelles, concours) ;
- **écoles reconnues** : diplôme visé, grade de licence ou master, CTI, titre RNCP (décision 15527 : seulement elles,
  niveau affiché) ;
- **alternance** : fiches en apprentissage, et ce qu'on en sait (rythme, insertion).

## 5. Ce qui se relit à la main avant d'être écrit

- 20 actions Onisep « hors base » tirées au hasard dans les familles licence et master : vrai manque ou défaut de
  rapprochement. Tant que ce n'est pas fait, le manque des licences et masters s'écrit « au plus ».
- 10 métiers Onisep sans action en base : la formation requise existe-t-elle vraiment hors de la base ?

## 6. Banc à sec (Q5)

30 questions d'étudiants du supérieur et de questions métiers, écrites **avant** d'être jouées. Pour chacune, on
cherche dans la base et dans les fichiers à plat la donnée qui répondrait, sans modèle : **oui** (le fait est là et
atteignable), **partiel** (une partie, ou au niveau national seulement), **non**. On note où le fait manque et quelle
source le porterait. Aucun appel au moteur, aucun tour payant.
