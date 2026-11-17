"""Joue chaque levier de la vague métiers sur une copie EN MÉMOIRE de la base (aucune écriture disque) : la cible doit
être verte avant, rouge après."""
import sqlite3, sys, time
sys.path.insert(0, ".")
from src.collect import graphe_debouches as gd, graphe_metiers as gm
sys.path.insert(0, "tests")
BASE = sys.argv[1]
CIBLES = {k: v for k, v in __import__("test_metiers").CIBLES.items()}
noms = sys.argv[2:] or sorted(CIBLES)
disque = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
t0 = time.time(); ref = sqlite3.connect(":memory:"); disque.backup(ref); print(f"copie en mémoire {time.time()-t0:.0f} s", flush=True)
avant = gm.controler(ref)
print("avant :", sorted(avant) or "vert", flush=True)
for nom in noms:
    m = sqlite3.connect(":memory:"); ref.backup(m)
    gd.saboter(m, nom)
    apres = gm.controler(m)
    ok = CIBLES[nom] not in avant and CIBLES[nom] in apres
    print(f"{'ROUGIT' if ok else 'ÉCHEC '} {nom:36s} -> {CIBLES[nom]:24s} fautes après : {sorted(apres)}", flush=True)
    m.close()
