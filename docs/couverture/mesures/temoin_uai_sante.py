"""Mesure de la conception des lots 1 et 2 (ordre 2026-10-07-1611), lecture seule, base c44cb994d85e.
Lit l'état des lieux de Jarvis : ~/projets/_orientai-ref/couverture-2026-10-07/out/c1_out.json (filières des fiches).
    PYTHONPATH=. unshare -rn python docs/couverture/mesures/temoin_uai_sante.py"""
import json, sqlite3, csv, collections, re
con = sqlite3.connect("file:data/processed/base_etape_c.sqlite?mode=ro", uri=True)
c1 = json.load(open("/home/matteo_linux/projets/_orientai-ref/couverture-2026-10-07/out/c1_out.json"))
FOR = {"D.E Infirmier": "FOR.2378", "DTS Imagerie médicale et radiologie thérapeutique": "FOR.6827", "D.E Ergothérapeute": "FOR.1113",
       "D.E manipulateur/trice en électroradiologie médicale": "FOR.1112", "Certificat de capacité d'Orthophoniste": "FOR.1180",
       "D.E Psychomotricien": "FOR.1179", "Certificat de capacité d'Orthoptiste": "FOR.372", "D.E Pédicure-Podologue": "FOR.652",
       "D.E Audioprothésiste": "FOR.9301", "D.E Technicien de Laboratoire Médical": "FOR.10383", "Diététique et nutrition": "FOR.10892",
       "Biologie médicale": "FOR.10910", "Opticien-Lunetier": "FOR.578", "Prothésiste dentaire": "FOR.8651"}
af = collections.defaultdict(set)
for r in csv.DictReader(open("data/raw/onisep/ideo_actions_es.csv", encoding="utf-8-sig"), delimiter=";"):
    m = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]); af[m.group(0)].add(r["ENS code UAI"])
cols = [c[1] for c in con.execute("pragma table_info(identifiant)")]
uai = collections.defaultdict(set)
for nid, sysn, val in con.execute("select noeud_id, systeme, valeur from identifiant where systeme like '%uai%'") if "systeme" in cols else []:
    uai[nid].add(val)
tot = collections.Counter()
for f in c1["fiches"]["sante"]:
    if f["role"] != "principal" or f["type"] not in ("ifsi", "diplome_sante", "bts"): continue
    fo = FOR[f["filiere"]]; u = uai.get(f["id"], set())
    tot[(f["filiere"], "uai_connu" if u else "sans_uai", bool(u & af[fo]))] += 1
print("colonnes identifiant", cols)
for k, v in sorted(tot.items()): print(k, v)
