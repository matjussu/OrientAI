"""Contrôle des ajouts de Jarvis (avenant du 03/11, Matteo 14115), le même que ce matin (`docs/un_coup/combo/controle_questions.py`, réutilisé tel quel) :
empreinte, aucune question déjà dans une banque. S'y ajoute la comparaison aux 15 neuves, qui ne sont pas dans une banque du dépôt, et le compte attendu.
Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/large4/controle_ajouts.py
"""
from __future__ import annotations

import difflib
import json
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
sys.path.insert(0, str(DEPOT / "docs/un_coup/combo"))
import controle_questions as cq  # noqa: E402

from src.un_coup import banc_large4 as bl  # noqa: E402
from src.un_coup import eclaireur_combo as ecc  # noqa: E402

cq.FICHIER, cq.SHA = bl.QUESTIONS_AJOUTS, bl.AJOUTS_SHA
code = cq.main()
ajouts = [(f"{q['id']}.{k}", t) for q in json.loads(bl.QUESTIONS_AJOUTS.read_bytes())["questions"] for k, t in enumerate(q["tours"])]
neuves = {cq.norme(q["question"]): q["id"] for q in ecc.questions_neuves()}
if not neuves or not ajouts:
    raise SystemExit("preuve sur zéro élément : échec")
proches = []
for i, t in ajouts:
    m = difflib.get_close_matches(cq.norme(t), list(neuves), n=1, cutoff=cq.SEUIL)
    if m:
        proches.append((i, neuves[m[0]]))
print(f"contre les 15 neuves : {proches or 'aucune'}")
print(f"{len({i.rsplit('.', 1)[0] for i, _ in ajouts})} conversations, {len(ajouts)} tours (attendu : 16 et 17)")
qs = bl.questions_banc("bh")
print(f"banc : {len(qs)} tours (attendu 191), identifiants en double : {len(qs) - len({q['id'] for q in qs})}, champ famille transmis : {any('famille' in q for q in qs)}")
sys.exit(code or (len(ajouts) != 17) or (len(qs) != 191))
