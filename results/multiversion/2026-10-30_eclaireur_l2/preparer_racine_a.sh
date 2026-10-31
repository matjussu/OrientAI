#!/bin/sh
# Chantier vitesse : racine du bras A (la v2t) et base des deux bras, communes aux éclaireurs L2 et L3 et au banc commun
# (REGLE.md de chaque dossier). À lancer AU GO seulement, pendant le tour de Jarvis (racine 1,2 Go, base 0,4 Go).
# - Racine A : archive de REF (la v2t servie au moment du go, ou le gel 598cda91 si la v2t n'est pas en prod), plus UN
#   fichier de banc de feat/vitesse-lot3 : versions/v2j.py, qui n'ajoute que l'échéance longue (ORIENTIA_BANC_ECHEANCE_S) ;
#   hors de src/v2, l'empreinte ne change pas. Vérifie que le fichier recopié ne retire rien et que le src_v2_sha de la
#   racine est SHA_ATTENDU (ac7688dd9627 au gel).
# - Base : copie de la base du gel (lecture seule de l'original, empreinte relue avant et après), 2c614d46a01f.
# Usage : sh preparer_racine_a.sh <REF> <SHA_ATTENDU> <tag>...   (un lien vers chaque dossier de tag dans la racine)
set -eu
WT=/home/matteo_linux/projets/OrientIA-wt-vitesse3
REF=$1; SHA_ATTENDU=$2; shift 2
COURT=$(git -C $WT rev-parse --short "$REF")
REFS=/home/matteo_linux/projets/.orientia-bases-ref
A=$REFS/racine_a_v2t_$COURT
ORIG=/home/matteo_linux/projets/OrientIA-wt-dauphine/data/processed/gel_v2t_2c614d46a01f/base_etape_c.sqlite   # déplacée le 30/10 vers 13h50 par Claudette 1 (Jarvis)
BASE=$REFS/v2t_gel/base_etape_c.sqlite
PY=/home/matteo_linux/projets/OrientIA-wt-vitesse2/.venv/bin/python
libre=$(df -BG --output=avail /mnt/c | tail -1 | tr -dc 0-9)
[ "$libre" -ge 15 ] || { echo "ARRÊT : C: à ${libre} Go"; exit 2; }
if [ ! -e "$BASE" ]; then
  avant=$(sha256sum "$ORIG" | cut -c1-12); [ "$avant" = 2c614d46a01f ] || { echo "ARRÊT : base du gel à $avant"; exit 6; }
  mkdir -p "$(dirname $BASE)" && cp "$ORIG" "${ORIG%.sqlite}.manifest.json" "$(dirname $BASE)/"
  [ "$(sha256sum "$ORIG" | cut -c1-12)" = "$avant" ] || { echo "ALERTE : l'original a changé"; exit 7; }
fi
[ "$(sha256sum "$BASE" | cut -c1-12)" = 2c614d46a01f ] || { echo "ARRÊT : copie de la base fausse"; exit 8; }
if [ ! -e "$A" ]; then
  mkdir -p "$A"
  git -C $WT archive "$REF" | tar -x -C "$A"
fi
# Recopiés à chaque passage, même sur une racine existante (30/10 : le levier du plafond par appel est arrivé après la
# préparation de la racine, `appliquer_echeance_longue`) ; depuis la tête COMMITÉE de feat/vitesse-lot3.
# 31/10 : aussi lanceur.py (réponse vide qui gardait l'usage mais perdait le facturé et les appels).
for f in src/eval/multiversion/versions/v2j.py src/eval/multiversion/lanceur.py; do
  retraits=$(git -C $WT diff "$REF" feat/vitesse-lot3 -- $f | grep -c '^-[^-]' || true)
  [ "$retraits" -eq 0 ] || { echo "ARRÊT : $f recopié retire des lignes de $REF"; exit 4; }
  git -C $WT show feat/vitesse-lot3:$f > "$A/$f"
done
grep -q "vide.cout_facture_usd" "$A/src/eval/multiversion/lanceur.py" \
  || { echo "ARRÊT : la racine A n'a pas le correctif de la réponse vide"; exit 10; }
grep -q "def appliquer_echeance_longue" "$A/src/eval/multiversion/versions/v2j.py" \
  || { echo "ARRÊT : la racine A n'a pas le levier du plafond par appel"; exit 9; }
sha=$(cd "$A" && $PY -c "from src.api.v2 import sha_src_v2; print(sha_src_v2())")
[ "$sha" = "$SHA_ATTENDU" ] || { echo "ARRÊT : src_v2_sha de la racine A = $sha, attendu $SHA_ATTENDU"; exit 5; }
mkdir -p "$A/results/multiversion"
for t in "$@"; do [ -e "$A/results/multiversion/$t" ] || ln -s $WT/results/multiversion/$t "$A/results/multiversion/$t"; done
echo "$A prête : v2t ($REF), src_v2_sha $sha ; base $BASE (2c614d46a01f) ; liens : $*"
