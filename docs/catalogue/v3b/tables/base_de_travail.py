"""V3b couche 1, C2 hors branchement : le module `src/collect/ecoles_v3b.py` appliqué à une COPIE de la base servie,
puis les 11 contrôles T-V3B et le témoin canonique (la copie, privée de la couche 1, est la base servie à l'empreinte).

À lancer au premier plan sous le verrou partagé :
    flock -n /tmp/clairiere-lourd.lock .venv/bin/python docs/catalogue/v3b/tables/base_de_travail.py <dossier>
La base servie est lue en immuable, jamais écrite ; la copie (427 Mo) est écrite dans <dossier> et SUPPRIMÉE à la fin,
sauf `--garder`. Aucune base n'est publiée, aucune variable de prod touchée.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import time
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
from src.collect import controles_v3b as C  # noqa: E402
from src.collect import ecoles_v3b as E  # noqa: E402

SERVIE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"


def main() -> None:
    dossier = Path(sys.argv[1])
    garder = "--garder" in sys.argv
    dossier.mkdir(parents=True, exist_ok=True)
    copie = dossier / "base_travail_v3b.sqlite"
    if copie.exists():
        raise SystemExit(f"{copie} existe déjà : rien n'est écrasé")
    if shutil.disk_usage(dossier).free < 5 * 2**30:
        raise SystemExit("moins de 5 Go libres : arrêt (garde disque)")
    t0 = time.time()
    shutil.copyfile(SERVIE, copie)
    try:
        con = sqlite3.connect(copie)
        con.row_factory = sqlite3.Row
        formations = [dict(r) for r in con.execute("SELECT * FROM formation")]
        avant_ids = {f["id"] for f in formations}
        communes = [dict(r) for r in con.execute("SELECT code_insee, nom, code_departement FROM commune")]
        con.row_factory = None
        e = E.EcolesV3b(formations, lieux := [], valeurs := [], communes=communes)
        e.construire()
        neuves = [f for f in formations if f["id"] not in avant_ids]
        E.appliquer_sqlite(con, e, neuves, lieux)
        fautes = C.controler(con)
        servie = sqlite3.connect(f"file:{SERVIE}?immutable=1", uri=True)
        canon = C.canonique(servie, con)
        compte = dict(con.execute("SELECT champ, COUNT(*) FROM valeur WHERE champ LIKE 'ecole\\_%' ESCAPE '\\' "
                                  "GROUP BY champ").fetchall())
        print(json.dumps({"bilan": e.bilan(), "fiches_neuves": len(neuves), "lieux": len(lieux),
                          "lieux_sans_insee": [(l["id"], l["commune"]) for l in lieux if not l["code_insee"]],
                          "valeurs_par_champ": compte, "controles": {k: v[:3] for k, v in fautes.items()},
                          "controles_verts": not fautes, "canonique": canon, "canonique_vert": not canon,
                          "secondes": round(time.time() - t0)}, ensure_ascii=False, indent=1))
    finally:
        if not garder:
            copie.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
