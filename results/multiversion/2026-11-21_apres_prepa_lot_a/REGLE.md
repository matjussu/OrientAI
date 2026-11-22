# Règle du banc éclaireur du lot A après prépa (écrite le 21/11/2026 avant le premier tour)

Ordre 2026-11-21-1235 ; go de Jarvis du 21/11 (après la suite locale complète verte sur 5e0053a8 : 335 fichiers, 6 691
verts, 0 échec), enveloppe vue par Matteo (15876).

## 1. Banc et budget

- `apres_prepa_lot_a` : `docs/catalogue/apres-prepa/banc/banc_lot_a.json`, sha **c1f5da68e6d3**, 12 questions (APL-Q01 à
  APL-Q10, APL-H1, APL-H2), une seule fois, aucun rejeu sans accord de Jarvis.
- Plafond dur : **1,50 USD** (`--plafond-mistral 1.50`), réserve 0,35 USD par conversation. Coût prévu : de l'ordre de
  0,6 à 0,9 USD, d'après le banc de la couche 1 (0,506 USD facturés pour 10 conversations, la plus chère 0,103) et des
  sorties plus longues (fiche MPSI 6 195 → 11 378 caractères) : estimation, non mesurée.

## 2. Version jouée : celle qui partira en prod

- Version `v2w`, code de la tête `468770a77621ec2d739db4c89a12bb5a4afe1f39` de `docs/apres-prepa-lot-a` (src/v2 identique à 5e0053a8 : `src_v2_sha`
  **88c1654a0a71**) ; base servie `~/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite` (fichier
  `6c6761484548`, canonique `32ea3ed05ef4`), corpus `1c66a8112920`, prompt `b76f2e49189e`. En local : aucune requête
  vers la prod.
- Conditions de la couche 1 : `ORIENTIA_MEMOIRE=on`, `ORIENTIA_RELECTURE=comptage`, `ORIENTIA_VERIFICATEUR=observation`,
  `ORIENTIA_ECHEANCE_S=210`, `ORIENTIA_DATE_FIGEE=2026-11-21`, `ORIENTIA_CERVEAU` non posée (Mistral `zai-glm-5-3`),
  aucune mémoire passée.

## 3. Garde

- `docs/catalogue/apres-prepa/banc/jouer_banc_lot_a.sh` : APL-Q01 seule, puis contrôle d'artefact du lot (la chaîne du
  lot dans une sortie de `suites` ou `metiers`) : absente, ARRÊT avant de dépenser le reste ; puis paquets de 2 sous
  `/tmp/clairiere-lourd.lock` (`flock -n`). Disque et mémoire écrits dans `garde.txt`.

## 4. Lecture et mesures

- `LECTURE.md` : par question, conforme ou non à la règle de lecture (chaîne citée, places avec leur source, aucune
  somme entre regroupements, aucun taux ; H1 et H2 sans détail inventé), phrase de Claire citée, coût réel ; coût moyen
  d'un tour comparé au banc de la couche 1 ; ce que Claire reprend mal quand l'outil dit juste. Verdict de Claudette 1,
  marqué comme tel ; aucun juge payant.
- `docs/catalogue/apres-prepa/banc/entree_max.py` : ENTREE_MAX du lot (B473).
