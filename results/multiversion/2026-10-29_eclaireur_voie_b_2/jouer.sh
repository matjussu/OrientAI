#!/bin/sh
# Éclaireur 2 de la voie (b) (REGLE.md de ce dossier et son avenant, go de Matteo 13810) : A, la v2s de la prod (archive
# de origin/main 7abafae2 plus les 6 fichiers de capture et d'enregistrement) ; (b), v2sb (ce worktree). 21 conversations
# du vertical en entier (27 tours), en série, une à la fois, l'ordre des bras alterné (A (b), puis (b) A), le même jour
# chez Scaleway, capture armée sur les deux, base P2 sur les deux.
# 1re conversation V-SAN-02 (avenant : un taux d'accès demandé, l'appel qui pose les jetons y a des chiffres à poser ;
# `garde_pose.py` l'exige sur la 1re conversation de (b)).
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_eclaireur_voie_b_2/jouer.sh <racine de l'archive A>
set -u
TAG=2026-10-29_eclaireur_voie_b_2
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
A=$1
BASE=/home/matteo_linux/projets/.orientia-bases-ref/p2_v2s/base_etape_c.sqlite
PREMIERE=V-SAN-02
CONVS="V-SAN-02 V-INF-06 V-INF-08 V-INF-09 V-INF-13 V-INF-17 V-INF-19 V-INF-20 V-SAN-03 V-SAN-05 V-SAN-07 V-SAN-14
V-SAN-15 V-SAN-18 V-MAT-06 V-MAT-08 V-MAT-09 V-MAT-10 V-MAT-11 V-MAT-13 V-MAT-14"
jouer() {  # $1 bras (A|B), $2 conversation
  case $1 in A) v=v2s; r=$A;; B) v=v2sb; r=$WT;; esac
  (cd "$r" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$BASE ORIENTIA_V2_VERSION=v2s \
     ORIENTIA_DATE_FIGEE=2026-10-13 ORIENTIA_BANC_RAISONNEMENT=1 $WT/.venv/bin/python -u -m src.eval.multiversion run \
     --version $v --banc vertical --tag $TAG --limite $2 --exige-raisonnement --plafond-mistral 11.00 \
     --reserve-mistral 0.50) || { echo "ARRÊT : lanceur en échec ou arrêté ($v, $2)"; exit 4; }
  python3 $WT/results/multiversion/$TAG/garde_402.py $WT/results/multiversion/$TAG/${v}__vertical.jsonl $2 || exit 5
  if [ "$v" = v2sb ] && [ "$2" = $PREMIERE ]; then
    python3 $WT/results/multiversion/$TAG/garde_pose.py $WT/results/multiversion/$TAG/v2sb__vertical.jsonl $2 || exit 6
  fi
}
i=0
for c in $CONVS; do
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: à ${libre} Go avant $c"; exit 2; fi
  if [ "$memoire" -lt 1500 ]; then echo "ARRÊT : mémoire disponible à ${memoire} Mo avant $c"; exit 3; fi
  case $((i % 2)) in 0) ordre="A B";; 1) ordre="B A";; esac
  for b in $ordre; do jouer $b $c; done
  i=$((i + 1))
done
echo "fini"
