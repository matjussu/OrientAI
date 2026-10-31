#!/bin/sh
# Recette v2t, R3 : rejeu ciblé alterné (avenant R3 de REGLE.md). Modèle : 2026-10-29_rejeu_v2s_d8/jouer_rejeu.sh, sans
# railway run (clé Mistral passée par l'environnement de la seule commande, décision de Jarvis du 30/10).
# Usage (racine du worktree) : sh results/multiversion/2026-10-30_recette_v2t/jouer_r3.sh <racine archive v2s> <base v2s>
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-dauphine
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
V2S_RACINE=$1
BASE_V2S=$2
BASE_V2T=$WT/data/processed/base_etape_c.sqlite
TAG=2026-10-30_r3_v2t
REC=$WT/results/multiversion/2026-10-30_recette_v2t
CONVS="V-INF-04 V-INF-05 V-INF-12 V-INF-14 V-INF-18 V-INF-19 V-MAT-10 V-MAT-14 V-MAT-15 V-SAN-01 V-SAN-05 V-SAN-07 V-SAN-11 V-SAN-15 V-SAN-20"
ECO="E2 E5 E6 E7 E9 E13"
mkdir -p $WT/results/multiversion/$TAG "$V2S_RACINE/results/multiversion"
[ -e "$V2S_RACINE/results/multiversion/$TAG" ] || ln -s $WT/results/multiversion/$TAG "$V2S_RACINE/results/multiversion/$TAG"
vert() {  # $1 version, $2 racine, $3 base, $4 conversation
  (cd "$2" && env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$3 ORIENTIA_V2_VERSION=$1 ORIENTIA_DATE_FIGEE=2026-10-13 \
     PYTHONPATH=$2 $PY -u -m src.eval.multiversion run --version $1 --banc vertical --tag $TAG --limite $4 \
     --plafond-mistral 4.60 --reserve-mistral 0.42)
  f=$WT/results/multiversion/$TAG/$1__vertical.jsonl
  if grep -q '"Status 402\|spending limit' "$f" 2>/dev/null; then echo "ARRÊT : refus 402 de Mistral"; exit 4; fi
  $PY $WT/results/multiversion/2026-10-29_rejeu_v2s_d8/controle_conversation.py "$f" $4 || { echo "ARRÊT : artefact"; exit 3; }
}
ECO_TOTAL=0
eco() {  # $1 version, $2 racine, $3 base, $4 lanceur (relatif à la racine), $5 question
  sortie=$(cd "$2" && env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$3 ORIENTIA_V2_VERSION=$1 \
     ORIENTIA_DATE_FIGEE=2026-10-13 PYTHONPATH=$2 $PY -u $4 --version $1 --plan recette_eco --prefixe r3_eco_$5 \
     --questions $5 --passes 1 --plafond 0.45 2>&1)
  echo "$sortie"
  if echo "$sortie" | grep -q 'Status 402\|spending limit'; then echo "ARRÊT : refus 402 de Mistral"; exit 4; fi
  cout=$(echo "$sortie" | sed -n 's/^total : \([0-9.]*\) USD facturés.*/\1/p' | tail -1)
  ECO_TOTAL=$($PY -c "print(round($ECO_TOTAL + ${cout:-0}, 6))")
  echo "éco cumulé : $ECO_TOTAL USD"
  if $PY -c "import sys;sys.exit(0 if $ECO_TOTAL > 0.90 else 1)"; then echo "ARRÊT : éco au-dessus de 0,90"; exit 5; fi
}
i=1
for c in $CONVS; do
  if [ $((i % 2)) -eq 1 ]; then vert v2s "$V2S_RACINE" $BASE_V2S $c; vert v2t "$WT" $BASE_V2T $c
  else vert v2t "$WT" $BASE_V2T $c; vert v2s "$V2S_RACINE" $BASE_V2S $c; fi
  i=$((i + 1))
done
echo "vertical : $($PY -c "import json;print(json.load(open('$WT/results/multiversion/$TAG/budget.json'))['depense_usd'].get('mistral',0))") USD"
for q in $ECO; do
  if [ $((i % 2)) -eq 1 ]; then
    eco v2s "$V2S_RACINE" $BASE_V2S results/multiversion/2026-10-29_recette_v2s/jouer_eco.py $q
    eco v2t "$WT" $BASE_V2T results/multiversion/2026-10-30_recette_v2t/jouer_eco.py $q
  else
    eco v2t "$WT" $BASE_V2T results/multiversion/2026-10-30_recette_v2t/jouer_eco.py $q
    eco v2s "$V2S_RACINE" $BASE_V2S results/multiversion/2026-10-29_recette_v2s/jouer_eco.py $q
  fi
  i=$((i + 1))
done
mkdir -p $REC/r3_eco
cp $V2S_RACINE/results/multiversion/2026-10-29_recette_v2s/reponses_r3_eco_*_v2s.json $REC/r3_eco/ 2>/dev/null
mv $REC/reponses_r3_eco_*_v2t.json $REC/r3_eco/ 2>/dev/null
echo "fini ; éco $ECO_TOTAL USD"
