"""Preuve du back de M2 : hors du bloc `domaines` ajouté, toutes les sorties sont identiques à l'octet.

    python docs/domaines/m2/preuve_m2.py <ancien.jsonl> <nouveau.jsonl> --sortie <ecarts.json>

Les dumps viennent de `docs/debouches/socle/preuve_socle.py dump` (ancien code et ancienne base contre nouveau code et
nouvelle base). Pour chaque sortie, le bloc `domaines` est retiré (à toute profondeur) de la nouvelle seulement ; une
clé `domaines` dans l'ancienne serait un écart. Échec si une sortie diffère encore, si aucune sortie ne porte le bloc
(la preuve ne verrait pas l'ajout), ou si une sortie du cerveau (lire_fiche, comparer, chercher) le porte.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CERVEAU = ("bc_lire_fiche", "v2_lire_fiche", "comparer", "comparer_debouches", "chercher", "bc_chercher")


def sans_domaines(x):
    if isinstance(x, dict):
        return {k: sans_domaines(v) for k, v in x.items() if k != "domaines"}
    if isinstance(x, list):
        return [sans_domaines(v) for v in x]
    return x


def porte(x) -> bool:
    if isinstance(x, dict):
        return "domaines" in x or any(porte(v) for v in x.values())
    if isinstance(x, list):
        return any(porte(v) for v in x)
    return False


def lire(p: Path) -> dict:
    return {d["k"]: d["v"] for d in map(json.loads, p.open(encoding="utf-8"))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ancien", type=Path)
    ap.add_argument("nouveau", type=Path)
    ap.add_argument("--sortie", type=Path, required=True)
    a = ap.parse_args(argv)
    av, nv = lire(a.ancien), lire(a.nouveau)
    communes = sorted(set(av) & set(nv))
    ecarts, avec_bloc, cerveau_avec_bloc = [], {}, []
    for k in communes:
        va, vn = json.loads(av[k]), json.loads(nv[k])
        if porte(vn):
            avec_bloc[k.split("|")[0]] = avec_bloc.get(k.split("|")[0], 0) + 1
            if k.split("|")[0] in CERVEAU:
                cerveau_avec_bloc.append(k)
        if va != sans_domaines(vn):
            ecarts.append(k)
    doc = {"sorties_comparees": len(communes), "cles_seulement_ancien": sorted(set(av) - set(nv)),
           "cles_seulement_nouveau": sorted(set(nv) - set(av)), "ecarts_hors_bloc_domaines": len(ecarts),
           "exemples_ecarts": ecarts[:10], "sorties_portant_le_bloc": avec_bloc,
           "sorties_du_cerveau_portant_le_bloc": cerveau_avec_bloc[:10]}
    a.sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(doc, ensure_ascii=False))
    ok = not ecarts and not cerveau_avec_bloc and avec_bloc and not doc["cles_seulement_ancien"] \
        and not doc["cles_seulement_nouveau"]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
