"""Diff de deux bases C, table par table, sur les clés primaires de `src.base_c.CLES` (ordre 2026-10-02-1910).

    .venv/bin/python docs/correctifs/2026-10-02-bachelors-ingenieur/diff_bases.py AVANT.sqlite APRES.sqlite

Lecture seule (`mode=ro`), 0 appel. Écrit `diff.json` à côté de ce fichier : pour chaque table, lignes ajoutées,
retirées et modifiées (clé et colonnes changées), puis les fiches touchées, rangées en deux listes : statut changé, et
raison seule changée.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.base_c import CLES  # noqa: E402

ICI = Path(__file__).parent


def lignes(con: sqlite3.Connection, table: str) -> dict[tuple, dict]:
    con.row_factory = sqlite3.Row
    cle = CLES[table]
    return {tuple(r[k] for k in cle): dict(r) for r in con.execute(f'SELECT * FROM "{table}"')}


def main(avant: str, apres: str) -> dict:
    a = sqlite3.connect(f"file:{avant}?mode=ro", uri=True)
    b = sqlite3.connect(f"file:{apres}?mode=ro", uri=True)
    out: dict = {"avant": avant, "apres": apres, "tables": {}}
    for table in CLES:
        la, lb = lignes(a, table), lignes(b, table)
        modif = []
        for k in sorted(set(la) & set(lb), key=str):
            cols = sorted(c for c in la[k] if la[k][c] != lb[k].get(c))
            if cols:
                modif.append({"cle": list(k), "colonnes": cols,
                              "avant": {c: la[k][c] for c in cols}, "apres": {c: lb[k][c] for c in cols}})
        out["tables"][table] = {"lignes_avant": len(la), "lignes_apres": len(lb),
                                "ajoutees": [list(k) for k in sorted(set(lb) - set(la), key=str)],
                                "retirees": [list(k) for k in sorted(set(la) - set(lb), key=str)],
                                "modifiees": modif}
    statut = sorted({m["cle"][0] for m in out["tables"]["valeur"]["modifiees"] if "statut" in m["colonnes"]})
    raison = sorted({m["cle"][0] for m in out["tables"]["valeur"]["modifiees"]
                     if "statut" not in m["colonnes"] and "raison" in m["colonnes"]})
    out["fiches_statut_change"] = statut
    out["fiches_raison_seule"] = raison
    out["resume"] = {t: {"ajoutees": len(v["ajoutees"]), "retirees": len(v["retirees"]), "modifiees": len(v["modifiees"])}
                     for t, v in out["tables"].items()}
    return out


if __name__ == "__main__":
    resultat = main(sys.argv[1], sys.argv[2])
    (ICI / "diff.json").write_text(json.dumps(resultat, ensure_ascii=False, indent=1, default=str) + "\n",
                                   encoding="utf-8")
    print(json.dumps({"resume": resultat["resume"], "fiches_statut_change": len(resultat["fiches_statut_change"]),
                      "fiches_raison_seule": len(resultat["fiches_raison_seule"])}, ensure_ascii=False, indent=1))
