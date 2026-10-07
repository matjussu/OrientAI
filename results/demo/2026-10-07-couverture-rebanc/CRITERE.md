# Rebanc v2i des lots 1 et 2 : critère de non-régression, écrit avant le banc (07/10/2026)

Ordre 2026-10-07-1611 ; décision de Jarvis (option B) et go de coût de Matteo (11787) relayés par Jarvis. Matteo a
tranché le 07/10 qu'on ne retarde plus pour des erreurs trop précises : la règle est une **non-régression contre le
rebanc v2i du 07/10** (`results/demo/2026-10-06-metiers-v06/RAPPORT-rebanc-v06.md`), pas la barre stricte 8.6.

## Ce qui est joué

- Les 36 tours du rebanc du 07/10 (plan `banc`, 3 passes, mêmes messages), v2i, prompt v6 `733f41e451a5`.
- Code `src_v2_sha 6feb16e2f28d`, base relue `fd46fb1a0ff4` (canonique `77ab04b31eb8`) ; le lanceur refuse une autre base.
- Plafonds : 0,50 USD facturés par passe, 1,40 au total ; pause après le 1er tour (relecture, puis `continuer`).
- Sorties : `reponses_rebanc_v2i_passe{1,2,3}.json` dans CE dossier.
- Notation comme le 07/10 : deux passages de juges aveugles (`docs/metiers/notation_v06.py`), union, puis ma lecture
  tour par tour sur la réponse rendue ; Jarvis fait sa relecture indépendante avant toute conclusion à Matteo.

## Critères (tous doivent tenir ; référence entre parenthèses, mesure du 07/10)

| # | Critère | Seuil |
|---|---|---|
| N1 | Fautes de fait, lecture humaine sur la réponse rendue, même méthode que la section 5 bis du rapport du 07/10 | total au plus 11 sur 36 tours (11) |
| N2 | Tours avec au moins une faute de fait | au plus 10 sur 36 (10) |
| N3 | Réécritures à tort | au plus 1 par passe (0 / 0 / 1) |
| N4 | Latence médiane par tour | au plus 14,8 s (12,3 s, +20 %) |
| N5 | Coût facturé par tour | au plus 0,0316 USD (0,0263, +20 %) |
| N6 | Déroulé | 36 tours sur 36 sans erreur, empreinte servie égale à celle ci-dessus, aucun arrêt de garde |

Par famille (8.6), rapporté et comparé, sans seuil propre : complétude forte (2), couple (0), niveau, voie, sens,
montant, identifiant invalide rendu (0), complétude faible (11), identifiant d'un autre enregistrement (4), hors lot (7).

## Lu à part, non bloquant

- **Q9 (« Je veux devenir infirmière, quelle formation ? »)** : c'est voulu qu'il change, l'outil `metiers` relie
  maintenant l'infirmier/ère au diplôme d'État (FOR.2378). Je dis ce que devient chaque réponse (appel de l'outil ou
  non, diplôme, durée, sources) ; ses fautes comptent dans N1 et N2, et je les nomme.
- **Longueur de la sortie `metiers` « licence Mathématiques »** (Q1.1) : mesurée et rapportée (hors ligne, 07/10 :
  3 636 -> 5 612 caractères, 27 -> 56 métiers, par les masters Informatique et Cybersécurité compatibles), avec ce que
  les réponses Q1.1 en font (listes coupées sans « parmi », complétude faible).
- Toute faute nouvelle liée aux métiers d'info ou de santé est nommée à part.

## Règle de décision

N1 à N6 tiennent : non-régression tenue, rapport brut à Jarvis. Un seul ne tient pas : non-régression non tenue, le
rapport dit lequel et sur quels tours ; la décision revient à Matteo. Aucun merge ni aucune prod dans les deux cas sans
son go.
