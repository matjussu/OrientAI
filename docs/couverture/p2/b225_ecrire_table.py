"""B225, train P2 : verse les propositions de `b225_mesure_for.py` dans `data/reference/metiers/correspondance_for_lot4.csv`,
au statut « propose » : la construction relie chaque fiche à son diplôme et le diplôme à ses métiers Onisep, rien n'est
montré avant la relecture de Matteo.

Usage : python3 -I docs/couverture/p2/b225_ecrire_table.py <propositions.csv>

Lignes versées : verdict « libelle » ou « unanime » (une FOR, mode « diplome ») et « options_toutes » (DNA : une ligne par
option, aucune choisie). Les « à trancher » et « sans FOR » restent dans la relecture, sans ligne. Une filière déjà dans
la table (ligne relue d'un lot précédent) n'est jamais réécrite : comptée.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.insertion import norme_libelle  # noqa: E402

TABLE = RACINE / "data/reference/metiers/correspondance_for_lot4.csv"
NIVEAU = {"autre": "cs"}       # les CS du lot gardent le type « autre » ; leur niveau de table est « cs » (lot 4)
NOTE = "B225, proposé le 28/10/2026 (ordre 2026-10-28-0840), relecture groupée P2"


def main(propositions: str) -> int:
    with TABLE.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        colonnes, lignes = list(r.fieldnames or []), list(r)
    deja = {x["filiere"] for x in lignes}
    comptes = Counter()
    with open(propositions, encoding="utf-8", newline="") as fh:
        props = list(csv.DictReader(fh, delimiter=";"))
    for p in props:
        if p["verdict"] not in ("libelle", "unanime", "options_toutes"):
            continue
        if p["filiere"] in deja:
            comptes["deja_dans_la_table"] += 1
            continue
        niveau = NIVEAU.get(p["type"], p["type"])
        fors = ([x.split(" ", 1) for x in p["fors_en_presence"].split(" | ")] if p["verdict"] == "options_toutes"
                else [(p["FOR"], p["libelle_for"])])
        for f, lib in fors:
            lignes.append({"niveau": niveau, "filiere": p["filiere"], "fiches": p["fiches"],
                           "mode": "options_toutes" if p["verdict"] == "options_toutes" else "diplome",
                           "noeud": f"dn:{niveau}:{norme_libelle(lib)}", "FOR": f, "libelle_for": lib, "parcours": "",
                           "metiers_cites_onisep": p["metiers_onisep"] if p["verdict"] != "options_toutes" else "",
                           "statut": "propose", "relu_par": "", "relu_le": "", "message": "", "note": NOTE})
            comptes[f"lignes:{niveau}"] += 1
        comptes["filieres"] += 1
    with TABLE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(json.dumps(dict(sorted(comptes.items())), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
