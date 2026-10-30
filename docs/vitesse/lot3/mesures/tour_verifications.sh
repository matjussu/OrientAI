#!/bin/sh
# Chantier vitesse, L3 : les vérifications sur la base v2t en un seul passage, PENDANT le tour de Jarvis seulement.
# Copie de la base de Claudette 1 (lecture seule) dans le scratchpad, empreinte de l'original avant et après, gardes
# (C: au moins 15 Go, mémoire bornée, premier plan), tests `base` du lot, puis tour_verifications.py, puis la copie effacée.
# Usage (racine du worktree feat/vitesse-lot3) : sh docs/vitesse/lot3/mesures/tour_verifications.sh <scratchpad>
set -u
ORIG=/home/matteo_linux/projets/OrientIA-wt-dauphine/data/processed/base_etape_c.sqlite
ATTENDU=2c614d46a01f   # base du gel de la v2t (canonique 4be6b21b9e9d), confirmée par Claudette 1 le 30/10 à 11h23
PY=/home/matteo_linux/projets/OrientIA-wt-vitesse2/.venv/bin/python
S=$1/base_v2t
libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
[ "$libre" -ge 15 ] || { echo "ARRÊT : C: à ${libre} Go"; exit 2; }
avant=$(sha256sum "$ORIG" | cut -c1-12)
[ "$avant" = "$ATTENDU" ] || { echo "ARRÊT : base v2t à $avant, attendu $ATTENDU"; exit 3; }
mkdir -p "$S" && cp "$ORIG" "$S/" && cp "${ORIG%.sqlite}.manifest.json" "$S/"
copie=$(sha256sum "$S/base_etape_c.sqlite" | cut -c1-12)
[ "$copie" = "$ATTENDU" ] || { echo "ARRÊT : copie à $copie"; rm -f "$S/base_etape_c.sqlite"; exit 4; }
ulimit -v 6000000
export ORIENTIA_BASE_C_PATH="$S/base_etape_c.sqlite" ORIENTIA_V2_VERSION=v2u
echo "== tests base du lot"
timeout 900 $PY -m pytest tests/test_vitesse_lot3.py -q -p no:cacheprovider --basetemp="$1/pt_tour" -k "base or sur_la_base"
echo "== vérifications"
timeout 900 $PY docs/vitesse/lot3/mesures/tour_verifications.py
apres=$(sha256sum "$ORIG" | cut -c1-12)
rm -f "$S/base_etape_c.sqlite" "$S/base_etape_c.manifest.json"; rm -rf "$1/pt_tour"
echo "original avant $avant, après $apres ; copie effacée ; C: $(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9) Go"
[ "$avant" = "$apres" ] || { echo "ALERTE : l'original a changé"; exit 5; }
