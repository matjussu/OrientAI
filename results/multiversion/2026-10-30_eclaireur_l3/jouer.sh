#!/bin/sh
# Éclaireur L3 (REGLE.md de ce dossier ; go de Matteo à recopier dans la règle avant le 1er appel). A : la v2t
# (racine de preparer_racine_a.sh) ; B : la v2u (ce worktree). 12 conversations du vertical en entier (21 tours par bras,
# tirage.json), en série, une à la fois, l'ordre des bras alterné (A B, puis B A), le même jour chez Scaleway, base du
# gel v2t (2c614d46a01f) sur les deux, ÉCHÉANCE LONGUE (600 s) sur les deux : l'échéance de 120 s s'applique ensuite en temps normalisé.
# 1re conversation V-SAN-10 : la santé d'office (M1) prend dès son 1er tour (garde d'artefact non vide dès la 1re
# conversation, règle de Matteo 13779).
# Usage (racine du worktree) : sh results/multiversion/2026-10-30_eclaireur_l3/jouer.sh <racine A>
set -u
TAG=2026-10-30_eclaireur_l3
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse3
PY=/home/matteo_linux/projets/OrientIA-wt-vitesse2/.venv/bin/python
A=$1
BASE=/home/matteo_linux/projets/.orientia-bases-ref/v2t_gel/base_etape_c.sqlite
# Rejeu (arrêt du 30/10, ARRET.md) : CONVS_REJEU remplace la liste, dans l'ordre donné, alternance reprise à A B.
CONVS=${CONVS_REJEU:-"V-SAN-10 V-INF-08 V-INF-12 V-INF-20 V-SAN-01 V-SAN-19 V-INF-04 V-SAN-20 V-INF-14 V-MAT-14 V-INF-17 V-INF-18"}
D=$WT/results/multiversion/$TAG
jouer() {  # $1 bras (A|B), $2 conversation
  case $1 in A) v=v2t; r=$A;; B) v=v2u; r=$WT;; esac
  (cd "$r" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$BASE ORIENTIA_V2_VERSION=$v ORIENTIA_BANC_ECHEANCE_S=600 \
     ORIENTIA_DATE_FIGEE=2026-10-13 $PY -u -m src.eval.multiversion run \
     --version $v --banc vertical --tag $TAG --limite $2 --plafond-mistral 9.00 --reserve-mistral 0.50) \
     || { echo "ARRÊT : lanceur en échec ou arrêté ($v, $2)"; exit 4; }
  python3 $WT/results/multiversion/2026-10-30_eclaireur_l2/garde_402.py $D/${v}__vertical.jsonl $2 || exit 5
  python3 $WT/results/multiversion/2026-10-30_eclaireur_l2/garde_echeance.py $D/${v}__vertical.jsonl $2 || exit 7
  python3 $D/lire_eclaireur.py garde $D/${v}__vertical.jsonl $2 || exit 6
}
i=0
for c in $CONVS; do
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  if [ "$libre" -lt 12 ]; then echo "ARRÊT : C: à ${libre} Go avant $c"; exit 2; fi   # 12 Go pour le rejeu (Jarvis, 31/10)
  if [ "$memoire" -lt 1500 ]; then echo "ARRÊT : mémoire disponible à ${memoire} Mo avant $c"; exit 3; fi
  case $((i % 2)) in 0) ordre="A B";; 1) ordre="B A";; esac
  for b in $ordre; do jouer $b $c; done
  # Sonde du débit (rejeu, protocole accordé par Jarvis le 30/10) : après la 1re conversation, sur ses deux bras.
  if [ $i -eq 0 ] && [ -n "${CONVS_REJEU:-}" ]; then
    for v in v2t v2u; do python3 $WT/results/multiversion/2026-10-30_eclaireur_l2/garde_debit.py $D/${v}__vertical.jsonl $c || exit 8; done
  fi
  i=$((i + 1))
done
echo "fini"
