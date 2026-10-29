"""Listes de contrôle du lot L4 (ordre 2026-10-27-1555) : écrites par script, jamais tapées.

- `data/reference/domaines/l4_perimetre.csv` : chaque fiche qui entre par le lot (filière d'une ligne d'inclusion de mode
  « specifique », sans domaine ni règle de la table A qui la ferait déjà entrer), avec son domaine attendu : la clé
  d'affichage du poste de sa ligne de `specifiques_nsf.csv` (`affiche_comme.csv`, en remontant la nomenclature NSF) ; le
  statut d'affichage est celui de la ligne de la table (proposé tant que Matteo ne l'a pas relue).
  Limite assumée, comme pour les BTS (L1) et L3 : la liste relit la même table que la construction ; elle prouve que chaque
  fiche arrive avec ce domaine, pas que le rapprochement au RNCP est juste. C'est la relecture groupée qui le tranche.
- `data/reference/domaines/base_avant_l4.csv` : les fiches de la base d'avant (passe 0) et leur domaine.
- `data/reference/domaines/l4_changements_domaine.csv` : aucun changement de domaine décidé (en-tête seul).

    PYTHONPATH=. python docs/couverture/l4/ecrire_listes_l4.py <corpus_b2.json> <base_avant.sqlite>
"""
import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from src.collect.inclusion import Inclusion
from src.collect.nsf_bts import GroupesBTS
from src.collect.specifiques import Specifiques, type_l4

RACINE = Path(__file__).resolve().parents[3]
DOM = RACINE / "data/reference/domaines"


def ecrire(nom: str, colonnes: list[str], lignes: list[dict]) -> None:
    with (DOM / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(corpus: str, base_avant: str) -> int:
    inc = Inclusion.charger()
    spec = Specifiques.charger()
    nsf = GroupesBTS.charger([], [])
    with (DOM / "affiche_comme.csv").open(encoding="utf-8") as fh:
        sise = {(r["niveau"], r["code"]): (r["affichage"], r["statut"]) for r in csv.DictReader(fh, delimiter=";")
                if r["nomenclature"] == "sise"}
    lignes, dehors = [], Counter()
    for f in json.loads(Path(corpus).read_text(encoding="utf-8")):
        if f.get("source") not in ("parcoursup", "parcoursup_apprentissage"):
            continue
        if inc.filis_postbac.get(f.get("fili_code")) != "specifique" or inc.par_domaine_ou_regle(f.get("domaine"),
                                                                                                 f.get("domaine_regle")):
            continue
        fid = f"{'psup' if f['source'] == 'parcoursup' else 'psup_app'}:{f['cod_aff_form']}"
        t = type_l4(f.get("form_lib_voe_acc")) or "hors_lot"
        x = spec.ligne(f.get("form_lib_voe_acc"), f.get("filiere_detaillee"))
        if x is None:
            dehors[f"{t}:sans_ligne"] += 1
            continue
        if x["nomenclature"] == "aucun":
            # Train P2 (B263, 13739) : domaine non précisé, aucun affichage attendu (statut « sans_domaine »).
            lignes.append({"id": fid, "domaine": "non_precise", "affichage": "", "source": f"SPEC:{t}:aucun:-:-",
                           "statut_affichage": "sans_domaine"})
            continue
        a = (nsf.cle_affichage(x["code"]) if x["niveau"] == "grp" else nsf.affichage.get(f"{x['niveau']}:{x['code']}")) \
            if x["nomenclature"] == "nsf" else sise.get((x["niveau"], x["code"]))
        if not a:
            dehors[f"{t}:sans_affichage"] += 1
            continue
        statut = x["statut"] if x["statut"] != "valide" else a[1]
        lignes.append({"id": fid, "domaine": a[0], "affichage": a[0],
                       "source": f"SPEC:{t}:{x['nomenclature']}:{x['niveau']}:{x['code']}", "statut_affichage": statut})
    if not lignes:
        raise ValueError("liste vide : la preuve porterait sur zéro fiche")
    lignes.sort(key=lambda x: x["id"])
    ecrire("l4_perimetre.csv", ["id", "domaine", "affichage", "source", "statut_affichage"], lignes)
    con = sqlite3.connect(f"file:{base_avant}?mode=ro&immutable=1", uri=True)
    avant = [{"id": i, "domaine": d} for i, d in con.execute("SELECT id, domaine FROM formation ORDER BY id")]
    ecrire("base_avant_l4.csv", ["id", "domaine"], avant)
    ecrire("l4_changements_domaine.csv", ["id", "avant", "apres", "decision"], [])
    print(json.dumps({"l4_perimetre": len(lignes), "par_type": Counter(x["source"].split(":")[1] for x in lignes),
                      "par_domaine": Counter(x["domaine"] for x in lignes), "dehors": dehors, "base_avant": len(avant)},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
