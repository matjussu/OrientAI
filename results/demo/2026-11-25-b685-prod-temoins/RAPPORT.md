# B685 en prod : geste et témoins du 25/11/2026

Ordre 2026-11-24-1805. Procédure : `docs/fiabilite/b685/PROCEDURE-prod.md`. Phrase de Matteo tapée dans le terminal de
Claudette 2 le 25/11 vers 08h21 : « J'autorise Claudette 2 à mettre en prod B685 : passer la PR #356 en prête et la
fusionner à sa tête vérifiée, déployer le commit de la fusion avec la commande railway up de la procédure si Railway
saute le déploiement, et jouer les témoins jusqu'à 0,10 USD. »

## Avant le geste (08h21 à 08h36)

| fait | valeur |
|---|---|
| tête de #356 | c575c4fa, égale à l'origine ; PR fusionnable, dépôt PRIVATE |
| main | 1bced85a (#357, docs et résultats de B589 seulement, 0 ligne de code) ; fusion sans conflit |
| `/health` | v2 ok, `src_v2_sha` ce6cfdaf490a, cerveau mistral avec secours scaleway, `silence_s` null, `mistral_cle` ok |
| déploiement actif (ancre) | c51888e4 (B589) |
| disque C: | 16 682 Mo |
| `gh pr checks 356` | « pytest deterministe (bloquant) » en fail en 2 s, annotation « The job was not started because recent account payments have failed » (CI aveugle jusqu'au 01/12) |

Le check rouge a été remonté en `merge-blocked` à Jarvis, puis la question posée à Matteo dans le terminal : réponse
**« Fusionner »**, la suite locale complète verte sur 64554de8 (passe 3, `~/projets/_orientai-ref/suite685-b685-2026-11-24/`)
en tenant lieu. Geste reporté après 08h35, hors de la fenêtre du canary.

## Le geste

1. 08h36 : `gh pr ready 356`, puis relecture de la tête, des checks et de main (inchangés), puis
   `gh pr merge 356 --merge --match-head-commit c575c4fa…` : fusion **21a18aa8** (contient #357 et B685 ;
   `src_v2_sha` ce6cfdaf490a par `git archive`).
2. Railway : **SKIPPED** (43939c35), comme attendu.
3. 08h37 : `railway up` depuis `git archive` de 21a18aa8 (témoins avant envoi : `src_v2_sha` ce6cfdaf490a,
   `src/api/flux_mistral.py` présent, `TransportFluxMistral` branché dans `src/api/v2.py`).
4. 08h38 : déploiement **ec99a5ef SUCCESS**.

## Témoins

1. `/health` (`health.json`) : v2 ok, v2w, `src_v2_sha` ce6cfdaf490a, base 6c6761484548, prompt b76f2e49189e ; cerveau
   actif mistral, **`silence_s` 15**, **`debit`** = `{"jetons_s": 20.0, "fenetre_s": 20.0, "caracteres_min": 1548,
   "reel": {"jetons_s": 10.0, "fenetre_s": 60.0, "caracteres_min": 2322}}`, secours scaleway (`silence_s` 15),
   anomalie et levier nuls ; `mistral_cle` ok.
2. Canary local (`scripts/prod/canary_health.py`) : **VERT**, empreintes conformes.
3. Un tour réel (`temoins_prod_b685.py`, copie du lanceur du 24/11 adaptée à B685 ; `tours.json`) : « Est-ce que la
   licence de droit à Lyon 3 est sélective ? », 08h39, **VERT**, 7,7 s, 0,048 USD au tarif plein (majorant),
   **0,024 USD facturé** (ligne de journal). Ligne de journal du tour (`railway logs`, déploiement ec99a5ef) : 3 appels
   au cerveau, tous Mistral, sans échec, chacun avec **`premier_octet_s`** (0,663, 0,604, 0,631 s), que seul
   `TransportFluxMistral` écrit : **le chemin en flux sert en prod**. Fenêtres de débit à null (appels de 1 à 2,6 s).
   `/health` conforme après le tour.

Dépense des témoins : 0,048 USD au majorant sur 0,10.

## Ce qui n'est pas témoigné en prod

- La bascule réelle : elle n'a lieu que si Mistral est lent ou muet au moment d'un tour ; prouvée par les tests
  (`tests/api/test_flux_mistral.py`, leviers `silence_mistral_ignore`, `lenteur_ignoree`, `plancher_reel_ignore`,
  `bascule_non_collante`).
- Un appel long (plus de 20 s actives) jugé par les fenêtres en prod : à relever dans la surveillance (B706).

## Retour arrière (non joué)

Revert de 21a18aa8 sur main, PR, fusion sur go, puis `railway up` du commit de revert (procédure, section 5). Ancre :
c51888e4 retiré par Railway après le succès d'ec99a5ef, la voie sûre est le revert.

## Surveillance

Elle continue (`docs/prod/PROCEDURE-cerveau-mistral.md`, section 6), avec le comptage à part des bascules pour
lenteur et pour silence (`fenetre_min_car`, `fenetre_reelle_min_car`, B706). Relevé du 24/11 :
`docs/prod/surveillance-cerveau-mistral/2026-11-24.md`.
