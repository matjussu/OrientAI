#!/bin/sh
# Chantier vitesse : fichiers de tests v2 (aucune reconstruction ni copie de base) sur une archive git de HEAD et une
# copie de la base du gel v2t, un fichier à la fois, garde C: à 15 Go relue entre chaque fichier. Tour de Jarvis.
# Usage : sh suite_v2_base.sh <scratchpad> <fichiers de tests...> ; sortie <scratchpad>/suite_v2_base.out
set -u
S=$1; shift; A=$S/arch_v2; ORIG=/home/matteo_linux/projets/OrientIA-wt-dauphine/data/processed/base_etape_c.sqlite
PY=/home/matteo_linux/projets/OrientIA-wt-vitesse2/.venv/bin/python
libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9); [ "$libre" -ge 18 ] || { echo "ARRÊT : C: à $libre Go"; exit 2; }
avant=$(sha256sum "$ORIG" | cut -c1-12); [ "$avant" = 2c614d46a01f ] || { echo "ARRÊT : base à $avant"; exit 3; }
rm -rf "$A" && mkdir -p "$A" && (cd /home/matteo_linux/projets/OrientIA-wt-vitesse3 && git archive HEAD) | tar -x -C "$A"
cp "$ORIG" "${ORIG%.sqlite}.manifest.json" "$A/data/processed/"
B="$A/data/processed/base_etape_c.sqlite"
: > "$S/suite_v2_base.out"
for f in "$@"; do
  cd "$A" && env -u ORIENTIA_V2_VERSION METIERS_BASE="$B" ORIENTIA_BASE_C_PATH="$B" \
    $PY -m pytest "$f" -q -rfs -p no:cacheprovider --basetemp="$S/pt_v2" -o tmp_path_retention_policy=failed > "$S/un.out" 2>&1 &
  P=$!; tue=""
  while kill -0 $P 2>/dev/null; do
    libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
    if [ "$libre" -lt 15 ]; then tue="GARDE C: $libre Go"; kill $P; break; fi
    sleep 2
  done
  wait $P; rm -rf "$S/pt_v2"
  echo "== $f : $(tail -1 "$S/un.out") $tue" | tee -a "$S/suite_v2_base.out"
  grep -E "^(FAILED|ERROR|SKIPPED)" "$S/un.out" >> "$S/suite_v2_base.out"
  [ -n "$tue" ] && break
done
apres=$(sha256sum "$ORIG" | cut -c1-12); rm -rf "$A"
echo "original avant $avant après $apres ; C: $(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9) Go"
