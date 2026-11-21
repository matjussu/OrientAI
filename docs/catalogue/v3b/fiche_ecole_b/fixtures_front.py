"""Fiche d'école, variante B : fixtures du site tirées de VRAIES sorties de la route (`src/api/fiches.lire`, avec le bloc
`ecole`) et de la trame `formations`, jamais écrites à la main. Les fiches des vecteurs, plus psup:25821 (fiche
publique sans couche 1, qui doit rester inchangée).

Usage : PYTHONPATH=. python docs/catalogue/v3b/fiche_ecole_b/fixtures_front.py <base.sqlite> <racine du dépôt front>
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from src.api import fiches, forme

# Les fiches des vecteurs du contrat (lues dans vecteurs.json, jamais retapées), plus psup:25821 (fiche publique).
VECTEURS = json.loads((Path(__file__).with_name("vecteurs.json")).read_text(encoding="utf-8"))["vecteurs"]
IDS = [v["id"] for v in VECTEURS] + ["psup:25821"]


def main() -> None:
    base, front = Path(sys.argv[1]), Path(sys.argv[2])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    sha = hashlib.sha256(base.read_bytes()).hexdigest()[:12]
    code = subprocess.run(["git", "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
    origine = {"base_sha_fichier": sha, "code_back": code, "ecrit_par": "OrientIA docs/catalogue/v3b/fiche_ecole_b/fixtures_front.py"}
    reponse = fiches.lire(con, IDS, base_sha=sha)
    if reponse["inconnus"] or any("ecole" not in f for f in reponse["fiches"][:len(VECTEURS)]):
        raise SystemExit("fiche inconnue ou sans bloc ecole")
    trame = forme.formations({"designees": IDS}, con)
    d = front / "src/lib/api/__fixtures__"
    (d / "fiches_ecole_b.json").write_text(json.dumps({**reponse, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (d / "trame_ecole_b.json").write_text(json.dumps({**trame, "_origine": origine}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"fiches": [(f["id"], (f.get("ecole") or {}).get("mode")) for f in reponse["fiches"]],
                      "blocs": [(b["plateforme"], len(b["formations"])) for b in trame["blocs"]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
