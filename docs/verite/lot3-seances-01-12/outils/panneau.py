"""Fiche du panneau du site (route GET /v2/fiches, src/api/fiches.py) pour des ids, sur la base servie le 01/12."""
import json, sys, sqlite3
from pathlib import Path
from src.api import fiches as fr
con = sqlite3.connect(Path.home() / "projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite")
regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
libelles = dict(con.execute("SELECT champ, libelle FROM champ").fetchall())
dep = fr.noms_departements(con)
for i in sys.argv[1:]:
    f = fr.fiche(con, i, regles, libelles, dep)
    print("=====", i)
    print(json.dumps((f or {}).get("rubriques", {}).get(sys.argv[0] and "insertion") or f, ensure_ascii=False, indent=1)[:3000])
