#!/usr/bin/env bash
# V3b couche 1 : vraie construction de la base (PR B de Claudette 1 + couche 1), méthode éprouvée par Claudette 1 le
# 18/11 (deux temps : construction sans contrôles, puis contrôles seuls). Plan : PLAN-construction-couche1.md, section 5.
# Usage : construire.sh <etape>, une étape à la fois, dans l'ordre :
#   prep       code figé (git archive du SHA ci-dessous), bruts copiés, data/processed lié (lecture : formations.json)
#   corpus     catalogue 2026 ; corpus AVANT (code de la base de contrôle, b6edb4a0) qui doit redonner ses empreintes
#              (témoin d'instrument), puis corpus du code : a.json identique, b1 et b2 comparés ligne à ligne à ceux
#              d'avant, chaque écart rangé sous P1 ou P4 (ecarts.py), tout autre écart arrête (fusion du 19/11)
#   reelle     étape C sans contrôles -> base_etape_c.sqlite.a_controler (b2.json gardé)
#   blanc      étape C, levier construction_a_blanc, sans contrôles (témoin canonique) ; puis b2.json supprimé
#   controles  contrôles seuls de la base réelle, puis promotion ; exports supprimés
#   (ordre du 19/11 après-midi : canonique, puis temoins ; voir l'étape canonique)
#   temoins    contrôles globaux verts sur la base promue, puis un levier par contrôle sur une copie jetable
#              (tests/test_v3b_controles_globaux.py, refus du 18/11) ; copie supprimée
#   canonique  témoin canonique (blanc contre réelle, isole la couche 1), puis base de contrôle de la PR B contre la
#              base à blanc : chaque écart rangé sous P1, P4, P6 ou M19r (ecarts.py), rien d'inexpliqué ; blanc supprimé
# Chaque étape lourde : flock -n sur /tmp/clairiere-lourd.lock, garde.sh (celle de Claudette 1, seuil mémoire en
# argument) : mémoire 300 Mo pour reelle et blanc seulement (accord Matteo 15767, précision de Jarvis du 18/11), 1 Go
# ailleurs ; disque 10 752 Mo sur C:. C: relevé avant chaque étape ; /usr/bin/time pour le pic.
set -eu
ETAPE=${1:?étape}
SHA=${V3B_SHA:?V3B_SHA : SHA du code à construire (tête poussée de feat/v3b-couche1-c3)}
# Travail dans le scratchpad de la session (V3B_TRAVAIL), que la session a le droit de nettoyer ; ne va dans DURABLE
# que ce qui doit durer : journaux, empreintes, sorties des comparaisons (à la fin de chaque étape), puis la base promue
# et son manifeste (à la fin de canonique, si tout est vert). Décision de Jarvis du 19/11, après deux suppressions
# refusées hors de la zone de la session (dossiers du 18/11 et du 19/11 au matin, laissés tels quels).
REF=${V3B_TRAVAIL:?V3B_TRAVAIL : dossier de travail dans le scratchpad de la session}
# Durable de la construction : -19b porte la base du 19/11 au matin (bf5d8e0da77a) ; la reconstruction de l'après-midi
# (points 4 et 5 de la contre-relecture) est dans -19c ; celle de A4 (prix d'un an) va dans -19d, sans rien écraser.
DURABLE=${V3B_DURABLE:-$HOME/projets/_orientai-ref/v3b-construction-2026-11-19d}
WT=$HOME/projets/OrientIA-wt-vitesse2
PY=$WT/.venv/bin/python
CODE=$REF/code
SHA_AVANT=b6edb4a0bd19a7c3d37d5aff0413c5ea981b04df    # code de la base de contrôle (ctrl/apres/code.txt)
CODE_AVANT=$REF/code_avant
OUT=$REF/out
CTRL=$HOME/projets/_orientai-ref/relecture-prod-base-2026-11-18/ctrl/apres     # lecture seule (Claudette 1)
GARDE=$WT/docs/catalogue/v3b/construction/garde.sh
mkdir -p "$REF" "$OUT"
echo "$(date +%H:%M:%S) étape $ETAPE : C: $(df -BM --output=avail /mnt/c | tail -1 | tr -dc 0-9) Mo disponibles" >> "$OUT/disque.txt"
garder() {  # journaux et empreintes vers DURABLE, à la sortie de chaque étape (réussie ou non)
  mkdir -p "$DURABLE/avant"
  cp -p "$OUT"/*.log "$OUT"/*.txt "$DURABLE"/ 2>/dev/null || true
  cp -p "$OUT"/avant/*.log "$OUT"/avant/*.txt "$DURABLE"/avant/ 2>/dev/null || true
}
trap garder EXIT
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
  [ ! -e "$CODE_AVANT" ] || { echo "$CODE_AVANT existe déjà" >&2; exit 2; }
  mkdir -p "$CODE_AVANT"
  git -C "$WT" archive "$SHA_AVANT" src data/reference data/procedures | tar -x -C "$CODE_AVANT"
  ln -s "$CODE/data/raw" "$CODE_AVANT/data/raw"; ln -s "$WT/data/processed" "$CODE_AVANT/data/processed"
  echo "code $SHA ; corpus avant $SHA_AVANT" > "$OUT/code.txt" ;;
corpus)
  cd "$CODE"
  env -u ORIENTIA_CATALOGUE -u ORIENTIA_CATALOGUE_DIR timeout --foreground 300 "$PY" -m src.collect.session_catalogue \
    --annee 2026 --sortie "$OUT" > "$OUT/sc.log" 2>&1
  # 1. Corpus AVANT, par le code de la base de contrôle : il doit redonner les trois empreintes de Claudette 1
  #    (ctrl/apres/sha.txt), sinon l'instrument (bruts, catalogue, environnement) a bougé et rien de la suite ne vaut.
  #    Les b1 et b2 d'hier n'existent plus (supprimés par l'étape corpus du 18/11) : on les refait, on ne les suppose pas.
  AV=$OUT/avant; mkdir -p "$AV"; cd "$CODE_AVANT"
  lourd Aavant 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_a --sortie "$AV/a.json" > "$AV/a.log" 2>&1
  lourd Bavant 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b --entree "$AV/a.json" --sortie "$AV/b1.json" > "$AV/b.log" 2>&1
  sha256sum "$AV/a.json" "$AV/b1.json" > "$AV/sha.txt"; rm -f "$AV/a.json"
  lourd B2avant 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b2 --entree "$AV/b1.json" --sortie "$AV/b2.json" > "$AV/b2.log" 2>&1
  sha256sum "$AV/b2.json" >> "$AV/sha.txt"
  diff <(awk '{print $1}' "$AV/sha.txt") <(awk '{print $1}' "$CTRL/sha.txt" | head -3) \
    || { echo "ARRÊT : le corpus avant ne redonne pas les empreintes de la base de contrôle" >&2; exit 1; }
  echo "corpus avant identique à celui de la base de contrôle"
  # 2. Corpus du code. Supposé, non mesuré (Claudette 1, 19/11) : a.json inchangé (corpus_etape_a n'importe ni
  #    insertion.py ni sante.py) ; b1 change par insertion.py (P1), b2 par insertion.py et collect/sante.py (P1, P4).
  cd "$CODE"
  lourd A 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_a --sortie "$OUT/a.json" > "$OUT/a.log" 2>&1
  lourd B 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b --entree "$OUT/a.json" --sortie "$OUT/b1.json" > "$OUT/b.log" 2>&1
  sha256sum "$OUT/a.json" "$OUT/b1.json" > "$OUT/sha.txt"; rm -f "$OUT/a.json"
  [ "$(awk 'NR==1{print $1}' "$OUT/sha.txt")" = "$(awk 'NR==1{print $1}' "$AV/sha.txt")" ] \
    || { echo "ARRÊT : a.json a changé, ce que rien dans la fusion n'explique" >&2; exit 1; }
  ECARTS="env PYTHONPATH=$CODE $PY $CODE/docs/catalogue/v3b/construction/ecarts.py"
  $ECARTS corpus "$AV/b1.json" "$OUT/b1.json" --attendus P1,R4 > "$OUT/ecarts_b1.log" 2>&1 || { cat "$OUT/ecarts_b1.log"; exit 1; }
  rm -f "$AV/b1.json"
  lourd B2 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b2 --entree "$OUT/b1.json" --sortie "$OUT/b2.json" > "$OUT/b2.log" 2>&1
  sha256sum "$OUT/b2.json" >> "$OUT/sha.txt"; rm -f "$OUT/b1.json"
  $ECARTS corpus "$AV/b2.json" "$OUT/b2.json" --attendus P1,P4,R4 > "$OUT/ecarts_b2.log" 2>&1 || { cat "$OUT/ecarts_b2.log"; exit 1; }
  rm -f "$AV/b2.json"
  cat "$OUT/ecarts_b1.log" "$OUT/ecarts_b2.log" ;;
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
  if [ "${code:-0}" = 0 ] && [ -e "$OUT/canonique.ok" ]; then   # les deux étapes vertes : la base quitte le scratchpad
    mkdir -p "$DURABLE"; mv "$OUT/base_etape_c.sqlite" "$OUT/base_etape_c.manifest.json" "$DURABLE"/
    echo "base promue : $DURABLE/base_etape_c.sqlite" >> "$OUT/temoins.log"
  fi
  exit "${code:-0}" ;;
canonique)
  cd "$CODE"
  BLANC=$OUT/base_etape_c.sabote-construction_a_blanc.sqlite.a_controler
  lourd CANON 1024 timeout --foreground -s KILL 900 env SQLITE_TMPDIR="$OUT" "$PY" -c '
import sqlite3, sys
from src.collect import controles_v3b as C
ro = lambda p: sqlite3.connect(f"file:{p}?mode=ro", uri=True)
reelle = ro(sys.argv[2])
ecarts = C.canonique(ro(sys.argv[1]), reelle)
print("blanc contre réelle :", ecarts or "identiques hors couche 1")
sys.exit(1 if ecarts else 0)
' "$BLANC" "$OUT/base_etape_c.sqlite" > "$OUT/canonique.log" 2>&1 || code=$?
  # Fusion du 19/11 : la base de contrôle (code b6edb4a0) n'est plus « identique hors couche 1 » ; chaque écart doit
  # être rangé sous P1, P4, P6 ou M19r (ecarts.py). Répétition à sec du 19/11 contre la base candidate du 18/11 : 0 écart
  # inexpliqué, M19r 29 876 lignes (le total du commit 46764645), P1, P4 et P6 absents (pas encore dans ce code).
  lourd ECARTS 1024 timeout --foreground -s KILL 900 env SQLITE_TMPDIR="$OUT" PYTHONPATH="$CODE" "$PY" \
    "$CODE/docs/catalogue/v3b/construction/ecarts.py" base "$CTRL/base_etape_c.sqlite" "$BLANC" >> "$OUT/canonique.log" 2>&1 \
    || code=$?
  rm -f "$BLANC"
  # Ordre canonique puis temoins (accord de Jarvis du 19/11, après-midi) : canonique, en lecture seule, libère la base à
  # blanc (439 Mo) avant la copie jetable des témoins. Relevés du 19/11 : C: 11 506 Mo après controles, point bas prévu
  # des témoins vers 11 060 dans l'ordre d'avant, sous le seuil de 11 000 ; trois suppressions hors du scratchpad
  # refusées par le harnais. La base ne quitte le scratchpad qu'à la fin de temoins, si canonique est vert aussi.
  [ "${code:-0}" = 0 ] && touch "$OUT/canonique.ok"
  exit "${code:-0}" ;;
*) echo "étape inconnue : $ETAPE" >&2; exit 2 ;;
esac
