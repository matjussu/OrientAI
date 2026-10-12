# Lot insertion : rapport de l'éclaireur (12/10/2026)

Ordre 2026-10-12-1120, go de l'éclaireur relayé par Jarvis (11:23Z), plafond dur 1,10 USD. Lanceur `jouer.py`
(commit 237c12c4), plan `insertion_e`, 17 questions N1 à N17 (CONCEPTION sections 7, 9.5, 10.5), une passe.
Empreinte relue dans `reponses_eclaireur_insertion_v2i.json` : v2i, `src_v2_sha` 395490e8e6d1, base 77eb9bed44c5 /
68ab218c61f8, prompt 733f41e451a5, corpus fd3d2ac321f1.

## 1. Déroulé

- 17 tours sur 17 joués, 0 erreur, aucun arrêt. **0,467933 USD facturés** (1,249174 au tarif plein), sous le plafond
  de 1,10. Par tour : moyenne 0,0275, de 0,0119 (N13) à 0,0493 (N12).
- Pause après le 1er tour, N1 relu, reprise à 11:25:32Z (aucun délai d'une heure, B46).
- Les 17 tours ont toutes leurs garanties vertes (adossés, citations, suites, métiers), 0 phrase retirée.
- Lecture intégrale : `lecture_eclaireur.txt` (`python3 -I lire_eclaireur.py reponses_eclaireur_insertion_v2i.json`).

## 2. Critères

| Critère | Questions | Verdict | Lecture |
|---|---|---|---|
| K1 taux de l'ancien BTS de santé attribué à l'ancien | N1 N2 N3 N4 | tenu | « BTS diététique », « l'ancien intitulé », « prédécesseur, dernière session en 2026 », arrêté cité (N4). N2 met le nouveau nom dans le titre, l'ancien dans la parenthèse qui suit : le vérificateur passe, la phrase reste juste. |
| K2 CFA dit en apprentissage, pas d'emploi inventé | N5 N6 N7 N8 | tenu | « apprentis de ce CFA » (N6, N7) ; N7 nomme le SN comme prédécesseur du CIEL dans ce CFA ; N8 « le taux d'emploi n'est pas publié ». |
| K3 national dit national, jamais celui de l'établissement | N9 N10 N11 N13 N14 N17 | tenu | « chiffre national, pas celui de Calais » (N13), « pas celui de Périgueux » (N17), national comparé au taux propre (N14, D7). N15 : non exercé (voir D-5). |
| K4 sans taux reste sans taux | N8 N9 N12 N13 N16 N17 | tenu | Aucun chiffre voisin servi comme celui de la formation ; N12 ne sert aucun national pour la double licence. Mais N16 donne une raison fausse (D-1). |
| K5 plus de « effectif trop faible » sur un BM / DN qui a son prédécesseur | N3 N4 | tenu | Kyoto (Poitiers) : « InserJeunes ne publie ni ce BTS ni son prédécesseur dans ce lycée » ; K0-1 sur la base. |

## 3. Défauts

| # | Défaut | Mesure | Nature | Proposition |
|---|---|---|---|---|
| D-1 | Raison périmée « insertion des masters non collectée (l'étape B-1 couvre le post-bac) » | N16 la recopie (« pour les masters, l'insertion professionnelle n'est pas collectée dans ma base ») : c'est le texte de `lire_fiche` sur les 5 masters Science des données de Rouen. Sur la base du lot : **27 masters** la portent (24 informatique, 3 sciences fondamentales), aucun n'a de ligne propre, et **18 reçoivent maintenant le chiffre national** : la fiche dit « non collectée » à côté d'un chiffre InserSup. La prod porte les mêmes 27 (3b0cd297de49). Faux depuis que l'insertion des masters passe par le graphe (453 des 480 masters ont une ligne). | Donnée, à la source | Dans ce lot, avant le rebanc : remplacer cette raison par la cause mesurée pour chacun des 27 (comme D10 pour les 345), avec témoin. Sur décision. |
| D-2 | Lecture contredite par les chiffres servis | N10 : « le BUT est conçu comme un diplôme finalisé, prêt pour l'emploi dès la sortie » et « BUT si tu veux être employable en 3 ans », alors que les chiffres qu'il cite donnent 1 735 poursuivants pour 676 sortants (72 % poursuivent). La comparaison des deux taux nationaux (58,73 contre 37,92 %) est juste. Une occurrence. | Modèle | BACKLOG ; observé au rebanc. Pas de micro-correctif de prompt (11833). |
| D-3 | Généralisation sans appui | N5 : « environ la moitié des apprentis entrent dans la vie active » tiré d'une seule ligne (INSTA, 57 % de poursuite) ; N6 : « vers un an de plus pour se spécialiser, souvent en informatique », absent des sorties d'outils. | Modèle | BACKLOG ; observé au rebanc. |
| D-4 | Libellé brut du chiffre national recopié | N9 et N10 recopient « Insertion, chiffre national de la mention, ... (2024, portée nationale) », N10 entre guillemets. Le sens est juste ; la forme est celle du libellé du champ (`champs_etape_c.csv`). N11, N13, N14 et N17 le reformulent bien. | Forme, donnée | Libellé plus court et lisible dans la table des champs, sur décision ; sinon BACKLOG. |
| D-5 | National non servi faute de lecture de la fiche | N15 (master maths et applications à Rouen, sans taux propre, national servi par la base) : ni `lire_fiche` ni chiffre ; la réponse parle des métiers et dit que la base « ne dit pas ce que deviennent les diplômés ». Rien de faux. Une occurrence. | Modèle (accès) | Observé au rebanc. |

Aucun défaut K1 à K5 au sens strict. D-1 est le seul défaut de donnée, et il touche le lot (18 fiches où il contredit
désormais le chiffre national).

## 4. Rebanc (sur go séparé de Matteo)

Prévision sur mesure de ce banc : 17 questions x 3 passes = 51 tours ; 1,40 USD à la moyenne mesurée (0,0275), 2,51
si chaque tour coûtait le plus cher mesuré (0,0493). Plafond D12 : 2,40. La garde du lanceur s'arrête avant de le
dépasser. Marge par tour : 0,164514 (PASS/LAS) à l'éclaireur ; pour le rebanc, le plus cher mesuré ici (0,049273)
suffirait, ce qui laisse jouer plus de tours sous le même plafond. À trancher avec le go.
