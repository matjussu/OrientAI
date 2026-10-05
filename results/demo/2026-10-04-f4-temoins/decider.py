"""Critère des témoins réels de F4 (voir jouer.py), appliqué à reponses.json avec les lectures de F3 bis."""
from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

ICI = Path(__file__).resolve().parent
BASE = ICI.parents[2] / "data/processed/base_etape_c.sqlite"
spec = importlib.util.spec_from_file_location("d3bis", ICI.parent / "2026-10-04-f3bis" / "decider.py")
d3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d3)


def main() -> int:
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    out = {}
    for conv in rep["conversations"]:
        t = conv["tours"][-1]
        f = d3.fin(t)
        g = {**(f.get("garanties") or {}), "suites": (f.get("fil") or {}).get("garantie_suites")}
        err = [e["outil"] for e in d3.etapes(t) if e.get("erreur")]
        if conv["id"] == "Q1-parcours":
            ids = d3.designees(t)
            b = [i for i in ids if con.execute("""SELECT 1 FROM lieu l JOIN rangement_lu r ON r.id = l.id WHERE l.id = ?
                 AND l.code_departement = '69' AND r.role = 'principal' AND r.cle = 'maths'""", (i,)).fetchone()]
            a = d3.lit_les_maths(t)
            out[conv["id"]] = {"a": a, "b": len(b), "designees": len(ids), "c": g, "d": err,
                               "vert": bool(a and b and all(v is True for v in g.values()) and not err)}
        else:
            s = any(e["outil"] == "suites" for e in d3.etapes(t))
            out[conv["id"]] = {"suites_appele": s, "c": g, "d": err,
                               "vert": bool(s and all(v is True for v in g.values()) and not err)}
    out["tous_verts"] = all(v["vert"] for k, v in out.items() if isinstance(v, dict)) and len(rep["conversations"]) == 2
    (ICI / "decision.json").write_text(json.dumps(out | {"health_avant": rep.get("health_avant"),
                                                         "health_apres": rep.get("health_apres"),
                                                         "cout_total_usd": rep.get("cout_total_usd")},
                                                  ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
