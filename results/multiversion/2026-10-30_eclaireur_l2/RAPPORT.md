# Éclaireur L2 : rapport (30/10/2026, Claudette 2)

Go de Matteo 13880. Joué le 30/10 de 13h17 à ~14h05 Paris, chez Scaleway, base du gel v2t (2c614d46a01f / 4be6b21b9e9d),
corpus feb4fb4806ed, prompt v10, échéance de banc 600 s, date figée au 2026-10-13. A = v2t (racine d17bbda9, `src_v2_sha`
ac7688dd9627) ; B = v2u (feat/vitesse-lot3, bec08e16eade). Témoins de démarrage verts (`temoins_demarrage.jsonl`).

## Déroulé

- 12 conversations, 15 tours par bras, 0 erreur, `jouer.sh` rc 0 (`jouer.log`).
- Contrôle commun d'artefacts « complet » après chacune des 24 conversations jouées ; garde 402 et garde L2 de présence
  (f193ad65) passées partout.
- 1re conversation V-INF-13 : réécriture pour chiffres seuls sur les deux bras dès le 1er tour ; B porte
  `reecriture_effort` = « none » et l'effort « none » dans l'appel ; A aucun effort ; appels appariés 4/4.
- Dépense : 4,58 USD au registre (`budget.json`), plafond 8,00 ; A 2,44 USD, B 2,14 USD (coût du lanceur).

## Critères (`lire_eclaireur.py lire`, `lecture.json`)

| | A (v2t) | B (v2u) | critère | verdict |
|---|---|---|---|---|
| C1 : réécritures pour chiffres seuls, temps normalisé médian | 6 réécritures, 19,91 s | 6 réécritures, 6,60 s | B ≤ 0,5 × A | tient |
| C2 : tours avec relevés restants à la vérification finale | 0 | 0 | B ≤ A + 1 | tient |
| C3 : phrases retirées par le nettoyage | 3 | 5 | B ≤ A + 2 | tient, À LA LIMITE |
| C4 : `</think>` servi, erreurs dues à `reasoning_effort` | 0, 0 | 0, 0 | 0 et 0 | tient |
| C5 : lecture par Jarvis de V-SAN-04.1, V-MAT-02.1, V-INF-05.1 | | | pas de perte de fond | À LIRE (`C5_reponses.md`) |

## Relevés sans décider

- Temps normalisé du tour : médiane A 52,2 s, B 59,3 s ; p90 120 s sur les deux (plafonné) ; 2 échéances simulées à
  120 s sur chaque bras (V-INF-05.0 et 05.1). L'effet de B305 n'est pas simulé ici (non calculé).
- La médiane du tour n'est PAS un critère de cet éclaireur et ne baisse pas sur cet échantillon : les réécritures ne
  tombent pas sur les mêmes tours d'un bras à l'autre (B réécrit sur V-SAN-04.1, V-SAN-15.0, V-MAT-02.0, V-MAT-02.1 où A
  ne réécrit pas ; A sur V-INF-05.0, V-INF-16.0, V-MAT-15.0 où B ne réécrit pas). Écart de 7 s, sous la borne haute du
  bruit par tour (22,2 s, B318). C'est ce que C1 isole : le temps d'UNE réécriture.
- Coût médian par tour : A 0,130 USD, B 0,135 USD ; coût total B -12 %.
- Réécritures aux autres causes : 1 par bras (V-INF-05.1, absences + chiffres, garde sa réflexion sur les deux).
- C5 : des trois réponses choisies avant le jeu sur leur sujet, une seule a vraiment exercé L2 (V-MAT-02.1). V-SAN-04.1
  et V-INF-05.1 n'ont pas réécrit pour chiffres seuls en B : leurs écarts avec A ne sont pas attribuables à L2.
- Observation, hors critère (B340) : lignes de sources écrites par le modèle sans lien, fusionnées avec le bloc du code,
  dont deux titres en double sur V-SAN-04.1 : 3 réponses en B (V-SAN-04.1, V-MAT-02.0, V-MAT-09.0), 0 en A. Une seule
  des trois a exercé L2 (V-MAT-02.0) : non attribuable à L2 sur cet échantillon, à suivre au banc commun (D-contrôles).
- Observation pour C5 : la CVEC (105 €) est citée dans 3 réponses de A et 2 de B ; elle manque à B sur V-MAT-02.1 (prix
  non demandé) et V-INF-05.1 (prix sur 5 ans demandé ; tour sans L2). A cite un tarif EPITA (30 260 €, bac+3, 2024) que
  B dit ne pas avoir trouvé dans les 8 fiches lues.

## Verdict

C1 à C4 tiennent ; le verdict attend C5 (Jarvis). Rien de joué au-delà de cet éclaireur : L3 sur go de Jarvis.
