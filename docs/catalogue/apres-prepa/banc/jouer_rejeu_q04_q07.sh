#!/bin/bash
# Lot A : rejeu de Q04 à Q07 seules après les retouches du banc éclaireur (go de Jarvis du 21/11, une fois, plafond 0,35
# USD, sur le reste de 1,08 du plafond du lot). Mêmes conditions que jouer_banc_lot_a.sh ; tag NEUF, le banc d'avant
# reste intact pour l'avant/après. Attend le verrou (flock -w), au lieu de refuser, pour ne pas se couper entre deux
# paquets quand Claudette 2 a un build court.
# usage : jouer_rejeu_q04_q07.sh <base_etape_c.sqlite> <tag>
set -euo pipefail
BASE="${1:?base sqlite}" TAG="${2:?tag}"
cd "$(dirname "$0")/../../../.."
R="results/multiversion/$TAG"
[ -f "$BASE" ] || { echo "base $BASE absente"; exit 2; }
[ -f "$R/REGLE.md" ] || { echo "REGLE.md du tag absente : elle s'écrit avant le 1er tour"; exit 2; }
export ORIENTIA_V2_VERSION=v2w ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage ORIENTIA_VERIFICATEUR=observation \
  ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-21 ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C ORIENTIA_SABOTAGE_V2
if [ -z "${MISTRAL_API_KEY:-}" ]; then
  MISTRAL_API_KEY="$(.venv/bin/python -c 'from dotenv import dotenv_values; print(dotenv_values(".env").get("MISTRAL_API_KEY") or "")')"
  export MISTRAL_API_KEY
fi
[ -n "$MISTRAL_API_KEY" ] || { echo "MISTRAL_API_KEY absente de l'environnement et du .env"; exit 2; }
echo "$(date '+%d/%m %H:%M') C: $(df -m /mnt/c | tail -1 | awk '{print $4}') Mo, mémoire disponible $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo" >> "$R/garde.txt"
flock -w 3600 /tmp/clairiere-lourd.lock timeout -s KILL 1200 .venv/bin/python -m src.eval.multiversion run \
  --version v2w --banc apres_prepa_lot_a --tag "$TAG" --limite APL-Q04,APL-Q05,APL-Q06,APL-Q07 \
  --plafond-mistral 0.35 --reserve-mistral 0.15
