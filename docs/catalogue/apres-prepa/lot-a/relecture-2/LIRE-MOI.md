# Lot A après prépa : dossier de contre-relecture (retouches du 21/11)

Mêmes fichiers que `../relecture/`, produits par `../sorties_relecture.py` sur un `git archive` de la tête `4bd06843` et
la base servie (`6c6761484548`), hors ligne. Les constats d'origine sont dans
`~/projets/_orientai-ref/apres-prepa-lot-a-2026-11-21/constats/R1.md` à `R4.md`. Sources : celles de `../relecture/LIRE-MOI.md`.

| Constat | Mécanisme retouché | Où le voir | Test et levier (`tests/test_prepas_lot_a.py`) |
|---|---|---|---|
| B1 (R1 B1, R2 C1) agrégats G2E gardés | totaux écartés sur la classe `tdAvecBarreNoireEnBas` de la page, plus sur le libellé ; contrôle par le gras et par la somme de chaque bloc | `02_agregats.md` (BCPST : 13 écartés, dont les 2 en minuscule ; contrôle élargi à 0) ; `03_lignes_et_places.md`, totaux (BCPST G2E : 23 lignes, 258 places) | `test_aucune_ligne_gardee_n_est_un_total`, levier `scei_agregats_par_libelle` |
| B2 (R4 B1) places étoilées attribuées à la 2e année | une ligne interfilière dit « (n places partagées) » ; la légende dit qu'elles ne sont pas réservées à la 2e année ; gabarit du libellé à reprendre pour ce cas ; plus d'étoile (fin du double sens avec les classes étoilées, R4 C1) | `03bis_banque_complete.md` (PC, Polytech Inter-Filière ; TPC, CESI) | `test_places_interfilieres_marquees_et_hors_des_totaux`, levier `prepa_places_partagees_attribuees` |
| B3 (R4 B2) « pas de MP, PSI sur place (elle se fait alors...) » | « présentes : ... Absentes de ce lycée : ... », rien au-delà du MESR ; servi en prod sur 165 fiches avant le lot (42 avec deux absentes), mesure du 21/11 | `06_sorties_par_voie.md`, lignes « Dans ce lycée » | `test_lycee_presentes_et_absentes_sans_affirmation_sans_source`, levier `prepa_lycee_phrase_avant` |
| B4 (R2 C5, R4 B3) « ENS (9 ; 99 places) » | chaque ligne porte son concours (total de son bloc, classe `tdAvecBarreNoireAGauche`) ; le résumé dit « regroupement de la page SCEI » et compte écoles à concours propre et concours communs ; la vue d'un regroupement range les écoles par concours. Étendue : 42 regroupements sur 110 réunissent plusieurs concours | `06` (BCPST) ; `03bis` | `test_regroupement_range_ses_ecoles_par_concours`, levier `prepa_banque_sans_concours` |
| C1 (R4 C1, R2 C7) nombres nus, « hors * » | « (n écoles ; p places pour la PC ; k écoles à places partagées) » | `06` | (couvert par B2 et B4) |
| C2 (R4 C2) « Les plus fréquentes » | intégrés en nombre ; pourcentages à partir de 100 intégrés (`SEUIL_PARTS`, règle proposée) ; égalités au 5e rang toutes dites jusqu'à 10 ; « par ligne de SCEI, une école peut avoir plusieurs lignes » | `06` (TPC, TB, MP) | `test_petit_effectif_sans_pourcentage_et_egalites_dites`, levier `prepa_parts_petits_effectifs` |
| C3 (R4 C3) liste coupée à 60 | plus de coupe (la plus grande banque a 115 lignes) ; une liste identique à celle d'une 2e année précédente y renvoie | `03bis` (PC, Polytech : 115 lignes) | `test_liste_identique_renvoie_a_la_precedente`, levier `prepa_listes_repetees` |
| C4 (R2 C2, C3, C4) | libellé ou concours qui énumère des 2e années sans celle de la page : « [le libellé de SCEI ne nomme pas la TSI] » (6 lignes, toutes en TSI) ; doublons de libellé : rangés sous leur concours (cycle international de Centrale en MP) ; noms et abréviations dits « de SCEI, que la page ne définit pas » | `06` (TSI) ; `03` (colonne « Concours ») | `test_libelle_qui_ne_nomme_pas_la_filiere_est_dit` |
| C5 (R2 C6) « None » | intégrés vides laissés vides (fichier de relecture seulement ; Claire ne l'a jamais reçu) | `03` | - |
| C6 (R1 m2, R4 C4) citations | TSI, TPC : art. 11 cité (« première et seconde années »), art. 10 en contexte ; TB : page du ministère, art. 15 en contexte ; MP2I, PCSI : la phrase de l'affectation qui porte le sujet de « Elle » ; arrêté nommé en clair | `01_table_voies.md`, `06` | `test_citations_portent_ce_qu_elles_affirment` ; source falsifiée : `test_levier_source_falsifiee_arrete_la_construction` |
| C7 (R3 C1 à C5) commerce | (a) Clermont : « 60 places tous campus, dont 40 sur le campus de cette fiche et 20 sur un autre campus, sans fiche » ; (b) toutes les fiches du programme avec leur commune, « places pour toute l'école, tous campus » quand le document le dit ; (c) « sur les 18 programmes dont le document du ministère donne un nombre » ; (d) phrase du ministère avec la suivante (D1 et D2 sont d'autres voies) ; (e) « je n'ai pas de fiche sur son entrée après prépa », plus de « ma base » | `06` (ECG, ECT), `04_commerce.md` | `test_commerce_toutes_les_fiches_et_la_phrase_entiere`, leviers `prepa_commerce_une_fiche`, `prepa_ministere_coupe` |

Contrôle de `02_agregats.md` élargi : lignes gardées en gras, ou dont le libellé commence par concours, banque ou total,
sans tenir compte de la casse : 0 sur les 9 pages.

Ce qui change aussi pour MPSI et MP2I, déjà servies : places et regroupements dans le résumé, ligne du lycée, condition
d'option de la MP2I avec son sujet, arrêté nommé. Tailles (`../mesure_tailles_lot_a.json`) : plus longue sortie par
fiche MPSI 9 999 caractères (6 195 sur main) ; plus longue de toutes, PTSI avec « Concours POLYTECH », 14 133.
