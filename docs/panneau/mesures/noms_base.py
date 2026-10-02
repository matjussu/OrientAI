"""Noms des formations tels que la route `GET /v2/fiches` les rend, pour les 3 945 formations de la base : jeu de test de
la mise en forme lisible du front (lot du panneau, palier 4, voie b de Matteo, 11169). Lot du panneau.

    .venv/bin/python docs/panneau/mesures/noms_base.py <sortie.json>

Lecture seule, 0 appel API. Le nom est calculé par `forme.nom_affiche`, la fonction même de la route ; les lignes
identiques sont regroupées avec leur compte, pour que le jeu reste petit et que chaque formation soit couverte.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.api.forme import nom_affiche  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"


def main(sortie: Path) -> None:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    lignes: Counter = Counter()
    for f in con.execute("SELECT * FROM formation"):
        f = dict(f)
        lignes[(f["type"], f["type_libelle"], nom_affiche(f), f["specialite"], f["espace"], bool(f["apprentissage"]))] += 1
    sortie.write_text(json.dumps({
        "base_sha_fichier": hashlib.sha256(BASE.read_bytes()).hexdigest()[:12],
        "formations": sum(lignes.values()),
        "lignes": [{"type": t, "type_libelle": tl, "nom": n, "specialite": s, "espace": e, "apprentissage": a, "n": k}
                   for (t, tl, n, s, e, a), k in sorted(lignes.items(), key=lambda x: (x[0][0], x[0][2], str(x[0][3])))],
    }, ensure_ascii=False, indent=0) + "\n")
    print(f"{sum(lignes.values())} formations, {len(lignes)} lignes distinctes -> {sortie}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
