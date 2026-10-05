"""Recopie de la relecture de Matteo (Telegram 11551, « ok reco », relayée par Jarvis le 05/10/2026) : l'extrait L5,
doctorat en mathématiques vers MET.880 « enseignant/e-chercheur/euse », passe `valide`. Appliquée APRÈS le banc de A
à Z (consigne de Jarvis : le banc reste sur la base b7cb3f4b4053). Rejouable.

    .venv/bin/python docs/metiers/relecture_11551.py
"""
from __future__ import annotations

import csv
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "data/reference/metiers/etapes_relevees.csv"
EXTRAIT = ("Pour accéder aux postes de maîtres de conférences, les étudiants doivent être titulaires d'un doctorat et "
           "être qualifiés aux fonctions de maître de conférences par une section du CNU (Conseil national des "
           "universités).")


def main() -> None:
    with P.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        cols, lignes = list(r.fieldnames or []), list(r)
    (l5,) = [x for x in lignes if x["ligne_id"] == "L5"]
    if l5["extrait"] != EXTRAIT:
        raise SystemExit("l'extrait L5 n'est plus celui que Matteo a relu : rien n'est validé")
    l5.update(statut="valide", relu_par="Matteo", relu_le="2026-10-05", note="message 11551")
    with P.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print("L5 validée (11551)")


if __name__ == "__main__":
    main()
