#!/bin/bash
# Suite locale COMPLÈTE sur la tête, qui tient lieu de CI tant que les Actions GitHub sont bloquées (facturation du
# compte, 19/11) : procédure de prod V3b, section 1.
#
# UN fichier de test par processus, l'un après l'autre, jamais deux à la fois (décision de Jarvis du 20/11, après un
# processus de 10 fichiers tué par le harnais pour mémoire système critique : chaque module charge son `Outils` sur la
# base, et la mémoire s'accumule dans un seul processus). Garde mémoire (1 Go disponible) et garde disque (10 240 Mo) de
# `garde.sh`, qui coupent d'elles-mêmes ; au premier coupe-circuit (garde, délai, harnais), la suite S'ARRÊTE et dit le
# fichier en cause : on n'insiste pas deux fois.
#
# Base finale du train et catalogue 2026 posés (sans ORIENTIA_CATALOGUE_DIR, 9 tests qui reconstruisent une base échouent
# sur « catalogue introuvable », mesure du 20/11). test_v2_lotC.py à la fin, délai long : lire_fiche en détail sur toutes
# les fiches, deux passages ; 32 ms par appel sur la base V3b contre 34,1 ms pour main sur la base servie (mesure du
# 20/11), environ 40 min. tests/mini_bench : aucun test collecté (pytest rend 5), hors liste.
#
#   V3B_SUITE_SORTIE=<dossier jetable> docs/catalogue/v3b/construction/suite_locale.sh [fichiers...]
# Sans argument : toute la suite. Code de sortie 0 seulement si chaque fichier est vert.
set -u
cd "$(dirname "$0")/../../../.."
SORTIE=${V3B_SUITE_SORTIE:?V3B_SUITE_SORTIE : dossier jetable (scratchpad)}
B=${V3B_BASE_FINALE:-$HOME/projets/_orientai-ref/v3b-construction-2026-11-19d/base_etape_c.sqlite}
CAT=${V3B_CATALOGUE_DIR:-$HOME/projets/_orientai-ref/v3b-construction-2026-11-19/out}
GARDE=docs/catalogue/v3b/construction/garde.sh
mkdir -p "$SORTIE"; : > "$SORTIE/suite_locale.log"
echo "tête $(git rev-parse HEAD) ; base $(sha256sum "$B" | cut -c1-12) ; catalogue $CAT ; $(date '+%d/%m %H:%M')" >> "$SORTIE/suite_locale.log"
if [ $# -gt 0 ]; then
  liste="$*"
else
  liste="$(ls tests/test_*.py | grep -v test_v2_lotC.py) $(ls tests/api/test_*.py tests/eval_battery/test_*.py \
    tests/eval_multiversion/test_*.py tests/memoire/test_*.py tests/relecture/test_*.py tests/test_validator/test_*.py \
    tests/universites/test_*.py 2>/dev/null) tests/test_v2_lotC.py"
fi
total=0; n=0
for f in $liste; do
  rm -rf "$SORTIE/bt"
  delai=1800; [ "$f" = tests/test_v2_lotC.py ] && delai=5400
  METIERS_BASE=$B V3B_BASE_TRAVAIL=$B ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=$CAT \
    bash "$GARDE" 10240 1024 "$SORTIE/garde.log" -- timeout "$delai" .venv/bin/python -m pytest -q -p no:cacheprovider \
    --basetemp="$SORTIE/bt" -o tmp_path_retention_policy=none --no-header -rfE "$f" > "$SORTIE/fichier.txt" 2>&1
  rc=$?
  ligne=$(grep -E '[0-9]+ (passed|failed|skipped)' "$SORTIE/fichier.txt" | tail -1)
  p=$(echo "$ligne" | grep -oE '[0-9]+ passed' | grep -oE '[0-9]+'); total=$((total + ${p:-0})); n=$((n + 1))
  echo "rc=$rc $f | $ligne | C: $(df -m /mnt/c | tail -1 | awk '{print $4}') Mo, mémoire $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo" >> "$SORTIE/suite_locale.log"
  grep -E '^(FAILED|ERROR)' "$SORTIE/fichier.txt" >> "$SORTIE/suite_locale.log"
  if [ $rc != 0 ] && [ $rc != 5 ]; then
    echo "ARRÊT au fichier $f (rc=$rc ; 99 = garde, 124 = délai, 1 = échec) après $n fichiers, $total verts" >> "$SORTIE/suite_locale.log"
    rm -rf "$SORTIE/bt"; exit 1
  fi
done
rm -rf "$SORTIE/bt"
echo "TOTAL : $n fichiers, $total tests verts, 0 échec" >> "$SORTIE/suite_locale.log"
exit 0
