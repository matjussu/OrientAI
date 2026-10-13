"""B72 enrichissement, phase 1 : couverture de la chaîne fiche -> diplôme national (lien releve_de) -> FOR Idéo-Actions
(libellé égal) -> fiche RNCP (« FOR URL référentiel ») -> Formacode, sur toutes les fiches de la base, par domaine ; et
fréquence de chaque Formacode dans l'export RNCP (fiches actives). Écrit la table d'enrichissement dans <sortie.json>.
Lecture seule.
usage : python3 -I chaine_b72.py <base.sqlite> <ideo_actions_es.csv> <rncp_export.zip> <sortie.json>"""
import collections
import csv
import io
import json
import re
import sqlite3
import sys
import zipfile

base, ideo, zrncp, sortie = sys.argv[1:5]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
with open(ideo, encoding="utf-8-sig", newline="") as f:
    r = csv.reader(f, delimiter=";")
    h = next(r)
    i_lib, i_ref = h.index("Formation (FOR) libellé"), h.index("FOR URL référentiel")
    for_rncp = collections.defaultdict(set)
    for x in r:
        m = re.search(r"rncp/(\d+)", x[i_ref] or "")
        if m:
            for_rncp[x[i_lib].strip().lower()].add("RNCP" + m.group(1))
z = zipfile.ZipFile(zrncp)


def lire(nom):
    with z.open(nom) as f:
        r = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";")
        h = next(r)
        return h, list(r)


hs, std = lire("export_fiches_CSV_Standard_2026_10_04.csv")
actif = {x[hs.index("Numero_Fiche")]: x[hs.index("Actif")] for x in std}
_, fc = lire("export_fiches_CSV_Formacode_2026_10_04.csv")
formacode = collections.defaultdict(list)
freq = collections.Counter()
for num, code, lib in fc:
    formacode[num].append((code, lib))
    if actif.get(num) == "ACTIVE":
        freq[(code, lib)] += 1

# fiche -> diplôme national
dn = collections.defaultdict(set)
for fid, lib in con.execute("SELECT n1.formation_id, n2.libelle FROM lien l JOIN noeud n1 ON n1.noeud_id = l.de "
                            "JOIN noeud n2 ON n2.noeud_id = l.vers WHERE l.nature = 'releve_de' "
                            "AND n2.type_noeud = 'diplome_national' AND n1.formation_id IS NOT NULL"):
    dn[fid].add(lib.strip().lower())
fiches = list(con.execute("SELECT id, domaine, intitule FROM formation"))
table, couv = {}, collections.defaultdict(collections.Counter)
for fid, dom, intit in fiches:
    rn = {n for d in dn.get(fid, ()) for n in for_rncp.get(d, ())}
    codes = sorted({c for n in rn for c in formacode.get(n, [])})
    c = couv[dom or "aucun"]
    c["fiches"] += 1
    c["avec_dn"] += bool(dn.get(fid))
    c["avec_rncp"] += bool(rn)
    c["avec_formacode"] += bool(codes)
    if codes:
        table[fid] = {"rncp": sorted(rn), "formacode": [f"{k} {lib}" for k, lib in codes]}
json.dump(table, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("couverture par domaine :")
for d, c in sorted(couv.items()):
    print(f"  {d:8s} {dict(c)}")
print("fréquence (fiches RNCP actives) des Formacodes portés par nos fiches :")
portes = collections.Counter(tuple(x.split(" ", 1)) for t in table.values() for x in t["formacode"])
for (code, lib), n in sorted(portes.items(), key=lambda x: -freq[x[0]])[:25]:
    print(f"  {code} {lib[:45]:45s} actives {freq[(code, lib)]:5d} ; nos fiches {n}")
print("  ...")
for (code, lib), n in sorted(portes.items(), key=lambda x: freq[x[0]])[:12]:
    print(f"  {code} {lib[:45]:45s} actives {freq[(code, lib)]:5d} ; nos fiches {n}")
