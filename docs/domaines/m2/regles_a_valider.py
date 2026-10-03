"""Règles de rangement encore à relire (statut `propose`), une ligne par règle fine, avec effectif et exemple
(ordre 2026-10-03-1255, plan M2). Lecture seule de la base ; liste extraite, jamais tapée.

    python docs/domaines/m2/regles_a_valider.py [--base data/processed/base_etape_c.sqlite]

Règle fine : la ligne de référence qui a produit le lien (ligne de regles_par_type.csv, spécialité de BTS lue dans
InserJeunes, ligne d'alias, règle de la table A d'un secondaire, classement d'une double licence), retrouvée dans la
colonne `preuve` du lien. Écrit docs/domaines/m2/regles_a_valider.csv.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_domaines import AFFICHE  # noqa: E402

SORTIE = Path(__file__).resolve().parent / "regles_a_valider.csv"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    con.execute(f"CREATE TEMP TABLE aff AS {AFFICHE} SELECT poste, aff FROM affiche")
    with (RACINE / "data/reference/domaines/doubles_licences.csv").open(encoding="utf-8") as fh:
        lecture = {r["id"] for r in csv.DictReader(fh, delimiter=";") if r["note"]}
    groupes: dict[tuple, list] = defaultdict(list)
    for de, role, regle, preuve, vers, libelle, aff, typ, intitule in con.execute("""
            SELECT l.de, l.role, l.regle_id, l.preuve, l.vers, n.libelle, replace(a.aff, 'dom:aff:', ''), f.type,
                   f.intitule
            FROM lien l JOIN noeud n ON n.noeud_id = l.vers JOIN formation f ON f.id = l.de
            LEFT JOIN temp.aff a ON a.poste = l.vers
            WHERE l.nature = 'rangee_dans' AND l.statut = 'propose' ORDER BY l.de"""):
        if regle == "domaine_double_licence":
            cle = "doubles licences classées à la lecture" if de in lecture else "doubles licences classées par script"
        elif regle == "domaine_nsf_mefstat11":
            cle = f"BTS {preuve.split(':', 1)[1]}"
        else:
            cle = preuve
        groupes[(regle, role, cle, typ if regle != "domaine_double_licence" else "licence")].append(
            (de, intitule, f"{aff} ({libelle})"))
    lignes = []
    for (regle, role, cle, typ), liens in sorted(groupes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        cibles = sorted({c for *_, c in liens})
        lignes.append({"regle": regle, "role": role, "regle_fine": cle, "type": typ, "liens": len(liens),
                       "formations": len({d for d, *_ in liens}), "range_dans": " | ".join(cibles[:4]),
                       "exemple": f"{liens[0][0]} : {liens[0][1]}"})
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    total = con.execute("SELECT count(DISTINCT de), count(*) FROM lien WHERE nature = 'rangee_dans' "
                        "AND statut = 'propose'").fetchone()
    print(f"{len(lignes)} règles fines, {total[1]} liens, {total[0]} formations -> {SORTIE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
