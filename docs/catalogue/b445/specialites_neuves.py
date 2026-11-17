"""B445, P2 (décision Jarvis du 16/11) : spécialités neuves du catalogue sans ligne de domaine dans
`data/reference/domaines/specifiques_nsf.csv`.

Usage : PYTHONPATH=. python3 docs/catalogue/b445/specialites_neuves.py <dossier session_catalogue> [--ecrire]

Lit les lignes écrites par `session_catalogue` (neuves classées), et pour chaque (type L4, spécialité) sans ligne :
1. une ligne « domaine non précisé » (`aucun`), validée par la décision P2 de Jarvis, en attendant la relecture de
   Matteo ; `--ecrire` l'ajoute à la table (jamais une ligne déjà présente) ;
2. une proposition pour cette relecture, par la règle du lot L4 (docs/couverture/l4/table_specifiques.py) : fiche RNCP de
   même intitulé normé dans les familles du type, groupe NSF unique ; sinon la cause. Écrite dans
   `propositions_nsf.csv` à côté de ce script. Aucune proposition n'est appliquée ici.
"""
from __future__ import annotations

import collections
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture/l4"))
from src.collect import specifiques  # noqa: E402
from src.collect.sources_officielles import chemin_verifie  # noqa: E402
from table_specifiques import COLONNES, FAMILLES, norme  # noqa: E402

RELU_PAR = "Jarvis (P2 du 16/11, ordre 2026-11-16-1340 : domaine non précisé en attendant la relecture de Matteo)"


def specialites(dossier: Path) -> dict[tuple[str, str], list[str]]:
    ids = json.loads((dossier / "session_catalogue_2026.ids.json").read_text(encoding="utf-8"))
    table = specifiques.Specifiques.charger()
    sortie = collections.defaultdict(list)
    for espace, prefixe in (("psup", "psup"), ("app", "psup_app")):
        neuves = set(ids["ids_neuves"][espace])
        with (dossier / f"session_catalogue_2026_{espace}.csv").open(encoding="utf-8") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                if x["cod_aff_form"] not in neuves:
                    continue
                t = specifiques.type_l4(x["form_lib_voe_acc"])
                if t is None or table.ligne(x["form_lib_voe_acc"], x["fil_lib_voe_acc"]) is not None:
                    continue
                sortie[(t, specifiques.specialite(x["fil_lib_voe_acc"]))].append(f"{prefixe}:{x['cod_aff_form']}")
    return dict(sortie)


def propositions(spe: dict[tuple[str, str], list[str]]) -> list[dict]:
    z = zipfile.ZipFile(chemin_verifie("rncp_export_2026_10"))
    nom = {n.split("_CSV_")[1].rsplit("_2026", 1)[0]: n for n in z.namelist()}
    lire = lambda k: csv.DictReader(io.TextIOWrapper(z.open(nom[k]), encoding="utf-8-sig"), delimiter=";")  # noqa: E731
    nsf = collections.defaultdict(set)
    for r in lire("Nsf"):
        nsf[r["Numero_Fiche"]].add(r["Nsf_Code"][:3])
    par_nom = collections.defaultdict(list)
    for r in lire("Standard"):
        par_nom[(r["Abrege_Libelle"], norme(r["Intitule"]))].append(r)
    sortie = []
    for (t, s), ids in sorted(spe.items()):
        cands = [r for fam in FAMILLES.get(t, ()) for r in par_nom.get((fam, norme(s)), [])]
        actives = [r for r in cands if r["Actif"] == "ACTIVE"]
        retenues = actives or cands
        groupes = sorted({g for r in retenues for g in nsf.get(r["Numero_Fiche"], ())})
        cause = ("type sans famille RNCP" if t not in FAMILLES else "aucune fiche RNCP de même intitulé" if not retenues
                 else f"fiches RNCP aux groupes NSF {groupes or 'absents'}" if len(groupes) != 1 else "")
        sortie.append({"type": t, "specialite": s, "fiches": len(ids), "exemple": ids[0],
                       "groupe_nsf_propose": "" if cause else groupes[0],
                       "preuve": "rncp_export_2026_10:" + ",".join(sorted(r["Numero_Fiche"] for r in retenues))
                       if retenues else "", "cause_sans_proposition": cause})
    return sortie


def main(dossier: Path, ecrire: bool) -> int:
    spe = specialites(dossier)
    if not spe:
        raise SystemExit("aucune spécialité neuve sans ligne : la preuve porterait sur zéro ligne")
    props = propositions(spe)
    with (ICI / "propositions_nsf.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(props[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(props)
    lignes = [{"type": t, "specialite": s, "nomenclature": "aucun", "niveau": "-", "code": "-", "fiches": len(ids),
               "statut": "valide", "relu_par": RELU_PAR, "relu_le": "2026-11-16",
               "preuve": f"catalogue 2026, B445 (ex. {ids[0]})",
               "note": "spécialité neuve du catalogue 2026, domaine non précisé (étiquette interne, jamais dite à "
                       "l'élève) jusqu'à la relecture groupée, proposition dans docs/catalogue/b445/propositions_nsf.csv"}
              for (t, s), ids in sorted(spe.items())]
    print(f"{len(lignes)} spécialités, {sum(len(v) for v in spe.values())} fiches ; "
          f"{sum(1 for p in props if p['groupe_nsf_propose'])} avec une proposition RNCP")
    if ecrire:
        table = RACINE / "data/reference/domaines/specifiques_nsf.csv"
        deja = {(x["type"], x["specialite"]) for x in csv.DictReader(table.open(encoding="utf-8"), delimiter=";")}
        nouvelles = [x for x in lignes if (x["type"], x["specialite"]) not in deja]
        with table.open("a", encoding="utf-8", newline="") as fh:
            csv.DictWriter(fh, fieldnames=COLONNES, delimiter=";", lineterminator="\n").writerows(nouvelles)
        print(f"{len(nouvelles)} lignes ajoutées à {table.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), "--ecrire" in sys.argv[2:]))
