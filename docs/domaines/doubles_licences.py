"""Classe les licences à intitulé de double diplôme (ordre 2026-10-03-1255, M1) et écrit
`data/reference/domaines/doubles_licences.csv`, une ligne par fiche, extraite de la base (jamais tapée).

    python docs/domaines/doubles_licences.py [--base data/processed/base_etape_c.sqlite]

`double_licence` : deux mentions nationales de licence lisibles dans l'intitulé (« Double licence - A / B », ou
« Licence - Double diplôme - Licence A, B » quand « A, B » n'est pas une mention nationale à elle seule). Le reste est
écrit `a_relire`, mentions vides : la relecture le classe (`double_licence` avec ses deux mentions, ou
`licence_plus_autre`, principal = la mention de la fiche, décision Q6 de Matteo 11295). Une ligne déjà relue (statut
autre que `propose`) n'est jamais réécrite.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_debouches import mentions_nationales  # noqa: E402
from src.collect.graphe_domaines import EST_DOUBLE  # noqa: E402
from src.collect.insertion import norme_libelle  # noqa: E402

SORTIE = RACINE / "data/reference/domaines/doubles_licences.csv"
CHAMPS = ("id", "intitule", "classe", "mention_1", "mention_2", "statut", "relu_par", "relu_le", "note")
# « (?: -(?: |$)|$) » : un intitulé peut finir par « - » sans suite (4 doubles du domaine éco-gestion, 22/10).
SLASH = re.compile(r"^Double licence - (.+?) / (.+?)(?: -(?: |$)|$)")
VIRGULE = re.compile(r"^Licence - Double diplôme - Licence (.+?) - ")


def classer(intitule: str, nationales: set[str]) -> tuple[str, str, str]:
    nat = lambda s: norme_libelle(s) in nationales  # noqa: E731
    m = SLASH.match(intitule)
    if m and nat(m.group(1)) and nat(m.group(2)):
        return "double_licence", m.group(1).strip(), m.group(2).strip()
    m = VIRGULE.match(intitule)
    if m and not nat(m.group(1)) and ", " in m.group(1):
        a, b = m.group(1).split(", ", 1)
        if nat(a) and nat(b):
            return "double_licence", a.strip(), b.strip()
    return "a_relire", "", ""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    a = ap.parse_args(argv)
    nationales = mentions_nationales()
    existant = {}
    if SORTIE.exists():
        with SORTIE.open(encoding="utf-8") as fh:
            existant = {r["id"]: r for r in csv.DictReader(fh, delimiter=";")}
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    lignes = []
    for id_, intitule in con.execute("SELECT id, intitule FROM formation WHERE type = 'licence' ORDER BY id"):
        if not EST_DOUBLE.search(intitule or ""):
            continue
        if id_ in existant and existant[id_]["statut"] != "propose":
            lignes.append(existant[id_])
            continue
        classe, m1, m2 = classer(intitule, nationales)
        lignes.append({"id": id_, "intitule": intitule, "classe": classe, "mention_1": m1, "mention_2": m2,
                       "statut": "propose", "relu_par": "", "relu_le": "", "note": ""})
    if not lignes:
        raise SystemExit("aucune licence à intitulé de double diplôme : la liste ne prouverait rien")
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CHAMPS, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    comptes = {}
    for r in lignes:
        comptes[r["classe"]] = comptes.get(r["classe"], 0) + 1
    print(f"{len(lignes)} fiches écrites dans {SORTIE.name} : {comptes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
