"""Test à sec de `temoins_prod.py` : sans réseau ni clé, sur les fournisseurs relevés par l'éclaireur du 20/10 et sur le
`/health` que rend le code de la branche. Chaque verdict attendu, puis chaque levier doit changer le verdict.

    .venv/bin/python results/demo/2026-10-20-eclaireur-scaleway/tester_a_sec.py   (depuis la racine du dépôt)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[2]))
sys.path.insert(0, str(ICI))
import temoins_prod as t  # noqa: E402

from src.api import cerveau  # noqa: E402


def tours(fichier):
    return [o for o in map(json.loads, (ICI / fichier).read_text(encoding="utf-8").splitlines()) if not o.get("entete")]


def ev(fournisseurs, **fin):
    return [{"type": "sources"}, {"type": "token", "content": "x"},
            {"type": "done", "secours": "aucun", "garanties": {"adosses": True, "citations": True},
             "fournisseurs_cerveau": fournisseurs, **fin}]


def sante(actif, **c):
    return {**t.ATTENDU, "cerveau": {**cerveau.sante({"demande": actif, "actif": actif, "anomalie": None}), **c}}


cas = []
for o in tours("tours_scaleway.jsonl"):
    cas.append((f"{o['id']} servi par Scaleway, attendu scaleway", t.verdict(ev(o["fournisseurs"]), "scaleway")[0], "VERT"))
    cas.append((f"{o['id']} servi par Scaleway, attendu mistral", t.verdict(ev(o["fournisseurs"]), "mistral")[0], "ROUGE"))
b = tours("tours_bascule.jsonl")[0]
cas += [
    ("Q1 en bascule, attendu scaleway", t.verdict(ev(b["fournisseurs"]), "scaleway")[0], "ORANGE"),
    ("client Mistral seul, attendu mistral", t.verdict(ev(None), "mistral")[0], "VERT"),
    ("client Mistral seul, attendu scaleway", t.verdict(ev(None), "scaleway")[0], "ROUGE"),
    ("secours de l'échéance", t.verdict(ev(b["fournisseurs"][:0] or [{"fournisseur": "scaleway"}], secours="vide"),
                                        "scaleway")[0], "ROUGE"),
    ("garantie rouge", t.verdict(ev([{"fournisseur": "scaleway"}], garanties={"adosses": False}), "scaleway")[0], "ROUGE"),
    ("tour sans done", t.verdict([{"type": "error"}], "scaleway")[0], "ROUGE"),
    ("/health scaleway sain", t.ecarts_sante(sante("scaleway"), "scaleway") == [], True),
    ("/health mistral sain", t.ecarts_sante(sante("mistral"), "mistral") == [], True),
    ("/health mistral quand scaleway attendu", bool(t.ecarts_sante(sante("mistral"), "scaleway")), True),
    ("/health anomalie", bool(t.ecarts_sante(sante("scaleway", anomalie="SCALEWAY_API_KEY absente"), "scaleway")), True),
    ("/health levier posé", bool(t.ecarts_sante(sante("scaleway", sabotage="scaleway_en_panne"), "scaleway")), True),
    ("/health sans bloc cerveau", bool(t.ecarts_sante(dict(t.ATTENDU), "mistral")), True),
    ("/health empreinte fausse", bool(t.ecarts_sante({**sante("scaleway"), "src_v2_sha": "0"}, "scaleway")), True),
]
rouges = [c for c in cas if c[1] != c[2]]
for nom, obtenu, attendu in cas:
    print(f"{'ok ' if obtenu == attendu else 'KO '} {nom} : {obtenu}")
print(f"{len(cas) - len(rouges)} sur {len(cas)}")
sys.exit(1 if rouges else 0)
