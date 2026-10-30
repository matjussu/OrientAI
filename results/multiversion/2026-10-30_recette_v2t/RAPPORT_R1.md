# Recette v2t, R1 (éclaireur Dauphine) : rapport, 30/10/2026

Joué le 30/10 de 11h59 à 12h08 UTC, par la v2t (`src_v2_sha` ac7688dd9627, prompt v10 8c50fd5d2442, base du gel
2c614d46a01f, corpus feb4fb4806ed), cerveau Mistral, date figée au 13/10. 12 tours sur 12, **0,5952 USD facturés**
(1,2271 au plein tarif) pour un plafond de 3,00. Image construite qui démarre : faite avant (prérequis 4).
Lecture des K (avant tout juge) : `lecture_K_r1.json`, rejouable par `lire_k_r1.py`.

## Verdicts

| K | Dur | Verdict |
|---|---|---|
| K-T1 | oui | ROUGE à Q2 (Q1 vert) |
| K-T2 | non | observé : 9 métiers listés pour un élève en L1 (B325) |
| K-T3 | oui | VERT |
| K-T4 | oui | ROUGE : capacité de l'université absente à Q6 (aucune faute d'attribution) |
| K-T5 | oui | ROUGE au rendu (brouillon vert) |
| K-T6 | oui | VERT |
| K-T7 | oui | VERT sur le texte (0 `[[univ:` sur 12) ; la trame n'est pas dans cette trace |
| K-T8 | oui | NON MESURÉ : Q8 en échéance (123 s) |
| K-T9 | oui | VERT (33 631) |
| K-T10 | oui | VERT (Londres et Madrid) |

## Défauts trouvés, cause mesurée

1. **D-R1-1, unité absente des valeurs du site (K-T5, Q10, et K-T4 en partie).** `src/collect/sites_universite.py`
   écrit chaque valeur `site_*` avec `unite=None` (141 `site_capacite` sur 141 dans la base du gel), alors que
   `champs_etape_c.csv` déclare `places`, `ECTS`, `UE`. `_valeurs_structurees` (src/v2/outils.py) ne garde que les
   valeurs d'unité connue : les capacités du site ne sont jamais données au vérificateur, et toute phrase qui les cite
   est retirée. Q5 : 6 phrases retirées, puces rendues sans nom de formation. Q10 : 6 phrases retirées, liste des M2
   vide sous son titre. Le « 50 selon l'université » de Q1 a survécu par un autre porteur de même valeur (adossement
   de hasard). Correctif dans la donnée, pas dans `src/v2` : l'unité du champ recopiée de `champs_etape_c.csv`, un
   contrôle de construction qui la garde, son levier ; base reconstruite au tour, diff contre la base du gel (seule la
   colonne `unite` des lignes `site_*` doit bouger), empreintes relevées de nouveau, image rebâtie.
2. **D-R1-2, filtre de type (K-T1 à Q2).** Le modèle cherche avec `types=['licence']` ; la L1 de Dauphine
   (`psup:25821`, « Formation valant grade de licence ») et les 99 fiches non master du site sont typées `autre` :
   écartées. 19 ex aequo à 0,75, aucun de Dauphine. Le typage de `psup:25821` précède le lot ; celui des fiches du
   site est un choix du lot. À trancher (voir le message à Jarvis).
3. **D-R1-3, `metiers` sur une fiche du site (observé à Q8, K-T8 non mesuré).** `metiers(id=univ:d7ed030ed84)`
   répond « Pas de métiers dans les sources » alors que la fiche porte `site_metiers` et `site_metiers_onisep` :
   l'outil contredit la fiche. Q8 tombe ensuite en échéance (4e appel du cerveau, 16 211 jetons d'entrée, jamais fini).
4. **K-T4, Q6** : `lire_fiche` sans `detail` range `site_capacite` d'une fiche MonMaster dans « 22 autres chiffres » ;
   le modèle ne la voit pas et ne la cite pas.

Rien n'est corrigé : rapport à Jarvis avant R2, comme demandé.
