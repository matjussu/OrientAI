"""Pourquoi un métier Onisep n'est pas en base : classement métier par métier (lecture seule)."""
import csv, json, re, sqlite3, sys, zipfile, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
sys.path.insert(0, ".")
from src.collect.insertion import norme_libelle
from src.collect.ideo_fiches import normalize_all_metiers

BASE = sys.argv[1]
z = zipfile.ZipFile("data/raw/metiers/onisep_ideo_fiches_metiers.zip")
(n,) = [x for x in z.namelist() if x.endswith(".xml")]
fiches = {f["identifiant"]: f for f in normalize_all_metiers(ET.parse(z.open(n)).getroot().findall("metier"))}
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
en_base = {v.split(":",1)[1] if v.startswith("met:") else v for (v,) in con.execute("SELECT valeur FROM identifiant WHERE systeme='onisep_met'")}
dn_for = defaultdict(set)
for nid, v in con.execute("SELECT noeud_id, valeur FROM identifiant WHERE systeme='onisep_for'"): dn_for[v].add(nid)
dn_rncp = defaultdict(set)
for nid, v in con.execute("SELECT noeud_id, valeur FROM identifiant WHERE systeme='rncp'"): dn_rncp[v.upper().replace("RNCP","")].add(nid)
dn_lib = defaultdict(set)
for nid, lib, tf in con.execute("SELECT noeud_id, libelle, type_formation FROM noeud WHERE type_noeud='diplome_national'"):
    dn_lib[norme_libelle(lib)].add(nid)
# actions Onisep du supérieur, par FOR
for_info = {}
for r in csv.DictReader(open("data/raw/onisep/ideo_actions_es.csv", encoding="utf-8-sig"), delimiter=";"):
    fo = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0)
    d = for_info.setdefault(fo, {"lib": r["Formation (FOR) libellé"].strip(), "type": Counter(), "rncp": set(), "n": 0})
    d["n"] += 1; d["type"][r["FOR type"]] += 1
    m = re.search(r"/rncp/(\d+)", r["FOR URL référentiel"] or "")
    if m: d["rncp"].add(m.group(1))
classe = Counter(); par_type = Counter(); detail = []
for mid, f in fiches.items():
    if mid in en_base: classe["en_base"] += 1; continue
    fors = [x["id"] for x in f["formations_min_requise"]]
    if not fors: cat = "sans_formation_min"
    else:
        cats = []
        for fo in fors:
            if fo in dn_for: cats.append("for_deja_sur_dn"); continue
            inf = for_info.get(fo)
            if not inf: cats.append("for_hors_superieur"); continue
            if any(dn_rncp.get(r) for r in inf["rncp"]): cats.append("joignable_rncp"); continue
            if dn_lib.get(norme_libelle(inf["lib"])): cats.append("joignable_libelle"); continue
            cats.append("sup_sans_cle:" + inf["type"].most_common(1)[0][0])
        ordre = ["for_deja_sur_dn", "joignable_rncp", "joignable_libelle"]
        cat = next((c for c in ordre if c in cats), None) or next((c for c in cats if c.startswith("sup_sans_cle")), cats[0])
    classe[cat.split(":")[0]] += 1
    if cat.startswith("sup_sans_cle"): par_type[cat.split(":",1)[1]] += 1
    detail.append({"met": mid, "nom": f["nom_metier"], "niveau": (f["niveau_acces_min"] or {}).get("libelle"), "cat": cat,
                   "fors": [(fo, (for_info.get(fo) or {}).get("lib")) for fo in fors],
                   "salaire": "Salaire du débutant" in (f["vie_professionnelle"] or "") or "alaire" in (f["vie_professionnelle"] or "")})
print(json.dumps({"fiches": len(fiches), "classes": classe, "sup_sans_cle_par_type": par_type.most_common(25)}, ensure_ascii=False, indent=1))
json.dump(detail, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
