#!/bin/bash
# B722 (ordre 2026-11-29-1625) : banc éclaireur accordé par Jarvis (order-unblock du 29/11, point 5), plafond 0,50 USD.
# ÉCRIT le 30/11 avant tout tour ; joué seulement après la suite complète verte sur la tête.
# usage : jouer_banc.sh <base_etape_c.sqlite> <banc> <tag> <ID1,ID2> [tag du registre de budget]
# Recopié de docs/couverture/fiches_recherche/banc/jouer_banc.sh ; changent : le banc en argument, le plafond (0,50), la
# réserve (0,20 : V3B-Q04 estimée à 0,144 le 19/11) et la source de la clé (moteur/.env, le worktree n'en a pas).
set -euo pipefail
BASE="${1:?base sqlite}" BANC="${2:?banc}" TAG="${3:?tag}" IDS="${4:?ids}" REG="${5:-$3}"
cd "$(dirname "$0")/../../../.."
[ -f "$BASE" ] || { echo "base $BASE absente (un FICHIER sqlite)"; exit 2; }
mkdir -p "results/multiversion/$TAG"
[ -f "results/multiversion/$TAG/REGLE.md" ] || cp docs/couverture/b722/banc/REGLE-banc.md "results/multiversion/$TAG/REGLE.md"
echo "C: $(df -m /mnt/c | tail -1 | awk '{print $4}') Mo, mémoire $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo, $(date +%H:%M:%S)" \
  > "results/multiversion/$TAG/garde.txt"
export ORIENTIA_V2_VERSION=v2w ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage \
  ORIENTIA_VERIFICATEUR=observation ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-18 \
  ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C ORIENTIA_SABOTAGE_V2
# demarrer() lit MISTRAL_API_KEY dans l'environnement seulement : posée SEULE, lue par dotenv, jamais affichée.
ENV_CLE="${ENV_CLE:-$HOME/projets/clairiere/moteur/.env}"
if [ -z "${MISTRAL_API_KEY:-}" ]; then
  MISTRAL_API_KEY="$(.venv/bin/python -c 'import sys; from dotenv import dotenv_values; print(dotenv_values(sys.argv[1]).get("MISTRAL_API_KEY") or "")' "$ENV_CLE")"
  export MISTRAL_API_KEY
fi
[ -n "$MISTRAL_API_KEY" ] || { echo "MISTRAL_API_KEY absente de l'environnement et de $ENV_CLE"; exit 2; }
exec flock -n /tmp/clairiere-lourd.lock timeout -s KILL 900 .venv/bin/python -m src.eval.multiversion run \
  --version v2w --banc "$BANC" --tag "$TAG" --limite "$IDS" --budget-tag "$REG" \
  --plafond-mistral 0.50 --reserve-mistral 0.20
