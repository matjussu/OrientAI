"""P1 du banc commun (REGLE.md de 2026-10-30_banc_commun_v2u) : dans les 8 fichiers de tests mixtes, les tests qui ne
copient ni ne reconstruisent de base. 0 USD, lecture du code seulement (AST), aucune base ouverte.

Un test est « lourd » si son corps, ou celui d'un helper ou d'une fixture du même fichier qu'il utilise (transitivement),
contient : une copie de fichier (`shutil.copy*`), une copie en mémoire (`.backup(`), un sabotage de base
(`saboter(`), une construction (`construire(`, `pipeline_donnee`), ou une écriture dans une copie (`sqlite3.connect(c)`
hors `mode=ro`, sauf une petite base créée en mémoire par le test : `:memory:` sans `.backup(` n'est
pas une copie de la base). Sortie : pour chaque fichier, les noms des tests légers, à passer en `-k` ou en identifiants.
Usage : python3 selection_p1.py <racine du dépôt>  -> selection_p1.json à côté de ce fichier
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

FICHIERS = ("tests/test_metiers.py", "tests/test_couverture_menage.py", "tests/test_couverture_lot4.py",
            "tests/test_couverture_b16_b17.py", "tests/test_eco_gestion_lot1.py", "tests/test_v2s_p2.py",
            "tests/test_fiches_non_trouvees.py", "tests/eval_multiversion/test_v2i_recette.py")
LOURD = re.compile(r"shutil\.copy|\.backup\(|saboter\(|construire\(|pipeline_donnee|"
                   r"sqlite3\.connect\((?![^)]*(mode=ro|:memory:))")


def analyser(chemin: Path) -> dict:
    src = chemin.read_text(encoding="utf-8")
    arbre = ast.parse(src)
    defs = {n.name: n for n in arbre.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    noms = set(defs)
    direct = {k: bool(LOURD.search(ast.get_source_segment(src, n) or "")) for k, n in defs.items()}
    deps = {}
    for k, n in defs.items():
        utilises = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)} | {a.arg for a in n.args.args}
        deps[k] = (utilises & noms) - {k}
    lourd = dict(direct)
    change = True
    while change:
        change = False
        for k in defs:
            if not lourd[k] and any(lourd[d] for d in deps[k]):
                lourd[k] = change = True
    tests = [k for k in defs if k.startswith("test_")]
    return {"legers": [t for t in tests if not lourd[t]], "lourds": [t for t in tests if lourd[t]],
            "helpers_lourds": sorted(k for k in defs if lourd[k] and not k.startswith("test_"))}


def main() -> None:
    racine = Path(sys.argv[1])
    sortie = {f: analyser(racine / f) for f in FICHIERS}
    (Path(__file__).with_name("selection_p1.json")).write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                              encoding="utf-8")
    for f, r in sortie.items():
        print(f"{f} : {len(r['legers'])} légers, {len(r['lourds'])} lourds ; helpers lourds {r['helpers_lourds']}")


if __name__ == "__main__":
    main()
