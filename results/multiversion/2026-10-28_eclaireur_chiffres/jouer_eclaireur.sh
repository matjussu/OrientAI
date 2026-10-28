#!/bin/sh
# Éclaireur des chiffres désignés (REGLE.md de ce dossier) : 15 conversations du vertical puis PIE-02 du lot v2, chez
# Mistral, date figée, version v2r9 (prompt v9). Plafond cumulé 3,90 USD (registre du tag). Arrêt si C: passe sous
# 15 Go ou si la mémoire disponible est sous 3 Go au départ d'un banc.
# Usage (racine du worktree, sur le signal de Jarvis) : sh results/multiversion/2026-10-28_eclaireur_chiffres/jouer_eclaireur.sh
set -eu
TAG=2026-10-28_eclaireur_chiffres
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
    "$@"
}
verifier vertical
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc vertical --tag $TAG --plafond-mistral 3.90 \
  --reserve-mistral 0.42 \
  --limite V-INF-02,V-INF-03,V-INF-05,V-INF-10,V-INF-11,V-INF-12,V-INF-14,V-INF-16,V-INF-21,V-MAT-02,V-MAT-04,V-SAN-04,V-SAN-12,V-SAN-19,V-SAN-20
verifier lot_v2
rr .venv/bin/python -u -m src.eval.multiversion run --version v2r9 --banc lot_v2 --tag $TAG --plafond-mistral 3.90 \
  --reserve-mistral 0.42 --limite PIE-02
echo "fini"
