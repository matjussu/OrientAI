"""État de départ du contenu servi sur les 800 fiches PASS et LAS, hors ligne, aucun modèle.

Pour chaque fiche : `lire_fiche(detail)` du code mesuré, et on relève ce qui est servi : capacités MMOPK publiées par
l'université (lignes « Places en <filière> »), taux de passage nationaux (« Passage en MMOPK »), réforme 2027, et la
raison donnée quand les capacités sont « non disponible ». Puis `metiers(id)` et `suites(id)` (nb de la méta).

    python -I contenu_800.py <racine_code> <base.sqlite> <sortie.json>
"""
import collections, json, re, sqlite3, sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation

assert mod.__file__.startswith(racine), mod.__file__
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
fiches = con.execute("SELECT id, type, etablissement FROM formation WHERE type IN ('pass','las') ORDER BY id").fetchall()
assert collections.Counter(f[1] for f in fiches) == {"pass": 287, "las": 513}
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)

RAISON = re.compile(r"Places en MMOPK publiées par l'université : non disponible \(([^)]*)\)")
lignes = []
for fid, typ, etab in fiches:
    t = o.executer("lire_fiche", json.dumps({"id": fid, "detail": True}), EtatConversation()).texte
    m = RAISON.search(t)
    rm = o.executer("metiers", json.dumps({"id": fid}), EtatConversation())
    rs = o.executer("suites", json.dumps({"id": fid}), EtatConversation())
    lignes.append({"id": fid, "type": typ, "etablissement": etab,
                   "capacites": bool(re.search(r"Places en (medecine|pharmacie|maieutique|odontologie|kinesitherapie)", t)),
                   "passage_national": "Passage en MMOPK en 1 ou 2 ans" in t,
                   "reforme": "Réforme 2027" in t,
                   "raison_capacites_absentes": m.group(1) if m else None,
                   "metiers_nb": (rm.meta or {}).get("nb"), "suites_nb": (rs.meta or {}).get("nb")})
res = collections.defaultdict(collections.Counter)
for l in lignes:
    r = res[l["type"]]
    r["fiches"] += 1
    for k in ("capacites", "passage_national", "reforme"):
        r[k] += l[k]
    r["metiers_nb>0"] += bool(l["metiers_nb"])
    r["suites_nb>0"] += bool(l["suites_nb"])
    if l["raison_capacites_absentes"]:
        r["raison: " + l["raison_capacites_absentes"]] += 1
etabs_capa = sorted({l["etablissement"] for l in lignes if l["capacites"]})
resume = {"par_type": {k: dict(v) for k, v in res.items()}, "etablissements_avec_capacites": etabs_capa}
json.dump({"resume": resume, "fiches": lignes}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(resume, ensure_ascii=False, indent=1))
