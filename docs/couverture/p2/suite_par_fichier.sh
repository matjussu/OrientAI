#!/usr/bin/env bash
# Suite complète jouée un fichier à la fois (train P2, 29/10/2026). À lancer seulement sur le tour de Jarvis.
#
#   bash docs/couverture/p2/suite_par_fichier.sh <trace.txt> <basetemp> [fichiers...]
#
# Sans fichiers : tous les tests/**/test_*.py, SAUF test_domaines.py et test_socle_debouches.py (~11 Go de basetemp à
# eux deux, mesure du 28/10, REPRISE) qui se jouent à part, chacun par un appel nommé de ce script.
# Reprenable : un fichier déjà noté dans la trace n'est pas rejoué (le crash du 28/10 a coupé une suite à mi-course).
# Garde : arrêt (code 3) avant le fichier suivant si le disque du basetemp passe sous 12 Go libres ou n'est pas
# mesurable, ou si la mémoire disponible passe sous 1 500 Mo (le crash du 28/10 est survenu avec ~1 Go disponible ;
# cause non établie). Jusqu'au 28/12 le disque lu était /mnt/c, et une mesure vide sautait la garde (B862). Seuils
# réglables par SUITE_MIN_C_GO (nom gardé, le disque n'est plus C:) et SUITE_MIN_MEM_MO (levier du témoin de la garde,
# jamais pour jouer la suite). Tests : tests/test_garde_disque_scripts.py.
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
  rm -rf "$basetemp"; mkdir -p "$basetemp"
  libre=$(df -BG --output=avail "$basetemp" | tail -1 | tr -d ' G')
  case $libre in ''|*[!0-9]*)
    echo "# ARRÊT avant $f : disque non mesurable ($basetemp) ($(date -Iseconds))" >> "$trace"
    exit 3 ;;
  esac
  dispo=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  if [ "$libre" -lt "${SUITE_MIN_C_GO:-12}" ] || [ "$dispo" -lt "${SUITE_MIN_MEM_MO:-1500}" ]; then
    echo "# ARRÊT avant $f : disque $libre Go, mémoire disponible $dispo Mo ($(date -Iseconds))" >> "$trace"
    exit 3
  fi
  sortie=$("$py" -m pytest -q -p no:cacheprovider --basetemp="$basetemp" "$f" 2>&1)
  code=$?
  resume=$(printf '%s\n' "$sortie" | tail -1)
  echo "$code $f $resume | disque ${libre} Go, mém. ${dispo} Mo" >> "$trace"
  if [ "$code" -ne 0 ] && [ "$code" -ne 5 ]; then
    printf '%s\n' "$sortie" | grep -E '^(FAILED|ERROR) ' | sed 's/^/   /' >> "$trace"
  fi
done
rm -rf "$basetemp"
echo "# fin $(date -Iseconds)" >> "$trace"
