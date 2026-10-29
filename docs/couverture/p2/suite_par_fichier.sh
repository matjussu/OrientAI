#!/usr/bin/env bash
# Suite complète jouée un fichier à la fois (train P2, 29/10/2026). À lancer seulement sur le tour de Jarvis.
#
#   bash docs/couverture/p2/suite_par_fichier.sh <trace.txt> <basetemp> [fichiers...]
#
# Sans fichiers : tous les tests/**/test_*.py, SAUF test_domaines.py et test_socle_debouches.py (~11 Go de basetemp à
# eux deux, mesure du 28/10, REPRISE) qui se jouent à part, chacun par un appel nommé de ce script.
# Reprenable : un fichier déjà noté dans la trace n'est pas rejoué (le crash du 28/10 a coupé une suite à mi-course).
# Garde : arrêt avant le fichier suivant si C: passe sous 12 Go libres ou la mémoire disponible sous 1 500 Mo
# (le crash du 28/10 est survenu avec ~1 Go disponible ; cause non établie). Seuils réglables par
# SUITE_MIN_C_GO et SUITE_MIN_MEM_MO (levier du témoin de la garde, jamais pour jouer la suite).
# Le basetemp est vidé après chaque fichier : sans ça, chaque test garde sa copie de la base (2,4 Go en 4 min, 28/10).
set -u
trace=$1; basetemp=$2; shift 2
racine=$(cd "$(dirname "$0")/../../.." && pwd)
py=${ORIENTIA_PY:-$racine/../OrientIA/.venv/bin/python}
cd "$racine" || exit 2
if [ $# -gt 0 ]; then fichiers=("$@"); else
  mapfile -t fichiers < <(find tests -name 'test_*.py' -not -path '*/__pycache__/*' \
    -not -name test_domaines.py -not -name test_socle_debouches.py | sort)
fi
touch "$trace"
grep -q '^# début' "$trace" || echo "# début $(date -Iseconds), tête $(git rev-parse --short HEAD), ${#fichiers[@]} fichiers" >> "$trace"
for f in "${fichiers[@]}"; do
  if grep -q " $f " "$trace"; then continue; fi
  libre_c=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  dispo=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  if [ "$libre_c" -lt "${SUITE_MIN_C_GO:-12}" ] || [ "$dispo" -lt "${SUITE_MIN_MEM_MO:-1500}" ]; then
    echo "# ARRÊT avant $f : C: $libre_c Go, mémoire disponible $dispo Mo ($(date -Iseconds))" >> "$trace"
    exit 3
  fi
  rm -rf "$basetemp"; mkdir -p "$basetemp"
  sortie=$("$py" -m pytest -q -p no:cacheprovider --basetemp="$basetemp" "$f" 2>&1)
  code=$?
  resume=$(printf '%s\n' "$sortie" | tail -1)
  echo "$code $f $resume | C: ${libre_c} Go, mém. ${dispo} Mo" >> "$trace"
  if [ "$code" -ne 0 ] && [ "$code" -ne 5 ]; then
    printf '%s\n' "$sortie" | grep -E '^(FAILED|ERROR) ' | sed 's/^/   /' >> "$trace"
  fi
done
rm -rf "$basetemp"
echo "# fin $(date -Iseconds)" >> "$trace"
