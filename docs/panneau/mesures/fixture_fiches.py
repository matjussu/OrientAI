"""Jeu de fiches réelles pour les tests et la vérification du front (lot du panneau, paliers 2 et 4).

    .venv/bin/python docs/panneau/mesures/fixture_fiches.py ../OrientAI_Platform/src/lib/api/__fixtures__/fiches_reelles.json

Rejoue `src/api/fiches.lire` (le code de la route) sur la vraie base pour les 30 formations de la maquette v1
(`_orientai-ref/maquettes-lot-panneau/maquette-v1-panneau-et-frise-2026-10-01.html`, ids listés ci-dessous, relevés
le 02/10), plus un id inconnu. La sortie a exactement la forme de la réponse de `GET /v2/fiches` : le front la sert
par une doublure, 0 appel API, et ses chiffres sont ceux de la base, pas ceux de la maquette.
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
os.environ.pop("ORIENTIA_SABOTAGE_PROD", None)

from src.api import fiches  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
IDS_MAQUETTE = [
    "psup:5482", "psup:32042", "psup:32116", "psup:5469", "psup:39126", "psup:5605", "psup:5421", "psup:27984",
    "psup:23381", "psup:23384", "psup:27362", "psup:26778", "psup:33536", "psup:28097", "mm:1603218DIU47",
    "mm:1603218DH2WG", "mm:1602453X53DC", "mm:1601877WG3VE", "psup:6888", "psup:35489", "psup:27055", "psup:28739",
    "psup:28736", "psup:26467", "psup:13055", "psup:19412", "psup:23199", "mm:1702555D5FKN", "mm:1703389KLMHD",
    "psup:7520",
]
INCONNU = "psup:999999"


def main(sortie: str) -> None:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    corps = fiches.lire(con, IDS_MAQUETTE + [INCONNU])
    corps["base_sha_fichier"] = "2472b5f03105"
    Path(sortie).write_text(json.dumps(corps, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{sortie} : {len(corps['fiches'])} fiches, inconnus {corps['inconnus']}")


if __name__ == "__main__":
    main(sys.argv[1])
