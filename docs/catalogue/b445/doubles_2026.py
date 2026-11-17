"""B445 : doubles diplômes neufs du catalogue 2026, absents de `data/reference/domaines/doubles_licences.csv`.

Usage : python3 -I docs/catalogue/b445/doubles_2026.py <base construite sur le catalogue> [--ecrire]

Critère de la relecture 13655 de Matteo (docs/couverture/l4/classer_doubles_13655.py), écrit avant la liste :
- `double_licence` : l'intitulé nomme DEUX mentions de licence, chacune filière d'une licence Parcoursup 2025 ; elle
  reçoit ses deux mentions, dans l'ordre de l'intitulé ;
- sinon `licence_plus_autre` : un principal, celui de la mention de la fiche.
Le script pré-range par la forme « Double licence - A / B » ; les cas que la forme ne tranche pas sont NOMMÉS par
identifiant dans `NOMMES`, relus à la main le 17/11 (Claudette 2, délégation Jarvis du 16/11). Écrit
`doubles_2026.csv` à côté de ce script ; `--ecrire` ajoute les lignes à la table (jamais une ligne déjà présente).
"""
import csv
import re
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
TABLE = RACINE / "data/reference/domaines/doubles_licences.csv"
EST_DOUBLE = re.compile(r"\bdouble[- ](licence|dipl[ôo]me)\b", re.I)   # graphe_domaines.EST_DOUBLE
FORME = re.compile(r"^Double licence - (.+?) / (.+?) -\s*(.*)$")
RELU = "Claudette 2 (B445, critère de Matteo 13655, délégation Jarvis du 16/11)"

# Relus un par un le 17/11 : id -> (classe, mention_1, mention_2, raison).
NOMMES = {
    "psup:32565": ("licence_plus_autre", "", "", "licence + programme d'établissement « Sciences et Sciences sociales »"),
    "psup:32568": ("licence_plus_autre", "", "", "licence + programme d'établissement « Sciences et Sciences sociales »"),
    "psup:32553": ("licence_plus_autre", "", "", "licence + programme « Humanités littéraires et Sciences sociales »"),
    "psup:32556": ("licence_plus_autre", "", "", "licence + programme « Humanités littéraires et Sciences sociales »"),
    "psup:32558": ("licence_plus_autre", "", "", "licence + programme « Humanités littéraires et Sciences sociales »"),
    "psup:32560": ("licence_plus_autre", "", "", "licence + programme d'établissement, seconde mention non nommée"),
    "psup:35165": ("licence_plus_autre", "", "", "« Double licence - Sciences - Droit » : la seconde mention n'est pas "
                                                 "nommée (« Sciences »)"),
    "psup:50692": ("licence_plus_autre", "", "", "« Humanités et sciences politique » : programme, seconde mention non "
                                                 "établie par l'intitulé"),
    "psup:50895": ("double_licence", "Mathématiques", "Physique", "« Double Diplôme Mathématiques-Physique » : deux "
                                                                  "mentions nationales nommées"),
    "psup:51997": ("double_licence", "Sociologie", "Science politique", "« Double-Diplôme Sociologie, Science politique » : "
                                                                        "deux mentions nationales nommées"),
    "psup:51572": ("licence_plus_autre", "", "", "LLCER Anglais / Espagnol : une mention, deux langues"),
    "psup:51915": ("licence_plus_autre", "", "", "LLCER Anglais - Espagnol : une mention, deux langues"),
    "psup:52541": ("licence_plus_autre", "", "", "LPE + Bachelor of arts binational : licence + diplôme étranger"),
}


def mentions_2025() -> set[str]:
    with (RACINE / "data/raw/parcoursup_2025.csv").open(encoding="utf-8-sig") as fh:
        return {" ".join(x["fil_lib_voe_acc"].split()) for x in csv.DictReader(fh, delimiter=";")
                if x["fili"] in ("Licence", "Licence_Las")}


def main(base: str, ecrire: bool) -> int:
    deja = {x["id"] for x in csv.DictReader(TABLE.open(encoding="utf-8"), delimiter=";")}
    nationales = mentions_2025()
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    lignes = []
    for i, intitule in con.execute("SELECT id, intitule FROM formation WHERE type = 'licence' ORDER BY id"):
        if not EST_DOUBLE.search(intitule or "") or i in deja:
            continue
        if i in NOMMES:
            classe, m1, m2, raison = NOMMES[i]
        else:
            m = FORME.match(intitule)
            a, b = (m.group(1).strip(), m.group(2).strip()) if m else ("", "")
            if m and a in nationales and b in nationales and a != b:
                classe, m1, m2, raison = "double_licence", a, b, "forme « Double licence - A / B », deux mentions nationales"
            else:
                classe, m1, m2, raison = "licence_plus_autre", "", "", "licence + autre diplôme ou programme (DU, BTS, " \
                                                                       "diplôme étranger, école) : principal de la mention"
        lignes.append({"id": i, "intitule": intitule, "classe": classe, "mention_1": m1, "mention_2": m2,
                       "statut": "valide", "relu_par": RELU, "relu_le": "2026-11-17",
                       "note": f"B445, catalogue 2026 : {raison}"})
    if not lignes:
        raise SystemExit("aucun double neuf : la preuve porterait sur zéro ligne")
    champs = list(lignes[0])
    with (ICI / "doubles_2026.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(f"{len(lignes)} doubles neufs : "
          f"{sum(x['classe'] == 'double_licence' for x in lignes)} double_licence, "
          f"{sum(x['classe'] == 'licence_plus_autre' for x in lignes)} licence_plus_autre")
    if ecrire:
        with TABLE.open("a", encoding="utf-8", newline="") as fh:
            csv.DictWriter(fh, fieldnames=champs, delimiter=";", lineterminator="\n").writerows(lignes)
        print(f"{len(lignes)} lignes ajoutées à {TABLE.relative_to(RACINE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--ecrire" in sys.argv[2:]))
