"""Extrait la NSF (nomenclature des spécialités de formation, décret 94-522) du document INSEE archivé dans
`data/reference/domaines/sources/insee_nsf_fqp03.pdf` vers `data/reference/domaines/nsf.csv` (niveaux 4, 17, 100).

    python docs/domaines/extraire_nsf.py

Lecture par `pdftotext -layout` de la section II du document (« Domaines et groupes de spécialités aux niveaux 4, 17
et 100 ») : les libellés sont ceux du document, jamais tapés. Échec si le compte n'est pas celui du décret (4 domaines,
17 sous-domaines, 93 groupes, art. D311-4 du Code de l'éducation) ou si un groupe n'a pas de sous-domaine parent.
"""
from __future__ import annotations

import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
PDF = RACINE / "data/reference/domaines/sources/insee_nsf_fqp03.pdf"
SORTIE = RACINE / "data/reference/domaines/nsf.csv"
SHA_PDF = "19a35c495d6288ae3f46d5ca95786848db147feaada665bc4a17f50e2a2ee78a"
COMPTES = {"domaine": 4, "sous_domaine": 17, "groupe": 93}
GROUPE = re.compile(r"(?<!\d)(\d{3}) ?- ?(\S.*)$")
SOUS_DOMAINE = re.compile(r"(?<!\d)(\d{2}) - (.+?)\s*$")
DOMAINE = re.compile(r"^\s*(\d)\s*[-.]\s*(Domaines [^.]+)\.\s*$")


def texte() -> list[str]:
    sha = hashlib.sha256(PDF.read_bytes()).hexdigest()
    if sha != SHA_PDF:
        raise SystemExit(f"{PDF.name} : sha {sha[:12]} au lieu de {SHA_PDF[:12]}")
    sortie = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], check=True, capture_output=True, text=True).stdout
    lignes = sortie.splitlines()
    debut = next(i for i, l in enumerate(lignes) if l.strip().startswith("II - DOMAINES ET GROUPES"))
    fin = next(i for i, l in enumerate(lignes) if l.strip().startswith("III - CODES LETTRES"))
    return lignes[debut:fin]


def extraire(lignes: list[str]) -> list[dict]:
    domaines, sous, groupes = {}, {}, {}
    cadre = True  # « Cadre général de classement (Niveaux 4 et 17) » : les 17 sous-domaines, avant les grilles
    courant: tuple[str, int] | None = None
    for ligne in lignes:
        if ligne.strip().startswith("Groupes de spécialités"):
            cadre = False
        m = DOMAINE.match(ligne)
        if m and not cadre:
            domaines[m.group(1)] = m.group(2).strip()
            courant = None
            continue
        if cadre:
            m = SOUS_DOMAINE.search(ligne)
            if m:
                sous[m.group(1)] = m.group(2)
            continue
        m = GROUPE.search(ligne)
        if m:
            courant = (m.group(1), m.start(1))
            groupes[m.group(1)] = m.group(2).strip()
            continue
        if courant is None:
            continue
        suite = ligne[courant[1]:].strip() if len(ligne) > courant[1] else ""
        if not suite or suite.startswith(("…", "-")) or GROUPE.search(suite):
            courant = None
            continue
        groupes[courant[0]] = f"{groupes[courant[0]]} {suite}"
    lignes_csv = [{"niveau": "domaine", "code": c, "libelle": l, "parent": ""} for c, l in sorted(domaines.items())]
    lignes_csv += [{"niveau": "sous_domaine", "code": c, "libelle": l, "parent": c[0]} for c, l in sorted(sous.items())]
    lignes_csv += [{"niveau": "groupe", "code": c, "libelle": re.sub(r"\s+", " ", l), "parent": c[:2]}
                   for c, l in sorted(groupes.items())]
    return lignes_csv


def verifier(lignes_csv: list[dict]) -> list[str]:
    fautes = []
    par_niveau = {n: {r["code"] for r in lignes_csv if r["niveau"] == n} for n in COMPTES}
    for n, attendu in COMPTES.items():
        if len(par_niveau[n]) != attendu:
            fautes.append(f"{n} : {len(par_niveau[n])} postes au lieu de {attendu}")
    for r in lignes_csv:
        parent_niveau = {"sous_domaine": "domaine", "groupe": "sous_domaine"}.get(r["niveau"])
        if parent_niveau and r["parent"] not in par_niveau[parent_niveau]:
            fautes.append(f"{r['niveau']} {r['code']} sans parent {r['parent']}")
    return fautes


def main() -> int:
    lignes_csv = extraire(texte())
    fautes = verifier(lignes_csv)
    if fautes:
        print("ÉCHEC : " + " ; ".join(fautes), file=sys.stderr)
        return 1
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["niveau", "code", "libelle", "parent"], delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes_csv)
    print(f"{len(lignes_csv)} postes écrits dans {SORTIE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
