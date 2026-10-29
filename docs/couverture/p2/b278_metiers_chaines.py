"""B278 (train P2, décision de Matteo 13784, option b de K-P2f) : table métier -> chaîne de procédure du lot L4, tirée de
la base par script, jamais tapée. Un métier entre dans une chaîne si la vue `metier_lu` le relie à au moins un noeud de
formation d'un type de cette chaîne (`src/v2/chaines_l4.py`, PAR_TYPE : efts -> travail social ; dn_made, dna, ecole_art
-> écoles d'art ; iep -> IEP) ; chaque ligne garde ses noeuds de départ en preuve. Une ligne sans lien de donnée reste
dehors (règle de Matteo 13784).

La chaîne du droit (« après une licence de droit : avocat et magistrat ») n'est pas tirée par type : la base n'a aucun
noeud métier « avocat » ni « magistrat » (relevé du 29/10, base a54f69f9a042), et les 5 métiers reliés à la licence Droit
(attaché, greffier, directeur des services pénitentiaires, secrétaire juridique) ne sont pas l'objet de la chaîne. Elle
est écrite dehors ici, avec sa raison, pour la relecture de Jarvis.

Sortie, à plat dans `src/v2` (sous `src_v2_sha`) : `metiers_chaines.json`, au statut « propose » tant que Jarvis ne l'a
pas relue ; le code ne lit que les lignes « valide ».

    python3 -I docs/couverture/p2/b278_metiers_chaines.py [base]
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
SORTIE = RACINE / "src/v2/metiers_chaines.json"
PAR_TYPE = {"efts": "travail_social", "dn_made": "ecoles_art", "dna": "ecoles_art", "ecole_art": "ecoles_art",
            "iep": "iep"}


def construire(base: str) -> dict:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    lignes: dict[tuple[str, str], dict] = {}
    for de, niveau, metier, libelle in con.execute(
            "SELECT DISTINCT de, niveau, metier, libelle_metier FROM metier_lu ORDER BY metier, de"):
        chaine = PAR_TYPE.get(niveau or "")
        if not chaine:
            continue
        x = lignes.setdefault((metier, chaine), {"metier": metier, "libelle": libelle, "chaine": chaine, "departs": []})
        x["departs"].append(de)
    for x in lignes.values():
        x["statut"] = "propose"
    with open(base, "rb") as fh:
        empreinte = hashlib.sha256(fh.read()).hexdigest()[:12]
    vides = sorted(set(PAR_TYPE.values()) - {c for _, c in lignes})
    return {"_regle": __doc__.split("\n\n")[0].replace("\n", " "), "_base": empreinte,
            "_dehors": {"droit": "aucun noeud métier avocat ni magistrat dans la base ; les métiers de la licence Droit "
                                 "ne sont pas l'objet de la chaîne",
                        **{c: "aucun métier relié à une formation de ce type" for c in vides}},
            "lignes": sorted(lignes.values(), key=lambda x: (x["chaine"], x["libelle"]))}


def main(argv: list[str]) -> int:
    base = argv[0] if argv else str(RACINE / "data/processed/base_etape_c.sqlite")
    t = construire(base)
    ancien = json.loads(SORTIE.read_text(encoding="utf-8")) if SORTIE.exists() else {"lignes": []}
    relus = {(x["metier"], x["chaine"]): x for x in ancien["lignes"] if x.get("statut") != "propose"}
    for x in t["lignes"]:                               # une relecture déjà recopiée n'est pas écrasée
        if (x["metier"], x["chaine"]) in relus:
            r = relus[(x["metier"], x["chaine"])]
            x.update(statut=r["statut"], relu_par=r.get("relu_par"), relu_le=r.get("relu_le"))
    SORTIE.write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"lignes": len(t["lignes"]), "par_chaine": {c: sum(x["chaine"] == c for x in t["lignes"])
                                                                for c in sorted({x["chaine"] for x in t["lignes"]})},
                      "dehors": sorted(t["_dehors"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
