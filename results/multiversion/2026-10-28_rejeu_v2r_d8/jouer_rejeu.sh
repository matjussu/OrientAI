#!/bin/sh
# Rejeu ciblé de D1b, recette P1 (REGLE.md de 2026-10-28_recette_v2r, section 7). Conversations en cause : celles des 2
# tours de la v2r en échéance au vertical (V-INF-14.0, V-MAT-14.1), jouées en entier : 4 tours par version et par passe.
# 2 passes ; alternance conversation par conversation, ordre inversé d'une passe à l'autre (repris de
# 2026-10-26_rejeu_v2p_d8/jouer_rejeu.sh). v2p : git archive de main fd84ccac (src_v2_sha 1fdc4860dbb1, filets B172 et
# B174 compris) sur la base de prod 2389eda134b9 ; v2r : ce worktree sur la base L3. Un tag par passe ; dans l'archive,
# results/multiversion/<tag> est un lien vers le dossier du tag de ce worktree. Plafond 1,75 USD par passe, 3,50 au total.
# Usage : sh jouer_rejeu.sh <racine archive v2p>
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
PY=$WT/.venv/bin/python
V2P_RACINE=$1
BASE_V2P=$WT/data/processed/base_etape_c_v2p.sqlite
BASE_V2R=$WT/data/processed/base_etape_c.sqlite
CONVS="V-INF-14 V-MAT-14"
jouer() {  # $1 version, $2 racine, $3 base, $4 conversation, $5 tag
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$3 ORIENTIA_V2_VERSION=$1 ORIENTIA_DATE_FIGEE=2026-10-13 \
     PYTHONPATH=$2 $PY -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $5 --limite $4 --plafond-mistral 1.75 --reserve-mistral 0.42)
}
for passe in 1 2; do
  TAG=2026-10-28_rejeu_v2r_d8_p$passe
  mkdir -p $WT/results/multiversion/$TAG "$V2P_RACINE/results/multiversion"
  [ -e "$V2P_RACINE/results/multiversion/$TAG" ] || ln -s $WT/results/multiversion/$TAG "$V2P_RACINE/results/multiversion/$TAG"
  i=$passe
  for c in $CONVS; do
    if [ $((i % 2)) -eq 1 ]; then jouer v2p "$V2P_RACINE" $BASE_V2P $c $TAG; jouer v2r "$WT" $BASE_V2R $c $TAG
    else jouer v2r "$WT" $BASE_V2R $c $TAG; jouer v2p "$V2P_RACINE" $BASE_V2P $c $TAG; fi
    i=$((i + 1))
  done
done
echo "fini"
