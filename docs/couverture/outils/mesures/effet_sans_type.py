"""B26, mécanisme « trouvé sous un autre type » : fréquence sur les appels archivés. Aucun modèle, aucun fichier modifié.
Chaque appel chercher_formations archivé qui porte `types` est rejoué tel quel, puis sans `types` ; on compte ceux à
0 qui trouvent quelque chose sans le filtre, et les types des fiches alors trouvées (lus dans la base).

    python -I effet_sans_type.py <racine_code> <appels_archives.json> <base.sqlite> <sortie.json>
"""
import json, re, sys, sqlite3, collections
racine, entree, base, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation
assert mod.__file__.startswith(racine)
con = sqlite3.connect(base)
type_de = dict(con.execute("SELECT id, type FROM formation"))
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
def jouer(a):
    r = o.executer("chercher_formations", json.dumps(a, ensure_ascii=False), EtatConversation())
    m = re.search(r"(\d+) formation\(s\) trouvée\(s\)", r.texte)
    return (int(m.group(1)) if m else None), r
lignes = []
for e in json.load(open(entree, encoding="utf-8"))["chercher_formations"]:
    a = e["arguments"]
    if not a.get("types"): continue
    n, _ = jouer(a)
    if n != 0: 
        lignes.append({"arguments": a, "compte": n}); continue
    b = {k: v for k, v in a.items() if k != "types"}
    n2, r2 = jouer(b)
    lignes.append({"arguments": a, "compte": 0, "compte_sans_types": n2,
                   "types_trouves_sans_filtre": dict(collections.Counter(type_de.get(i, "?") for i in r2.ids))})
zero = [l for l in lignes if l["compte"] == 0]
gagne = [l for l in zero if l.get("compte_sans_types")]
v = {"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "appels_avec_types": len(lignes),
     "en_erreur": sum(1 for l in lignes if l["compte"] is None), "a_zero": len(zero), "a_zero_trouvent_sans_types": len(gagne),
     "dont_autre_parmi_les_rendus": sum(1 for l in gagne if "autre" in l["types_trouves_sans_filtre"]), "detail": gagne, "lignes": lignes}
json.dump(v, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: x for k, x in v.items() if k not in ("detail", "lignes")})
for l in gagne: print(" ", json.dumps(l["arguments"], ensure_ascii=False)[:130], "->", l["compte_sans_types"], l["types_trouves_sans_filtre"])
