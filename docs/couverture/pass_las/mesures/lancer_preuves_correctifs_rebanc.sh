#!/bin/bash
# Preuves finales des correctifs du rebanc : rejeu des sorties d'outils (K6 du rebanc), rejeu du vérificateur sur les
# 75 tours, lecture des effectifs dans les archives ; code avant (8f2b3dd8) et code final (a54ed096), base du lot.
set -euo pipefail
P=/tmp/claude-1000/-home-matteo-linux-projets/c23a7211-6da7-439a-a41a-8d7f4672fd5c/scratchpad/preuves
B2=/tmp/claude-1000/-home-matteo-linux-projets/c23a7211-6da7-439a-a41a-8d7f4672fd5c/scratchpad/b2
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
    env -u MISTRAL_API_KEY "$PY" -I "$B2/b2_rebanc.py" "$P/$n" "$BASE" "${REP[@]}" > "$P/verif_$n.json"
    env -u MISTRAL_API_KEY "$PY" -I "$B2/b2_extraire.py" "$P/$n" "$WT" > "$P/archives_$n.json"
done
echo fini
