"""Règle « gain net » (CONTRAT-F2, section 10, écrite et commitée avant le passage) : le critère 6.3 au message 2,
lu de la même façon sur la v2f (ce passage, prod) et sur la v2g (F3 bis, results/demo/2026-10-04-f3bis/reponses.json).
Aucun appel au modèle ; base F1 décidée lue en lecture seule, même règle pour les deux versions.

    .venv/bin/python results/demo/2026-10-04-ref-v2f/decider.py            # décide
    .venv/bin/python results/demo/2026-10-04-ref-v2f/decider.py --temoins  # la v2g seule, avant le passage
"""
from __future__ import annotations

import importlib.util
import json
import sqlite3
import sys
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
F3BIS = ICI.parent / "2026-10-04-f3bis" / "reponses.json"


def _module(chemin: Path, nom: str):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


f3 = _module(ICI.parent / "2026-10-04-f3" / "decider.py", "decider_f3")
fin, etapes, designees = f3.fin, f3.etapes, f3.designees


def norme(t: str) -> str:
    t = unicodedata.normalize("NFKD", str(t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def lecture_maths(t) -> list[str]:
    """(a') : une étape chercher_formations ou trouver_formation dont la phrase d'étape (écrite par le serveur depuis
    les arguments : filières, intitulé, texte, domaines) contient « math »."""
    return [e["texte"] for e in etapes(t) if e.get("outil") in ("chercher_formations", "trouver_formation")
            and "math" in norme(e.get("texte")) and not e.get("erreur")]


def noter(rep: dict, con: sqlite3.Connection) -> dict:
    def lyon_maths(i: str) -> bool:
        return con.execute("""SELECT 1 FROM formation f JOIN lieu l ON l.id = f.id JOIN rangement_lu r ON r.id = f.id
            WHERE f.id = ? AND l.code_departement = '69' AND r.role = 'principal' AND r.cle = 'maths'""",
                           (i,)).fetchone() is not None
    passes = {}
    for conv in rep["conversations"]:
        m2 = conv["tours"][1] if len(conv["tours"]) > 1 else None
        if m2 is None:
            passes[conv["id"]] = {"vert": False, "message_2": "absent"}
            continue
        ids = designees(m2)
        g = fin(m2).get("garanties") or {}
        d = {"a_lecture_maths": lecture_maths(m2), "designees": len(ids),
             "b_lyon_rangees_maths": [i for i in ids if lyon_maths(i)],
             "c_garanties": {"adosses": g.get("adosses"), "citations": g.get("citations")},
             "d_appels_en_erreur": [e["outil"] for e in etapes(m2) if e.get("erreur")],
             "etapes_message_2": [e.get("texte") for e in etapes(m2)], "cout_usd": fin(m2).get("cout_usd"),
             "latence_s": round((fin(m2).get("latency_ms") or 0) / 1000, 1)}
        d["vert"] = bool(d["a_lecture_maths"] and d["b_lyon_rangees_maths"]
                         and all(v is True for v in d["c_garanties"].values()) and not d["d_appels_en_erreur"])
        passes[conv["id"]] = d
    return {"version": (rep.get("health_avant") or {}).get("version"), "arret": rep.get("arret"),
            "cout_total_usd": rep.get("cout_total_usd"), "passes": passes,
            "verts": sum(1 for v in passes.values() if v["vert"]), "joues": len(passes)}


def main() -> int:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    v2g = noter(json.loads(F3BIS.read_text(encoding="utf-8")), con)
    if "--temoins" in sys.argv:
        print(json.dumps({k: v2g[k] for k in ("version", "verts", "joues")} | {
            "b_par_passe": {k: len(v["b_lyon_rangees_maths"]) for k, v in v2g["passes"].items()},
            "a_par_passe": {k: v["a_lecture_maths"] for k, v in v2g["passes"].items()}}, ensure_ascii=False, indent=1))
        return 0
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    v2f = noter(rep, con)
    v2g_tient = v2g["verts"] == 3 and v2g["joues"] == 3
    v2f_complet = v2f["joues"] == 3 and not v2f["arret"]
    echecs_v2f = v2f["joues"] - v2f["verts"]
    gain_net = v2g_tient and v2f_complet and echecs_v2f >= 2
    issue = ("2 : gain net, F4 avec les deux corrections" if gain_net else
             "3 : pas de gain net, seul le correctif du libellé part en prod" if v2f_complet and v2g_tient else
             "indécidable : passage incomplet ou v2g non tenue à la relecture")
    decision = {"date": "2026-10-04", "regle": "CONTRAT-F2, section 10", "health_avant": rep.get("health_avant"),
                "health_apres": rep.get("health_apres"), "v2f": v2f, "v2g_f3bis": v2g,
                "cote_a_cote_b": {"v2f": {k: len(v["b_lyon_rangees_maths"]) for k, v in v2f["passes"].items()},
                                  "v2g": {k: len(v["b_lyon_rangees_maths"]) for k, v in v2g["passes"].items()}},
                "echecs_v2f": echecs_v2f, "gain_net": gain_net, "issue": issue}
    (ICI / "decision.json").write_text(json.dumps(decision, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: decision[k] for k in ("cote_a_cote_b", "echecs_v2f", "gain_net", "issue")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
