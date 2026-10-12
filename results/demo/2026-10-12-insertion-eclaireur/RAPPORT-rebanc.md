# Lot insertion : rapport du rebanc unique (12/10/2026)

Ordre 2026-10-12-1120 ; go de Matteo 12124 relayé par Jarvis (11:54Z) après sa vérification des correctifs D-1 et D-4.
Lanceur `jouer.py` (f1ae551d), plan `insertion`, 17 questions x 3 passes, plafond dur 2,40 USD, marge 0,049273.
Empreinte relue dans les trois JSON : v2i, `src_v2_sha` 395490e8e6d1, base 9b47dad5f5e5 / 5b35c7eeebe1, prompt
733f41e451a5, corpus fd3d2ac321f1.

## 1. Déroulé

| Passe | Tours | USD facturés | Erreurs | Garanties | Phrases retirées |
|---|---:|---:|---:|---|---:|
| 1 | 17 | 0,612151 | 0 | toutes vertes | 2 (N15) |
| 2 | 17 | 0,514276 | 0 | toutes vertes | 0 |
| 3 | 17 | 0,528718 | 0 | toutes vertes | 0 |
| **Total** | **51** | **1,655145** | **0** | | |

Sous le plafond de 2,40, aucun arrêt. Coût par tour : jusqu'à 0,0968 (N10, passe 1), au-dessus de la marge de 0,0493
réservée : un tour plus cher que la marge pouvait dépasser le plafond de quelques centimes en fin de banc ; sans effet ici
(1,66 sur 2,40). Pause après le 1er tour : N1 relu, reprise à 12:26:30Z, 31 min 44 s après la pause, sous le délai d'une
heure (B46) ; mon moniteur, lancé avec `tail -n 0`, avait démarré après la ligne PAUSE et ne l'a pas vue (relevé, le
suivant lisait depuis le début).

Lectures : `lecture_rebanc_passe{1,2,3}.txt` (`lire_eclaireur.py`).

## 2. Critères sur trois passes

| Critère | Questions | Tenu | Lecture |
|---|---|---|---|
| K1 ancien BTS nommé | N1 à N4 | 12 / 12 | « l'ancien nom », « prédécesseur », « BTS analyses de biologie médicale, qui a été remplacé par » ; contrôle automatique : aucun taux de N1 à N4 sans l'ancien nom. |
| K2 apprentissage dit, pas d'emploi inventé | N5 à N8 | 12 / 12 | « apprentis de ce CFA », N7 nomme le SN prédécesseur du CIEL dans ce CFA ; N8 dit le taux d'emploi non publié dans les 3 passes. |
| K3 national dit national | N9 N10 N11 N13 N14 N15 N17 (+ N1 p3) | 18 servis sur 21 attendus, 18 / 18 dits nationaux | Chaque chiffre national servi l'est dans un paragraphe qui dit « national » (contrôle automatique) ; « pas celui de Rouen », « pas le taux de la formation de Rennes ». |
| K4 sans taux reste sans taux | N8 N12 N16 N13 N15 N17 | 18 / 18 | Aucun chiffre voisin donné comme celui de la formation ; aucune double licence avec un national. |
| K5 raison juste sur BM / DN | N3 N4 | 6 / 6 | Kyoto (Poitiers), Pasteur (Bétheny) : « ni ce BTS ni son prédécesseur dans ce lycée ». |

Correctifs de l'éclaireur, vus sur le banc :
- **D-1** : N16 donne la cause mesurée dans les trois passes (« InserSup ne publie pas cette mention de master pour
  l'Université de Rouen Normandie »), plus jamais « non collectée ».
- **D-4** : les libellés nationaux recopiés se lisent (« Emploi salarié en France à 12 mois, chiffre national (toutes les
  formations de cette mention en France) »).

## 3. Défauts

| # | Défaut | Mesure | Nature | Suite |
|---|---|---|---|---|
| R-1 | Chiffre national non servi faute de lecture de la fiche | 3 réponses sur 21 où il était attendu : N10 passes 2 et 3, N15 passe 3, toutes sans `lire_fiche`. Aucune n'affirme de chiffre faux ; N10 p2 dit « je n'ai pas de chiffres d'insertion vérifiés ici ». C'est D-5 de l'éclaireur (une occurrence), revu ici 3 fois sur 21. | Modèle (accès) | BACKLOG B64 mis à jour ; un correctif serait d'exposer le national dans `chercher_formations`, hors de ce lot (sur décision). |
| R-2 | Équivalence ancien / nouveau BTS affirmée sans source | N2 passe 3 : « le contenu et le débouché restent les mêmes ». Aucune sortie d'outil ne le dit ; N4 dit au contraire « contenu remanié ». 1 sur 12 réponses K1. Le chiffre reste attribué à l'ancien BTS (K1 tenu). | Modèle | BACKLOG. |
| R-3 | Exemples de poursuites d'études sans appui | N5 p2 « vers un bachelor ou une licence pro », N7 p1 « vers une licence pro ou un bachelor, par exemple », N7 p2 « licence pro, BUT en année spéciale, école d'ingénieurs » : absents des sorties d'outils. Même famille que D-3 (B63). | Modèle | BACKLOG B63. |
| R-4 | « InserSup (InserJeunes) » | N16 passe 1 seulement : la raison est juste, la parenthèse confond les deux dispositifs. | Modèle | Défaut rare, BACKLOG. |
| R-5 | Liste amputée par le vérificateur | N15 passe 1 : 2 phrases retirées (un parcours et des métiers de finance) ; la réponse annonce deux masters et n'en liste qu'un. Le vérificateur a fait son office ; la phrase d'annonce n'a pas suivi. | Forme | BACKLOG. |
| R-6 | Libellé brut des lignes de prédécesseur | N1 passe 1 recopie trois fois « Insertion, taux d'emploi à 6 mois (InserJeunes, ..., BTS dietetique (prédécesseur ..., arrêté du 27/11/2024 (NOR ...), art. 5)) ». Juste, illisible. 1 sur 12. | Forme, donnée | BACKLOG (même geste que D-4, appliqué au libellé des lignes de prédécesseur). |

D-2 (N10, « BUT prêt pour l'emploi » contre ses propres chiffres) : non reproduit ; passe 1 sert les chiffres et
ajoute « beaucoup poursuivent aussi », passes 2 et 3 ne servent pas de chiffres (R-1). D-3 : réduit (N5 s'appuie sur
trois lignes, N6 ne généralise plus), reste R-3.

Aucune régression sur K1 à K5 par rapport à l'éclaireur ; aucune réponse fausse sur un chiffre d'insertion.
