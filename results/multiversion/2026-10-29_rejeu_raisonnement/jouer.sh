#!/bin/sh
# Rejeu du raisonnement (REGLE.md de ce dossier, go de Matteo 13774) : bras A (v2r de la prod, archive de origin/main
# plus les fichiers de capture de d7fe7353) et B (v2r9, ce worktree), le tour 0 seul de 4 conversations du vertical,
# en série, une conversation à la fois, l'ordre des bras alterné (A B, B A). Capture du raisonnement armée sur les deux.
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_rejeu_raisonnement/jouer.sh <racine archive A>
set -u
TAG=${TAG:-2026-10-29_rejeu_raisonnement}
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
A=$1
PLAFOND=1.20
RESERVE=0.25
DATE=2026-10-13
CONVS=${CONVS:-"V-INF-03 V-INF-11 V-INF-14 V-INF-05"}
garde() {
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: à ${libre} Go avant $1"; exit 2; fi
  if [ "$memoire" -lt 1500 ]; then echo "ARRÊT : mémoire disponible à ${memoire} Mo avant $1 (seuil de Jarvis, 1 500 Mo)"; exit 3; fi
}
jouer() {  # $1 bras (A|B), $2 conversation
  case $1 in A) v=v2r; r=$A;; B) v=v2r9; r=$WT;; esac
  (cd "$r" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r \
     ORIENTIA_DATE_FIGEE=$DATE ORIENTIA_BANC_RAISONNEMENT=1 $WT/.venv/bin/python -u -m src.eval.multiversion run \
     --version $v --banc vertical --tag $TAG --limite $2 --premiers-tours 1 --exige-raisonnement --plafond-mistral $PLAFOND \
     --reserve-mistral $RESERVE) \
    || { echo "ARRÊT : lanceur en échec ou arrêté ($v, $2)"; exit 4; }
}
i=0
for c in $CONVS; do
  garde $c
  case $((i % 2)) in 0) ordre="A B";; 1) ordre="B A";; esac
  for b in $ordre; do jouer $b $c; done
  i=$((i + 1))
done
echo "fini"
