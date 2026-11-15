#!/usr/bin/env python3
"""Relève `src_v2_sha` et l'empreinte du corpus (`sections.jsonl`, lot M4) et pose les empreintes de la v2w aux deux endroits qui les portent : `ATTENDU_V2W`
(src/api/v2.py) et le bloc `v2` du canary (docs/prod/empreintes_attendues.json). Sur l'arbre de travail pendant le
chantier ; la valeur de prod se relève sur `git archive` du commit de la PR (`--arbre <dossier>`), comme pour la v2v.

Usage : python docs/memoire/relever_v2w.py [--arbre <dossier extrait par git archive>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from src.api.v2 import sha_src_v2  # noqa: E402
from src.v2.prompt import SHAS_FICHIER  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arbre", help="dossier extrait par git archive (défaut : l'arbre de travail)")
    a = ap.parse_args()
    sha = sha_src_v2(Path(a.arbre) / "src/v2") if a.arbre else sha_src_v2()
    prompt = SHAS_FICHIER["v11"][:12]
    sections = (Path(a.arbre) if a.arbre else RACINE) / "data/procedures/sections.jsonl"
    corpus = hashlib.sha256(sections.read_bytes()).hexdigest()[:12]
    v2 = RACINE / "src/api/v2.py"
    t = v2.read_text(encoding="utf-8")
    t, n = re.subn(r'ATTENDU_V2W = \{\*\*ATTENDU_V2V, "src_v2_sha": "[^"]*", "prompt_fichier_sha": "[^"]*",\n'
                   r'( *)"corpus_sha": "[^"]*"\}',
                   lambda m: f'ATTENDU_V2W = {{**ATTENDU_V2V, "src_v2_sha": "{sha}", "prompt_fichier_sha": "{prompt}",\n'
                             f'{m.group(1)}"corpus_sha": "{corpus}"}}', t)
    if n != 1:
        raise SystemExit("ATTENDU_V2W introuvable dans src/api/v2.py")
    v2.write_text(t, encoding="utf-8")
    e = RACINE / "docs/prod/empreintes_attendues.json"
    d = json.loads(e.read_text(encoding="utf-8"))
    d["v2"].update(version="v2w", src_v2_sha=sha, prompt_fichier_sha=prompt, corpus_sha=corpus)
    e.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("v2w", sha, prompt, corpus)


if __name__ == "__main__":
    main()
