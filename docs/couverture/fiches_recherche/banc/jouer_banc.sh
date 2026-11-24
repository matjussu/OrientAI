#!/bin/bash
# B589 option A (ordre 2026-11-24-1805, go de Matteo 16018) : V3B-Q08 seule, 2 passages (deux tags), sur le banc du lot fiches
# justes (docs/couverture/fiches_justes/banc/banc_fiches_justes.json, sha eea215cd500d, texte et attendus inchangés),
# pour lire avant et après côte à côte avec results/multiversion/2026-11-24_fiches_justes et _rejeu.
# ÉCRIT le 24/11, NON joué : sur go de Matteo relayé par Jarvis seulement, après la suite complète verte.
# usage : jouer_banc.sh <base_etape_c.sqlite> <tag> <ID1,ID2> [tag du registre de budget]
# Le 2e passage compte dans le registre du 1er (--budget-tag) : le plafond de 0,15 USD porte sur les deux.
# Paquets de 2 conversations, au premier plan, sous le verrou partagé (flock -n : refuse si tenu). Conditions du banc
# du 24/11, date figée comprise. Recopié de docs/couverture/fiches_justes/banc/jouer_banc.sh ; changent : le plafond
# (0,15), la réserve (0,07 : Q08 la plus chère estimée à 0,049 le 24/11 ; 0,35 dépasserait le plafond) et le registre.
set -euo pipefail
BASE="${1:?base sqlite}" TAG="${2:?tag}" IDS="${3:?ids}" REG="${4:-$2}"
cd "$(dirname "$0")/../../../.."
[ -f "$BASE" ] || { echo "base $BASE absente (un FICHIER sqlite)"; exit 2; }
[ -f "results/multiversion/$TAG/REGLE.md" ] || { echo "REGLE.md du tag absente : elle s'écrit avant le 1er tour"; exit 2; }
export ORIENTIA_V2_VERSION=v2w ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage \
  ORIENTIA_VERIFICATEUR=observation ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-18 \
  ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C ORIENTIA_SABOTAGE_V2
# demarrer() lit MISTRAL_API_KEY dans l'environnement seulement : posée SEULE, lue dans .env par dotenv ; jamais
# `source .env`, jamais la valeur affichée.
if [ -z "${MISTRAL_API_KEY:-}" ]; then
  MISTRAL_API_KEY="$(.venv/bin/python -c 'from dotenv import dotenv_values; print(dotenv_values(".env").get("MISTRAL_API_KEY") or "")')"
  export MISTRAL_API_KEY
fi
[ -n "$MISTRAL_API_KEY" ] || { echo "MISTRAL_API_KEY absente de l'environnement et du .env"; exit 2; }
exec flock -n /tmp/clairiere-lourd.lock timeout -s KILL 560 .venv/bin/python -m src.eval.multiversion run \
  --version v2w --banc fiches_justes --tag "$TAG" --limite "$IDS" --budget-tag "$REG" \
  --plafond-mistral 0.15 --reserve-mistral 0.07
