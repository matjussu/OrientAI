# Couverture : backlog relevé pendant les lots 1 et 2 (07/10/2026), rien de fait

Chaque ligne porte sa mesure ou dit qu'elle n'en a pas. Ordre 2026-10-07-1611 ; état et mesures du lot :
`ETAT-lots-1-2.md`.

## Relevé pendant le lot

| # | Sujet | Mesure | Proposition |
|---|---|---|---|
| B1 | **Étape CAPES NSI pour les formations info** (Jarvis, 07/10) | 63 formations hors maths (licences Informatique, double Économie-Informatique) atteignent l'étape « CAPES de mathématiques » par la ligne L1 (`*licences_fil`, 11546) et aucune étape NSI : trompeur par omission pour un élève d'informatique. Compte : `RELECTURE-lots-1-2.md`, section 6. | Relever l'étape CAPES NSI sur devenirenseignant.gouv.fr (extrait, page archivée), ligne d'étape relue par Matteo ; décider avant la prod si l'étape maths reste montrée seule (`PROCEDURE-prod-lots-1-2.md`, prérequis 2). |
| B2 | Correction de l'état des lieux : BTS SIO non renommé | Relevé de Jarvis (07/10, `sources-info-sante-2026-10-07/`) : le BTS SIO garde son nom ; « Services numériques aux organisations » (RNCP41844) est un certificat de spécialisation de niveau 4, pas le BTS. | Corriger l'hypothèse « SIO -> SNO » du lot 4 avant d'en écrire la conception. |
| B3 | Validation des règles du fil bornée au périmètre des maths | Mesuré le 07/10 : 281 insertions de masters info et 10 secondes mentions sont `propose` (colonne `perimetre` de `regles_relues_fil.csv`). | Relecture de Matteo (sections 3 et 4 de la liste) ; si elle passe, ajouter `info` au périmètre des deux lignes, avec son message. |
| B4 | Mentions de licence atteintes seulement par une seconde mention `propose` | 7 liens métier de `dn:licence:DROIT` (3 de plus par `rncp_vise` ; diff de lien entre 8403a226d37b et fd3bd2fd7032) existaient sur 8403a226d37b et ne sont plus construits : la mention n'est atteinte que par les secondes mentions des doubles info, désormais à relire. | Rien à faire : ils reviennent à la reconstruction si Matteo valide ces secondes mentions ; alors ils seront `propose` et à relire comme mention neuve. |
| B5 | Témoin UAI : 69 formations de santé | Annexe de `RELECTURE-lots-1-2.md` : motif calculé : 29 même établissement probable, 18 autre établissement de la commune, 15 action dans le département seulement, 7 sans aucune action Idéo de la FOR dans le département (`relecture/annexe_ecarts_uai.csv`). | Lire les fiches « à lire » ; le témoin reste un témoin (décision de Jarvis du 07/10). |
| B6 | FOR.2378 liée à l'ancienne fiche RNCP de l'infirmier | Export Idéo-Formations du 15/09/2026 : FOR.2378 pointe RNCP39923 ; la réingénierie (arrêté du 20/02/2026) crée RNCP42589 au 01/09/2026. | Rien à changer dans la base (le lien passe par la FOR, pas par le RNCP) ; à rejouer au prochain export Idéo. |
| B7 | Insertion des formations de santé | Aucun dispositif officiel d'open data pour les diplômes d'État, certificats et DTS (relevé de Jarvis, 07/10 : InserSup sans DE de santé) ; BTS de santé dans InserJeunes. | Critère I « non applicable » écrit pour les DE, CC et DTS ; BTS de santé au lot insertion. |
| B8 | Instrument de test réseau coupé | `unshare -rn` laisse `lo` éteint : 4 tests de `test_fumee_v2` tombent en `ConnectError` (mesure du 07/10) ; verts avec `ip link set lo up`. | Écrire la commande complète dans le CLAUDE.md du dépôt (section 5) au prochain passage. |
| B9 | Liste de relecture : critère « à trancher » des masters | Le critère de nom marquait la plupart des métiers des masters (première version de la liste, 07/10) ; remplacé par R1 (sous bac + 2) pour licences et masters. | Si Matteo veut un autre critère pour les masters, l'écrire avant la prochaine liste. |
| B10 | Forme de la sortie `metiers` d'une licence quand ses masters compatibles portent beaucoup de métiers (option C, Jarvis 07/10) | Hors ligne, appels du banc du 07/10, base de prod contre base relue : « licence Mathématiques » 3 636 -> 5 612 caractères, 27 -> 56 métiers (masters Informatique et Cybersécurité compatibles, relus en 11784) ; la v0.4 avait raccourci une sortie de 6 094 caractères. | Décision de Matteo si le rebanc montre un problème (par ex. métiers limités par master, « appelle metiers avec le master »). |
| B11 | Libellé de `metiers` quand un nom n'est pas exact | Rebanc du 07/10 soir, P3 Q8.1 : la sortie pour « ingénieur » écrit « Métiers reliés dont le nom contient ces mots » devant actuaire, cryptologue, data scientist (la recherche passe par les synonymes de la table des noms) ; la réponse en tire « 13 autres métiers dont le nom contient ingénieur ». | Écrire « dont le nom ou un synonyme contient ces mots » (`src/v2/metiers.py`, NOM_NON_EXACT), sur go. |
| B12 | Étape PASS/LAS vers le DE infirmier | Rebanc du 07/10 soir, P3 Q9.1 : « étudiants en PASS ou LAS -> 2e année » quand l'arrêté (art. 19, II) leur ouvre le 2e semestre de la 1re année. | À suivre au lot PASS/LAS (lot 6) ; aucune ligne de l'outil ne porte cette étape aujourd'hui. |

