#!/bin/sh
# Éclaireur de la voie (b) (REGLE.md de ce dossier, go de Matteo 13795) : A, la prod (archive de origin/main plus les
# fichiers de capture et d'enregistrement) ; (b), v2rb (ce worktree). 11 conversations du vertical en entier, en série,
# une à la fois, l'ordre des bras alterné (A (b), puis (b) A), le même jour chez Scaleway, capture armée sur les deux.
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_eclaireur_voie_b/jouer.sh <racine de l'archive A>
set -u
TAG=2026-10-29_eclaireur_voie_b
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
A=$1
CONVS="V-INF-11 V-INF-12 V-INF-14 V-INF-16 V-INF-21 V-MAT-02 V-MAT-04 V-SAN-04 V-SAN-12 V-SAN-19 V-SAN-20"
jouer() {  # $1 bras (A|B), $2 conversation
  case $1 in A) v=v2r; r=$A;; B) v=v2rb; r=$WT;; esac
  (cd "$r" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r \
     ORIENTIA_DATE_FIGEE=2026-10-13 ORIENTIA_BANC_RAISONNEMENT=1 $WT/.venv/bin/python -u -m src.eval.multiversion run \
     --version $v --banc vertical --tag $TAG --limite $2 --exige-raisonnement --plafond-mistral 7.00 \
     --reserve-mistral 0.50) || { echo "ARRÊT : lanceur en échec ou arrêté ($v, $2)"; exit 4; }
  python3 $WT/results/multiversion/$TAG/garde_402.py $WT/results/multiversion/$TAG/${v}__vertical.jsonl $2 || exit 5
  if [ "$v" = v2rb ] && [ "$2" = V-INF-11 ]; then
    python3 $WT/results/multiversion/$TAG/garde_pose.py $WT/results/multiversion/$TAG/v2rb__vertical.jsonl $2 || exit 6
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
