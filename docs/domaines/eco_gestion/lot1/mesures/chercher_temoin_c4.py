"""Cherche un témoin discriminant du levier c4_ignore_voies : une phrase qui nomme un master tiré d'une voie d'accès
Onisep rendue par metiers, adossée sans le levier, non adossée avec. Lecture seule, hors ligne."""
import json, os, re, sqlite3, sys
sys.path.insert(0, ".")
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation, noter_resultat, Pipeline
from src.v2 import verificateur as vf
base = sys.argv[1]
o = Outils(chemin_base=base, conversation=True, fil=True); o.activer_metiers(v06=True)
class F:
    def classify(self, *a, **k): raise AssertionError
p = Pipeline(client=None, outils=o, classifieur=F(), connaissance=True, conversation=True, fil=True, metiers=True, sources_par_lien=True)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
noms = sorted({r[0] for r in con.execute("SELECT DISTINCT n.libelle FROM metier_lu l JOIN noeud n ON n.noeud_id = l.metier")})
lib = {}
for k, v in o.lexique_masters.items():
    lib.setdefault(v if isinstance(v, str) else k, k)
trouves = []
for nom in noms:
    e = EtatConversation()
    r = o.executer("metiers", json.dumps({"metier": nom}), e)
    if r.erreur: continue
    noter_resultat("metiers", r, e, True, True)
    voies = [l for l in r.texte.split("\n") if "voie d'accès (texte de la fiche Onisep)" in l]
    for v in voies:
        fid = re.search(r"\[\[(f-[0-9a-f]+)\]\]", v).group(1)
        for norme in sorted(vf.masters_des_voies([v], o.lexique_masters)):
            phrase = f"Des masters ({norme.lower()}) mènent aussi au métier [[{fid}]]."
            os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
            sans = [x["norme"] for x in p._suites_non_adossees(phrase, e)]
            os.environ["ORIENTIA_SABOTAGE_V2"] = "c4_ignore_voies"
            avec = [x["norme"] for x in p._suites_non_adossees(phrase, e)]
            os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
            if not sans and avec:
                trouves.append((nom, fid, norme, avec))
print(len(noms), "métiers lus ;", len(trouves), "témoins")
for t in trouves:
    if "statisticien" in t[0] or t[0] == "actuaire": print(t)
