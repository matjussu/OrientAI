#!/bin/bash
# Construit B-1, B-2 et C dans un dossier de sortie, depuis l'étape A de main. Usage : construire.sh <racine_code> <sortie>
set -euo pipefail
RACINE=$1; OUT=$2; PY=/home/matteo_linux/projets/OrientIA/.venv/bin/python
A=/home/matteo_linux/projets/OrientIA/data/processed/formations_etape_a.json
mkdir -p "$OUT"; cd "$RACINE"
echo "debut $(date -Is) racine=$RACINE head=$(git -C "$RACINE" rev-parse --short HEAD 2>/dev/null || echo archive) sabotages=${ORIENTIA_SABOTAGE_INSERTION:-}${ORIENTIA_SABOTAGE_NATIONAL:-}"
echo "arbre_propre=$(git -C "$RACINE" status --porcelain | wc -l)"
sha256sum "$A" | cut -c1-12
$PY -m src.collect.corpus_etape_b --entree "$A" --sortie "$OUT/etape_b1.json"
$PY -m src.collect.corpus_etape_b2 --entree "$OUT/etape_b1.json" --sortie "$OUT/etape_b2.json"
$PY -m src.collect.base_etape_c --corpus "$OUT/etape_b2.json" --sortie "$OUT/c" --sans-copie-resultats
sha256sum "$OUT"/etape_b1.json "$OUT"/etape_b2.json "$OUT"/c/base_etape_c.sqlite
$PY -c "import json,sys;print('canonique',json.load(open(sys.argv[1]))['sortie']['empreinte_canonique'][:12])" "$OUT/c/base_etape_c.manifest.json"
echo "fin $(date -Is)"
