"""D-1 (éclaireur du lot insertion) : cause mesurée, sur les données brutes, du manque d'insertion des masters qui portent
la raison périmée « insertion des masters non collectée (l'étape B-1 couvre le post-bac) ». Même clé que
`graphe_fil_maths.FilMaths.insertion_masters` : MonMaster (ifc) -> Paysage actuel + mention normée -> lignes InserSup
« Master LMD » des promotions lues. Témoin positif : les masters qui ont une ligne propre doivent tous trouver leur clé.
    python3 -I masters_sans_ligne.py <racine_code> <base.sqlite> > masters_sans_ligne_<sha>.json"""
import csv, json, sqlite3, sys
from collections import Counter, defaultdict
RACINE, BASE = sys.argv[1:3]
sys.path.insert(0, RACINE)
from src.collect.insertion import norme_libelle            # noqa: E402
from src.collect.graphe_fil_maths import ORDRE_PROMOS      # noqa: E402
VIEILLE = "insertion des masters non collectée (l'étape B-1 couvre le post-bac)"
c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
mm = {str(r["ifc"]): r for r in json.load(open(f"{RACINE}/data/raw/monmaster_2025.json", encoding="utf-8"))}
ins, par_paysage, par_mention = defaultdict(list), defaultdict(set), defaultdict(set)
for r in csv.DictReader(open(f"{RACINE}/data/raw/insersup_diplomes_ensemble_2023_2024.csv", encoding="utf-8"), delimiter=";"):
    if r["type_diplome_long"] == "Master LMD" and not r["libelle_diplome"].startswith("Tout") and r["promo"] in ORDRE_PROMOS:
        k = (r["id_paysage_actuel"], norme_libelle(r["libelle_diplome"]))
        ins[k].append(r); par_paysage[k[0]].add(k[1]); par_mention[k[1]].add(k[0])
avec_ligne = {r[0] for r in c.execute("SELECT DISTINCT id FROM insertion_lue")}
vieux = [r[0] for r in c.execute("SELECT id FROM valeur_lue WHERE champ = 'insertion' AND raison = ?", (VIEILLE,))]
masters = [r for r in c.execute("SELECT id, identifiant_source, intitule, etablissement, domaine FROM formation "
                                 "WHERE type = 'master'")]
def cause(ifc):
    m = mm.get(str(ifc))
    if not m or not m.get("id_paysage_actuel"):
        return "sans_paysage", None
    k = (m["id_paysage_actuel"], norme_libelle(m.get("mention")))
    if ins.get(k):
        return "ligne_existe", k
    if k[0] not in par_paysage:
        return "etablissement_absent_insersup", k
    return "mention_absente_pour_cet_etablissement", k
temoin = Counter(cause(ifc)[0] for i, ifc, *_ in masters if i in avec_ligne)
detail = {}
for i, ifc, intit, etab, dom in masters:
    if i in vieux:
        cz, k = cause(ifc)
        detail[i] = {"cause": cz, "cle": k, "intitule": intit, "etablissement": etab, "domaine": dom,
                     "mentions_insersup_de_cet_etablissement": sorted(par_paysage.get(k[0], []))[:8] if k else None}
autres = Counter(r[0] for r in c.execute("SELECT f.type FROM valeur_lue v JOIN formation f ON f.id = v.id WHERE v.raison "
                                         "LIKE '%étape B-1%' OR v.raison LIKE '%non collecté%'"))
json.dump({"base": BASE.rsplit("/", 1)[-1], "temoin_masters_avec_ligne": dict(temoin), "vieille_raison": len(vieux),
           "causes": dict(Counter(d["cause"] for d in detail.values())), "raisons_B1_par_type_tous_champs": dict(autres),
           "detail": detail}, sys.stdout, ensure_ascii=False, indent=1)
