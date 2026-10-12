#!/bin/bash
# Preuves des correctifs du rebanc (B47, S6, F-HSAN-02) : rejeu des sorties d'outils, rejeu du vérificateur sur les
# 75 tours, lecture des effectifs dans les archives ; code avant (8f2b3dd8) et code final (a54ed096), base du lot.
#
#     unshare -rn bash lancer_preuves_correctifs_rebanc.sh <dossier_de_travail>
#
# <dossier_de_travail>/avant et <dossier_de_travail>/apres : `git archive 8f2b3dd8` et `git archive a54ed096`, avec
# data/processed et les bruts de data/raw (hors git) liés en lecture depuis le worktree. Sorties dans <dossier_de_travail> ;
# puis classer_correctifs_rebanc.py et comparer_b47_archives.py. Le rejeu avant redonne à l'octet les tours de
# rejeu_rebanc_k6_d3d02d57d1fa.json (67093969).
set -euo pipefail
P=${1:?dossier de travail}
WT=/home/matteo_linux/projets/OrientIA-wt-metiers
R=$WT/results/demo/2026-10-10-pass-las-eclaireur
M=$WT/docs/couverture/pass_las/mesures
BASE=/home/matteo_linux/projets/_orientai-ref/pass-las-2026-10-10/bases/base_lot_38c6f29d2d17.sqlite
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
REP=("$R/reponses_rebanc_pass_las_v2i_passe1.json" "$R/reponses_rebanc_pass_las_v2i_passe2.json"
     "$R/reponses_rebanc_pass_las_v2i_passe3.json")
ip link set lo up
for n in avant apres; do
    cd "$P/$n"
    env -u MISTRAL_API_KEY "$PY" -I "$M/rejeu_rebanc_k6.py" "$P/$n" "$BASE" "$P/outils_$n.json" "${REP[@]}" | tail -1
    env -u MISTRAL_API_KEY "$PY" -I "$M/b47_verificateur_rebanc.py" "$P/$n" "$BASE" "${REP[@]}" > "$P/verif_$n.json"
    env -u MISTRAL_API_KEY "$PY" -I "$M/b47_effectifs_archives.py" "$P/$n" "$WT" > "$P/archives_$n.json"
done
echo fini
