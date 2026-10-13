"""B72 enrichissement, phase 1 : chaîne diplôme -> RNCP -> Formacode, mesurée sur les diplômes de santé du tableau
d'accès et sur des diplômes de maths et d'info. Lecture seule ; sources : Idéo-Actions ES (Onisep, ODbL) pour
diplôme -> RNCP (« FOR URL référentiel »), export RNCP de France compétences (Licence Ouverte, 04/10/2026) pour
RNCP -> Formacode.
usage : python3 -I formacode_b72.py <ideo_actions_es.csv> <rncp_export.zip>"""
import collections
import csv
import io
import re
import sys
import zipfile

ideo, zrncp = sys.argv[1], sys.argv[2]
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
with z.open("export_fiches_CSV_Formacode_2026_10_04.csv") as f:
    r = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";")
    next(r)
    formacode = collections.defaultdict(list)
    for num, code, lib in r:
        formacode[num].append(f"{code} {lib}")

CAS = ["certificat de capacité d'orthophoniste", "diplôme d'État d'ergothérapeute", "diplôme d'État de psychomotricien",
       "certificat de capacité d'orthoptiste", "diplôme d'État de pédicure-podologue", "diplôme d'État d'audioprothésiste",
       "diplôme d'État de manipulateur d'électroradiologie médicale", "diplôme d'État d'infirmier",
       "licence mention mathématiques", "licence mention informatique", "BUT informatique",
       "BTS services informatiques aux organisations", "licence mention mathématiques et informatique appliquées aux sciences humaines et sociales"]
for c in CAS:
    k = c.lower()
    rn = for_rncp.get(k) or {n for lib, ns in for_rncp.items() if lib.startswith(k) for n in ns}
    print(f"== {c} : {len(rn)} fiche(s) RNCP via Idéo")
    for n in sorted(rn)[:3]:
        print(f"   {n} : {formacode.get(n, ['(aucun Formacode)'])}")
