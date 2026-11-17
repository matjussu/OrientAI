# Train 1 : référence de dérive réécrite (geste T-DERIVE du 17/11/2026)

Geste nommé `--ecrire-reference-derive` (B137, décision de Matteo 13521), fait le 17/11 après lecture du diff, accord de
Jarvis (ordre 2026-11-16-1340). Rien ne touche la prod : la base promue reste locale jusqu'au go de Matteo pour le train.

- Base lue avant le geste : `~/projets/_orientai-ref/train1-2026-11-17/`, fichier 4fe599536e37 (refusée par le seul
  T-DERIVE). Base promue : fichier 22f16f78ce20, empreinte canonique d0a98214c9a7, 34 895 formations, 52 641 faits ;
  tous les contrôles verts.
- Référence d'avant : 41 230 faits. **Aucune valeur de la référence n'a changé** (le seul défaut était la couverture).

## Faits neufs : 11 674, tous expliqués

| Famille | Source, indicateur | Faits |
|---|---|---|
| V2, insertion des licences pro (1 019 fiches) | insersup : taux_emploi_salarie_fr (3 horizons), effectif_sortants, salaire_median_net, taux_emploi_stable, effectif_poursuivants | 3 057, 1 019, 1 019, 1 019, 554 |
| V2, inscrits SISE | sise_diplomes_2024_25 : inscrits_lp, inscrits_m2 | 1 088, 181 |
| Vague métiers (Claudette 1) | onisep_ideo_fiches_metiers : formations_min_non_reliees_onisep, salaire_debutant_onisep, marche_travail_onisep, niveau_acces_metier, voie_acces_metier ; rome_4_0_v61 : competences_metier | 902, 885, 852, 417, 280, 335 |
| Catalogue 2026 | inserjeunes_cfa_bts et inserjeunes_bts : taux_emploi, taux_poursuite_etudes | 66 |

Contrôle des 66 faits InserJeunes : leurs 22 portées ne servent qu'à des fiches neuves du catalogue 2026 (vérifié dans la
base du train contre `session_catalogue_2026.ids.json`).

## Faits disparus : 263

InserJeunes (CFA et BTS) 249, InserSup 14, sur 85 portées. Contrôle : dans la base servie (2e86c1b31161), chacune de ces
85 portées ne servait qu'à des fiches sorties du catalogue 2026 (`ids_sortis`), et aucune n'est plus reliée dans la base
du train.

## Défaut latent trouvé au geste

La première promotion d'une base V2 a planté à l'export (`KeyError « univ »` dans `identifiant_deduit`) : un chiffre SISE
porte son propre identifiant, et aucune règle de déduction n'existait pour l'espace `univ`. Corrigé (identifiant gardé
tel quel), avec son test ; la promotion a été refaite.
