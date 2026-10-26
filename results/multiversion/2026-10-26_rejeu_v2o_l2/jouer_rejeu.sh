#!/bin/sh
# Rejeu ciblé v2l contre v2o-L2 (CRITERE.md de ce dossier), alterné conversation par conversation.
# v2l : git archive de main b6e512e1 (src_v2_sha d10e3f72768e) dans le scratchpad, dont results/multiversion/<tag> est un
# lien vers ce dossier ; v2o-L2 : le worktree. Même tag, même registre de budget, même environnement.
# Usage : sh jouer_rejeu.sh <racine archive v2l> <plafond USD>
set -u
TAG=2026-10-26_rejeu_v2o_l2
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
V2L_RACINE=$1
PLAFOND=$2
CONVS="V-INF-01 V-INF-03 V-INF-05 V-INF-07 V-INF-10 V-INF-14 V-INF-15 V-INF-21 V-SAN-05 V-SAN-09 V-SAN-11 V-SAN-12 V-SAN-20"
jouer() {  # $1 version, $2 racine, $3 conversation
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
     ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=$1 \
     ORIENTIA_DATE_FIGEE=2026-10-13 .venv/bin/python -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $TAG --limite $3 --plafond-mistral $PLAFOND --reserve-mistral 0.42)
}
i=0
for c in $CONVS; do
  if [ $((i % 2)) -eq 0 ]; then jouer v2l "$V2L_RACINE" $c; jouer v2o "$WT" $c
  else jouer v2o "$WT" $c; jouer v2l "$V2L_RACINE" $c; fi
  i=$((i + 1))
done
echo "fini"
