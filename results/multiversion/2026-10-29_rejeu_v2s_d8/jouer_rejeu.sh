#!/bin/sh
# Rejeu ciblé de D8, recette P2 (REGLE.md de 2026-10-29_recette_v2s, section 7 de la règle P1 et avenant 2). Conversations
# en cause : les 6 du vertical dont un tour v2s est en échéance (V-INF-14, V-SAN-01, V-SAN-05, V-SAN-20, V-INF-04,
# V-INF-05), jouées en entier : 13 tours par version et par passe. 2 passes ; alternance conversation par conversation,
# ordre inversé d'une passe à l'autre (repris de 2026-10-28_rejeu_v2r_d8/jouer_rejeu.sh). v2r : git archive de main
# 90624c9f (src_v2_sha bcfb243c8b67) sur la base de prod L3 53587eaf2615 (copie de ~/projets/.orientia-bases-ref/l3_v2r) ;
# v2s : ce worktree sur la base P2 a54f69f9a042. Un tag par passe ; dans l'archive, results/multiversion/<tag> est un lien
# vers le dossier du tag de ce worktree. Plafond du rejeu 5,00 USD (avenant 2) : registre de 2,92 par passe (2,50 + la
# réserve de 0,42 que la garde pose avant chaque conversation), et arrêt après la passe 1 si elle a dépassé 2,50.
# Contrôle d'artefacts après chaque conversation, pour les deux versions (controle_conversation.py) ; arrêt sur un 402.
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_rejeu_v2s_d8/jouer_rejeu.sh <racine archive v2r>
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-couv
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
V2R_RACINE=$1
BASE_V2R=/home/matteo_linux/projets/.orientia-bases-ref/l3_v2r/base_etape_c.sqlite
BASE_V2S=$WT/data/processed/base_etape_c.sqlite
CONVS="V-INF-14 V-SAN-01 V-SAN-05 V-SAN-20 V-INF-04 V-INF-05"
jouer() {  # $1 version, $2 racine, $3 base, $4 conversation, $5 tag
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$3 ORIENTIA_V2_VERSION=$1 ORIENTIA_DATE_FIGEE=2026-10-13 \
     PYTHONPATH=$2 $PY -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $5 --limite $4 --plafond-mistral 2.92 --reserve-mistral 0.42)
  f=$WT/results/multiversion/$5/$1__vertical.jsonl
  if grep -q '"Status 402\|spending limit' "$f" 2>/dev/null; then echo "ARRÊT : refus 402 de Mistral"; exit 4; fi
  $PY $WT/results/multiversion/2026-10-29_rejeu_v2s_d8/controle_conversation.py "$f" $4 || { echo "ARRÊT : artefact"; exit 3; }
}
for passe in 1 2; do
  TAG=2026-10-29_rejeu_v2s_d8_p$passe
  mkdir -p $WT/results/multiversion/$TAG "$V2R_RACINE/results/multiversion"
  [ -e "$V2R_RACINE/results/multiversion/$TAG" ] || ln -s $WT/results/multiversion/$TAG "$V2R_RACINE/results/multiversion/$TAG"
  i=$passe
  for c in $CONVS; do
    if [ $((i % 2)) -eq 1 ]; then jouer v2r "$V2R_RACINE" $BASE_V2R $c $TAG; jouer v2s "$WT" $BASE_V2S $c $TAG
    else jouer v2s "$WT" $BASE_V2S $c $TAG; jouer v2r "$V2R_RACINE" $BASE_V2R $c $TAG; fi
    i=$((i + 1))
  done
  depense=$($PY -c "import json;print(json.load(open('$WT/results/multiversion/$TAG/budget.json'))['depense_usd'].get('mistral',0))")
  echo "passe $passe : $depense USD"
  if [ "$passe" = 1 ] && $PY -c "import sys;sys.exit(0 if $depense > 2.50 else 1)"; then echo "ARRÊT : passe 1 au-dessus de 2,50"; exit 5; fi
done
echo "fini"
