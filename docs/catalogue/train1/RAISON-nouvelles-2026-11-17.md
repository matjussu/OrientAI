# Train 1 : raison des chiffres de page publique des nouvelles (17/11/2026)

Décision de Jarvis du 17/11 (ordre 2026-11-16-1340), après la revue des 20 fiches, faite APRÈS le banc et le juge (aucune
construction pendant le juge). Pas de rejeu du banc : aucune valeur lue par Claire ne change, seules des raisons de
chiffres absents (preuve ci-dessous).

## Ce qui change

Sur une formation **nouvelle au catalogue 2026** (absente du catalogue de 2025), un chiffre de session 2025 d'une page
publique Parcoursup disait « page publique non relevée » : vrai mais trompeur, il n'a jamais existé. Il dit désormais :
« formation nouvelle au catalogue 2026 : pas encore de session, donc pas de chiffres de candidats ». Une formation « sans
chiffres publiés » (déjà au catalogue 2025) garde la raison du relevé. Code : `raison_page` dans
`src/collect/base_etape_c.py`, levier `ORIENTIA_SABOTAGE_C=page_neuve_non_relevee`.

## Contrôle et témoin

T-CATALOGUE-RAISON (`session_catalogue.controler_raisons`) exige la nouvelle raison sur ces chiffres, et échoue s'il ne
voit aucune nouvelle (preuve sur zéro fiche). Témoin rouge d'abord, sur la version fautive : la base du banc
(22f16f78ce20) rend **7 024 fautes**. La base refaite passe tous les contrôles.

## Diff de la base (avant 22f16f78ce20 / d0a98214c9a7, après 989775fc3c26 / fcf7540265c2)

Toutes les tables identiques, empreinte par table, sauf `valeur` ; `valeur` hors colonne `raison` identique (1 176 804
lignes). Lignes changées : 7 024, sur **878 fiches**, toutes de `page_publique_parcoursup`, session 2025, de « page
publique non relevée » vers la nouvelle raison, 878 par champ : candidats_ont_postule, candidats_classes,
candidats_ont_pu_recevoir_une_proposition, candidats_ont_choisi_d_integrer, repartition_admis_bac_general,
repartition_admis_bac_techno, repartition_admis_bac_pro, repartition_admis_autres.

Sortie complète : `DIFF-raisons-2026-11-17.txt` (même dossier). Base : `~/projets/_orientai-ref/train1-2026-11-17-raisons/`,
locale jusqu'au go de Matteo. Empreinte de base mise à jour dans `ATTENDU_V2W` et `docs/prod/empreintes_attendues.json` ;
démarrage à blanc de la v2w hors réseau sur cette base : vert.

## Reste, non traité ici

- La ligne « Filières où candidater : non indiqué sur la fiche Parcoursup (page publique non relevée) » d'une nouvelle est
  un texte de l'outil, pas une valeur : inchangée.
- `tests/test_metiers.py` : 3 échecs (`test_seul_ce_qui_est_relu_est_lisible`, sabotages `metier_decision_orpheline` et
  `metier_salaire_suspect_non_relu`), à l'identique sur la base du banc et sur la base refaite : antérieurs à ce
  changement, sans lien avec lui (comptes de la vague métiers).
