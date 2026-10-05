"""Recopie de la relecture de Matteo (Telegram 11546, « ok reco », relayée par Jarvis le 05/10/2026) dans les fichiers
de relecture des métiers. Rejouable : réécrit les mêmes valeurs.

    .venv/bin/python docs/metiers/relecture_11546.py

P6 : le relecteur est Matteo, nommé avec son message ; ce script ne décide rien, il recopie ce qui a été décidé :
- les 23 mentions et les 2 alias : `valide` ;
- 4 retraits (R1 : métiers dont le niveau d'accès Onisep est inférieur à bac+2, retirés des listes de licences) :
  une décision `rejete` par lien, qui prime sur la ligne de la mention ;
- étapes L1 à L4 et extraits F1 à F10 : `valide` ; L5 (doctorat vers MET.880, R3) reste `propose` : Jarvis soumet son
  extrait à Matteo avant validation.
Les identifiants des métiers retirés sont lus dans la base construite par leur libellé Onisep exact (jamais tapés).
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
REF = RACINE / "data/reference/metiers"
QUI, QUAND, MESSAGE = "Matteo", "2026-10-05", "11546"
RETRAITS = [  # (mention, libellé Onisep exact du métier retiré, niveau d'accès lu sur la page de revue)
    ("dn:licence:INFORMATIQUE", "technicien/ne de maintenance en informatique", "bac ou équivalent"),
    ("dn:licence:PHYSIQUE", "électromécanicien/ne", "bac ou équivalent"),
    ("dn:licence:ECONOMIE ET GESTION", "assistant/e commercial/e", "bac ou équivalent"),
    ("dn:licence:GESTION", "conseiller/ère relation client à distance", "CAP ou équivalent"),
]
ETAPES_VALIDES = {f"L{i}" for i in range(1, 5)} | {f"F{i}" for i in range(1, 11)}


def lire(p: Path) -> tuple[list[str], list[dict]]:
    with p.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        return list(r.fieldnames or []), list(r)


def ecrire(p: Path, cols: list[str], lignes: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True, help="base métiers construite (lecture seule)")
    args = ap.parse_args()
    cols, lignes = lire(REF / "relecture_mentions.csv")
    for x in lignes:
        x.update(statut="valide", relu_par=QUI, relu_le=QUAND, message=MESSAGE)
    ecrire(REF / "relecture_mentions.csv", cols, lignes)
    cols, lignes = lire(REF / "alias_mention_metier.csv")
    for x in lignes:
        x.update(statut="valide", relu_par=QUI, relu_le=QUAND)
    ecrire(REF / "alias_mention_metier.csv", cols, lignes)
    cols, lignes = lire(REF / "etapes_relevees.csv")
    for x in lignes:
        if x["ligne_id"] in ETAPES_VALIDES:
            x.update(statut="valide", relu_par=QUI, relu_le=QUAND, note=f"message {MESSAGE}")
    ecrire(REF / "etapes_relevees.csv", cols, lignes)
    with sqlite3.connect(f"file:{args.base}?mode=ro", uri=True) as con:
        decides = []
        for mention, libelle, niveau in RETRAITS:
            (met,) = [r[0] for r in con.execute(
                "SELECT l.vers FROM lien l JOIN noeud n ON n.noeud_id = l.vers WHERE l.de = ? AND l.nature = "
                "'accessible_avec' AND n.libelle = ?", (mention, libelle))]
            decides.append({"mention_noeud": mention, "metier": met, "libelle": libelle, "statut": "rejete",
                            "relu_par": QUI, "relu_le": QUAND, "message": MESSAGE,
                            "note": f"R1 : niveau d'accès Onisep {niveau}, inférieur à bac+2"})
    ecrire(REF / "liens_metiers_decides.csv", ["mention_noeud", "metier", "libelle", "statut", "relu_par", "relu_le",
                                               "message", "note"], decides)
    print("relecture 11546 recopiée :", len(decides), "retraits")


if __name__ == "__main__":
    main()
