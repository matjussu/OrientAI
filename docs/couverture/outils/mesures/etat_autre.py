"""B26 et B30 : relevés gratuits sur la base et les archives, aucun modèle. Rejoue les comptes de PROPOSITION-outils.md :
fiches « autre » par préfixe d'intitulé, CS par filière et voie, nœuds de diplôme qui portent nature et durée (Idéo),
appels archivés lire_fiche/comparer qui lisent une fiche CS, appels archivés typés qui nomment la filière d'un CS.

    python -I etat_autre.py <racine_code> <appels_archives.json> <base.sqlite> <sortie.json>
"""
import collections, glob, json, sqlite3, sys
racine, entree, base, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2.outils import normaliser
con = sqlite3.connect(base)
v = {"base": base}
v["types"] = dict(con.execute("SELECT type, COUNT(*) FROM formation GROUP BY type ORDER BY 2 DESC"))
pref = collections.Counter(i.split(" - ")[0].strip() for (i,) in con.execute("SELECT intitule FROM formation WHERE type = 'autre'"))
v["autre_par_prefixe"] = dict(pref.most_common())
v["cs_par_filiere_et_voie"] = [list(r) for r in con.execute(
    "SELECT type, filiere, apprentissage, COUNT(*) FROM formation WHERE intitule LIKE 'Certificat de Sp%' GROUP BY 1, 2, 3")]
cs = {r[0] for r in con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Sp%'")}
attr = {}
for nid, tf, aj in con.execute("SELECT noeud_id, type_formation, attributs_json FROM noeud WHERE type_noeud = 'diplome_national'"):
    a = json.loads(aj or "{}").get("diplome")
    if a: attr[nid] = a
v["noeuds_dn_avec_nature_duree"] = attr
v["fiches_reliees_a_ces_noeuds"] = con.execute(
    f"SELECT COUNT(DISTINCT de) FROM lien_lu WHERE nature = 'releve_de' AND vers IN ({','.join('?' * len(attr))})",
    list(attr)).fetchone()[0]
# appels archivés lire_fiche / comparer
vus = {}
def marcher(x):
    if isinstance(x, dict):
        if x.get("nom") in ("lire_fiche", "comparer") and "arguments" in x:
            a = x["arguments"]
            try: a = json.loads(a) if isinstance(a, str) else a
            except json.JSONDecodeError: a = None
            if isinstance(a, dict): vus.setdefault((x["nom"], json.dumps(a, sort_keys=True, ensure_ascii=False)), a)
        for y in x.values(): marcher(y)
    elif isinstance(x, list):
        for y in x: marcher(y)
for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
    if not f.endswith((".json", ".jsonl")): continue
    t = open(f, errors="ignore").read()
    if "lire_fiche" not in t and "comparer" not in t: continue
    try: objs = [json.loads(l) for l in t.splitlines() if l.strip()] if f.endswith(".jsonl") else [json.loads(t)]
    except (json.JSONDecodeError, UnicodeDecodeError): continue
    for o in objs: marcher(o)
ids = lambda a: {str(i).strip("[] ") for i in ([a.get("id")] + list(a.get("ids") or [])) if i}
v["lire_fiche_comparer_archives"] = len(vus)
v["lire_fiche_comparer_sur_un_cs"] = [[k[0], a] for k, a in vus.items() if ids(a) & cs]
# appels typés qui nomment la filière d'un CS
fil_cs = sorted({r[0] for r in con.execute("SELECT filiere FROM formation WHERE intitule LIKE 'Certificat de Sp%'")})
mots_cs = [set(normaliser(f).split()) - {"aux", "de", "la", "le", "et"} for f in fil_cs]
d = json.load(open(entree, encoding="utf-8"))
v["filieres_cs"] = fil_cs
v["appels_types_nommant_une_filiere_cs"] = {}
for outil, champ in (("chercher_formations", "intitule_contient"), ("trouver_formation", "texte")):
    typés = [e["arguments"] for e in d[outil] if e["arguments"].get("types")]
    hits = [a for a in typés if any(m <= set(normaliser(a.get(champ) or "").split()) for m in mots_cs)
            or set(a.get("filieres") or []) & set(fil_cs)]
    v["appels_types_nommant_une_filiere_cs"][outil] = {"appels_types": len(typés), "nommant": hits}
json.dump(v, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: (x if not isinstance(x, (dict, list)) or len(json.dumps(x)) < 400 else "...") for k, x in v.items()}, ensure_ascii=False, indent=0))
