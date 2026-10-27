#!/bin/sh
# Éclaireur v2q contre v2p (REGLE.md de ce dossier), chez Scaleway, alterné question par question, en série.
# v2p : git archive de main 3e751517 (src_v2_sha 1fdc4860dbb1, la prod) dans le scratchpad, dont
# results/multiversion/<tag> est un lien vers ce dossier ; v2q : le worktree. Même tag, donc même registre de budget
# (un seul plafond pour les deux versions), même base, même date figée, même environnement.
# Usage : sh jouer_eclaireur.sh <racine archive v2p> <plafond USD> <marge USD par tour> [questions...]
set -u
TAG=2026-10-27_eclaireur_v2q
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
V2P_RACINE=$1
PLAFOND=$2
MARGE=$3
shift 3
QUESTIONS=${*:-$(cd "$WT" && .venv/bin/python results/multiversion/$TAG/choisir_questions.py | sed -n 's/^LIMITE=//p' | tr ',' ' ')}
jouer() {  # $1 version, $2 racine, $3 conversation
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=$1 \
     ORIENTIA_DATE_FIGEE=2026-10-27 $WT/.venv/bin/python -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $TAG --limite $3 --plafond-mistral $PLAFOND --reserve-mistral $MARGE)
}
i=0
for q in $QUESTIONS; do
  if [ $((i % 2)) -eq 0 ]; then jouer v2p "$V2P_RACINE" $q; jouer v2q "$WT" $q
  else jouer v2q "$WT" $q; jouer v2p "$V2P_RACINE" $q; fi
  i=$((i + 1))
done
echo "fini"
