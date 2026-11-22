"""B528 : diff ligne à ligne de la table des places relue, avant (commit 4190f7ec) et après la correction de l'extracteur,
et les fiches dont le champ `ecole_places_2026` change (module de la couche 1 en mémoire sur les tables gelées, comme
`tests/test_ecoles_v3b.py` ; aucune base). Sortie : `DIFF-places-B528.md`."""
from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
from src.collect import controles_v3b as C  # noqa: E402
from src.collect import ecoles_v3b as E  # noqa: E402

AVANT = "4190f7ec"


def lire(texte: str) -> list[dict]:
    return list(csv.DictReader(io.StringIO(texte), delimiter=";"))


def places_par_fiche(t: dict) -> dict[str, str]:
    os.environ.pop("ORIENTIA_SABOTAGE_C", None)
    ids = {}
    for cle, r in t["rattachements"].items():
        for f in r["fiches"].split():
            ids[f] = t["actions"][cle]["uai"]
    formations = [{"id": i, "espace": i.split(":")[0], "uai": u, "domaine": "eco_gestion"} for i, u in sorted(ids.items())]
    e = E.EcolesV3b(formations, [], vals := [], t)
    e.construire()
    return {v["id"]: v["valeur_texte"] for v in vals if v["champ"] == "ecole_places_2026"}


def main() -> None:
    avant = lire(subprocess.run(["git", "show", f"{AVANT}:data/reference/v3b_places_2026.csv"], cwd=DEPOT,
                                capture_output=True, text=True, check=True).stdout)
    apres = lire((DEPOT / "data/reference/v3b_places_2026.csv").read_text(encoding="utf-8"))
    def par_n(rows):
        d = defaultdict(Counter)
        for r in rows:
            d[int(r["n"])][(r["porte_colonne"], r["porte_libelle"], r["nombre"], r.get("campus", ""))] += 1
        return d
    a, b = par_n(avant), par_n(apres)
    nom = {int(r["n"]): (r["ecole_programme"], r["statut"], r["pages"]) for r in apres}
    t_apres = C.tables()
    t_avant = dict(t_apres)
    t_avant["places"] = defaultdict(list)
    for r in avant:
        t_avant["places"][int(r["n"])].append(r)
    pa, pb = places_par_fiche(t_avant), places_par_fiche(t_apres)
    fiches = sorted(f for f in set(pa) | set(pb) if pa.get(f) != pb.get(f))
    out = ["# B528 : table des places, diff ligne à ligne (avant 4190f7ec, après la correction de l'extracteur)", "",
           "Une rangée par porte : (colonne, libellé, nombre, campus). « - » : retirée ; « + » : ajoutée. Nombre vide : "
           "« non communiqué par l'école ». Campus : la porte ne va qu'à la fiche de ce campus.", ""]
    changees = [n for n in sorted(set(a) | set(b)) if a[n] != b[n]]
    out.append(f"Lignes du document changées : {len(changees)} sur {len(b)} ; portes avant {len(avant)}, après {len(apres)}.")
    out.append(f"Fiches dont le champ des places change : {len(fiches)}.")
    for n in changees:
        e, st, pg = nom[n]
        out += ["", f"## Ligne {n}, page {pg} ({st}) : {e[:90]}"]
        out += [f"- - {x}" for x in sorted((a[n] - b[n]).elements())]
        out += [f"- + {x}" for x in sorted((b[n] - a[n]).elements())]
    out += ["", "## Fiches dont les places changent", ""]
    for f in fiches:
        def court(txt):
            return "; ".join(f"{p['libelle'] or p['colonne']} {p['nombre'] if p['nombre'] is not None else 'NC'}"
                             for p in json.loads(txt)) if txt else "aucune"
        out.append(f"- {f} : avant [{court(pa.get(f))}] ; après [{court(pb.get(f))}]")
    (ICI / "DIFF-places-B528.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(json.dumps({"lignes_changees": len(changees), "fiches_changees": len(fiches)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
