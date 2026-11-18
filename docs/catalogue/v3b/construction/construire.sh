#!/usr/bin/env bash
# V3b couche 1 : vraie construction de la base (PR B de Claudette 1 + couche 1), méthode éprouvée par Claudette 1 le
# 18/11 (deux temps : construction sans contrôles, puis contrôles seuls). Plan : PLAN-construction-couche1.md, section 5.
# Usage : construire.sh <etape>, une étape à la fois, dans l'ordre :
#   prep       code figé (git archive du SHA ci-dessous), bruts copiés, data/processed lié (lecture : formations.json)
#   corpus     catalogue 2026, étapes A, B-1, B-2 ; empreintes comparées à celles de la base de contrôle de la PR B
#   reelle     étape C sans contrôles -> base_etape_c.sqlite.a_controler (b2.json gardé)
#   blanc      étape C, levier construction_a_blanc, sans contrôles (témoin canonique) ; puis b2.json supprimé
#   controles  contrôles seuls de la base réelle, puis promotion ; exports supprimés
#   temoins    contrôles globaux verts sur la base promue, puis un levier par contrôle sur une copie jetable
#              (tests/test_v3b_controles_globaux.py, refus du 18/11) ; copie supprimée
#   canonique  témoin canonique (blanc contre réelle) et écart à la base de contrôle de la PR B ; blanc supprimé
# Chaque étape lourde : flock -n sur /tmp/clairiere-lourd.lock, garde.sh (celle de Claudette 1, seuil mémoire en
# argument) : mémoire 300 Mo pour reelle et blanc seulement (accord Matteo 15767, précision de Jarvis du 18/11), 1 Go
# ailleurs ; disque 10 752 Mo sur C:. C: relevé avant chaque étape ; /usr/bin/time pour le pic.
set -eu
ETAPE=${1:?étape}
SHA=${V3B_SHA:?V3B_SHA : SHA du code à construire (tête poussée de feat/v3b-couche1-c3)}
REF=$HOME/projets/_orientai-ref/v3b-construction-2026-11-18
WT=$HOME/projets/OrientIA-wt-vitesse2
PY=$WT/.venv/bin/python
CODE=$REF/code
OUT=$REF/out
CTRL=$HOME/projets/_orientai-ref/relecture-prod-base-2026-11-18/ctrl/apres     # lecture seule (Claudette 1)
GARDE=$WT/docs/catalogue/v3b/construction/garde.sh
mkdir -p "$REF" "$OUT"
echo "$(date +%H:%M:%S) étape $ETAPE : C: $(df -BM --output=avail /mnt/c | tail -1 | tr -dc 0-9) Mo disponibles" >> "$OUT/disque.txt"
lourd() {   # lourd <nom> <seuil_memoire_Mo> <commande...> : verrou, gardes, pic mémoire et durée dans $OUT/temps.txt
  local nom=$1 mem=$2; shift 2
  flock -n -o /tmp/clairiere-lourd.lock "$GARDE" 10752 "$mem" "$OUT/garde.log" -- \
    /usr/bin/time -f "$nom %e s %M Ko" -a -o "$OUT/temps.txt" "$@"
}
export ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=$OUT
case $ETAPE in
prep)
  [ ! -e "$CODE" ] || { echo "$CODE existe déjà" >&2; exit 2; }
  mkdir -p "$CODE"
  git -C "$WT" archive "$SHA" src docs data/reference data/procedures results/concordance results/donnee_etape_c | tar -x -C "$CODE"
  cp -a "$WT/data/raw" "$CODE/data/raw"
  ln -s "$WT/data/processed" "$CODE/data/processed"
  echo "code $SHA" > "$OUT/code.txt" ;;
