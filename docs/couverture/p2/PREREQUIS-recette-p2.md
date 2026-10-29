# Prérequis de la recette P2 (v2s) : état au 29/10/2026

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
| 5 | Témoins figés re-tirés (B246), suite complète, CI | en cours | B246 fait (`BACKLOG`, B246 P2) ; suite du 29/10 : 255 fichiers, puis rejeux (`mesures/suite_p2_*.txt`) ; défauts trouvés et corrigés : B270, B272, B273, pages du CRPE ; restent `test_domaines` et `test_socle_debouches` (tour), `test_visite_de_la_base` (décision), CI |
| 6 | Test d'accès P2 sur la base finale | fait | 0 rouge neuf, 72 non rouges, 27 pré-existants (`mesures/ACCES-p2-final.txt`) |
| 7 | Empreintes sur `git archive`, image qui démarre | empreintes faites ; image après la recette de Claudette 2 | `src_v2_sha` d015182226b2, base 7bcdbbe0b031 / bff60f1cff1c, corpus db0b7fe0e6fb, prompt v8 (`git archive` de b6c7d000, commit 9f3f0f48) ; `docker build` et `/health` au tour |
| 8 | Questions figées, relues par Jarvis | validées par Jarvis (29/10), à présenter à Matteo | `QUESTIONS-eclaireur-p2.md` (30 tours : 15 L4, 7 témoins, 8 neuves) |
