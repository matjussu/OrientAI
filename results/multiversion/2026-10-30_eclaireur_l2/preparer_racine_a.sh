#!/bin/sh
# Éclaireur L2 (REGLE.md de ce dossier) : racine du bras A, la v2s de la prod. À lancer AU GO seulement (1,2 Go).
# Archive de origin/main (989e3634 au 30/10), plus UN fichier de banc de feat/vitesse-lot3 : versions/v2j.py, qui ne
# fait qu'ajouter l'échéance longue (ORIENTIA_BANC_ECHEANCE_S) ; hors de src/v2, donc l'empreinte de la v2s ne change pas.
# Vérifie : le diff du fichier recopié n'ajoute que ce bloc, et le src_v2_sha de la racine est celui de la v2s.
set -eu
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse3
TAG=2026-10-30_eclaireur_l2
MAIN=$(git -C $WT rev-parse --short origin/main)
A=/home/matteo_linux/projets/.orientia-bases-ref/racine_a_v2s_$MAIN
libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
[ "$libre" -ge 15 ] || { echo "ARRÊT : C: à ${libre} Go"; exit 2; }
[ ! -e "$A" ] || { echo "ARRÊT : $A existe déjà"; exit 3; }
mkdir -p "$A"
git -C $WT archive origin/main | tar -x -C "$A"
git -C $WT show feat/vitesse-lot3:src/eval/multiversion/versions/v2j.py > "$A/src/eval/multiversion/versions/v2j.py"
ajouts=$(git -C $WT diff origin/main feat/vitesse-lot3 -- src/eval/multiversion/versions/v2j.py | grep '^[-+][^-+]' | grep -c '^-' || true)
[ "$ajouts" -eq 0 ] || { echo "ARRÊT : le fichier recopié retire des lignes de main"; exit 4; }
PY=/home/matteo_linux/projets/OrientIA-wt-vitesse2/.venv/bin/python
sha=$(cd "$A" && $PY -c "from src.api.v2 import sha_src_v2; print(sha_src_v2())")
[ "$sha" = 6bc4f7b1fc4a ] || { echo "ARRÊT : src_v2_sha de la racine A = $sha, attendu 6bc4f7b1fc4a"; exit 5; }
mkdir -p "$A/results/multiversion"
ln -s $WT/results/multiversion/$TAG "$A/results/multiversion/$TAG"
echo "$A prête : v2s, src_v2_sha $sha, échéance longue de banc recopiée, lien vers le tag"
