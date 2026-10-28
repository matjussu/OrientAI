"""Table des spécialités de BTS vers leur groupe NSF (`data/reference/domaines/bts_nsf.csv`), écrite par règle et non
tapée (lot L1 de la couverture totale, ordre 2026-10-27-1200).

Une ligne par spécialité de BTS de Parcoursup 2025 (scolaire et apprentissage, option retirée), avec :
- le groupe lu et sa source : `inserjeunes` (lycée ou CFA, `nsf_bts.GroupesBTS`), sinon `rncp` (fiche RNCP active de
  BTS, BTSA ou BTSM de même libellé normé, un seul groupe dans le fichier Nsf de l'export RNCP du 04/10/2026), sinon
  `ambigu` (plusieurs groupes lus) ou `a_donner` (rien trouvé : la relecture donne le groupe, ou la spécialité reste
  dehors) ;
- la clé d'affichage la plus proche et le statut de sa ligne (`affiche_comme.csv`) ;
- le nombre de formations de Parcoursup 2025 (scolaires et en apprentissage) de la spécialité.
Toute ligne neuve est `propose`. Régénérer garde les colonnes de relecture (statut, relu_par, relu_le, note) d'une ligne
existante, et son groupe s'il a été donné à la relecture.

    PYTHONPATH=. python -m src.collect.table_bts_nsf            # écrit la table
    PYTHONPATH=. python -m src.collect.table_bts_nsf --verifier # code 1 si la table est périmée
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from src.collect.nsf_bts import DOMAINES, GroupesBTS, cle_specialite, lire_csv

RACINE = Path(__file__).resolve().parents[2]
TABLE = DOMAINES / "bts_nsf.csv"
RAW = RACINE / "data/raw"
RNCP = RAW / "metiers/rncp_export_fiches_csv_2026-10-05.zip"
COLONNES = ("specialite", "groupe", "source", "cle_affichage", "statut_affichage", "formations", "statut", "relu_par",
            "relu_le", "note")
RELECTURE = ("statut", "relu_par", "relu_le", "note")
PREFIXE_RNCP = re.compile(r"^(BTSA?M?|Brevet de technicien sup[ée]rieur(?: agricole| maritime)?)\s*[-:]?\s*", re.I)


def specialites_parcoursup() -> dict[str, tuple[str, int]]:
    """clé normée -> (libellé le plus fréquent, sans option ni apprentissage ; nombre de formations)."""
    libelles: dict[str, Counter] = defaultdict(Counter)
    for nom in ("parcoursup_2025.csv", "parcoursup_apprentissage_2025.csv"):
        for r in lire_csv(RAW / nom):
            if "BTS" not in r["fili"]:
                continue
            lib = re.sub(r"\s*-\s*en apprentissage\s*$", "", r["fil_lib_voe_acc"], flags=re.I).strip()
            lib = re.sub(r"\s+-\s+option\s+.*$", "", lib, flags=re.I).strip()
            libelles[cle_specialite(lib)][lib] += 1
    return {k: (c.most_common(1)[0][0], sum(c.values())) for k, c in libelles.items() if k}


def groupes_rncp() -> dict[str, set[str]]:
    with zipfile.ZipFile(RNCP) as z:
        lire = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig"), delimiter=";"))  # noqa: E731
        standard = lire("export_fiches_CSV_Standard_2026_10_04.csv")
        nsf = defaultdict(set)
        for r in lire("export_fiches_CSV_Nsf_2026_10_04.csv"):
            nsf[r["Numero_Fiche"]].add(r["Nsf_Code"][:3])
    out: dict[str, set[str]] = defaultdict(set)
    for r in standard:
        if r["Abrege_Libelle"] in ("BTS", "BTSA", "BTSM") and r["Actif"] == "ACTIVE":
            out[cle_specialite(PREFIXE_RNCP.sub("", r["Intitule"].strip()))] |= nsf[r["Numero_Fiche"]]
    return out


def construire() -> list[dict]:
    g = GroupesBTS.charger(lire_csv(RAW / "inserjeunes_lycee_pro_bts.csv"), lire_csv(RAW / "inserjeunes_cfa_bts.csv"))
    anciennes = {cle_specialite(x["specialite"]): x for x in lire_csv(TABLE)}
    rncp = groupes_rncp()
    out = []
    for cle, (libelle, n) in sorted(specialites_parcoursup().items(), key=lambda x: x[1][0]):
        lus = g.lus(libelle)
        a = anciennes.get(cle)
        if len(lus) == 1:
            groupe, source = next(iter(lus)), "inserjeunes"
        elif a and a.get("source") == "relecture" and a["groupe"]:
            groupe, source = a["groupe"], "relecture"
        elif len(rncp.get(cle, ())) == 1 and not lus:
            groupe, source = next(iter(rncp[cle])), "rncp"
        else:
            groupe, source = "", "ambigu" if lus or rncp.get(cle) else "a_donner"
        aff = g.cle_affichage(groupe) if groupe else None
        ligne = {"specialite": libelle, "groupe": groupe, "source": source, "cle_affichage": aff[0] if aff else "",
                 "statut_affichage": aff[1] if aff else "", "formations": n, "statut": "propose", "relu_par": "",
                 "relu_le": "", "note": ""}
        if source == "ambigu":
            ligne["note"] = f"groupes lus : {', '.join(sorted(lus | rncp.get(cle, set())))}"
        if a:
            ligne.update({k: a.get(k, "") for k in RELECTURE})
        out.append(ligne)
    return out


def ecrire(lignes: list[dict], p: Path = TABLE) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNES, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--verifier", action="store_true")
    args = a.parse_args()
    neuves = construire()
    if args.verifier:
        if [{k: str(v) for k, v in x.items()} for x in neuves] != lire_csv(TABLE):
            print("bts_nsf.csv périmée : régénérer", file=sys.stderr)
            return 1
        return 0
    ecrire(neuves)
    par_source = Counter(x["source"] for x in neuves)
    print(f"{len(neuves)} spécialités, {sum(x['formations'] for x in neuves)} formations ; sources {dict(par_source)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
