"""Copie, pour les tests du front, des 30 fiches réelles de `fiches_reelles.json` telles que la route `/v2/fiches` de
la marche M2 les rend (bloc `domaines` compris). Lecture seule de la base ; mêmes ids, même ordre.

    python docs/domaines/m2/fiches_reelles_m2.py --front ~/projets/OrientAI_Platform
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.api import fiches  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--front", type=Path, required=True)
    a = ap.parse_args(argv)
    dossier = a.front / "src/lib/api/__fixtures__"
    ids = [f["id"] for f in json.loads((dossier / "fiches_reelles.json").read_text(encoding="utf-8"))["fiches"]]
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    corps = fiches.lire(con, ids)
    corps["base_sha_fichier"] = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    if corps["inconnus"] or sum(1 for f in corps["fiches"] if "domaines" in f) == 0:
        raise SystemExit("ids inconnus ou aucun bloc domaines : la copie ne servirait à rien")
    (dossier / "fiches_reelles_m2.json").write_text(json.dumps(corps, ensure_ascii=False, indent=1) + "\n",
                                                    encoding="utf-8")
    print(f"{len(corps['fiches'])} fiches, base {corps['base_sha_fichier']}")
    # Cas de la marche M2 : les exemples cités par Matteo (11283, 11290), puis des cas tirés par requête.
    un = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    cas = ["psup:35342", "psup:11638",
           un("SELECT noeud_id FROM noeud WHERE json_extract(attributs_json, '$.double_diplome') = 1 "
              "AND noeud_id IN (SELECT id FROM formation WHERE type = 'licence') ORDER BY noeud_id"),
           un("SELECT id FROM formation WHERE type = 'las' AND specialite = 'majeure Droit' ORDER BY id"),
           un("SELECT id FROM formation WHERE intitule LIKE 'DN MADE%' ORDER BY id"),
           un("SELECT id FROM formation WHERE type = 'bts' AND specialite LIKE '%Cybersécurité%' ORDER BY id")]
    corps_cas = fiches.lire(con, cas)
    corps_cas["base_sha_fichier"] = corps["base_sha_fichier"]
    (dossier / "fiches_domaines_cas.json").write_text(json.dumps(corps_cas, ensure_ascii=False, indent=1) + "\n",
                                                      encoding="utf-8")
    print("cas :", [(f["id"], [p["cle"] for p in f["domaines"]["principaux"]]) for f in corps_cas["fiches"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
