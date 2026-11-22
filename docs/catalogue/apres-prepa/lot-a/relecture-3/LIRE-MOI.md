# Lot A après prépa : contrôle ciblé du dernier tour (21/11)

Produit par `../sorties_relecture.py` sur un `git archive` de la tête `595bf570` et la base servie (`6c6761484548`),
hors ligne. Seuls les fichiers touchés sont ici : `01_table_voies.md`, `03bis_banque_complete.md` (avec les vues
ajoutées en fin de fichier) et `06_sorties_par_voie.md`. `02`, `03`, `04` et `05`, regénérés sur la même tête, sont
identiques à ceux de `../relecture-2/` (comparés hors en-tête). Constats d'origine :
`~/projets/_orientai-ref/apres-prepa-lot-a-2026-11-21/constats/apres/`.

| Point du dernier tour | Ce qui change | Où le voir | Test (`tests/test_prepas_lot_a.py`) |
|---|---|---|---|
| 1. Total sous un nom qui ne couvre qu'une partie des lignes (R2 C5, R4 B3) | un regroupement qui réunit plusieurs totaux de concours, ou un total et des lignes sans total, ne reçoit plus de total : « ENS (9 écoles ou voies d'école, sous 2 totaux de concours de la page et 3 sans total ; places : par total, dans le détail du regroupement) » ; la vue donne les places de chaque total | `06` (BCPST, MP...) ; `03bis`, vues ajoutées | `test_regroupement_range_ses_ecoles_par_concours` (« 99 places » absent), levier `prepa_banque_sans_concours` |
| 2. Vues absentes (R4 N2) | ajoutées en fin de `03bis` : BCPST « ENS », MP « Banque CENTRALE-SUPELEC », MPSI avec « Concours POLYTECH » ; le renvoi dit « que la liste de la MP ci-dessus » : la liste visée est dans la même réponse, au-dessus (vérifié par le test) | `03bis`, fin | `test_liste_identique_renvoie_a_la_precedente`, levier `prepa_listes_repetees` |
| 3. Mots (R2 N1, N2, R4 N1) | « écoles ou voies d'école » pour les lignes ; « sous le total « … » » et « sans total de concours sur la page » à la place de « concours propre » et « concours communs » ; « regroupement » défini là où il apparaît (titre d'un bloc de la page) ; « toutes à places partagées » au lieu de « 1 école ; 1 école à places partagées » | `06`, `03bis` | même test que le point 1 |
| 4. Lignes étr. et cycle international dans un total (R2 C3) | plus de total pour ces regroupements ; dans la vue, ces lignes sont nommées une à une (sans total, ou sous « Concours Cycle International Centrale-Supelec MP » avec son total) | `03bis`, MP Centrale-Supélec | - |
| 5. TSI (R4 N3) | « [libellé de SCEI sans la TSI : ouverture à la TSI non établie par la page, à vérifier auprès du concours] », et la même consigne dans le résumé | `06` (TSI) | `test_libelle_qui_ne_nomme_pas_la_filiere_est_dit` |
| 6. Commerce (R3 N1) | « ce document ne sépare pas l'ECG de l'ECT », rien de plus | `06` (ECG, ECT) | `test_commerce_rend_les_places_par_programme_et_la_fiche`, levier `prepa_ect_part_inventee` |
| 7. Petits | « 1 place partagée » ; égalités comptées en entier (TPC : « à égalité : 7 lignes à 2 intégrés ») ; la phrase des places propres n'est imprimée que si la chaîne en montre (R4 N4) ; colonne Article de TB : « page des CPGE du ministère » ; les deux « ENS de Lyon » de MPI : « [deux lignes de ce nom sur la page, que SCEI ne distingue pas] » (la page leur donne deux codes de concours sans nom) | `06`, `03bis`, `01` | `test_petit_effectif_sans_pourcentage_et_egalites_dites` |
| 8. Tirage TB changé à graine égale (R2 N4) | cause : le script de relecture tire les 6 filières avec un seul générateur, dans l'ordre PC, PT, TSI, BCPST, TB, TPC ; la population BCPST passée de 97 à 95 (retouche B1) décale les tirages suivants. Ne touche que le script de relecture : le moteur ne tire rien au hasard (aucun `random` dans `src/v2/prepas.py`, `ecoles.py`, `src/collect/prepas.py`). Non corrigé (changer déplacerait tous les tirages relus) : B629 | - | - |

Backlog versé : B628 (« toute l'école » : marque sur 11 programmes, mention sur 9 ; EDHEC et TBS) et B629 ; B609 remesuré.
Déjà au backlog : Marrakech (B606, B597), EM Normandie (B605), MPSI vers MPI et article 18 (B618), libellés bruts (B619),
commune du lycée (B624).

Tailles (`../mesure_tailles_lot_a.json`, tête `595bf570`, main → lot) : fiche MPSI 6 195 → 11 402 ; plus longue de toutes
14 233 (PTSI, « Concours POLYTECH ») ; PCSI 11 569 ; TSI 5 030 ; TPC 4 294 ; BCPST 4 213 ; TB 3 955 ; ECG 5 228 ; ECT 5 242.
Test d'accès sur la tête : 109 cas, 0 case rouge.
