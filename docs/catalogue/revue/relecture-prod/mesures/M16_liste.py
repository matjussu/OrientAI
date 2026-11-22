"""M16 de la relecture de la prod : liste des lieux de rang 1 dont le point Parcoursup est à plus de SEUIL_LIEU_KM du centre
de leur commune (hors 97x, 98x, 99), par la règle même de la construction (`base_etape_c.lieu_a_verifier`), pour la
relecture fiche par fiche (lequel des deux est juste : la ville ou le point).

Usage : PYTHONPATH=. python docs/catalogue/revue/relecture-prod/mesures/M16_liste.py <base.sqlite> <sortie.csv>
"""
from __future__ import annotations

import csv
import sqlite3
import sys

from src.base_c import haversine_km
from src.collect.base_etape_c import lieu_a_verifier


def main(base: str, sortie: str) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    rows = []
    for r in con.execute("SELECT l.id, l.libelle, l.commune, l.code_departement, l.lat, l.lon, c.lat, c.lon, f.type, "
                         "f.intitule, f.lien_officiel FROM lieu l JOIN commune c ON c.code_insee = l.code_insee "
                         "JOIN formation f ON f.id = l.id WHERE l.rang = 1 AND l.precision_geo IN ('formation', 'a_verifier')"):
        if lieu_a_verifier(r[4], r[5], {"centre": {"coordinates": [r[7], r[6]]}}, r[3]):
            rows.append({"id": r[0], "etablissement": r[1], "commune_affichee": r[2], "departement": r[3], "lat": r[4],
                         "lon": r[5], "km": round(haversine_km(r[4], r[5], r[6], r[7]), 1), "type": r[8],
                         "intitule": r[9], "fiche_officielle": r[10], "verdict": "", "relu_par": ""})
    rows.sort(key=lambda x: -x["km"])
    with open(sortie, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} lieux")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
