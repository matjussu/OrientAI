"""Écrit `src/v2/mentions_master.json` : nom InserSup d'une mention de master (majuscules sans accents) -> libellé Onisep
de la même mention (« master mention X », accents compris), quand le rapprochement est exact et unique (mêmes règles que
`libelles_mentions.py` : accents retirés et minuscules des deux côtés, rien d'autre). Liste extraite par script, jamais
tapée (règle 13 iii).

    .venv/bin/python docs/verite/m1-phrases/ecrire_mentions_master.py <csv onisep> <base.sqlite>
"""
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from libelles_mentions_lib import correspondances  # noqa: E402

exacts = correspondances(sys.argv[1], sqlite3.connect(sys.argv[2]))[0]
cible = Path(__file__).resolve().parents[3] / "src/v2/mentions_master.json"
cible.write_text(json.dumps(dict(sorted(exacts.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(f"{len(exacts)} mentions écrites dans {cible}")
