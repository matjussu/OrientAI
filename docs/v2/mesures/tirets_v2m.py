"""v2m, ordre 2026-10-14-1310 (D7) : mesure de la normalisation des tirets longs (`vf.normaliser_tirets`) sur tous les
tirets du modèle des bancs v2l (13/10) et v2m (14/10), avant/après, ligne par ligne, pour relecture.

Périmètre : réponses hors court-circuit, encarts d'aide du code retirés (comme D7), bloc « Sources » exclu par la
fonction. Noms officiels lus dans la base (`vf.noms_a_tiret`). Sortie : `tirets_v2m.txt` (comptes, puis chaque ligne
changée, classée tableau / puce / prose) ; le témoin positif (un tiret connu est remplacé) tourne avant la mesure.
Usage (racine du worktree) : python docs/v2/mesures/tirets_v2m.py
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import routeur as rt  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

FICHIERS = ["results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl",
            "results/multiversion/2026-10-13_recette_v2l/v2l__lot_v2.jsonl",
            "results/multiversion/2026-10-14_recette_v2m/v2m__vertical.jsonl",
            "results/multiversion/2026-10-14_recette_v2m/v2m__lot_v2.jsonl"]
AIDES = (rt.AIDE, rt.AIDE_DOUX["tu"], rt.AIDE_DOUX["vous"])


def sans_aide(texte: str) -> list[str]:
    """Les morceaux du texte hors encarts d'aide (le code les écrit, D7 les retire)."""
    return re.split("|".join(re.escape(a) for a in AIDES), texte)


def main() -> int:
    con = sqlite3.connect(f"file:{RACINE / 'data/processed/base_etape_c.sqlite'}?mode=ro", uri=True)
    noms = vf.noms_a_tiret(con)
    assert vf.normaliser_tirets("Oui — et non.")[0] == "Oui, et non.", "témoin positif"
    lignes, comptes, reponses = [], Counter(), Counter()
    for f in FICHIERS:
        for x in map(json.loads, (RACINE / f).read_text(encoding="utf-8").splitlines()):
            if (x.get("trace") or {}).get("court_circuit"):
                continue
            touche = False
            for morceau in sans_aide(x["answer"]):
                apres, n = vf.normaliser_tirets(morceau, noms)
                if not n:
                    continue
                touche = True
                for a, b in zip(morceau.split("\n"), apres.split("\n")):
                    if a != b:
                        genre = "tableau" if a.lstrip().startswith("|") else "puce" if re.match(r"\s*[-*•]\s", a) else "prose"
                        comptes[genre] += 1
                        lignes.append(f"[{genre}] {Path(f).stem}:{x['id']}.{x['turn']}\n  AVANT {a.strip()}\n  APRÈS {b.strip()}")
            reponses[Path(f).stem] += touche
    sortie = [f"noms officiels à tiret lus dans la base : {len(noms)}",
              f"réponses touchées : {dict(reponses)}", f"lignes changées : {dict(comptes)}", ""] + lignes
    (Path(__file__).with_suffix(".txt")).write_text("\n".join(sortie) + "\n", encoding="utf-8")
    print("\n".join(sortie[:3]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
