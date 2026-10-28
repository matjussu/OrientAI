#!/bin/sh
# Reprise de l'éclaireur des chiffres désignés (REGLE.md de ce dossier) : 12 conversations du vertical puis PIE-02,
# chez Mistral, date figée, version v2r9 (prompt v9 b4062fbb60ee). Plafond 2,50 USD facturés (registre du tag).
# Usage (racine du worktree) : sh results/multiversion/2026-10-28_eclaireur_chiffres_reprise/jouer_reprise.sh
set -eu
TAG=2026-10-28_eclaireur_chiffres_reprise
WT=$(pwd)
verifier() {
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc '0-9')
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  echo "avant $1 : C: $libre Go, mémoire disponible $memoire Mo"
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: sous 15 Go"; exit 2; fi
  if [ "$memoire" -lt 3000 ]; then echo "ARRÊT : mémoire disponible sous 3 Go"; exit 3; fi
}
rr() {
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env ORIENTIA_CERVEAU=mistral \
    ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r ORIENTIA_DATE_FIGEE=2026-10-13 \
    "$@" || { echo "ARRÊT : le lanceur a échoué ou a été arrêté (code $?)"; exit 4; }
}
verifier vertical
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc vertical --tag $TAG --plafond-mistral 2.50 \
  --reserve-mistral 0.30 \
  --limite V-INF-10,V-INF-11,V-INF-12,V-INF-14,V-INF-16,V-INF-21,V-MAT-02,V-MAT-04,V-SAN-04,V-SAN-12,V-SAN-19,V-SAN-20
verifier lot_v2
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc lot_v2 --tag $TAG --plafond-mistral 2.50 \
  --reserve-mistral 0.30 --limite PIE-02
echo "fini"
