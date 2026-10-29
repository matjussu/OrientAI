#!/bin/sh
# Banc de capture de la réflexion (REGLE.md de ce dossier, go de Matteo 13795) : la prod (archive de origin/main plus
# les fichiers de capture), 15 conversations du vertical en entier, en série, une à la fois, capture armée.
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_capture_reflexion/jouer.sh <racine de l'archive>
set -u
TAG=2026-10-29_capture_reflexion
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
A=$1
CONVS="V-INF-01 V-INF-06 V-INF-14 V-INF-18 V-INF-20 V-SAN-09 V-SAN-12 V-SAN-13 V-SAN-18 V-SAN-20 V-MAT-02 V-MAT-04 V-MAT-06 V-MAT-08 V-MAT-09"
for c in $CONVS; do
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: à ${libre} Go avant $c"; exit 2; fi
  if [ "$memoire" -lt 1500 ]; then echo "ARRÊT : mémoire disponible à ${memoire} Mo avant $c"; exit 3; fi
  (cd "$A" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r \
     ORIENTIA_DATE_FIGEE=2026-10-13 ORIENTIA_BANC_RAISONNEMENT=1 $WT/.venv/bin/python -u -m src.eval.multiversion run \
     --version v2r --banc vertical --tag $TAG --limite $c --exige-raisonnement --plafond-mistral 6.00 \
     --reserve-mistral 0.40) || { echo "ARRÊT : lanceur en échec ou arrêté ($c)"; exit 4; }
  python3 $WT/results/multiversion/$TAG/garde_402.py $WT/results/multiversion/$TAG/v2r__vertical.jsonl $c || exit 5
done
echo "fini"
