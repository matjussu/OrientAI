# 4. Prépas de commerce : les 23 programmes, leurs places et la fiche citée

Code : <git archive>/src/v2/prepas.py ; base `/home/matteo_linux/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` ; SCEI 2026 ; graines (20261121, 20261122). Produit par docs/catalogue/apres-prepa/lot-a/sorties_relecture.py.


À relire contre `data/reference/v3b_places_2026.csv` (ligne `n` du document du ministère des places 2026) et les fiches citées (`lire_fiche`). Colonne « fiches L3 » : fiches d'entrée après prépa qui portent la ligne `n`.

| Banque | n | Programme (nœud) | Places du nœud | Fiches L3 | Lignes « prépa » de la banque portées par ces fiches |
|---|---|---|---|---|---|
| concours:bce | 1 | Audencia Business School Nantes (programme grande école) | 525 | univ:e3c8c7905e9, univ:e4d377b4651 | BCE 525 |
| concours:bce | 2 | Brest Business School (BBS) (programme grande école) | 20 | univ:e596894be72 | BCE 20 |
| concours:bce | 3 | BSB (ESC Dijon- Bourgogne) (programme grande école) | 200 | univ:e1acb0f8fb1, univ:e2b5fb8e8d2 | BCE 200 |
| concours:bce | 4 | EDHEC Business School (programme grande école) | 490 | univ:e27cb85d56d | BCE 490 |
| concours:bce | 6 | emlyon Business School (programme grande école) | 525 | univ:eb5378a7065 | BCE, ECG+ECT 525 |
| concours:bce | 7 | Clermont School of Business (programme grande école) | 60 | univ:ef185526a77 | BCE (campus Clermont) 40 |
| concours:bce | 8 | ESCP Business School (programme grande école) | 430 | univ:e41ab321f58 | BCE 430 |
| concours:bce | 9 | ESSEC (programme grande école) | 445 | univ:e503246ef39 | BCE 445 |
| concours:bce | 10 | EXCELIA Business School (programme grande école) | 50 | (aucune) |  |
| concours:bce | 11 | GEM - Grenoble Ecole de Management (programme grande école) | 545 | univ:e120b3587cf, univ:ed86f091850 | BCE 545 |
| concours:bce | 12 | HEC Paris (programme grande école) | 415 | univ:ea14baf1a08 | BCE 415 |
| concours:bce | 13 | ICN Business School (programme grande école) | 100 | univ:e2ce9d04063, univ:e4086abc145 | BCE 100 |
| concours:bce | 14 | INSEEC Grande Ecole | 55 | univ:e0911f92e22, univ:e726cc285ae, univ:eb1be19dec0 | BCE 55 |
| concours:bce | 15 | Institut Mines-Télécom Business School Diplôme d’études supérieures de gestion (PGE) | 45 | univ:e14d552cad3 | BCE 45 |
| concours:bce | 16 | ISC Paris Grande Ecole (programme grande école) | 30 | univ:e249c9cdc02, univ:ec3ddb313b5 | BCE 30 |
| concours:bce | 17 | SCBS - South Champagne Business School (Troyes) | 20 | univ:e15ab80c1f1 | BCE 20 |
| concours:bce | 18 | SKEMA Business School (programme grande école) | 565 | univ:e072e499cd7, univ:ec240f2f386 | BCE 565 |
| concours:bce | 19 | Toulouse Business School (TBS Education) (programme grande école) | 360 | univ:e3ce794685a | BCE 360 |
| concours:ecricome_prepa | 20 | EM Strasbourg (programme grande école) | 120 | (aucune) |  |
| concours:ecricome_prepa | 21 | KEDGE Business School (programme grande école) | 560 | univ:e391539bea1, univ:eaa84bfaa69 | ECRICOME PREPA 560 |
| concours:ecricome_prepa | 22 | Montpellier Business School (MBS School of Businessà Montpellier et Paris (programme grande école) | 285 | univ:e69447c887a | ECRICOME PREPA 285 |
| concours:ecricome_prepa | 23 | NEOMA Business School (programme grande école - Reims & Rouen) | 705 | univ:e29ccc5fee7, univ:eb009eaa144 | ECRICOME PREPA 705 |
| concours:ecricome_prepa | 24 | Rennes School of Business (ESC Rennes) (programme grande école) | 300 | univ:e9693264a56 | ECRICOME PREPA 300 |

Désaccords nœud/fiches (contrôle) : [('concours:bce', 7, 60, 40)]

Phrase du ministère citée (page des CPGE, l. 19) :

> La filière économique et commerciale prépare aux concours des écoles supérieures de commerce et de management (groupes BCE et Ecricome), ainsi que des écoles normales supérieures de Paris-Saclay (concours Économie et gestion, dit D2) et de Rennes (concours Droit – économie, dit D1). Outre les voies D1 et D2 qui conduisent aux ENS, cette filière en comporte deux autres : une voie générale (ECG), qui offre quatre parcours possibles, et une voie technologique (ECT).