corpus)
  cd "$CODE"
  env -u ORIENTIA_CATALOGUE -u ORIENTIA_CATALOGUE_DIR timeout --foreground 300 "$PY" -m src.collect.session_catalogue \
    --annee 2026 --sortie "$OUT" > "$OUT/sc.log" 2>&1
  lourd A 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_a --sortie "$OUT/a.json" > "$OUT/a.log" 2>&1
  lourd B 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b --entree "$OUT/a.json" --sortie "$OUT/b1.json" > "$OUT/b.log" 2>&1
  sha256sum "$OUT/a.json" "$OUT/b1.json" > "$OUT/sha.txt"; rm -f "$OUT/a.json"
  lourd B2 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b2 --entree "$OUT/b1.json" --sortie "$OUT/b2.json" > "$OUT/b2.log" 2>&1
  sha256sum "$OUT/b2.json" >> "$OUT/sha.txt"; rm -f "$OUT/b1.json"
  # Témoin d'instrument : aucun fichier de collecte n'a changé entre b6edb4a0 (base de contrôle) et ce code hors
  # base_etape_c.py ; les trois corpus doivent avoir les empreintes de Claudette 1.
  diff <(awk '{print $1}' "$OUT/sha.txt") <(awk '{print $1}' "$CTRL/sha.txt" | head -3) && echo "corpus identiques à la base de contrôle" ;;
reelle)
  cd "$CODE"
  lourd C1 300 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --corpus "$OUT/b2.json" --sortie "$OUT" \
    --sans-copie-resultats --sans-controles > "$OUT/c1.log" 2>&1 ;;
blanc)
  cd "$CODE"
  ORIENTIA_SABOTAGE_C=construction_a_blanc lourd C1blanc 300 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c \
    --corpus "$OUT/b2.json" --sortie "$OUT" --sans-copie-resultats --sans-controles > "$OUT/c1_blanc.log" 2>&1
  rm -f "$OUT/b2.json" ;;
controles)
  cd "$CODE"
  lourd C2 1024 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --sortie "$OUT" --sans-copie-resultats \
    --controler-seulement > "$OUT/c2.log" 2>&1 || code=$?
  rm -f "$OUT/base_etape_c.explorateur.json" "$OUT/base_etape_c_formations.csv"
  exit "${code:-0}" ;;
temoins)
  cp "$OUT/base_etape_c.sqlite" "$OUT/copie_temoins.sqlite"
  cd "$WT"
  lourd TEMOINS 1024 env V3B_BASE_CONSTRUITE="$OUT/base_etape_c.sqlite" V3B_COPIE_TEMOINS="$OUT/copie_temoins.sqlite" \
    timeout --foreground -s KILL 900 "$PY" -m pytest tests/test_v3b_controles_globaux.py -q -p no:cacheprovider \
    --basetemp="$OUT/bt" > "$OUT/temoins.log" 2>&1 || code=$?
  rm -rf "${OUT:?}/copie_temoins.sqlite" "${OUT:?}/bt"
  exit "${code:-0}" ;;
canonique)
  cd "$CODE"
  BLANC=$OUT/base_etape_c.sabote-construction_a_blanc.sqlite.a_controler
  lourd CANON 1024 timeout --foreground -s KILL 900 env SQLITE_TMPDIR="$OUT" "$PY" -c '
import sqlite3, sys
from src.collect import controles_v3b as C
ro = lambda p: sqlite3.connect(f"file:{p}?mode=ro", uri=True)
reelle = ro(sys.argv[2])
print("blanc contre réelle :", C.canonique(ro(sys.argv[1]), reelle) or "identiques hors couche 1")
print("contrôle PR B contre réelle :", C.canonique(ro(sys.argv[3]), reelle) or "identiques hors couche 1")
' "$BLANC" "$OUT/base_etape_c.sqlite" "$CTRL/base_etape_c.sqlite" > "$OUT/canonique.log" 2>&1 || code=$?
  rm -f "$BLANC"
  exit "${code:-0}" ;;
*) echo "étape inconnue : $ETAPE" >&2; exit 2 ;;
esac
