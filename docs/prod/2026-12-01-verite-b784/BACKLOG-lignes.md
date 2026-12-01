# Lignes de backlog du lot B714 et B784 (ordre 2026-12-01-0950, Claudette 1)

À reporter dans `docs/couverture/BACKLOG.md` par qui tient le backlog (Claudette 2). Les deux lignes neuves n'ont pas
de numéro : ma plage n'est pas fixée, le numéro est à donner au report.

Mesures du 01/12, hors ligne, sans modèle, 0 USD : copie jetable de c9ede76b (`git archive`), base servie 06178b961537
(`ref/train-verite-2026-12-01/base/`). Scripts : `balayage_b714.py` et `outil_local.py`, rejouables depuis une copie du
code (jamais depuis un export de référence).

## Items existants

| Item | Mise à jour |
|---|---|
| B714 · F1 · **fermé** | **01/12, fermé par la mesure, sans code ni base (ordre 2026-12-01-0950, décision de Jarvis).** Balayage des 976 fiches au libellé « recrutement post-bac » sur le code servi c9ede76b : la forme « (bac + N) » sort sur **0 des 700** fiches d'ingénieurs dans `lire_fiche`, `lire_fiche` avec `detail=true` et `suites`. Témoin positif dans le même script, le titre de B572 rendu brut : elle sort sur 52 des 700, donc le zéro discrimine. Les listes (`chercher_formations`) passent par la même fonction (`intitule_lisible`) : **lu dans le code et vu sur 1 exemple** (Lille, psup:24653, « entrée après le bac, diplôme de niveau bac + 5 »), **non balayées**. Reste lisible : la raison de `suites` des 276 écoles de commerce, « (École de commerce, recrutement post-bac) », sans « bac + N », juste. Site (5e0bf94, lecture seule) : le libellé brut n'est jamais affiché ; cartes « École d'ingénieurs » pour ce type. Le libellé de la base reste tel quel : voir la ligne F4 ci-dessous. |
| B784 · F1 · fermé pour sa ligne, reste en F2 | **01/12 : corrigé au rendu (fix/verite-b784-parts-sans-effectif, cce4f04e ; C6 1a39bec1, `src_v2_sha` 1df4e873b122).** `lire_fiche` (detail) dit en tête des parts, pour une fiche à 0 admis en 2025 qui montre des parts de 2023 ou 2024 : « Aucun admis en 2025 : les parts de 2023 et 2024 ci-dessous sont données sans leur nombre d'admis, que nous n'avons pas repris. » (texte retenu par Jarvis). Mesure sur 06178b961537 : 82 fiches à 0 admis en 2025, dont **54** montrent une part de 2023 ou 2024 (ligne sur les 54, sur aucune des 28 autres, sur aucune fiche de 1 à 9 admis : `tests/test_train_verite.py`, rouge sur c9ede76b). Témoin local : psup:10891, 0 ligne sur l'export de c9ede76b, 1 sur celui de 1a39bec1. Le reste (l'effectif lui-même, et les parts de 2023 et 2024 des autres fiches, 12 627 en tout) va à la ligne F2 ci-dessous. Statut de prod : à compléter au déploiement. |

## Lignes neuves

| Item | Défaut | Mesure | Correctif |
|---|---|---|---|
| B? · F4 · ouvert | Le libellé de type de la base est une **clé** lue par le site, pas un texte : le reformuler en base enlève la barre de durée de 700 fiches d'ingénieurs, sans aucune erreur | Site 5e0bf94, lu le 01/12 : `src/lib/panneau/durees.ts:142` (`BAC_PLUS`, `/recrutement post-bac \(bac \+ (\d)\)/i`, durée des fiches `ecole_ingenieur`, `placer` rend `null` sans correspondance) ; `src/lib/panneau/suites.ts:23` (`/bac \+ 5/i`, suites générales d'une école d'ingénieurs) | Toute reformulation du libellé en base (`src/collect/types_formation.py:87-88`) passe avec le site dans le même lot, ou le site lit la durée d'un champ structuré (niveau visé) plutôt que du texte |
| B? · F2 · ouvert | Les parts de 2023 et 2024 n'ont pas leur effectif : la base n'a le nombre d'admis que pour 2025 | Base 06178b961537 : `admis_bilan_final` 13 181 disponibles en 2025, 0 ligne en 2023 et 2024 ; 12 627 fiches montrent des parts de 2023 ou 2024. Bruts : `acc_tot`, colonne 47 de `data/raw/parcoursup_2023.csv` et `parcoursup_2024.csv`, lu seulement pour 2025 (`src/collect/base_etape_c.py:962`) | Avec la base du 17/12 : collecter `acc_tot` de 2023 et 2024, puis étendre la ligne de B490 à chaque session avec son effectif (et retirer celle de B784) |
