"""Lot Dauphine, U2 = C (Matteo 13835) : liste des fiches qui naissent du site, extraite de `rattachement.json`.

Règle 13 (iii) : la liste s'extrait de sa source par script, jamais tapée. Une fiche naît si elle se rattache à une clé
nationale (`cle_de_diplome_seulement` : ligne InserSup de la mention) ; les fiches sans aucune clé restent dehors et sont
listées à part (citées par leur nom et leur URL dans les suites).
Usage : python scripts/universites/dauphine_fiches_neuves.py
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")


def main() -> None:
    r = json.loads((DOSSIER / "rattachement.json").read_text(encoding="utf-8"))
    absentes = r["absentes_avec_cles"]
    if any(a["cle_de_fiche"] for a in absentes):
        raise SystemExit("une absente porte une clé de fiche : le rattachement a changé, relire avant d'extraire")
    neuves = [{k: a[k] for k in ("url", "intitule", "annee", "cles")} for a in absentes if a["cle_de_diplome_seulement"]]
    dehors = [{k: a[k] for k in ("url", "intitule", "annee")} for a in absentes
              if not a["cle_de_diplome_seulement"] and not a["cle_de_fiche"]]
    sortie = {"source": {"fichier": "docs/universites/dauphine/rattachement.json",
                         "base": r["reference"]["base"]["sha256"][:12]},
              "neuves": neuves, "sans_cle": dehors,
              "comptes": {"neuves": len(neuves), "sans_cle": len(dehors),
                          "neuves_par_annee": dict(Counter(n["annee"] for n in neuves))}}
    (DOSSIER / "lot" / "fiches_neuves.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                        encoding="utf-8")
    print(json.dumps(sortie["comptes"], ensure_ascii=False))


if __name__ == "__main__":
    main()
