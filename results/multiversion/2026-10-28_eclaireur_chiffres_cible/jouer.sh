#!/bin/sh
# Éclaireur ciblé des chiffres désignés (REGLE.md de ce dossier) : 5 conversations du vertical puis PIE-02, 10 tours,
# chez Mistral, date figée, version v2r9 (prompt v9 b403fa4aefd9). Plafond 1,10 USD facturés (registre du tag).
# Usage (racine du worktree) : sh results/multiversion/2026-10-28_eclaireur_chiffres_cible/jouer.sh
set -eu
TAG=2026-10-28_eclaireur_chiffres_cible
WT=$(pwd)
verifier() {
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc '0-9')
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  echo "avant $1 : C: $libre Go, mémoire disponible $memoire Mo"
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: sous 15 Go"; exit 2; fi
  if [ "$memoire" -lt 2500 ]; then echo "ARRÊT : mémoire disponible sous 2,5 Go (seuil de ce banc, Jarvis 29/10)"; exit 3; fi
}
rr() {
  railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env ORIENTIA_CERVEAU=mistral \
    ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r ORIENTIA_DATE_FIGEE=2026-10-13 \
    "$@" || { echo "ARRÊT : le lanceur a échoué ou a été arrêté (code $?)"; exit 4; }
}
verifier vertical
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc vertical --tag $TAG --plafond-mistral 1.10 \
  --reserve-mistral 0.30 \
  --limite V-INF-05,V-INF-10,V-INF-11,V-MAT-02,V-SAN-19
verifier lot_v2
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc lot_v2 --tag $TAG --plafond-mistral 1.10 \
  --reserve-mistral 0.30 --limite PIE-02
echo "fini"
