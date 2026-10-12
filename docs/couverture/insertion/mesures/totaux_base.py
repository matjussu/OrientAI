"""Totaux du lot insertion lus sur la base CONSTRUITE, une ligne par fiche (dédoublonné), contre la prod.
    python3 -I totaux_base.py <base_lot> <base_prod> <fiches.json> > totaux_base.json"""
import json, sqlite3, sys
from collections import Counter
LOT, PROD, FI = sys.argv[1:4]
def lire(p):
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    cols = [d[0] for d in c.execute("select * from insertion_lue limit 1").description]
    taux = {}
    for r in c.execute("select * from insertion_lue"):
        d = dict(zip(cols, r)); t = any(d[k] is not None for k in d if k.startswith("taux_"))
        taux[d["id"]] = taux.get(d["id"], False) or t
    nat = {r[0] for r in c.execute("select distinct id from valeur_lue where champ = 'insertion_nationale_emploi_salarie_fr'")}
    form = {r[0]: r[1:] for r in c.execute("select id, type, espace, domaine from formation")}
    return taux, nat, form
tp, np_, _ = lire(PROD); tl, nl, form = lire(LOT)
assert not np_, "la prod n'a aucun national"
F = {f["id"] for f in json.load(open(FI))["fiches"] if f["I_exigee"]}
res = Counter(); hors = Counter()
for i, (typ, esp, dom) in form.items():
    avant, apres, n = tp.get(i, False), tl.get(i, False), i in nl
    if not (apres != avant or n):
        continue
    etat = ("GAGNE taux propre" if apres and not avant else "PERD taux" if avant and not apres else
            "taux propre déjà + national" if avant and n else "GAGNE national seul")
    res[f"{typ} | {esp} | {etat}"] += 1
    if i not in F:
        hors[f"{typ} | {dom} | {etat}"] += 1
json.dump({"par_type": dict(sorted(res.items())), "hors_perimetre_mesure_en_phase_1": dict(sorted(hors.items())),
           "total": dict(Counter(k.split(" | ")[2] for k in res.elements()))}, sys.stdout, ensure_ascii=False, indent=1)
