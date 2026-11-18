"""V3b, front (B536) : fixtures du front tirées de VRAIES sorties du back (C4), jamais écrites à la main, comme au lot
Dauphine (scripts/universites/fixtures_front_f1.py).

Écrit, dans le dépôt front donné, `src/lib/api/__fixtures__/fiches_ecole_v3b.json` (réponse de `GET /v2/fiches`,
`src/api/fiches.lire`) et `trame_ecole_v3b.json` (trame `formations`, `src/api/forme.formations`) pour :
- univ:e503246ef39 : ESSEC, programme grande école, fiche neuve d'école (plateforme « ecole », bloc selon_ecole) ;
- psup:26156 : bachelor de l'ESSEC, fiche Parcoursup enrichie (plateforme « parcoursup », bloc selon_ecole) ;
- psup_app:48138 : ASCENCIA, apprentissage gratuit pour l'apprenti (R2) ;
- univ:df136697919 : Dauphine, fiche née du site (plateforme « universite ») ;
- psup:25821 : fiche Parcoursup sans couche 1 (aucun bloc selon_ecole).
Usage : PYTHONPATH=. python docs/catalogue/v3b/front/fixtures_front_v3b.py <base.sqlite> <racine du dépôt front>
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from src.api import fiches, forme

IDS = ["univ:e503246ef39", "psup:26156", "psup_app:48138", "univ:df136697919", "psup:25821"]


def main() -> None:
    base, front = Path(sys.argv[1]), Path(sys.argv[2])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    code = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
    origine = {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12], "code_back": code,
               "ecrit_par": "OrientIA docs/catalogue/v3b/front/fixtures_front_v3b.py (V3b, B536)"}
    reponse = fiches.lire(con, IDS)
    trame = forme.formations({"designees": IDS}, con)
    if reponse["inconnus"]:
        raise SystemExit(f"fiches inconnues de la base : {reponse['inconnus']}")
    dossier = front / "src/lib/api/__fixtures__"
    (dossier / "fiches_ecole_v3b.json").write_text(
        json.dumps({**reponse, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (dossier / "trame_ecole_v3b.json").write_text(
        json.dumps({**trame, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"fiches": [(f["id"], f["plateforme"], "selon_ecole" in f) for f in reponse["fiches"]],
                      "blocs": [(b["plateforme"], len(b["formations"])) for b in trame["blocs"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
