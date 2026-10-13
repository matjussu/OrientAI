"""Rejeu, sans modèle, des étapes regex du routeur de la v2j contre celles de la v2k sur toutes les questions archivées
(même corpus que `rejeu_routeur.py` : archives rendues et champs « question » des .json du dépôt), plus les récits de `data/recits_seed.json`. La v2k ajoute deux motifs légers
(« à bout », « je dors plus », décision de Matteo 12358) ; tout autre changement d'issue regex serait un défaut.

Routeur de la v2j : `src/v2/routeur.py` du commit 6ed36e52 (le code du banc, run 920d5e93), chargé depuis git.
Le type d'encart (complet ou doux) dépend du modèle de filtre : il n'est pas rejoué ici (voir consigne_filtre_d.py).
Usage : python docs/v2/mesures/rejeu_routeur_v2k.py > docs/v2/mesures/rejeu_routeur_v2k.txt
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture/rendu/mesures"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from archives import tours  # noqa: E402
from rejeu_routeur import banques, norme  # noqa: E402
from src.v2 import routeur as v2k  # noqa: E402

COMMIT_V2J = "6ed36e52"


def charger_v2j():
    src = subprocess.run(["git", "show", f"{COMMIT_V2J}:src/v2/routeur.py"], capture_output=True, text=True,
                         cwd=RACINE, check=True).stdout
    f = Path(tempfile.mkdtemp()) / "routeur_v2j.py"
    f.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("routeur_v2j", f)
    m = importlib.util.module_from_spec(spec)
    sys.modules["routeur_v2j"] = m          # dataclass lit le module de la classe dans sys.modules
    spec.loader.exec_module(m)
    return m


def issue(rt, q: str) -> str:
    if rt.vital(q):
        return "urgent"
    n, _ = rt.mal_etre(q)
    return "modele" + ("" if n == "aucun" else f"+{n}")


def main() -> int:
    v2j = charger_v2j()
    assert len(v2j.LEGER) == 4 and len(v2k.LEGER) == 6, "témoin : les deux routeurs chargés ne sont pas ceux attendus"
    vus, trans, changes = set(), Counter(), []
    qs = [t.get("question") or "" for t in tours()] + banques()     # même corpus que rejeu_routeur.py
    qs += [r["text"] for r in json.loads((RACINE / "data/recits_seed.json").read_text(encoding="utf-8"))["recits"]]
    for q in qs:
        k = norme(q)
        if not k or k in vus:
            continue
        vus.add(k)
        a, b = issue(v2j, q), issue(v2k, q)
        trans[(a, b)] += 1
        if a != b:
            changes.append(f"  [{a} -> {b}] {q[:170]!r}")
    print(f"questions distinctes : {len(vus)}")
    print("transitions v2j -> v2k (regex) :")
    for (a, b), n in trans.most_common():
        print(f"  {a:14s} -> {b:14s} {n}")
    print(f"questions dont l'issue regex change : {len(changes)}")
    print("\n".join(changes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
