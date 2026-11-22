"""Lot A, morceau 2 (ordre 2026-11-21-1235) : mesure, en lecture seule sur la base servie, de la jointure
concours (BCE, Ecricome Prépa) -> lignes du document des places 2026 (champ `n`) -> fiches qui portent ces lignes.
Usage : python mesure_jointure_commerce.py <base.sqlite> <sortie.json>"""
import json, sqlite3, sys, hashlib
from collections import defaultdict

base, sortie = sys.argv[1], sys.argv[2]
sha = hashlib.sha256(open(base, "rb").read()).hexdigest()[:12]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
porte = dict(con.execute("select id, valeur_texte from valeur where champ='ecole_porte'"))
types = dict(con.execute("select id, type from formation"))
par_n = defaultdict(list)          # n -> [(fiche, ligne)]
for fid, t in con.execute("select id, valeur_texte from valeur where champ='ecole_places_2026'"):
    for x in json.loads(t):
        if x["colonne"] == "prepa":
            par_n[x["n"]].append((fid, x))
out = {"base_sha_fichier": sha, "concours": {}}
for cle in ("bce", "ecricome_prepa"):
    (a,) = con.execute("select attributs_json from noeud where noeud_id=?", (f"concours:{cle}",)).fetchone()
    c = json.loads(a)
    lignes = []
    for e in c["ecoles"]:
        fiches = par_n.get(e["n"], [])
        libelles = sorted({x["libelle"] for _, x in fiches})
        lignes.append({"n": e["n"], "programme": e["ecole_programme"], "places_noeud": e["places"],
                       "fiches": len({f for f, _ in fiches}),
                       "fiches_L3": sorted({f for f, _ in fiches if porte.get(f) == "L3"}),
                       "fiches_par_type": dict(sorted(defaultdict(int, {}).items())) or
                       {t: sum(1 for f in {f for f, _ in fiches} if types.get(f) == t) for t in {types.get(f) for f, _ in fiches}},
                       "libelles_prepa": libelles})
    out["concours"][cle] = {"nom": c["nom"], "places": c["places"], "portes": c["portes"],
                            "non_comptees": c["non_comptees"], "lignes": lignes,
                            "lignes_sans_fiche": [l["n"] for l in lignes if not l["fiches"]],
                            "lignes_sans_fiche_L3": [l["n"] for l in lignes if not l["fiches_L3"]]}
tous_lib = defaultdict(int)
for n, fs in par_n.items():
    for lib in {x["libelle"] for _, x in fs}:
        tous_lib[lib] += 1
out["libelles_colonne_prepa"] = dict(sorted(tous_lib.items(), key=lambda x: -x[1]))
json.dump(out, open(sortie, "w"), ensure_ascii=False, indent=1)
for cle, c in out["concours"].items():
    print(cle, c["places"], "programmes", len(c["lignes"]), "sans fiche", c["lignes_sans_fiche"], "sans fiche L3", c["lignes_sans_fiche_L3"])
print(out["libelles_colonne_prepa"])
