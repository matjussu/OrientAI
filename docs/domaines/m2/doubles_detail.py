"""Liste détaillée des licences à intitulé de double diplôme et de leurs principaux (demande de Jarvis, 03/10, pour la
page de relecture de Matteo). Lecture seule de la base.

    python docs/domaines/m2/doubles_detail.py --base <sqlite>   # écrit docs/domaines/m2/doubles_licences_detail.csv
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_domaines import AFFICHE  # noqa: E402

REFS = RACINE / "data/reference/domaines"
SORTIE = Path(__file__).resolve().parent / "doubles_licences_detail.csv"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, required=True)
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    con.execute(f"CREATE TEMP TABLE aff AS {AFFICHE} SELECT poste, aff FROM affiche")
    libelles = {f"dom:aff:{r['cle']}": r["libelle"] for r in csv.DictReader((REFS / "affichage.csv").open(encoding="utf-8"),
                                                                             delimiter=";")}
    with (REFS / "doubles_licences.csv").open(encoding="utf-8") as fh:
        doubles = list(csv.DictReader(fh, delimiter=";"))
    lignes = []
    for d in doubles:
        intitule, etab = con.execute("SELECT intitule, etablissement FROM formation WHERE id = ?", (d["id"],)).fetchone()
        principaux = []
        for vers, lib in con.execute("SELECT l.vers, n.libelle FROM lien l JOIN noeud n ON n.noeud_id = l.vers WHERE "
                                     "l.de = ? AND l.nature = 'rangee_dans' AND l.role = 'principal' ORDER BY l.vers",
                                     (d["id"],)):
            affs = " + ".join(sorted(libelles[x] for (x,) in con.execute("SELECT aff FROM temp.aff WHERE poste = ?",
                                                                            (vers,))))
            principaux.append(f"{affs} (secteur officiel : {lib})")
        lignes.append({"id": d["id"], "intitule": intitule, "etablissement": etab,
                       "classe": "double licence" if d["classe"] == "double_licence" else "licence et un autre diplôme",
                       "principal_1": principaux[0], "principal_2": principaux[1] if len(principaux) > 1 else "",
                       "statut": d["statut"], "relu_par": d["relu_par"]})
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(f"{len(lignes)} formations -> {SORTIE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
