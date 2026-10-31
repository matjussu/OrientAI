# Recette v2t (lot Dauphine et F1) : rapport, 30/10/2026

Ordre 2026-10-30-0840, avenant F1 (Matteo 13851). Règle : `REGLE.md` (validée par Jarvis à 11h55, copie finale `ed013c4f`,
avenant R3 `3702c248`). Cerveau Mistral (`zai-glm-5-3`), date figée au 13/10. Version jugée : `src_v2_sha` f9853139b994,
prompt v10 8c50fd5d2442, base 2e86c1b31161 (canonique 47892be34907), corpus feb4fb4806ed ; image `orientia-v2t:d94d9ffb`.

## Verdict proposé : NON CONCLUANT sur D1b seul (zone grise de la règle : Matteo tranche)

Tous les points durs sont tenus sauf D1b, à **-0,089** après la lecture du rejeu, dans la zone « jusqu'à -0,14 non
concluant ». Rien n'est en échec.

| Point | Résultat | Où |
|---|---|---|
| K-T1, K-T3 à K-T10 (durs) | **verts** (R1bis ; R2 pour K-T3 et K-T7) | `lecture_K_r1bis.json`, `lecture_K_r2.json` |
| K-T2 (observé) | B325 reste (métiers pour un L1), hors lot | idem |
| D2, D2bis, D3, D4, D5, D6, D7, D9 | tenus | `CONTROLES_R2.md` |
| D8 | non tenu au banc (13 contre 6), **non imputable** au rejeu R3 (4 contre 5 sur 25 tours, éco 1 contre 1) | `rejeu_r3.json` |
| D1a | non tenu au premier passage (5 contre 3, l'écart = secours vides d'échéance) ; **tenu** après R3 (1 contre 1) | `rapport_d1_v2t.json`, `rapport_d1_v2t_r3.json` |
| D1b | -0,241 au premier passage (-0,063 sur les 63 tours sans échéance) ; **-0,089 après R3 : non concluant** | idem |
| Dérive du juge | aucune (v2s 4,13 rejugée contre 4,12 en P2 ; 4,17 après substitution) | idem |

Sur les 25 tours de R3 seuls, « références » v2t moins v2s : -0,16 ; la v2t y garde 2 secours vides d'échéance
(V-INF-18.0, V-SAN-11.0), la v2s aucun. Au premier passage, les 2 erreurs de fait v2t étaient hors lot (V-SAN-11.1 : erreur
du modèle sur une recherche par commune, B335 ; V-SAN-15.0 : faux positif du juge sur des cartes figées antérieures au lot
insertion, avec une omission réelle du prédécesseur, B17) ; leurs rejeux R3 n'en portent pas.

## Ce que la recette a corrigé (R1, avec tests et leviers)

D-R1-1 (unités des valeurs du site : le vérificateur retirait les capacités du site), D-R1-2 (types=licence accepte les
fiches qui disent « grade de licence », +27, toutes de Dauphine), D-R1-3 (`metiers` sur une fiche du site rend ses métiers
cités par l'université), K-T4 (capacité du site dans l'essentiel). Base reconstruite, diff contre le gel : seule la
colonne `unite` de 504 lignes `site_*` change. Suite complète : 5 213 réussis, 0 rouge. `RAPPORT_R1.md`.

## Dépense

R1 1,1790 + R2 6,2088 + R3 4,7001 = **12,0879 USD** sur 16,50 (plafond accordé : 12,89). Juge : abonnement, 0 USD.
Incident d'outil pendant le premier passage du juge (réinstallation automatique de Claude Code, lot 027, reprise sans
rejugement) : `D1_AVANT_DECISION.md`.

## À signaler à Matteo

- D1b non concluant (-0,089) : à trancher. La baisse se concentre sur les tours où Mistral a pendu aujourd'hui ; sur les
  63 tours sans échéance au premier passage, -0,063.
- Au BACKLOG : B334 (compte des fiches du site non adossé), B335 (« la seule » après une recherche par commune).
- Prod : procédure v2t à écrire (modèle `PROCEDURE-prod-v2s.md`) ; rien n'est déployé sans go.
