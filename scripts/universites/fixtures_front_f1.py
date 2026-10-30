"""F1 (lot Dauphine) : fixtures du front tirées de VRAIES sorties du back v2t, jamais écrites à la main.

Écrit, dans le dépôt front donné, `src/lib/api/__fixtures__/fiches_universite_v2t.json` (réponse de `GET /v2/fiches`,
`src/api/fiches.lire`) et `trame_universite_v2t.json` (trame `formations`, `src/api/forme.formations`) pour :
- univ:df136697919 : L2 Mathématiques-Informatique, née du site (type autre, grade de licence) ;
- univ:d4dd8ad0ceb : M1 Finance, née du site (grade de master) ;
- mm:2500012P38ZU : M1 MIAGE, fiche MonMaster présente sur le site (bloc selon_universite à côté du national) ;
- psup:25821 : L1 Mathématiques-Informatique, fiche Parcoursup (référence nationale).
Charge la base complète : au tour de Jarvis.
Usage : PYTHONPATH=. python scripts/universites/fixtures_front_f1.py <base.sqlite> <racine du dépôt front>
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

from src.api import fiches, forme

IDS = ["univ:df136697919", "univ:d4dd8ad0ceb", "mm:2500012P38ZU", "psup:25821"]


def main() -> None:
    base, front = Path(sys.argv[1]), Path(sys.argv[2])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    origine = {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
               "ecrit_par": "OrientIA scripts/universites/fixtures_front_f1.py (lot Dauphine, F1)"}
    reponse = fiches.lire(con, IDS)
    trame = forme.formations({"designees": IDS}, con)
    dossier = front / "src/lib/api/__fixtures__"
    (dossier / "fiches_universite_v2t.json").write_text(
        json.dumps({**reponse, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (dossier / "trame_universite_v2t.json").write_text(
        json.dumps({**trame, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"fiches": [f["id"] for f in reponse["fiches"]], "inconnus": reponse["inconnus"],
                      "blocs": [(b["plateforme"], len(b["formations"])) for b in trame["blocs"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
