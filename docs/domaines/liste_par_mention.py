"""Rangement des licences par mention (ordre 2026-10-03-1255) : squelette de la correspondance et liste des fiches
dont le domaine affiché change. Aucune écriture dans la base.

    python docs/domaines/liste_par_mention.py squelette   # ajoute à la correspondance les mentions absentes
    python docs/domaines/liste_par_mention.py liste       # écrit docs/domaines/changements.csv

Les mentions sont lues dans la base (`formation.specialite` des licences), jamais tapées. Une mention de licence sans
ligne dans la correspondance fait échouer `liste`. Une double licence est reconnue à son intitulé (« Double licence »,
« Double diplôme »), pas à une virgule dans la mention : « Physique, chimie » est une mention nationale unique, et la
plupart des doubles licences ne portent que leur première mention (« Double licence - Mathématiques / Informatique » a
pour spécialité « mention Mathématiques »), mesuré le 03/10 sur la base c84404ba22aa. Elle est rangée selon
`--doubles` : `inclusion` garde le domaine actuel (celle des deux mentions qui fait entrer la fiche), `premiere` prend
la première mention nommée.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
CORRESPONDANCE = RACINE / "data/reference/domaine_par_mention.csv"
SORTIE = RACINE / "docs/domaines/changements.csv"
CHAMPS = ("mention", "domaine_affiche", "statut", "fiches", "note")
# Domaine affiché aujourd'hui (front, src/lib/panneau/domaines.ts, choix K2 de Matteo 11143).
DOUBLE = re.compile(r"\bdouble[- ](licence|dipl[ôo]me)\b", re.I)
AFFICHE_ACTUEL = {"informatique": "info", "cyber": "info", "data_ia": "info", "sante": "sante",
                  "sciences_fondamentales": "sci"}


def mention(specialite: str | None) -> str:
    return re.sub(r"^mention\s+", "", specialite or "", flags=re.I).strip()


def licences(base: Path) -> list[tuple]:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    return con.execute("SELECT id, specialite, domaine, domaine_regle, intitule, etablissement FROM formation "
                       "WHERE type = 'licence' ORDER BY id").fetchall()


def lire(chemin: Path) -> dict[str, dict]:
    if not chemin.exists():
        return {}
    with chemin.open(encoding="utf-8") as fh:
        return {r["mention"]: r for r in csv.DictReader(fh, delimiter=";")}


def squelette(base: Path, chemin: Path) -> int:
    lignes = lire(chemin)
    compte = Counter(mention(r[1]) for r in licences(base))
    for m, n in compte.items():
        lignes.setdefault(m, {"mention": m, "domaine_affiche": "", "statut": "a_valider", "note": ""})
        lignes[m]["fiches"] = str(n)
    with chemin.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CHAMPS, delimiter=";")
        w.writeheader()
        for m in sorted(lignes, key=lambda k: (-int(lignes[k].get("fiches") or 0), k)):
            w.writerow({k: lignes[m].get(k, "") for k in CHAMPS})
    print(f"{len(compte)} mentions dans la base, {len(lignes)} lignes écrites dans {chemin.name}")
    return 0


def liste(base: Path, chemin: Path, doubles: str, sortie: Path) -> int:
    corr = lire(chemin)
    rows = licences(base)
    if not rows:
        raise SystemExit("aucune licence lue : la liste serait vide sans rien prouver")
    sans_ligne, change = [], []
    for id_, spe, dom, regle, intitule, etab in rows:
        m = mention(spe)
        actuel = AFFICHE_ACTUEL[dom]
        nouveau = (corr.get(m) or {}).get("domaine_affiche")
        if not nouveau:
            sans_ligne.append((id_, m))
            continue
        double = bool(DOUBLE.search(intitule or ""))
        if double and doubles == "inclusion":
            nouveau = actuel
        if nouveau != actuel:
            change.append({"id": id_, "mention": m, "avant": actuel, "apres": nouveau, "double": int(double), "domaine_inclusion": dom,
                           "regle_inclusion": regle, "intitule": intitule, "etablissement": etab})
    if sans_ligne:
        print(f"ÉCHEC : {len(sans_ligne)} licence(s) sans domaine affiché : {sans_ligne[:5]}", file=sys.stderr)
        return 1
    with sortie.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(change[0]) if change else ["id"], delimiter=";")
        w.writeheader()
        w.writerows(change)
    print(f"{len(rows)} licences lues, {len(change)} changent de domaine affiché (doubles : {doubles}) -> {sortie.name}")
    print(sorted(Counter((c["avant"], c["apres"]) for c in change).items(), key=lambda x: -x[1]))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("commande", choices=("squelette", "liste"))
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--correspondance", type=Path, default=CORRESPONDANCE)
    ap.add_argument("--doubles", choices=("inclusion", "premiere"), default="inclusion")
    ap.add_argument("--sortie", type=Path, default=SORTIE)
    a = ap.parse_args(argv)
    if a.commande == "squelette":
        return squelette(a.base, a.correspondance)
    return liste(a.base, a.correspondance, a.doubles, a.sortie)


if __name__ == "__main__":
    sys.exit(main())
