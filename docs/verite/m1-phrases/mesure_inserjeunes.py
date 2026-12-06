"""Lancer depuis la racine du dépôt : python docs/verite/m1-phrases/mesure_inserjeunes.py > docs/verite/m1-phrases/mesure_inserjeunes.json

Fiches dont la route GET /v2/fiches rend une insertion InserJeunes (les tuiles « en emploi 12 mois après » et
« poursuivent leurs études » du site), par la fonction même de la route (`src/api/fiches._insertion`), base servie."""
import collections, json, sqlite3, sys
sys.path.insert(0, ".")
from src.api import fiches
con = sqlite3.connect("file:data/processed/base_etape_c.sqlite?mode=ro", uri=True)
regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
ids = [r[0] for r in con.execute("SELECT DISTINCT id FROM insertion_lue WHERE dispositif='InserJeunes'")]
par = collections.Counter(); champs = collections.Counter(); sources = collections.Counter(); exemple = {}
total_fiches = con.execute("SELECT count(*) FROM formation").fetchone()[0]
for i in ids:
    esp = con.execute("SELECT espace, type FROM formation WHERE id=?", (i,)).fetchone()
    if not esp: continue
    ins = fiches._insertion(con, i, esp[0], regles)
    if not ins or ins["dispositif"] != "InserJeunes": continue
    par[esp[1]] += 1; sources[ins["source_id"]] += 1
    for c in ins["chiffres"]: champs[c["champ"]] += 1
    exemple.setdefault(ins["source_id"], (i, ins))
print(json.dumps({"base": "data/processed/base_etape_c.sqlite", "ids_avec_ligne_inserjeunes": len(ids),
  "fiches_avec_tuiles_inserjeunes": sum(par.values()), "formations_dans_la_base": total_fiches,
  "par_type": dict(par), "par_source": dict(sources), "par_champ": dict(champs),
  "exemples": {k: {"id": v[0], **{x: v[1][x] for x in ("etablissement", "diplome", "promotion", "regime", "chiffres")}} for k, v in exemple.items()}},
  ensure_ascii=False, indent=1))
