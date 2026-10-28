#!/bin/sh
# Avenant 12 de la REGLE : E15 et E16 seuls (plafond éco 1,50), puis vertical et lot v2, inchangés.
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
disque eco_suite
rr .venv/bin/python -u $T/jouer_eco.py --version v2r --plan recette_eco --prefixe recette_eco_suite --passes 1 \
  --questions E15 E16 --deja-facture 0.8008 --plafond 1.50
disque vertical
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r --banc vertical --tag $TAG --plafond-mistral 6.50 \
  --reserve-mistral 0.42
disque lot_v2
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r --banc lot_v2 --tag $TAG --plafond-mistral 7.50 \
  --reserve-mistral 0.42
echo "fini"
