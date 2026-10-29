# Prérequis de la recette P2 (v2s) : état au 29/10/2026, 10h50 : tous faits sauf le go de Matteo sur les questions

Ordre 2026-10-28-0840, Claudette 1. Section 1 de `PLAN-recette-p2.md`, point par point, avec la trace de chacun.
0 USD dépensé par Claudette 1 dans le train ; index du corpus calculé par Jarvis le 28/10 (autorisation 13747).
Décision de Jarvis du 29/10 : le vérificateur des chiffres de Claudette 2 n'entre pas dans la v2s (son éclaireur ciblé
tombe sur 2 critères) ; prompt v8 inchangé.

| # | Prérequis | État | Trace |
|---|---|---|---|
| 1 | Relecture P2 recopiée avec son numéro | fait | 13739, `recopier_relecture_13739.py` (28/10) |
| 2 | Table B262 validée, recopiée | fait | `data/reference/domaines/campus_etranger.csv` (28/10) |
| 3 | Base P2 finale, diff table par table | fait | base 7bcdbbe0b031, canonique bff60f1cff1c, 33 547 formations ; diff contre la base du 28/10 (80174b854543, elle-même diffée contre L4) : `champ` (3 lignes, B284) et `meta` seules (`mesures/diff_p2_finale_b284.txt`) |
| 4 | B261 : compte de la fiche, corpus et index | fait | fiche 33 501 = compte de la base (33 261 rangées + 240 « domaine non précisé ») ; corpus db0b7fe0e6fb ; index d75a0d61adc4 |
| 5 | Témoins figés re-tirés (B246), suite complète, CI | fait | suite du 29/10 : 255 fichiers (`mesures/suite_p2_b284.txt`), 30 rouges, tous traités : défauts corrigés B270, B272, B273, pages du CRPE ; comptes re-tirés et cités (B246) ; rejeux verts (`suite_p2_b284_rouges_apres_b270.txt`, `suite_p2_b246.txt`) ; `test_domaines` et `test_socle_debouches` joués un par un sous garde mémoire (`suite_p2_lourds.txt`, relevés `memoire_test_*.log`), verts après re-tirage ; visite verte après B275 (plafond des valeurs sur la mesure P2, décision de Jarvis) ; CI verte sur 36a09ef3 |
| 6 | Test d'accès P2 sur la base finale | fait | 0 rouge neuf, 72 non rouges, 27 pré-existants (`mesures/ACCES-p2-final.txt`) |
| 7 | Empreintes sur `git archive`, image qui démarre | fait | `src_v2_sha` d015182226b2, base 7bcdbbe0b031 / bff60f1cff1c, corpus db0b7fe0e6fb, prompt v8 (`git archive` de b6c7d000, commit 9f3f0f48 ; aucun fichier de `src/v2` changé depuis) ; image orientia-v2s:36a09ef3 : `/health` 9 clés sur 9, refus sur la base d'avant B284 (`mesures/temoin_image_v2s.txt`) |
| 8 | Questions figées, relues par Jarvis | validées par Jarvis (29/10), à présenter à Matteo | `QUESTIONS-eclaireur-p2.md` (30 tours : 15 L4, 7 témoins, 8 neuves) |

## Pour la décision de Matteo

- **Enveloppe** (plan, section 6) : éclaireur ~2,1 USD pour 30 tours (plafond 3,50) ; recette ~10,9 USD (plafonds 13,70) ;
  rejeu ciblé 0 à 3,50 ; total ~13,0 sans rejeu, plafond 20,70 USD. Juge sur abonnement : 0 USD.
- **Ce que la recette compare** : v2s (base P2, 33 547 formations, types du lot L4, B220 à B273) contre la v2r en prod,
  cerveau Mistral, date figée au 13/10 ; vérificateur des chiffres hors v2s.
- **À signaler** : B273 corrige un défaut aussi présent dans la v2r en prod (C5 relevait à tort un master écrit dans la
  voie d'accès citée) ; trois sigles (bim, sti, stl) sortent de la recherche par la règle de B75 sur la base P2.
- **Reportés en P3** : B271 (trace de deux secondes mentions), B274 (« ma base » des textes servis), B275 (découpe de la
  sortie de la visite), B267 (394 fiches « autres »), B268 (métiers des écoles d'ingénieurs).
