#!/usr/bin/env bash
# Lance le wrapper FastAPI OrientIA en local pour smoke E2E.
#
# Usage : ./scripts/run_api.sh [--comme-prod] [PORT]
#   --comme-prod : charge aussi scripts/reglages_prod.env (secours Scaleway, vérificateur en observation, tour de
#   210 s), les trois réglages par lesquels la prod diffère du défaut local. Pour lancer Claire à l'identique de la
#   prod : depuis ~/projets/clairiere/moteur (le reflet de la prod), avec cette option.
# Au démarrage, le serveur journalise version, commit, branche et base, et les écarts au /health de prod
# (src/api/garde_version.py).
# Defaults : PORT=8000, un seul worker (la mémoire des conversations du v2 vit dans le processus).
#
# Auth : si ORIENTIA_API_KEY est set dans .env, Bearer auth est activée.
# Sinon, auth désactivée (dev local sans token).
# Écoute sur 127.0.0.1 seulement (B863) : sans clé d'API, ce serveur répondrait à tout le réseau avec les vraies clés
# de modèles. La prod ne passe pas par ce script (CMD du Dockerfile).

set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -d ".venv" ]; then
    echo "ERREUR : .venv introuvable. Lance d'abord : python3 -m venv .venv && pip install -r requirements.lock" >&2
    exit 1
fi
# shellcheck disable=SC1091
source .venv/bin/activate

# Charge .env si présent (export des vars MISTRAL_API_KEY, ORIENTIA_API_KEY, etc.)
if [ -f .env ]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

COMME_PROD=
if [ "${1:-}" = "--comme-prod" ]; then
    COMME_PROD=1
    shift
fi
if [ -n "$COMME_PROD" ]; then
    set -a
    # shellcheck disable=SC1091
    source scripts/reglages_prod.env
    set +a
    [ -n "${SCALEWAY_API_KEY:-}" ] || echo "ATTENTION : SCALEWAY_API_KEY absente de .env : Mistral servira sans secours" >&2
    echo "Réglages de la prod chargés : secours $ORIENTIA_CERVEAU_SECOURS, vérificateur $ORIENTIA_VERIFICATEUR, tour ${ORIENTIA_ECHEANCE_S} s"
fi

PORT="${1:-${PORT:-8000}}"

if [ -n "${ORIENTIA_API_KEY:-}" ]; then
    AUTH_STATE="enabled"
else
    AUTH_STATE="disabled (no ORIENTIA_API_KEY in env)"
fi

echo "Starting OrientIA API on 127.0.0.1:$PORT — Bearer auth $AUTH_STATE"
exec uvicorn src.api.server:app \
    --host 127.0.0.1 \
    --port "$PORT" \
    --workers 1 \
    --reload
