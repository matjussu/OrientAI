#!/bin/sh
# Recette du lot du vérificateur des chiffres (REGLE.md de ce dossier) : trois bras le même jour chez Scaleway, en série,
# conversation par conversation, l'ordre des bras tournant d'une conversation à l'autre (A B C, B C A, C A B).
# A : la v2r de la prod (`git archive` de origin/main dans le scratchpad, dont results/multiversion/<tag> est un lien vers
# ce dossier) ; B : v2r9 (worktree, prompt v9) ; C : v2r9l (worktree, prompt v9l). Même tag, donc un seul registre de
# budget pour les trois ; même base, même date figée. Conversations lues dans les bancs (aucune liste tapée ici, sauf
# celle de la règle, recopiée par son script).
# Usage (racine du worktree) : sh results/multiversion/2026-10-29_recette_lot_chiffres/jouer.sh <racine archive A>
set -u
TAG=2026-10-29_recette_lot_chiffres
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse2
A=$1
PLAFOND=11.00
RESERVE=0.40
DATE=2026-10-13
VERTICAL="V-INF-02 V-INF-03 V-INF-05 V-INF-10 V-INF-11 V-INF-12 V-INF-14 V-INF-16 V-INF-21 V-MAT-02 V-MAT-04 V-SAN-04 V-SAN-12 V-SAN-19 V-SAN-20"
LOT_V2="PIE-02"
garde() {
  libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
  memoire=$(free -m | awk '/^Mem:/ {print $7}')
  if [ "$libre" -lt 15 ]; then echo "ARRÊT : C: à ${libre} Go avant $1"; exit 2; fi
  if [ "$memoire" -lt 1500 ]; then echo "ARRÊT : mémoire disponible à ${memoire} Mo avant $1 (seuil de Jarvis, 1 500 Mo)"; exit 3; fi
}
jouer() {  # $1 bras (A|B|C), $2 banc, $3 conversation
  case $1 in A) v=v2r; r=$A;; B) v=v2r9; r=$WT;; C) v=v2r9l; r=$WT;; esac
  (cd "$r" && railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api -- env \
     ORIENTIA_CERVEAU=scaleway ORIENTIA_BASE_C_PATH=$WT/data/processed/base_etape_c.sqlite ORIENTIA_V2_VERSION=v2r \
     ORIENTIA_DATE_FIGEE=$DATE $WT/.venv/bin/python -u -m src.eval.multiversion run --version $v --banc $2 --tag $TAG \
     --limite $3 --plafond-mistral $PLAFOND --reserve-mistral $RESERVE) \
    || { echo "ARRÊT : lanceur en échec ($v, $3)"; exit 4; }
}
i=0
for banc in vertical lot_v2; do
  convs=$VERTICAL; [ $banc = lot_v2 ] && convs=$LOT_V2
  for c in $convs; do
    garde $c
    case $((i % 3)) in 0) ordre="A B C";; 1) ordre="B C A";; 2) ordre="C A B";; esac
    for b in $ordre; do jouer $b $banc $c; done
    i=$((i + 1))
  done
done
echo "fini"
