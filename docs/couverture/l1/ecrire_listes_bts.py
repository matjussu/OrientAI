"""Listes de contrôle du lot L1 (ordre 2026-10-27-1200) : écrites par script, jamais tapées.

- `data/reference/domaines/bts_perimetre.csv` : chaque BTS qui entre par sa filière (ligne `fili` de la table
  d'inclusion), avec son domaine attendu (clé d'affichage de son groupe NSF), son groupe, sa source et le statut de sa
  ligne d'affichage. Limite assumée : la liste utilise le même module NSF que la construction (`nsf_bts.GroupesBTS`) ;
  elle prouve que chaque fiche arrive avec ce domaine, pas que le groupe est juste : c'est la relecture de Matteo
  (une ligne par spécialité, `bts_nsf.csv`) qui le tranche.
- `data/reference/domaines/base_avant_l1.csv` : les fiches de la base d'avant (v2p) et leur domaine.
- `data/reference/domaines/bts_changements_domaine.csv` : vide (aucun changement de domaine décidé).

    PYTHONPATH=. python docs/couverture/l1/ecrire_listes_bts.py <corpus_b2.json> <base_avant.sqlite>
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

from src.collect.inclusion import Inclusion
from src.collect.nsf_bts import DOMAINES, GroupesBTS, lire_csv

RAW = Path(__file__).resolve().parents[3] / "data/raw"


def ecrire(nom: str, colonnes: list[str], lignes: list[dict]) -> None:
    with (DOMAINES / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(corpus: str, base_avant: str) -> int:
    inc = Inclusion.charger()
    g = GroupesBTS.charger(lire_csv(RAW / "inserjeunes_lycee_pro_bts.csv"), lire_csv(RAW / "inserjeunes_cfa_bts.csv"))
    lignes = []
    for f in json.loads(Path(corpus).read_text(encoding="utf-8")):
        if f.get("source") not in ("parcoursup", "parcoursup_apprentissage"):
            continue
        # Lot L3 : la table a aussi des filières de mode « mention » (licences, BUT) ; seules celles de mode « nsf » ici.
        if inc.par_domaine_ou_regle(f.get("domaine"), f.get("domaine_regle")) or inc.filis_postbac.get(f.get("fili_code")) != "nsf":
            continue
        grp, source, _ = g.groupe(f.get("filiere_detaillee"))
        aff = g.cle_affichage(grp) if grp else None
        if aff:
            espace = "psup" if f["source"] == "parcoursup" else "psup_app"
            lignes.append({"id": f"{espace}:{f['cod_aff_form']}", "domaine": aff[0], "groupe": grp, "source": source,
                           "statut_affichage": aff[1]})
    if not lignes:
        raise ValueError("liste vide : la preuve porterait sur zéro fiche")
    lignes.sort(key=lambda x: x["id"])
    ecrire("bts_perimetre.csv", ["id", "domaine", "groupe", "source", "statut_affichage"], lignes)
    con = sqlite3.connect(f"file:{base_avant}?mode=ro&immutable=1", uri=True)
    avant = [{"id": i, "domaine": d} for i, d in con.execute("SELECT id, domaine FROM formation ORDER BY id")]
    ecrire("base_avant_l1.csv", ["id", "domaine"], avant)
    ecrire("bts_changements_domaine.csv", ["id", "avant", "apres", "decision"], [])
    print(json.dumps({"bts_perimetre": len(lignes), "base_avant": len(avant)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
