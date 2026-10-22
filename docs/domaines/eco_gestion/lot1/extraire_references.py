"""Références des contrôles T-ECO-PERIMETRE et T-ECO-RECOUVREMENT (lot 1 éco-gestion, ordre 2026-10-22-1450), extraites
par script, jamais tapées (règle 13 iii).

- `data/reference/domaines/eco_perimetre_lot1.csv` : chaque identifiant attendu dans la base du lot, tiré de l'oracle du
  22/10 (`mesures/mesurer_perimetre.py`, `classer_psup` corrigé), indépendant de la table A : Parcoursup 2025 et jeu
  apprentissage (catégories du lot 1, décisions de Matteo 13369), MonMaster 2025 (secteurs du domaine, mention AEI
  exclue) ;
- `data/reference/domaines/eco_domaines_avant.csv` : le domaine d'inclusion de chaque fiche de la base de prod
  8f1827b322de (`formation.domaine`), pour vérifier qu'aucune ne change hors des décisions nommées.

    python3 -I docs/domaines/eco_gestion/lot1/extraire_references.py <racine_bruts> <base_prod.sqlite>
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
import mesurer_perimetre as mp  # noqa: E402

LOT1 = {"licence_economie", "licence_gestion", "licence_economie_gestion", "licence_double_autre",
        "licence_double_eco_gestion", "but", "cpge_ecg_ect_d2", "ecole_commerce", "dcg",
        "grade_licence_dauphine_organisations",
        # cas limites inclus par Matteo (13369, Q2)
        "licence_aes", "cpge_d1", "licence_double_droit", "prepa_eco_hors_cpge"}
MM_SECTEURS = mp.MM_COEUR | mp.MM_LIMITES
MM_EXCLUES = {("Pluridisciplinaire droit, sciences économiques, AES", "ADMINISTRATION ET ECHANGES INTERNATIONAUX")}
SORTIE = RACINE / "data/reference/domaines"


def main(racine: Path, base: Path) -> int:
    lignes = []
    for x in mp.lire_csv(racine / "parcoursup_2025.csv"):
        c = mp.classer_psup(x)
        if c and c[0] in LOT1:
            lignes.append({"id": f"psup:{x['cod_aff_form']}", "categorie": c[0], "source": "parcoursup_2025"})
    for x in mp.lire_csv(racine / "parcoursup_apprentissage_2025.csv"):
        c = mp.classer_psup(mp.ligne_apprentissage(x))
        if c and c[0] in LOT1:
            lignes.append({"id": f"psup_app:{x['cod_aff_form']}", "categorie": c[0],
                           "source": "parcoursup_apprentissage_2025"})
    for r in json.loads((racine / "monmaster_2025.json").read_text(encoding="utf-8")):
        if r["secteur_disci_lib"] in MM_SECTEURS and (r["secteur_disci_lib"], r["mention"]) not in MM_EXCLUES:
            lignes.append({"id": f"mm:{r['ifc']}", "categorie": f"master:{r['secteur_disci_lib']}",
                           "source": "monmaster_2025"})
    ids = [x["id"] for x in lignes]
    if len(ids) != len(set(ids)):
        raise SystemExit("identifiant en double dans le périmètre")
    with (SORTIE / "eco_perimetre_lot1.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "categorie", "source"], delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted(lignes, key=lambda x: x["id"]))
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    avant = con.execute("SELECT id, domaine FROM formation ORDER BY id").fetchall()
    with (SORTIE / "eco_domaines_avant.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["id", "domaine"])
        w.writerows(avant)
    print(json.dumps({"perimetre": len(lignes), "par_source": {s: sum(1 for x in lignes if x["source"] == s)
                      for s in ("parcoursup_2025", "parcoursup_apprentissage_2025", "monmaster_2025")},
                      "domaines_avant": len(avant), "base_avant_sha": hashlib.sha256(base.read_bytes()).hexdigest()[:12]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2])))
