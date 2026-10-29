"""Test d'accès P2 rejoué (29/10) : verdicts d'une sortie `acces jouer` contre la colonne « verdict après » d'un tableau.

Les sorties JSON du test d'accès du 28/10 (`ACCES-p2-b221.md`) vivaient dans le scratchpad, perdu au crash d'Ubuntu ;
le tableau commité en garde les verdicts. Clé d'un cas : (type, outil, formulation), unique sur les 99 lignes du
tableau (relu le 29/10). Un cas ROUGE aujourd'hui et VERT dans le tableau est un ROUGE NEUF ; ROUGE des deux côtés,
PRÉ-EXISTANT. Les cas présents d'un seul côté sont listés : un cas disparu ne passe pas pour vert.

    python docs/couverture/p2/mesures/comparer_acces_tableau.py <spec.json> <tableau.md> <apres.json>

Code de sortie 1 s'il y a un rouge neuf ou un cas d'un seul côté.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.eval.couverture.acces import verdict  # noqa: E402


def lire_tableau(chemin: str) -> dict[tuple, str]:
    out = {}
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        if not ligne.startswith("| ") or ligne.startswith("| type |"):
            continue
        c = [x.strip() for x in ligne.strip().strip("|").split(" | ")]
        if len(c) != 6:
            raise SystemExit(f"ligne à {len(c)} colonnes : {ligne[:120]}")
        cle = (c[0], c[1], c[2])
        if cle in out:
            raise SystemExit(f"clé en double dans le tableau : {cle}")
        out[cle] = c[5]
    if not out:
        raise SystemExit("tableau vide : rien à comparer")
    return out


def main(spec_chemin: str, tableau: str, apres: str) -> int:
    spec = json.loads(Path(spec_chemin).read_text(encoding="utf-8"))
    avant = lire_tableau(tableau)
    b = json.loads(Path(apres).read_text(encoding="utf-8"))
    vus, neufs, pre, verts = set(), [], [], 0
    for x in b["cas"]:
        cle = (x["type"], x["outil"], x["formulation"])
        vus.add(cle)
        v = verdict(x, spec)
        if cle not in avant:
            continue
        if not v.startswith("ROUGE"):
            verts += 1
        elif avant[cle].startswith("VERT"):
            neufs.append((cle, v))
        else:
            pre.append(cle)
    seul_apres = sorted(vus - set(avant))
    seul_avant = sorted(set(avant) - vus)
    print(f"base : {b.get('base')} ; code : {b.get('code')}")
    print(f"cas comparés : {len(vus & set(avant))} sur {len(avant)} du tableau ; non rouges : {verts} ; "
          f"rouges pré-existants : {len(pre)} ; ROUGES NEUFS : {len(neufs)}")
    for cle, v in neufs:
        print("   rouge neuf :", cle, v)
    for cle in seul_avant:
        print("   dans le tableau, absent de la sortie :", cle)
    for cle in seul_apres:
        print("   dans la sortie, absent du tableau :", cle)
    return 1 if neufs or seul_avant or seul_apres else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
