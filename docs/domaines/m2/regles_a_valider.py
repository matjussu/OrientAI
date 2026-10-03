"""Règles de rangement à faire valider par Matteo, une ligne par règle (et par type quand la même règle touche
plusieurs types), avec effectif, exemple, avis (ordre 2026-10-03-1255, plan M2). Lecture seule de la base.

    python docs/domaines/m2/regles_a_valider.py --base <sqlite> [--lister]

Règle : la ligne de référence qui produit le lien, retrouvée par sa clé de preuve ; plus les rattachements d'affichage
(`affiche_comme.csv`) et les libellés d'élève (`affichage.csv`), que Matteo valide aussi. Les liens `exact_code` (le code
officiel de la source) ne passent pas en relecture ; les autres sont listés avec leur statut et leur relecteur (après
la décision 11302, la liste dit ce qui a été validé et par qui). Les colonnes `deja_valide_11298` et `reco_claudette` viennent de `avis_regles.csv` : une règle sans avis
fait échouer le script (pas de ligne muette). Écrit docs/domaines/m2/regles_a_valider.csv.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
ICI = Path(__file__).resolve().parent
REFS = RACINE / "data/reference/domaines"
SORTIE = ICI / "regles_a_valider.csv"


def lire(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def cle_regle(regle: str, preuve: str, de: str, lecture: set[str]) -> str:
    if preuve.startswith("regles_par_type.csv:"):
        return "type:" + preuve.split(":", 1)[1]
    if preuve.startswith("bts_nsf.csv:"):
        return "bts_nsf:" + preuve.split(":", 1)[1]
    if regle in ("domaine_mention_alias", "domaine_secondaire_mention"):
        return "alias:" + preuve.split(":", 2)[2]
    if regle == "domaine_double_licence":
        return "doubles:" + ("lecture" if de in lecture else "script")
    if regle == "domaine_secondaire_inclusion":
        return "secondaire_inclusion:" + preuve.split()[-1]
    if regle == "domaine_secondaire_intitule":
        return "secondaire_intitule:" + preuve.split()[-1]
    raise ValueError(f"règle {regle!r} sans clé de validation (preuve {preuve!r})")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--lister", action="store_true", help="liste les clés (règle, type), sans avis")
    ap.add_argument("--avis", type=Path, default=ICI / "avis_regles.csv")
    ap.add_argument("--sortie", type=Path, default=SORTIE)
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    lecture = {r["id"] for r in lire(REFS / "doubles_licences.csv") if r["note"]}
    libelle_aff = {f"dom:aff:{r['cle']}": r["libelle"] for r in lire(REFS / "affichage.csv")}
    lib = dict(con.execute("SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'domaine'"))
    parent = dict(con.execute("SELECT de, vers FROM lien WHERE nature = 'sous_domaine_de'"))
    rattache: dict[str, set] = defaultdict(set)
    relu_aff: dict[tuple, tuple] = {}
    for de, vers, st, rp in con.execute("SELECT de, vers, statut, relu_par FROM lien WHERE nature = 'affiche_comme'"):
        rattache[de].add(vers)
        relu_aff[(de, vers)] = (st, rp or "")

    def rattachement(poste: str) -> str | None:
        while poste:
            if poste in rattache:
                return poste
            poste = parent.get(poste)
        return None

    def affiche(poste: str) -> str:
        r = rattachement(poste)
        return " + ".join(sorted(libelle_aff[a] for a in rattache[r])) if r else "(aucun)"

    groupes: dict[tuple, dict] = defaultdict(lambda: {"liens": 0, "formations": set(), "exemple": None, "cible": set(),
                                                      "statut": set(), "relu_par": set()})

    def compter(cle: tuple, de: str, intitule: str, cible: str, statut: str, relu_par: str) -> None:
        g = groupes[cle]
        g["liens"] += 1
        g["formations"].add(de)
        g["exemple"] = g["exemple"] or f"{de} : {intitule}"
        g["cible"].add(cible)
        g["statut"].add(statut)
        g["relu_par"].add(relu_par)

    statut_aff = {r["cle"]: (r["statut"], r["relu_par"]) for r in lire(REFS / "affichage.csv")}
    for de, role, regle, preuve, vers, typ, intitule, statut, relu_par in con.execute("""
            SELECT l.de, l.role, l.regle_id, l.preuve, l.vers, f.type, f.intitule, l.statut, l.relu_par FROM lien l
            JOIN formation f ON f.id = l.de WHERE l.nature = 'rangee_dans' ORDER BY l.de, l.vers"""):
        if statut != "exact_code":
            compter((cle_regle(regle, preuve, de, lecture), role, typ), de, intitule,
                    f"{affiche(vers)} ({lib[vers]})", statut, relu_par or "")
        if role == "principal":
            r = rattachement(vers)
            for aff in sorted(rattache.get(r, ())):
                compter((f"affichage:{r.removeprefix('dom:')}", "rattachement", "*"), de, intitule,
                        f"{lib[r]} -> {libelle_aff[aff]}", *relu_aff[(r, aff)])
                cle = aff.removeprefix("dom:aff:")
                compter((f"libelle:{cle}", "libelle", "*"), de, intitule, f"« {libelle_aff[aff]} »",
                        *statut_aff[cle])
    if a.lister:
        for cle in sorted(groupes):
            print(";".join(cle))
        return 0
    avis = {(r["regle"], r["type"]): r for r in lire(a.avis)}
    sans_avis = [k for k in groupes if (k[0], k[2]) not in avis]
    if sans_avis:
        print(f"ÉCHEC : {len(sans_avis)} règle(s) sans avis dans avis_regles.csv : {sorted(sans_avis)[:8]}",
              file=sys.stderr)
        return 1
    lignes = []
    for (cle, role, typ), g in sorted(groupes.items(), key=lambda kv: (kv[0][1] in ("rattachement", "libelle"),
                                                                       -len(kv[1]["formations"]), kv[0])):
        av = avis[(cle, typ)]
        lignes.append({"regle": cle, "role": role, "type": typ, "formations": len(g["formations"]),
                       "liens": g["liens"], "range_dans": " | ".join(sorted(g["cible"]))[:200],
                       "exemple": g["exemple"], "statut": " | ".join(sorted(g["statut"])),
                       "relu_par": " | ".join(sorted(g["relu_par"])), "deja_valide_11298": av["deja_valide_11298"],
                       "reco_claudette": av["reco_claudette"], "decision_11302": av["decision_11302"]})
    with a.sortie.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    comptes = dict(con.execute("SELECT statut, count(*) FROM lien WHERE nature = 'rangee_dans' GROUP BY statut"))
    print(f"{len(lignes)} lignes ({sum(1 for x in lignes if x['role'] in ('principal', 'secondaire'))} règles de "
          f"rangement), liens de rangement par statut {comptes} -> {a.sortie.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
