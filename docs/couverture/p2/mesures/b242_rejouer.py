"""B242, train P2 : l'appel du modèle de L2 (recette P1) rejoué hors ligne sur une base. Usage : python docs/couverture/p2/mesures/b242_rejouer.py <base.sqlite>, sous unshare -rn."""
import sys, sqlite3, json
sys.path.insert(0, ".")
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
base = sys.argv[1]
o = outils_servis(base, True)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
vrais = [r[0] for r in con.execute("SELECT id FROM formation WHERE type IN ('licence','las') AND intitule LIKE 'Double licence%' "
                                   "AND intitule LIKE '%Droit%' AND (intitule LIKE '%LEA%' OR intitule LIKE '%Langues étrangères appliquées%')")]
print("doubles droit-LEA dans la base :", len(vrais))
for a in [{"domaines": ["droit"], "intitule_contient": "LEA", "limite": 50, "types": ["licence"]},
          {"domaines": ["droit"], "intitule_contient": "langues", "limite": 50, "types": ["licence"]}]:
    r = o.executer("chercher_formations", a, EtatConversation())
    print(json.dumps(a, ensure_ascii=False), "->", r.texte.splitlines()[1], "| doubles rendues :", len(set(r.ids) & set(vrais)))
