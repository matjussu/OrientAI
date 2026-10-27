"""Transcrit le test d'accès du lot 1 éco-gestion (script `acces_eco.py`) en spécification du test générique
(`src/eval/couverture/acces.py`), par lecture du script et non à la main (règle 13 iii) : catégories et témoins lus dans
l'arbre syntaxique, cas relevés en exécutant le script jusqu'à sa boucle de jeu (aucun outil appelé), ids des témoins
remplacés par « $temoin:NOM ». Lot L0, ordre 2026-10-27-0900.

    python docs/couverture/l0/transcrire_acces_eco.py <base.sqlite> <spec.json>
"""
import ast
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
SCRIPT = RACINE / "docs/domaines/eco_gestion/lot1/mesures/acces_eco.py"
TABLEAU = RACINE / "docs/domaines/eco_gestion/lot1/mesures/acces_tableau.py"
PREFIXE = "SELECT id FROM formation WHERE "


def conditions(arbre: ast.Module, nom: str) -> dict[str, str]:
    for n in arbre.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == nom:
            out = {}
            for k, v in zip(n.value.keys, n.value.values):
                sql = ast.literal_eval(v.args[0])
                if not sql.startswith(PREFIXE):
                    raise ValueError(f"{nom}[{k.value}] : requête inattendue {sql!r}")
                out[k.value] = sql[len(PREFIXE):]
            return out
    raise ValueError(f"{nom} absent de {SCRIPT.name}")


def main(base: str, sortie: str) -> int:
    source = SCRIPT.read_text(encoding="utf-8")
    arbre = ast.parse(source)
    avant_jeu = source[:source.index("\nout = []")]
    ns = {"__name__": "transcription"}
    sys.argv = [str(SCRIPT), str(RACINE), base, "/dev/null"]
    exec(compile(avant_jeu, str(SCRIPT), "exec"), ns)  # noqa: S102 - script du dépôt, lu pour en relever les cas
    par_id = {v: k for k, v in ns["T"].items() if v is not None}
    cas = []
    for typ, form, outil, args, vise in ns["C"]:
        a = dict(args)
        if "id" in a:
            a["id"] = f"$temoin:{par_id[a['id']]}" if a["id"] is not None else "$temoin:absent"
        cas.append({"type": typ, "formulation": form, "outil": outil, "arguments": a, "vise": vise})
    tab = ast.parse(TABLEAU.read_text(encoding="utf-8"))
    acceptes = next(ast.literal_eval(n.value) for n in tab.body
                    if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "ACCEPTES")
    spec = {"lot": "éco-gestion lot 1 (transcription de acces_eco.py)",
            "categories": conditions(arbre, "CAT"), "temoins": conditions(arbre, "T"), "standard": [], "cas": cas,
            "acceptes": [{"type": t, "outil": o, "decision": d} for (t, o), d in acceptes.items()],
            "hors_perimetre": ["droit"]}
    Path(sortie).write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"cas": len(cas), "categories": len(spec["categories"]), "temoins": len(spec["temoins"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
