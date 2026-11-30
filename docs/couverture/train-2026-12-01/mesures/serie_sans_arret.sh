#!/bin/bash
# Série ciblée du train, mêmes réglages que docs/catalogue/v3b/construction/suite_locale.sh (un fichier par processus,
# gardes 10 240 Mo disque et 1 024 Mo mémoire, 300 Mo pour test_eco_gestion_lot1.py joué test par test), SANS arrêt au
# premier échec : chaque échec est relevé avec son message, pour être classé ensuite. Arrêt seulement sur garde (99) ou
# délai (124). Lancé depuis la racine du worktree.
#   serie_sans_arret.sh <sortie> <liste>
set -u
SORTIE=$1; LISTE=$2
B=$HOME/projets/clairiere/ref/b733-construction-2026-11-29/base_etape_c.sqlite
CAT=$HOME/projets/clairiere/ref/v3b-construction-2026-11-19/out
GARDE=docs/catalogue/v3b/construction/garde.sh
mkdir -p "$SORTIE"; LOG=$SORTIE/serie.log; : > "$LOG"
echo "tête $(git rev-parse HEAD) ; état $(git status --short | grep -vc '^??') fichiers suivis modifiés ; base $(sha256sum "$B" | cut -c1-12) ; $(date '+%d/%m %H:%M')" >> "$LOG"
ECO=tests/test_eco_gestion_lot1.py
liste=$(cat "$LISTE")
if grep -qx "$ECO" "$LISTE"; then
  ids=$(timeout 300 .venv/bin/python -m pytest --collect-only -q -p no:cacheprovider "$ECO" 2>/dev/null | grep "^$ECO::")
  liste=$(for x in $liste; do if [ "$x" = "$ECO" ]; then echo "$ids"; else echo "$x"; fi; done)
fi
set -f
n=0; verts=0; sautes=0; echecs=0
for f in $liste; do
  rm -rf "$SORTIE/bt"
  mem=1024; case "$f" in "$ECO::"*) mem=300 ;; esac
  METIERS_BASE=$B V3B_BASE_TRAVAIL=$B ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=$CAT \
    bash "$GARDE" 10240 "$mem" "$SORTIE/garde.log" -- timeout 1800 .venv/bin/python -m pytest -q -p no:cacheprovider \
    --basetemp="$SORTIE/bt" -o tmp_path_retention_policy=none --no-header -rfE "$f" > "$SORTIE/fichier.txt" 2>&1
  rc=$?; n=$((n + 1))
  ligne=$(grep -E '[0-9]+ (passed|failed|skipped|error)' "$SORTIE/fichier.txt" | tail -1)
  p=$(echo "$ligne" | grep -oE '[0-9]+ passed' | grep -oE '[0-9]+'); verts=$((verts + ${p:-0}))
  s=$(echo "$ligne" | grep -oE '[0-9]+ skipped' | grep -oE '[0-9]+'); sautes=$((sautes + ${s:-0}))
  e=$(echo "$ligne" | grep -oE '[0-9]+ (failed|error)' | grep -oE '[0-9]+' | paste -sd+ | bc); echecs=$((echecs + ${e:-0}))
  echo "rc=$rc $f | $ligne | C: $(df -m /mnt/c | tail -1 | awk '{print $4}') Mo, mémoire $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo" >> "$LOG"
  if [ $rc != 0 ] && [ $rc != 5 ]; then
    grep -E '^(FAILED|ERROR)' "$SORTIE/fichier.txt" >> "$LOG"
    cp "$SORTIE/fichier.txt" "$SORTIE/echec_$n.txt"
  fi
  if [ $rc = 99 ] || [ $rc = 124 ]; then echo "ARRÊT garde ou délai ($rc) au fichier $f" >> "$LOG"; break; fi
done
rm -rf "$SORTIE/bt"
echo "TOTAL : $n unités, $verts verts, $sautes sautés, $echecs échecs" >> "$LOG"
