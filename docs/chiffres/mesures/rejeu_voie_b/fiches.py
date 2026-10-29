"""Fiches (`par_id`, forme de `Outils._indexer`) des seules formations d'une liste, lues en lecture seule dans la base C,
pour rejouer hors ligne le rendu de la voie (b) sans construire l'index entier (0 USD, mémoire négligeable)."""
from __future__ import annotations

import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parents[4] / "data/processed/base_etape_c.sqlite"


def par_id(ids) -> dict:
    ids = sorted(set(ids))
    if not ids:
        return {}
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    q = ",".join("?" * len(ids))
    lieux: dict[str, list] = {}
    for r in c.execute(f"SELECT id, commune FROM lieu WHERE id IN ({q}) ORDER BY id, rang", ids):
        lieux.setdefault(r["id"], []).append(r["commune"])
    out = {}
    for f in c.execute(f"SELECT id, intitule, etablissement, filiere, specialite, type, type_libelle, espace "
                       f"FROM formation WHERE id IN ({q})", ids):
        out[f["id"]] = {"id": f["id"], "intitule": f["intitule"], "etablissement": f["etablissement"],
                        "type": f["type"], "espace": f["espace"], "commune": (lieux.get(f["id"]) or [None])[0],
                        "specialite": f["specialite"], "filiere": f["filiere"]}
    c.close()
    return out
