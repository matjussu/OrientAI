#!/bin/bash
# Lot fiches justes (ordre 2026-11-24-0720) : banc ciblé de 10 questions (banc_fiches_justes.json, sha eea215cd500d).
# ÉCRIT le 24/11, NON joué : sur go de Matteo relayé par Jarvis seulement, après la suite complète verte.
# usage : jouer_banc.sh <base_etape_c.sqlite> <tag> <ID1,ID2>
# Paquets de 2 conversations, au premier plan, sous le verrou partagé (flock -n : refuse si tenu). Mêmes conditions que
# le banc « après » de la couche 1 du 19/11 (dont V3B-Q01, Q07, Q08, Q09 sont reprises), date figée comprise, pour
# lire Q01 à Q09 avant et après côte à côte.
set -euo pipefail
BASE="${1:?base sqlite}" TAG="${2:?tag}" IDS="${3:?ids}"
cd "$(dirname "$0")/../../../.."
[ -f "$BASE" ] || { echo "base $BASE absente (un FICHIER sqlite)"; exit 2; }
[ -f "results/multiversion/$TAG/REGLE.md" ] || { echo "REGLE.md du tag absente : elle s'écrit avant le 1er tour"; exit 2; }
export ORIENTIA_V2_VERSION=v2w ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage \
  ORIENTIA_VERIFICATEUR=observation ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-18 \
  ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C ORIENTIA_SABOTAGE_V2
exec flock -n /tmp/clairiere-lourd.lock timeout -s KILL 560 .venv/bin/python -m src.eval.multiversion run \
  --version v2w --banc fiches_justes --tag "$TAG" --limite "$IDS" \
  --plafond-mistral 1.20 --reserve-mistral 0.35
