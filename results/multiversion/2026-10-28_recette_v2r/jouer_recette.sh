#!/bin/sh
# Recette P1 (REGLE.md de ce dossier, sections 3, 8 et 9) : questions neuves, éco, vertical, lot v2, dans cet ordre,
# chez Mistral, date figée. Arrêt si C: passe sous 15 Go (seuil de Jarvis, 13687) ou si un banc échoue.
# Usage (racine du worktree) : sh results/multiversion/2026-10-28_recette_v2r/jouer_recette.sh
set -eu
TAG=2026-10-28_recette_v2r
T=results/multiversion/$TAG
WT=$(pwd)
disque() {
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc '0-9')
  echo "C: avant $1 : $libre Go"
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: sous 15 Go"; exit 2; fi
}
rr() {
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env ORIENTIA_CERVEAU=mistral \
    ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r ORIENTIA_DATE_FIGEE=2026-10-13 \
    "$@"
}
disque neuves
rr .venv/bin/python -u $T/jouer_neuves.py --version v2r --plan p1_neuves --prefixe recette_neuves --passes 1 --plafond 4.00
disque eco
rr .venv/bin/python -u $T/jouer_eco.py --version v2r --plan recette_eco --prefixe recette_eco --passes 1 --plafond 1.20
disque vertical
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r --banc vertical --tag $TAG --plafond-mistral 6.50 \
  --reserve-mistral 0.42
disque lot_v2
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r --banc lot_v2 --tag $TAG --plafond-mistral 7.50 \
  --reserve-mistral 0.42
echo "fini"
