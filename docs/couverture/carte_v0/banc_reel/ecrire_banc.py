"""Banc réel « supérieur, avant » (ordre 2026-11-16-1340, ajout de Jarvis, go Matteo 15549).

Écrit `banc_superieur_avant.json` à partir des 30 questions figées du banc à sec (commit dc15f261, sha 10ef1ed07d1b du
fichier), sans en changer un mot, et du verdict à sec de chacune (`banc_a_sec/resultats.json`), gardé pour la lecture.
Usage : ecrire_banc.py (depuis la racine du dépôt).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
SEC = ICI.parent / "banc_a_sec"
SHA_QUESTIONS = "10ef1ed07d1b"

q_octets = (SEC / "questions.json").read_bytes()
assert hashlib.sha256(q_octets).hexdigest().startswith(SHA_QUESTIONS), "questions.json a changé depuis dc15f261"
questions = json.loads(q_octets)["questions"]
a_sec = {li["id"]: li for li in json.loads((SEC / "resultats.json").read_text(encoding="utf-8"))["lignes"]}
items = [{"id": q["id"], "persona": "etudiant_superieur", "famille": q["public"], "tags": [q["public"]],
          "turns": [q["texte"]], "domaine": "superieur_avant",
          "attendus": {"fait": q["fait"], "a_sec": a_sec[q["id"]]["verdict"], "preuve_a_sec": a_sec[q["id"]]["preuve"]}}
         for q in questions]
doc = {"meta": {"source": "docs/couverture/carte_v0/banc_a_sec/questions.json (commit dc15f261, sha "
                          f"{SHA_QUESTIONS})", "ordre": "2026-11-16-1340, ajout du banc avant (Matteo 15549)",
                "questions": len(items)}, "items": items}
(ICI / "banc_superieur_avant.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(items), hashlib.sha256((ICI / "banc_superieur_avant.json").read_bytes()).hexdigest()[:12])
