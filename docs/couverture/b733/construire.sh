#!/usr/bin/env bash
# B733 (ordre 2026-11-29-1626) : base neuve, avec les deux colonnes du nom Parcoursup, dans un dossier neuf de
# clairiere/ref. Méthode de docs/catalogue/v3b/construction/construire.sh (19/11), réduite à ce lot.
# Usage : construire.sh <etape>, une étape à la fois, dans l'ordre :
#   prep       code figé (git archive de B733_SHA), bruts copiés (liens compris), data/processed lié
#   corpus     catalogue 2026, puis A, B1, B2 ; chaque empreinte doit être celle de la construction de la base servie
#              (ref/v3b-construction-2026-11-19d/sha.txt, corpus 4c4e1dd5 du manifeste de 6c6761484548), sinon ARRÊT :
#              le corpus d'entrée aurait bougé et la comparaison table par table ne prouverait rien
#   reelle     étape C sans contrôles -> base_etape_c.sqlite.a_controler
#   controles  contrôles seuls, puis promotion ; exports supprimés ; base et manifeste copiés dans DURABLE
# Mesure du 29/11 qui fonde le témoin : entre 7ff1057d (code de la base servie) et main a8f8cbfe, src/collect et
# data/reference ne diffèrent que par prepas.py et fiche_ecole_ref.py, qu'aucun module de la chaîne n'importe (import de
# base_etape_c, corpus_etape_a, _b, _b2, session_catalogue : ni l'un ni l'autre dans sys.modules).
# Chaque étape lourde : flock -n /tmp/clairiere-lourd.lock et garde.sh (seuils disque 10 752 Mo sur C:, mémoire 300 Mo
# pour reelle, 1 Go ailleurs, ceux du 19/11).
set -eu
ETAPE=${1:?étape}
SHA=${B733_SHA:?B733_SHA : commit du code à construire}
REF=${B733_TRAVAIL:?B733_TRAVAIL : dossier de travail dans le scratchpad de la session}
DURABLE=${B733_DURABLE:-$HOME/projets/clairiere/ref/b733-construction-2026-11-29}
WT=$HOME/projets/clairiere/worktrees/moteur-b733
PY=$WT/.venv/bin/python
CODE=$REF/code
OUT=$REF/out
ATTENDU=$HOME/projets/clairiere/ref/v3b-construction-2026-11-19d/sha.txt
GARDE=$CODE/docs/catalogue/v3b/construction/garde.sh
mkdir -p "$REF" "$OUT" "$DURABLE"
echo "$(date +%H:%M:%S) étape $ETAPE : C: $(df -BM --output=avail /mnt/c | tail -1 | tr -dc 0-9) Mo disponibles" >> "$OUT/disque.txt"
garder() { cp -p "$OUT"/*.log "$OUT"/*.txt "$DURABLE"/ 2>/dev/null || true; }
trap garder EXIT
lourd() {   # lourd <nom> <seuil_memoire_Mo> <commande...>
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
  sha256sum "$OUT/session_catalogue_2026.manifest.json" > "$OUT/catalogue_sha.txt"
  lourd A 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_a --sortie "$OUT/a.json" > "$OUT/a.log" 2>&1
  lourd B 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b --entree "$OUT/a.json" --sortie "$OUT/b1.json" > "$OUT/b.log" 2>&1
  sha256sum "$OUT/a.json" "$OUT/b1.json" > "$OUT/sha.txt"; rm -f "$OUT/a.json"
  lourd B2 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b2 --entree "$OUT/b1.json" --sortie "$OUT/b2.json" > "$OUT/b2.log" 2>&1
  sha256sum "$OUT/b2.json" >> "$OUT/sha.txt"; rm -f "$OUT/b1.json"
  diff <(awk '{print $1}' "$OUT/sha.txt") <(awk '{print $1}' "$ATTENDU") > "$OUT/temoin_corpus.txt" \
    || { echo "ARRÊT : le corpus ne redonne pas les empreintes de la construction de la base servie" >&2; exit 1; }
  echo "corpus identique à celui de la base servie (a, b1, b2)" | tee -a "$OUT/temoin_corpus.txt" ;;
reelle)
  cd "$CODE"
  lourd C1 300 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --corpus "$OUT/b2.json" --sortie "$OUT" \
    --sans-copie-resultats --sans-controles > "$OUT/c1.log" 2>&1 ;;
controles)
  cd "$CODE"
  lourd C2 1024 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --sortie "$OUT" --sans-copie-resultats \
    --controler-seulement > "$OUT/c2.log" 2>&1 || code=$?
  rm -f "$OUT/base_etape_c.explorateur.json" "$OUT/base_etape_c_formations.csv"
  if [ "${code:-0}" = 0 ]; then
    cp -p "$OUT/base_etape_c.sqlite" "$OUT/base_etape_c.manifest.json" "$DURABLE"/
    chmod a-w "$DURABLE/base_etape_c.sqlite"
    echo "base promue : $DURABLE/base_etape_c.sqlite" >> "$OUT/c2.log"
  fi
  exit "${code:-0}" ;;
*) echo "étape inconnue : $ETAPE" >&2; exit 2 ;;
esac
