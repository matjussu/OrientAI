#!/bin/bash
# Lot A après prépa : banc éclaireur des 12 questions (CONCEPTION-lot-a.md, section 5 ; go de Jarvis du 21/11, plafond dur
# 1,50 USD, enveloppe vue par Matteo 15876). Code de la tête et base servie EN LOCAL, aucune requête vers la prod.
# usage : jouer_banc_lot_a.sh <base_etape_c.sqlite> <tag>
# 1. la 1re conversation seule (APL-Q01) ; 2. contrôle d'artefact du lot : une sortie de `suites` (ou `metiers`) porte
# la chaîne du lot, sinon ARRÊT avant de dépenser le reste ; 3. les 11 autres par paquets de 2, au premier plan, sous le
# verrou partagé (flock -n). Plafond et réserve passés au lanceur, qui s'arrête au-delà.
set -euo pipefail
BASE="${1:?base sqlite}" TAG="${2:?tag}"
cd "$(dirname "$0")/../../../.."
R="results/multiversion/$TAG"
[ -f "$BASE" ] || { echo "base $BASE absente"; exit 2; }
[ -f "$R/REGLE.md" ] || { echo "REGLE.md du tag absente : elle s'écrit avant le 1er tour"; exit 2; }
export ORIENTIA_V2_VERSION=v2w ORIENTIA_MEMOIRE=on ORIENTIA_RELECTURE=comptage ORIENTIA_VERIFICATEUR=observation \
  ORIENTIA_ECHEANCE_S=210 ORIENTIA_DATE_FIGEE=2026-11-21 ORIENTIA_BASE_C_PATH="$BASE"
unset ORIENTIA_CERVEAU ORIENTIA_SABOTAGE_C ORIENTIA_SABOTAGE_V2
# demarrer() (src/api/v2.py) lit MISTRAL_API_KEY dans l'environnement seulement : on l'y pose, SEULE, lue dans .env par
# dotenv ; jamais `source .env` (autres clés), jamais la valeur affichée.
if [ -z "${MISTRAL_API_KEY:-}" ]; then
  MISTRAL_API_KEY="$(.venv/bin/python -c 'from dotenv import dotenv_values; print(dotenv_values(".env").get("MISTRAL_API_KEY") or "")')"
  export MISTRAL_API_KEY
fi
[ -n "$MISTRAL_API_KEY" ] || { echo "MISTRAL_API_KEY absente de l'environnement et du .env"; exit 2; }
echo "$(date '+%d/%m %H:%M') C: $(df -m /mnt/c | tail -1 | awk '{print $4}') Mo, mémoire disponible $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo" >> "$R/garde.txt"
jouer() {
  flock -n /tmp/clairiere-lourd.lock timeout -s KILL 560 .venv/bin/python -m src.eval.multiversion run \
    --version v2w --banc apres_prepa_lot_a --tag "$TAG" --limite "$1" --plafond-mistral 1.50 --reserve-mistral 0.35
}
jouer APL-Q01
.venv/bin/python - "$R" <<'PY'
import json, sys
from pathlib import Path
lignes = [json.loads(l) for l in (Path(sys.argv[1]) / "v2w__apres_prepa_lot_a.jsonl").read_text().splitlines()]
q1 = [l for l in lignes if l["id"] == "APL-Q01"]
MARQUES = ("Regroupements de la page SCEI de la", "regroupement « ", "Places offertes en 2026 aux candidats de prépa")
sorties = [o.get("texte") or "" for l in q1 for o in (l.get("trace") or {}).get("outils", [])
           if o.get("nom") in ("suites", "metiers")]
if not q1 or not any(m in s for s in sorties for m in MARQUES):
    sys.exit(f"ARRÊT : la chaîne du lot n'est dans aucune sortie de suites ou metiers de APL-Q01 ({len(sorties)} sorties)")
print("artefact du lot présent dans APL-Q01 :", sum(any(m in s for m in MARQUES) for s in sorties), "sortie(s)")
PY
for paquet in APL-Q02,APL-Q03 APL-Q04,APL-Q05 APL-Q06,APL-Q07 APL-Q08,APL-Q09 APL-Q10,APL-H1 APL-H2; do
  jouer "$paquet"
done
