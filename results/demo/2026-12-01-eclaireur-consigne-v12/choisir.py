"""Recopie par script (règle 13, iii) les questions de l'éclaireur depuis le banc vérité du 30/11 (branche
docs/banc-verite-2026-11-30, dba6d760), et les réponses v11 servies par la prod à ces mêmes tours, pour comparaison.

Usage : python choisir.py <dossier du banc vérité>
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
# (id, fichier de questions, nombre de tours joués) ; tours de comparaison lus dans le fichier de tours correspondant.
CHOIX = [("P2", "questions.json", 1), ("P4", "questions.json", 1), ("P8", "questions.json", 1),
         ("P9", "questions.json", 1), ("Q5", "questions.json", 1), ("S5", "questions.json", 1),
         ("S11", "questions.json", 1), ("V-INF-05", "questions_rejeu.json", 2), ("N4", "questions_rejeu.json", 1)]
TOURS = {"questions.json": "tours.json", "questions_rejeu.json": "tours_rejeu.json"}


def main(banc: Path) -> None:
    questions, v11 = [], {}
    for ident, fichier, n in CHOIX:
        (q,) = [x for x in json.loads((banc / fichier).read_text(encoding="utf-8")) if x["id"] == ident]
        questions.append({**q, "tours": q["tours"][:n], "source_banc": f"{fichier} (dba6d760)"})
        (c,) = [x for x in json.loads((banc / TOURS[fichier]).read_text(encoding="utf-8"))["conversations"]
                if x["id"] == ident]
        v11[ident] = [{"question": t["question"], "reponse": t["reponse"], "cout_usd": t.get("cout_usd")}
                      for t in c["tours"][:n]]
    (ICI / "questions.json").write_text(json.dumps(questions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ICI / "reponses_v11_prod.json").write_text(json.dumps(v11, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(questions), "conversations,", sum(len(q["tours"]) for q in questions), "tours")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
