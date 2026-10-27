#!/bin/sh
# Sonde de débit avant la reprise du banc (AVENANT-reprise.md, section 2) : la v2p joue V-INF-17, V-INF-18, V-MAT-11
# sous un tag à part, plafond 0,40 USD ; sortie : médiane du débit, appels mesurés, tours en panne. Reprise si débit >= 110,
# au moins 4 appels mesurés et 0 tour en panne (AVENANT-reprise.md, section 2).
# Usage : sh sonde_debit.sh <racine archive v2p>
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
TAG=2026-10-27_sonde_debit_$(date +%H%M)
mkdir -p "$WT/results/multiversion/$TAG" && ln -sfn "$WT/results/multiversion/$TAG" "$1/results/multiversion/$TAG"
(cd "$1" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
   ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2p \
   ORIENTIA_DATE_FIGEE=2026-10-27 $WT/.venv/bin/python -u -m src.eval.multiversion run --version v2p --banc vertical \
   --tag $TAG --limite V-INF-17,V-INF-18,V-MAT-11 --plafond-mistral 0.40 --reserve-mistral 0.15) \
   > "$WT/results/multiversion/$TAG/generation.log" 2>&1
echo "$TAG debit_mediane, appels_mesures, tours_en_panne : $(cd "$WT" && .venv/bin/python -I results/multiversion/2026-10-27_banc_v2q/debit.py results/multiversion/$TAG)"
