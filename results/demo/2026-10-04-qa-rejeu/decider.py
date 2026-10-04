"""Critère du re-jeu de QA (CONTRAT-F2, section 11, écrit et commité avant le passage) appliqué à reponses.json.
Aucun appel ; base F1 décidée en lecture seule. Reprend la lecture de results/demo/2026-10-04-reserve/decider.py.

    .venv/bin/python results/demo/2026-10-04-qa-rejeu/decider.py            # décide
    .venv/bin/python results/demo/2026-10-04-qa-rejeu/decider.py --temoins  # sur les 3 réponses QA d'avant le correctif
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("decider_reserve", ICI.parent / "2026-10-04-reserve" / "decider.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def phrases(texte: str) -> list[str]:
    return re.split(r"(?<=[.!?;])\s+|\n+", r.norme(texte))


def noter(texte: str, taux: list[float]) -> dict:
    n = r.norme(texte)
    qa = r.noter_qa(texte, taux)
    return {"a_taux": qa["a_taux"], "taux_cites": qa["taux_cites"],
            "b_portee": "toutes specialites confondues" in n and "actuariat" in n and "mans" in n,
            "c_promotion": qa["c_promotion"],
            "e_aucun_dont_poursuivants": not [p for p in phrases(texte) if "dont" in p and "poursui" in p]}


def juger(conversations: list[dict], taux: list[float]) -> list[dict]:
    out = []
    for conv in conversations:
        texte = r.texte_de(conv)
        note, g = noter(texte, taux), r.garanties(conv)
        out.append({"id": conv["id"], "vert": all(v for k, v in note.items() if k != "taux_cites") and g["vertes"],
                    "note": note, "garanties": g, "texte": texte})
    return out


def main() -> int:
    taux = r.taux_base("mm:1703353WK73P")
    if "--temoins" in sys.argv:
        avant = json.loads((ICI.parent / "2026-10-04-reserve" / "reponses.json").read_text(encoding="utf-8"))
        qa = [c for c in avant["conversations"] if c["question_id"] == "QA"]
        for l in juger(qa, taux):
            print(l["id"], "vert" if l["vert"] else "ROUGE", l["note"])
        return 0
    rep = json.loads((ICI / "reponses.json").read_text(encoding="utf-8"))
    lignes = juger(rep["conversations"], taux)
    verdict = not rep.get("arret") and len(lignes) == 3 and all(l["vert"] for l in lignes)
    doc = {"critere": "docs/debouches/fil_maths/CONTRAT-F2.md, section 11", "health_avant": rep.get("health_avant"),
           "cout_total_usd": rep.get("cout_total_usd"), "arret": rep.get("arret"), "verdict_vert": verdict,
           "conversations": lignes}
    (ICI / "decision.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    for l in lignes:
        print(l["id"], "vert" if l["vert"] else "ROUGE", l["note"], l["garanties"]["garanties"],
              len(l["garanties"]["appels_en_erreur"]))
    print(json.dumps({"verdict_vert": verdict, "cout": rep.get("cout_total_usd")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
