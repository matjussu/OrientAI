#!/bin/sh
# Banc vertical v2q contre v2p (REGLE.md de ce dossier), chez Scaleway, alterné conversation par conversation, en série.
# v2p : git archive de main (la prod) dans le scratchpad, dont results/multiversion/<tag> est un lien vers ce dossier ;
# v2q : le worktree. Même tag, donc un seul registre de budget pour les deux versions ; même base, même date figée.
# Les 57 conversations sont lues dans le banc, dans son ordre (aucune liste tapée).
# Usage : sh jouer_banc.sh <racine archive v2p> <plafond USD> <réserve USD par conversation> <date figée> [conversations...]
set -u
TAG=2026-10-27_banc_v2q
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
V2P_RACINE=$1
PLAFOND=$2
RESERVE=$3
DATE=$4
shift 4
CONVS=${*:-$(cd "$WT" && .venv/bin/python -I -c "
import json, pathlib
b = json.loads((pathlib.Path.home() / 'projets/_orientai-ref/verticale-2026-09/battery_verticale.json').read_text())
print(' '.join(i['id'] for i in b['items']))")}
jouer() {  # $1 version, $2 racine, $3 conversation
  (cd "$2" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=$1 \
     ORIENTIA_DATE_FIGEE=$DATE $WT/.venv/bin/python -u -m src.eval.multiversion run --version $1 --banc vertical \
     --tag $TAG --limite $3 --plafond-mistral $PLAFOND --reserve-mistral $RESERVE)
}
i=0
for c in $CONVS; do
  # Garde C: (Jarvis, 27/10 : seuil d'arrêt 14 Go, deux agents sur le même disque) : arrêt propre avant la conversation.
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  if [ "$libre" -lt 14 ]; then echo "STOP C: a ${libre} Go avant $c"; exit 3; fi
  if [ $((i % 2)) -eq 0 ]; then jouer v2p "$V2P_RACINE" $c; jouer v2q "$WT" $c
  else jouer v2q "$WT" $c; jouer v2p "$V2P_RACINE" $c; fi
  i=$((i + 1))
done
echo "fini"
