#!/bin/bash
# V3b couche 1 : banc « après » des 10 questions (CONCEPTION-couche-1.md, section 10, point 7 ; REGLE-banc-apres.md).
# PRÉPARÉ le 18/11, NON joué : sur go de Matteo relayé par Jarvis seulement, après C2 à C6.
# usage : jouer_banc_apres.sh <version> <base_etape_c.sqlite> <tag> <ID1,ID2>
#   version : nom du module de src/eval/multiversion/versions/ (C6) ; base : fichier sqlite construit par C2.
# Paquets de 2 conversations, au premier plan, sous le verrou partagé (flock -n : refuse si tenu). Arrêt automatique
# après la 1re conversation par le contrôle d'artefacts du lanceur (règle de Matteo 13779).
set -euo pipefail
VERSION="${1:?version}" BASE="${2:?base sqlite}" TAG="${3:?tag}" IDS="${4:?ids}"
cd "$(dirname "$0")/../../../.."
[ -f "src/eval/multiversion/versions/$VERSION.py" ] || { echo "version $VERSION absente (C6 non fait)"; exit 2; }
[ -f "$BASE" ] || { echo "base $BASE absente (un FICHIER sqlite, pas un dossier)"; exit 2; }
[ -f "results/multiversion/$TAG/REGLE.md" ] || { echo "REGLE.md du tag absente : elle s'écrit avant le 1er tour"; exit 2; }
export ORIENTIA_V2_VERSION="$VERSION" ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage \
  ORIENTIA_VERIFICATEUR=observation ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-18 \
  ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C
# Pas de --empreinte-prod : la prod sert encore la v2w ; l'empreinte jouée est celle d'ATTENDU de la version (demarrer()).
exec flock -n /tmp/clairiere-lourd.lock timeout -s KILL 560 .venv/bin/python -m src.eval.multiversion run \
  --version "$VERSION" --banc v3b_couche1 --tag "$TAG" --limite "$IDS" \
  --plafond-mistral 1.75 --reserve-mistral 0.35
