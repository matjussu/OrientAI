# B72, phase 2 : code et preuves (13/10/2026)

Ordre 2026-10-13-0836, go de Jarvis (B en mécanisme, PHASE1-enrichissement.md). Code : cb5f0957 puis a0f8bc2c (décision de licence) ; empreintes : 8efd5583 puis le commit qui suit a0f8bc2c.
0 USD, aucun modèle appelé. Licence : Matteo accepte les libellés Formacode comme mots de recherche internes, jamais
affichés à l'élève, source citée (12227) ; go de code et de prod (12224).

## Ce qui change

- `src/collect/enrichissement_recherche.py` écrit `src/v2/enrichissement_recherche.json` : 7 groupes (6 Formacode de la
  liste blanche, 1 filière IFSI), 462 fiches par intitulé exact, chaque mot avec sa source (code Formacode, numéro RNCP,
  diplôme national ; ou filière IFSI et 18 établissements portant l'expression). Base inchangée.
- `src/v2/outils.py` : l'index porte les mots ; `chercher_formations` les consulte (garde d'intitulé, et un appel de la
  base par intitulé exact concerné), `trouver_formation` les compte. À rang égal, la correspondance littérale passe
  avant. Sans apport de ces mots, la recherche est celle d'avant à l'octet. Leviers `enrichissement_ignore`,
  `litteral_apres`.

## Preuves

| Preuve | Résultat | Trace |
|---|---|---|
| Tableau d'accès, par la discipline (`chercher_formations`, fiches du diplôme rendues) | orthophonie 19 (+ la licence de préparation en tête), ergothérapie 16 (+ 4 littérales en tête), psychomotricité 20, orthoptie 16, podologie 14, audioprothèse 11 ; « soins infirmiers » et « infirmiers » : 344 trouvées ; tout à 0 sous `enrichissement_ignore` (état de main) | `tests/test_b72_enrichissement.py` |
| V-SAN-06.0, rejeu exact | psup:4591, **psup:28053**, psup:28054 ; sous le levier : psup:4591 seul | idem |
| Faux voisins (« psychologie », « psychologie cognitive », « prévention », « encadrement », « santé », « analyse médicale », « mathématiques », « informatique ») | texte, ids et meta identiques avec et sans les mots ; témoin : le même test rougit sur « psychologie » et « psychologie cognitive » quand une copie jetable ajoute « Psychologie cognitive » à l'audioprothésiste (variante A) | idem |
| Départage littéral | la licence psup:4591 reste rendue, en tête ; les trois instituts nommés « psychomotricité » restent rendus sur « ISRP psychomotricité » ; les deux tests rougissent sous `litteral_apres` | idem |
| Témoins des tests positifs | sous `enrichissement_ignore` posé avant la suite : 10 échecs sur les 10 visés | séance du 13/10 |
| Rejeu des 435 appels archivés, `git archive` de main 0b4bc436 contre la branche | **407 identiques à l'octet, 28 changés, exactement les 28 attendus** (0 changé non attendu, 0 attendu non changé) ; pertes : 3 appels perdent 1 fiche, un master d'informatique qui ne correspondait qu'à « Sorbonne » (contre 6 appels et 8 fiches sans le départage) | `out/rejeu_phase2.txt`, `out/rejeu_main.json`, `out/rejeu_branche.json`, `rejeu_b72.py`, `compare_rejeu_b72.py` |
| `src_v2_sha` | **027528e40667** sur `git archive` de a0f8bc2c (da33297a7aef sur cb5f0957, avant la décision de licence) ; témoin : la même fonction redonne 3a3fc50237e5 sur `git archive` de main 0b4bc436 (la prod) | `src/api/v2.py`, `docs/prod/empreintes_attendues.json` |
| Suite complète, hors ligne | 4 594 réussis, 63 ignorés, **62 échecs, tous antérieurs** : les mêmes 62 échouent sur `git archive` de main avec la même base (62 sur 62) ; cause lue sur un échec par fichier : `data/raw/metiers/onisep_ideo_fiches_metiers.zip` absent de cette copie de travail (tests qui reconstruisent une base) | séance du 13/10 |

Règle rendue au modèle : avant a0f8bc2c, « Formacode du RNCP » apparaissait dans 14 textes d'outil rejoués ; après, 0
(ni « Formacode » ni « RNCP »), le rejeu restant à 407 identiques et 28 changés attendus.

Non fait : pas de lint (ruff absent de l'environnement et de la CI). Les tests sur base sont ignorés en CI (base hors
git) : seuls les 3 tests sans base y tournent.
