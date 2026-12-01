#!/usr/bin/env bash
# Train « vérité » (ordre 2026-11-30-2035) : base NEUVE, chaîne complète A, B, B2, C, sur le modèle de
# docs/catalogue/v3b/construction/construire.sh (verrou /tmp/clairiere-lourd.lock, garde.sh de Claudette 1, inchangée).
# Pourquoi la chaîne complète : le corpus d'entrée de la base servie 9956b97769a3 (b2.json, sha 4c4e1dd50528, manifeste
# entrees.corpus) vivait dans un brouillon de session qui n'existe plus (constaté le 30/11). On le refait, on ne le suppose
# pas : le code de la prod (71c8bdff) doit d'abord redonner ce corpus à l'octet (témoin d'instrument : bruts, catalogue,
# environnement), sinon rien de la suite ne vaut.
# Usage : construire.sh <etape>, une étape à la fois, dans l'ordre :
#   prep       code du train et code de la prod (git archive), data/processed suivi + formations.json lié en lecture,
#              bruts liés en lecture (ref/v3b-construction-2026-11-19/code/data/raw : 33 sources conformes au verrou et
#              au manifeste de 9956b97769a3, vérifié le 30/11)
#   temoin     catalogue 2026 (sha d1d1264f… du manifeste) puis corpus A, B, B2 du code de la prod : b2 = 4c4e1dd5…
#   corpus     corpus A, B, B2 du train ; b2 comparé fiche à fiche à celui de la prod (attendu : B510 seul)
#   reelle     étape C du train, sans contrôles
#   controles  contrôles seuls, puis promotion dans DURABLE
#   ecarts     comparaison table par table avec 9956b97769a3 (SQL, temporaires sur disque)
# Chaque étape lourde : flock -n, garde 10 752 Mo sur C:, mémoire 300 Mo pour reelle, 1 Go ailleurs (règle du 18/11).
set -eu
ETAPE=${1:?étape}
SHA=${TRAIN_SHA:?TRAIN_SHA : tête poussée de train/verite-2026-12-01}
SHA_PROD=71c8bdff603b78ad7de0cd0a40701be8320cb500
W=${TRAIN_TRAVAIL:?TRAIN_TRAVAIL : dossier de travail dans le brouillon de la session}
CLAIRIERE=$HOME/projets/clairiere
DURABLE=$CLAIRIERE/ref/train-verite-2026-12-01/base
WT=$CLAIRIERE/worktrees/moteur-train-verite
PY=$WT/.venv/bin/python
RAW=$CLAIRIERE/ref/v3b-construction-2026-11-19/code/data/raw
SERVIE=$CLAIRIERE/ref/b733-construction-2026-11-29/base_etape_c.sqlite
GARDE=$WT/docs/catalogue/v3b/construction/garde.sh
CODE=$W/code; CODE_PROD=$W/code_prod; OUT=$W/out; AV=$W/out/prod
B2_SERVIE=4c4e1dd50528bc9d1a820ea07d0c3e8e2c68cfb5c1223a02554e254ad09cee14
CATALOGUE=d1d1264f41d935112e1f36672e96f1a58da9d82b955ec5d94776d3faba9f808d
mkdir -p "$OUT" "$AV" "$DURABLE"
echo "$(date +%H:%M:%S) étape $ETAPE : C: $(df -BM --output=avail /mnt/c | tail -1 | tr -dc 0-9) Mo, mémoire $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) Mo" >> "$OUT/disque.txt"
# Les journaux de la prod (témoin) sont préfixés : sans préfixe, leur sha.txt écrasait celui de la base (vu le 30/11).
garder() { cp -p "$OUT"/*.log "$OUT"/*.txt "$DURABLE"/ 2>/dev/null || true
           for f in "$AV"/*.log "$AV"/*.txt; do [ -e "$f" ] && cp -p "$f" "$DURABLE/prod_$(basename "$f")"; done; true; }
trap garder EXIT
lourd() {   # lourd <nom> <seuil_memoire_Mo> <commande...>
  local nom=$1 mem=$2; shift 2
  flock -n -o /tmp/clairiere-lourd.lock "$GARDE" 10752 "$mem" "$OUT/garde.log" -- \
    /usr/bin/time -f "$nom %e s %M Ko" -a -o "$OUT/temps.txt" "$@"
}
corpus() {  # corpus <dossier du code> <sortie> <préfixe>
  local c=$1 o=$2 p=$3; cd "$c"
  lourd "${p}A" 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_a --sortie "$o/a.json" > "$o/a.log" 2>&1
  lourd "${p}B" 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b --entree "$o/a.json" --sortie "$o/b1.json" > "$o/b.log" 2>&1
  sha256sum "$o/a.json" "$o/b1.json" > "$o/sha.txt"; rm -f "$o/a.json"
  lourd "${p}B2" 1024 timeout --foreground -s KILL 300 "$PY" -m src.collect.corpus_etape_b2 --entree "$o/b1.json" --sortie "$o/b2.json" > "$o/b2.log" 2>&1
  sha256sum "$o/b2.json" >> "$o/sha.txt"; rm -f "$o/b1.json"
}
export ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=$OUT
case $ETAPE in
prep)
  for d in "$CODE" "$CODE_PROD"; do [ ! -e "$d" ] || { echo "$d existe déjà" >&2; exit 2; }; done
  mkdir -p "$CODE" "$CODE_PROD" "$W/processed"
  git -C "$WT" archive "$SHA" src docs data/reference data/procedures results/concordance results/donnee_etape_c | tar -x -C "$CODE"
  git -C "$WT" archive "$SHA_PROD" src docs data/reference data/procedures results/concordance results/donnee_etape_c | tar -x -C "$CODE_PROD"
  # data/processed : un lien par fichier suivi par git (inchangés entre la prod et le train : git diff vide le 30/11), plus
  # formations.json ; liés en lecture, pas copiés (189 Mo de marge disque, relevé du 30/11 à 11,6 Go). Les étapes
  # écrivent dans --sortie, jamais ici.
  git -C "$WT" diff --quiet "$SHA_PROD" "$SHA" -- data/processed || { echo "ARRÊT : data/processed diffère" >&2; exit 2; }
  git -C "$WT" ls-tree --name-only "$SHA_PROD" data/processed/ | while read -r f; do ln -s "$WT/$f" "$W/processed/"; done
  ln -s "$CLAIRIERE/moteur/data/processed/formations.json" "$W/processed/formations.json"     # lu, jamais écrit
  for d in "$CODE" "$CODE_PROD"; do ln -s "$RAW" "$d/data/raw"; ln -s "$W/processed" "$d/data/processed"; done
  echo "code $SHA ; prod $SHA_PROD" > "$OUT/code.txt" ;;
temoin)
  cd "$CODE_PROD"
  env -u ORIENTIA_CATALOGUE -u ORIENTIA_CATALOGUE_DIR timeout --foreground 300 "$PY" -m src.collect.session_catalogue \
    --annee 2026 --sortie "$OUT" > "$OUT/sc.log" 2>&1
  [ "$(sha256sum < "$OUT/session_catalogue_2026.manifest.json" | cut -d' ' -f1)" = "$CATALOGUE" ] \
    || { echo "ARRÊT : le catalogue 2026 ne redonne pas celui du manifeste de 9956b97769a3" >&2; exit 1; }
  corpus "$CODE_PROD" "$AV" P
  [ "$(awk 'END{print $1}' "$AV/sha.txt")" = "$B2_SERVIE" ] \
    || { echo "ARRÊT : le code de la prod ne redonne pas le corpus de la base servie" >&2; exit 1; }
  echo "témoin vert : catalogue et corpus de la base servie redonnés à l'octet" | tee "$AV/temoin.txt" ;;
corpus)
  [ -e "$AV/temoin.txt" ] || { echo "témoin non joué ou rouge" >&2; exit 1; }
  corpus "$CODE" "$OUT" T
  "$PY" "$WT/docs/prod/2026-12-01-train-verite/ecarts_corpus.py" "$AV/b2.json" "$OUT/b2.json" > "$OUT/ecarts_corpus.txt" 2>&1
  rm -f "$AV/b2.json"; cat "$OUT/ecarts_corpus.txt" ;;
reelle)
  cd "$CODE"
  lourd C1 300 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --corpus "$OUT/b2.json" --sortie "$OUT" \
    --sans-copie-resultats --sans-controles > "$OUT/c1.log" 2>&1 ;;
controles)
  cd "$CODE"
  lourd C2 1024 timeout --foreground -s KILL 900 "$PY" -m src.collect.base_etape_c --sortie "$OUT" --sans-copie-resultats \
    --controler-seulement > "$OUT/c2.log" 2>&1 || code=$?
  if [ "${code:-0}" = 0 ]; then
    rm -f "$OUT/b2.json" "$OUT/base_etape_c.explorateur.json" "$OUT/base_etape_c_formations.csv"
    mv "$OUT/base_etape_c.sqlite" "$OUT/base_etape_c.manifest.json" "$DURABLE"/; chmod a-w "$DURABLE/base_etape_c.sqlite"
    sha256sum "$DURABLE/base_etape_c.sqlite" "$DURABLE/base_etape_c.manifest.json" > "$DURABLE/base_sha.txt"
  fi
  exit "${code:-0}" ;;
ecarts)
  lourd ECARTS 1024 timeout --foreground -s KILL 1800 env SQLITE_TMPDIR="$OUT" "$PY" \
    "$WT/docs/prod/2026-12-01-train-verite/ecarts_base.py" "$SERVIE" "$DURABLE/base_etape_c.sqlite" > "$OUT/ecarts_base.txt" 2>&1
  cat "$OUT/ecarts_base.txt" ;;
*) echo "étape inconnue : $ETAPE" >&2; exit 2 ;;
esac
