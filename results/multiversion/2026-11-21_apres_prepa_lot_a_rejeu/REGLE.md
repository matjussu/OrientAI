# Règle du rejeu de Q04 à Q07 du lot A après prépa (écrite le 21/11/2026 avant le premier tour)

Ordre 2026-11-21-1235 ; go de Jarvis du 21/11 (après les retouches du banc éclaireur, la suite locale complète verte sur
701aa07e : 335 fichiers, 6 695 verts, 0 échec).

- Banc `apres_prepa_lot_a` (sha c1f5da68e6d3), questions APL-Q04, APL-Q05, APL-Q06, APL-Q07 seules, une fois, aucun
  rejeu. Plafond **0,35 USD** (`--plafond-mistral 0.35`, réserve 0,15), sur le reste de 1,08 du plafond du lot (banc
  éclaireur : 0,4192 USD facturés). Tag neuf : le banc d'avant reste intact pour l'avant/après.
- Version `v2w`, code de la branche `docs/apres-prepa-lot-a` (src/v2 de 5236f4c6, `src_v2_sha` **48e853905c25**), base
  servie `6c6761484548` en local, mêmes conditions que le banc éclaireur (`REGLE.md` du tag
  `2026-11-21_apres_prepa_lot_a`, section 2). Aucune requête vers la prod.
- Lanceur : `docs/catalogue/apres-prepa/banc/jouer_rejeu_q04_q07.sh` (attend le verrou au lieu de refuser).
- Lecture : ajoutée à `results/multiversion/2026-11-21_apres_prepa_lot_a/LECTURE.md`, avant et après par question,
  contre les erreurs du banc éclaireur (Q04 école attribuée au mauvais regroupement, Q05 D1 et D2 attribués à l'ECG,
  Q06 « 18 écoles », Q07 condition étendue à la MPI).
