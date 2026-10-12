"""Totaux du lot insertion élargi (12/10) : par catégorie, fiches qui gagnent un taux propre, un chiffre national
seulement, ou rien. Fiches principales maths / info / santé des types dont l'insertion est exigée (définition du 07/10).
Règles : taux propre = 62 santé (prédécesseur) + 40 apprentissage (CFA direct) ; national = ligne InserSup « National »
promo 2024 diffusée, clé exacte, doubles licences exclues par leur type, et ligne faite d'au moins SEUIL établissements.
    python3 -I totaux.py <fiches.json> <perimetre_ids.json> <nationaux.json> <composition_nationale.json> <seuil> > totaux.json"""
import json, sys
from collections import Counter
FI, PE, NA, CO, SEUIL = sys.argv[1:6]; SEUIL = int(SEUIL)
F = [f for f in json.load(open(FI))["fiches"] if f["I_exigee"]]
P = json.load(open(PE)); propre = set(P["sante_62"]) | set(P["app_40"])
N = json.load(open(NA))["detail"]; C = json.load(open(CO))
TYPE = {"BUT": "but", "master": "Master LMD", "licence": "Licence générale"}
def national(f):
    d = N.get(f["id"])
    if not d or f["type"] == "double_licence" or not d["etat"].startswith("national diffusé"): return False
    return C[f"{TYPE[f['categorie']]}|{d['cle']}"]["etablissements"] >= SEUIL
res = Counter(); exclus_seuil = Counter()
for f in F:
    if f["I"]: etat = "taux propre déjà" + (" + national" if national(f) else "")
    elif f["id"] in propre: etat = "GAGNE taux propre"
    elif national(f): etat = "GAGNE national seul"
    else:
        etat = "rien"
        d = N.get(f["id"])
        if d and d["etat"].startswith("national diffusé") and f["type"] != "double_licence": exclus_seuil[d["cle"]] += 1
    res[(f["domaine"], f["categorie"], etat)] += 1
tot = Counter()
for (dom, cat, etat), v in res.items(): tot[etat] += v
json.dump({"seuil_etablissements": SEUIL, "par_categorie": {" | ".join(k): v for k, v in sorted(res.items())},
           "total": dict(tot), "exclus_par_le_seuil": dict(exclus_seuil)}, sys.stdout, ensure_ascii=False, indent=1)
