"""Contrôle d'artefacts (règle de Matteo 13779) après chaque conversation du rejeu, pour les DEUX versions : la v2r joue
sur son code de prod (git archive 90624c9f), dont le lanceur n'a pas ce contrôle ; il est donc fait ici, depuis le code du
worktree, sur les lignes écrites. Code de sortie 3 si un artefact manque.

    python controle_conversation.py <fichier jsonl> <conversation>
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from src.eval.multiversion.artefacts import manques_lanceur  # noqa: E402

fichier, conv = sys.argv[1:3]
tours = [json.loads(l) for l in Path(fichier).read_text(encoding="utf-8").splitlines() if l.strip()]
m = manques_lanceur([t for t in tours if t["id"] == conv])
print(f"contrôle d'artefacts {Path(fichier).name} {conv} (13779) : {m or 'complet'}")
sys.exit(3 if m else 0)
