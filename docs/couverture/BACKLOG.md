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

## Lots 3 à 8 de l'état des lieux

Définis dans l'état des lieux de Jarvis (vault), pas dans ce dépôt : demandés à Jarvis le 07/10, à recopier ici avec leur
mesure de départ.
