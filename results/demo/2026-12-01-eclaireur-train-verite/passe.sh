#!/usr/bin/env bash
# La passe de l'éclaireur du train complet (CRITERES.md), sur le signal de Jarvis seulement : à lancer SOUS le verrou, `flock /tmp/clairiere-lourd.lock passe.sh ...`.
# Lance le serveur depuis une copie `git archive` (jamais l'arbre de travail), attend son /health, joue `lancer.py`,
# arrête le serveur par son PID (jamais par motif) et vérifie que le port est libre.
# Usage : passe.sh <copie> <sha12 du prompt> <src_v2_sha> <sha12 de la base> <fichier de sortie>
set -uo pipefail
ARBRE=$1; PROMPT_SHA=$2; SRC_SHA=$3; BASE_SHA=$4; SORTIE=$5
ICI=$(cd "$(dirname "$0")" && pwd)
PORT=8011
JOURNAL="$(dirname "$SORTIE")/serveur_$(basename "$SORTIE" .json).log"

if ss -ltn | grep -q ":$PORT "; then echo "port $PORT déjà pris : arrêt"; exit 2; fi
(cd "$ARBRE" && exec ./scripts/run_api.sh --comme-prod "$PORT") > "$JOURNAL" 2>&1 &
PID=$!
echo "serveur PID $PID, journal $JOURNAL"
arreter() {
    kill "$PID" 2>/dev/null
    for _ in $(seq 1 60); do kill -0 "$PID" 2>/dev/null || break; sleep 1; done
    kill -0 "$PID" 2>/dev/null && { echo "serveur $PID encore vivant après 60 s : kill -9"; kill -9 "$PID"; }
    sleep 2
    if ss -ltn | grep -q ":$PORT "; then echo "ALERTE : port $PORT encore écouté après l'arrêt"; ss -ltnp | grep ":$PORT "; fi
}
trap arreter EXIT

for _ in $(seq 1 300); do
    if curl -s "http://127.0.0.1:$PORT/health" | grep -q '"v2":{"ok":true'; then break; fi
    kill -0 "$PID" 2>/dev/null || { echo "serveur mort au démarrage"; tail -30 "$JOURNAL"; exit 3; }
    sleep 2
done
curl -s "http://127.0.0.1:$PORT/health" > "$(dirname "$SORTIE")/health_$(basename "$SORTIE")"
grep "garde de version" "$JOURNAL" | head -20
ECLAIREUR_PROMPT_SHA=$PROMPT_SHA ECLAIREUR_SRC_V2_SHA=$SRC_SHA ECLAIREUR_BASE_SHA=$BASE_SHA ECLAIREUR_DEJA_USD=0 \
    ECLAIREUR_URL="http://127.0.0.1:$PORT" \
    "$ARBRE/.venv/bin/python" "$ICI/lancer.py" "$SORTIE"
echo "lanceur : code $?"
