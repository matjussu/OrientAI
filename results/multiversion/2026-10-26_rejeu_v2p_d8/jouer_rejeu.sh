#!/bin/sh
# Rejeu ciblé de D8, recette v2p (REGLE.md de 2026-10-26_recette_v2p, section 6, amendée par Jarvis le 26/10 ; go de Jarvis
# du 26/10, 19:14Z). Conversations en cause : celles des 5 tours de la v2p en échéance au vertical (V-INF-04.1, V-INF-04.2,
# V-INF-07.0, V-INF-19.1, V-INF-21.0), jouées en entier : 7 tours par version et par passe. 2 passes ; alternance
# conversation par conversation, l'ordre inversé d'une passe à l'autre (repris de 2026-10-26_rejeu_v2o_l2/jouer_rejeu.sh).
# v2l : git archive de main b6e512e1 (src_v2_sha d10e3f72768e, prompt v7.1) sur la base de prod 8f1827b322de ; v2p : ce
# worktree (1fdc4860dbb1, v8) sur sa base 2389eda134b9. Un tag par passe (le lanceur saute une conversation déjà jouée
# dans son tag) ; dans l'archive, results/multiversion/<tag> est un lien vers le dossier du tag de ce worktree.
# Plafond : 1,75 USD par passe, 3,50 au total (REGLE) ; réserve 0,42.
# Usage : sh jouer_rejeu.sh <racine archive v2l>
set -u
WT=/home/matteo_linux/projets/OrientIA-wt-eco
PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
V2L_RACINE=$1
BASE_V2L=/home/matteo_linux/projets/OrientIA-wt-v2m/data/processed/base_etape_c.sqlite
BASE_V2P=$WT/data/processed/base_etape_c.sqlite
CONVS="V-INF-04 V-INF-07 V-INF-19 V-INF-21"
jouer() {  # $1 version, $2 racine, $3 base, $4 conversation, $5 tag
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
     ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$3 ORIENTIA_V2_VERSION=$1 ORIENTIA_DATE_FIGEE=2026-10-13 \
     PYTHONPATH=$2 $PY -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $5 --limite $4 --plafond-mistral 1.75 --reserve-mistral 0.42)
}
for passe in 1 2; do
  TAG=2026-10-26_rejeu_v2p_d8_p$passe
  mkdir -p $WT/results/multiversion/$TAG "$V2L_RACINE/results/multiversion"
  [ -e "$V2L_RACINE/results/multiversion/$TAG" ] || ln -s $WT/results/multiversion/$TAG "$V2L_RACINE/results/multiversion/$TAG"
  i=$passe
  for c in $CONVS; do
    if [ $((i % 2)) -eq 1 ]; then jouer v2l "$V2L_RACINE" $BASE_V2L $c $TAG; jouer v2p "$WT" $BASE_V2P $c $TAG
    else jouer v2p "$WT" $BASE_V2P $c $TAG; jouer v2l "$V2L_RACINE" $BASE_V2L $c $TAG; fi
    i=$((i + 1))
  done
done
echo "fini"
