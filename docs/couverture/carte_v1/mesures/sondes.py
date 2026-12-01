"""Carte v1 : comptes ponctuels cités dans RAPPORT.md et BACKLOG-lignes.md, hors des scripts repris de la v0.

Usage : sondes.py <base>  (lecture seule, écrit sondes_<sha>.json à côté)
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent

REQUETES = {
    "fiches_avec_devenir_des_diplomes_ecole (ecole_devenir_12m)":
        "SELECT count(DISTINCT id) FROM valeur WHERE champ='ecole_devenir_12m' AND statut='disponible'",
    "fiches_parcoursup_avec_nature_du_diplome_ecole (ecole_rncp_type)":
        "SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ='ecole_rncp_type' "
        "AND f.espace IN ('psup','psup_app')",
    "liens_poursuite_onisep": "SELECT count(*) FROM lien WHERE nature='poursuite_onisep'",
    "licences_professorat_des_ecoles": "SELECT count(*) FROM formation WHERE type='licence' AND "
                                       "(filiere LIKE '%rofessorat des écoles%' OR intitule LIKE '%rofessorat des écoles%')",
}

if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    r = {k: con.execute(q).fetchone()[0] for k, q in REQUETES.items()}
    r["session_par_espace"] = {f"{e} {s}": n for e, s, n in con.execute(
        "SELECT espace, derniere_session, count(*) FROM formation GROUP BY 1, 2")}
    sha = hashlib.sha256(base.read_bytes()).hexdigest()[:12]
    r["base_sha_fichier"] = sha
    (ICI / f"sondes_{sha}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps(r, ensure_ascii=False, indent=1))
