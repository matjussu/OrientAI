#!/usr/bin/env bash
# Exporte les chemins de l'image d'un commit dans un dossier NEUF, puis imprime son sha_src_v2 (même calcul que
# src/api/v2.py:sha_src_v2, recopié pour ne rien importer du dépôt exporté). Usage : preparer_export.sh <commit> <dossier>
set -euo pipefail
C="$1"; D="$2"
REPO=/home/matteo_linux/projets/clairiere/worktrees/moteur-train-verite-b
test ! -e "$D" || { echo "REFUS : $D existe deja"; exit 1; }
mkdir -p "$D"
CHEMINS=$(git -C "$REPO" show "$C:Dockerfile" | grep -E "^COPY " | awk '{print $2}' | sed 's:/$::' | sort -u)
# shellcheck disable=SC2086
git -C "$REPO" archive "$C" Dockerfile .dockerignore $CHEMINS | tar -x -C "$D"
python3 -I - "$D/src/v2" <<'EOF'
import hashlib, sys
from pathlib import Path
paquet = hashlib.sha256()
for p in sorted(Path(sys.argv[1]).glob("*")):
    if p.is_file() and p.suffix in (".py", ".json"):
        paquet.update(p.name.encode() + p.read_bytes())
print("sha_src_v2", paquet.hexdigest()[:12])
EOF
echo "commit $(git -C "$REPO" rev-parse "$C")"
du -sh "$D" | cut -f1