## Lots 3 à 8 de l'état des lieux

Recopiés de `~/projets/_orientai-ref/couverture-2026-10-07/LOTS-et-definition.md` (Jarvis, 07/10, base de prod
`c44cb994d85e`, mesures de départ dans `c5_out.txt` du même dossier), avec les précisions de Jarvis du 07/10 au soir.

| Lot | Périmètre et mesure de départ | Effort (Jarvis) | État |
|---|---|---|---|
| 3 | Masters info, mention existante + métiers par FOR : 300 fiches, ~50 métiers (42 à créer) | moyenne | **fait dans ce lot** (inclus sur décision de Jarvis) : 319 masters info avec un métier une fois relus ; alias MIAGE à relire |
| 4 | BUT et BTS info + BUT SD : 615 fiches (BTS SIO 416, 83 CIEL et autres, BUT 101), métiers Onisep 4 à 17 par type ; parcours absent des fiches | moyenne | à faire ; hypothèse SIO -> SNO fausse (B2) |
| 5 | Insertion : 163 licences maths, 305 masters et 76 BUT info sans taux ; 244 BTS info en apprentissage (InserJeunes CFA absent de la base) | moyenne | à faire ; les 281 masters info rattachés ici attendent la relecture (B3) |
| 6 | PASS/LAS : étape MMOPK -> DE -> DES -> métiers, rattachée à « licence avec bloc santé » (réforme 2027) ; 800 fiches, ~30 à 57 métiers | forte | à faire |
| 7 | CPGE/CUPGE : étape école d'ingénieurs ; 178 fiches principales (+41 MP2I en secondaire) ; aucune liste officielle de destinations ; source candidate SCEI stat2025 (intégrés par école) | forte | à faire |
| 8 | Écoles, bachelors, « autre », titres pro : 127 fiches ; jointure Idéo-Actions par UAI bruitée, FOR des titres pro | forte | à faire |

Écart de départ (même fichier) : info 9 / 1 112 complètes (0,8 %), santé 0 / 1 440 ; après ce lot, état relu simulé :
info 26,9 % complètes et 36,0 % avec un métier, santé 38,6 % et 44,4 % (`ETAT-lots-1-2.md`).
