"""Second tirage, indépendant du premier (qui a servi à écrire le filtre) : 30 M2 parmi celles que le filtre du
département GARDE, graine 20261117, pour mesurer le taux de doublon résiduel. Pour chacune, les masters de la base
(MonMaster) du même département, avec leur mention, marqués s'ils partagent un mot de 5 lettres ou plus. Verdict à la
main dans RELECTURE-doublons-sise.md.
Usage : doublons_sise_residuel.py <base.sqlite>
"""
import json
import random
import sqlite3
import sys

sys.path.insert(0, ".")
from docs.catalogue.relecture.doublons_sise import mots  # noqa: E402

con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
m2 = con.execute("""SELECT f.id, f.intitule, f.etablissement, l.commune, l.code_departement FROM formation f
    JOIN lieu l ON l.id = f.id AND l.rang = 1 JOIN noeud n ON n.noeud_id = f.id
    WHERE n.cree_par_regle = 'sise_fiches_neuves' AND f.type = 'master' ORDER BY f.id""").fetchall()
base = con.execute("""SELECT f.id, f.intitule, f.etablissement, l.commune, l.code_departement FROM formation f
    JOIN lieu l ON l.id = f.id AND l.rang = 1 WHERE f.espace = 'mm'""").fetchall()
sortie = []
for fid, intitule, etab, commune, dep in random.Random(20261117).sample(m2, 30):
    m = mots(intitule)
    proches = sorted({(b[1].split(" - ")[0], b[2], b[3]) for b in base if b[4] == dep and m & mots(b[1])})
    sortie.append({"id": fid, "intitule": intitule, "etablissement": etab, "commune": commune, "departement": dep,
                   "masters_proches_du_departement": [{"mention": p[0], "etablissement": p[1], "commune": p[2]}
                                                       for p in proches]})
json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
