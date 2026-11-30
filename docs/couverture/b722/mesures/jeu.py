"""Jeu de mesure B722 : appels réels tronqués, ordre par id (sans tri ni pres_de), bancs du 15 au 24/11 (appels.json),
plus B732. Cibles fixées par un critère écrit AVANT toute règle candidate (29/11)."""
import json, re
def _norm(s): 
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")
CIBLES = {
  # qid: (critère lisible, fonction(fiche, lieux) -> bool)
  "B732": ("la licence psup:9272 (145 places), soeur de la LAS psup:28335", lambda f, l: f["id"] == "psup:9272"),
  "V3B-Q08": ("Strate et Camondo (écoles de design visées citées par la question)", lambda f, l: any(k in _norm(f["etablissement"]) for k in ("strate", "camondo"))),
  "Q18": ("le bachelor de l'ESSEC (établissement ESSEC)", lambda f, l: "essec" in _norm(f["etablissement"])),
  "Q01": ("une licence d'éco à Lyon 2 (Université Lumière Lyon 2)", lambda f, l: "lyon 2" in _norm(f["etablissement"]) or "lumiere" in _norm(f["etablissement"])),
  "FJ-03": ("une école de commerce de Troyes (intitulé « écoles de commerce »)", lambda f, l: "ecoles de commerce" in _norm(f["intitule"])),
  "V-INF-15": ("une licence à Montpellier (ville de l'élève)", lambda f, l: any(_norm(x["commune"] or "").startswith("montpellier") for x in l)),
  "V3B-Q04": ("un programme d'école de commerce (intitulé « écoles de commerce »)", lambda f, l: "ecoles de commerce" in _norm(f["intitule"])),
  "V3B-Q06": ("idem Q04", lambda f, l: "ecoles de commerce" in _norm(f["intitule"])),
  "V3B-Q10": ("idem Q04", lambda f, l: "ecoles de commerce" in _norm(f["intitule"])),
  "V3B-Q03": ("idem Q04", lambda f, l: "ecoles de commerce" in _norm(f["intitule"])),
}
def cas():
    import os
    a = json.load(open(os.path.join(os.path.dirname(__file__), "appels.json")))
    vus, out = set(), []
    for x in a:
        ar = x["args"]
        if not x["tronque"] or ar.get("tri") or ar.get("pres_de"):
            continue
        k = (x["qid"], json.dumps(ar, sort_keys=True, ensure_ascii=False))
        if k in vus: continue
        vus.add(k)
        out.append({"qid": x["qid"], "question": x["question"], "args": ar})
    out.append({"qid": "B732", "question": "licence LLCER anglais à Paris", "args": {"types": ["licence"], "intitule_contient": "LLCER anglais", "communes": ["Paris"], "limite": 20}})
    return out
