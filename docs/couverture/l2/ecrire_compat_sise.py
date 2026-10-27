"""Lignes de `data/reference/debouches/compatibilite_domaine.csv` pour les masters entrés par leur secteur SISE (lot L2,
ordre 2026-10-27-1310), écrites par règle et non tapées.

Règle : un secteur SISE de MonMaster 2025 est compatible avec la clé d'affichage que lui donne `affiche_comme.csv`
(ligne du secteur, sinon de sa discipline), c'est-à-dire avec le domaine qu'un parcours de ce secteur reçoit à
l'inclusion. Le contrôle T-DOMAINE continue donc de refuser un fait d'insertion d'un autre secteur (un master de droit
rattaché à une ligne InserSup d'économie, par exemple). Une ligne déjà présente (même système, discipline, domaine) n'est
pas dupliquée ; les lignes d'un lot précédent ne sont jamais touchées.

Relectures 13645 : le secteur d'une ligne de mention de `inclusion.csv` (MEEF en « enseignement », AEI en droit) est
aussi compatible avec le domaine de cette ligne.

    python docs/couverture/l2/ecrire_compat_sise.py
"""
import csv
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
TABLE = RACINE / "data/reference/debouches/compatibilite_domaine.csv"
NOTE_MENTION = "relectures 13645 : secteur d'une ligne de mention de inclusion.csv vers son domaine"
NOTE = "lot L2 (ordre 2026-10-27-1310) : secteur SISE vers sa clé d'affichage (affiche_comme.csv), domaine d'inclusion du parcours"


def main() -> int:
    aff = {(r["niveau"], r["code"]): r["affichage"] for r in csv.DictReader(
        (RACINE / "data/reference/domaines/affiche_comme.csv").open(encoding="utf-8"), delimiter=";")
        if r["nomenclature"] == "sise"}
    secteurs = {}
    for m in json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8")):
        cle = aff.get(("sect", m["secteur_disci"])) or aff.get(("disc", m["discipline"]))
        if cle:
            secteurs.setdefault(m["secteur_disci_lib"], set()).add(cle)
    import sys
    sys.path.insert(0, str(RACINE))
    from src.collect.inclusion import Inclusion
    par_mention = {(s, d) for (s, _), d in Inclusion.charger().mentions_incluses.items()}
    for s, d in par_mention:
        secteurs.setdefault(s, set()).add(d)
    with TABLE.open(encoding="utf-8", newline="") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    deja = {(l["systeme"], l["discipline"], l["domaine"]) for l in lignes}
    neuves = [{"systeme": "insersup_sectdis", "discipline": s, "domaine": c, "statut": "concorde",
               "note": NOTE_MENTION if (s, c) in par_mention else NOTE}
              for s, cles in sorted(secteurs.items()) for c in sorted(cles)
              if ("insersup_sectdis", s, c) not in deja]
    if not neuves:
        print("aucune ligne neuve")
        return 0
    with TABLE.open("a", encoding="utf-8", newline="") as fh:
        csv.DictWriter(fh, fieldnames=["systeme", "discipline", "domaine", "statut", "note"], delimiter=";",
                       lineterminator="\n").writerows(neuves)
    print(f"{len(neuves)} lignes ajoutées, {len(secteurs)} secteurs SISE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
