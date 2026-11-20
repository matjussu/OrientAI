"""Départage par l'expression entière dans trouver_formation (décision de Jarvis du 18/11, relecture d'affichage S-37) :
chaque appel joué avant (levier `egalite_phrase_ignoree`) et après, sur la même base ; on compare la tête (1er id) et les
10 premiers. Appels : test d'accès V3b (spec_couche1.json, acces_noms, cas_concours), appels littéraux des tests du dépôt,
105 noms d'établissement et 29 sigles de la couche 1, 1 500 fiches tirées (graine 20261118) cherchées par leur intitulé
exact et leur commune (forme de la mesure M6h de Claudette 1), 500 noms d'établissement de plusieurs mots tirés.
Usage : PYTHONPATH=. python docs/catalogue/v3b/mesures/egalite_phrase.py <base.sqlite> <sortie.json>"""
import ast
import json
import os
import random
import re
import sys
from pathlib import Path

from src.collect import controles_v3b as C
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[4]
ACCES = RACINE / "docs/catalogue/v3b/acces"


def appels(o) -> list[tuple[str, dict]]:
    out = []
    spec = json.loads((ACCES / "spec_couche1.json").read_text(encoding="utf-8"))
    for c in spec.get("cas", []):
        for a in c.get("appels", [c]):
            if a.get("outil") == "trouver_formation":
                out.append(("acces", a["arguments"]))
    sys.path.insert(0, str(ACCES))
    import acces_noms
    out += [("acces_noms", a) for l in acces_noms.CAS.values() for _, n, a in l if n == "trouver_formation"]
    out += [("concours", c["arguments"]) for c in json.loads((ACCES / "cas_concours.json").read_text(encoding="utf-8"))["cas"]
            if c["outil"] == "trouver_formation"]
    for f in sorted((RACINE / "tests").rglob("*.py")):
        for m in re.finditer(r'"trouver_formation", *(\{[^}]*\})', f.read_text(encoding="utf-8")):
            try:
                out.append((f"tests/{f.name}", ast.literal_eval(m.group(1))))
            except (ValueError, SyntaxError):
                pass
    T = C.tables()
    lieux = sorted({a["lieu"] for a in T["actions"].values()})
    sigles = sorted({a["sigle_etablissement"] for a in T["actions"].values() if a.get("sigle_etablissement")})
    out += [("nom_couche1", {"texte": x}) for x in lieux] + [("sigle_couche1", {"texte": x}) for x in sigles]
    rng = random.Random(20261118)
    fiches = [f for f in o.index if f["intitule"] and f.get("commune")]
    out += [("m6h_intitule_commune", {"texte": f["intitule"], "commune": f["commune"]}) for f in rng.sample(fiches, 1500)]
    etabs = sorted({f["etablissement"] for f in o.index if f["etablissement"] and len(f["etablissement"].split()) >= 2})
    out += [("etablissement", {"texte": e}) for e in rng.sample(etabs, 500)]
    return out


def jouer(o, args) -> list[str]:
    r = o.executer("trouver_formation", json.dumps(args, ensure_ascii=False), EtatConversation())
    return re.findall(r"^- \[([^\]]+)\]", r.texte, re.M)[:10]


def main():
    base, sortie = sys.argv[1], Path(sys.argv[2])
    o = outils_servis(base)
    tous = appels(o)
    res = []
    for jeu, args in tous:
        os.environ["ORIENTIA_SABOTAGE_V2"] = "egalite_phrase_ignoree"
        avant = jouer(o, args)
        os.environ.pop("ORIENTIA_SABOTAGE_V2")
        apres = jouer(o, args)
        res.append({"jeu": jeu, "arguments": args, "avant": avant, "apres": apres,
                    "tete_change": avant[:1] != apres[:1], "dix_change": avant != apres})
    par_jeu = {}
    for r in res:
        j = par_jeu.setdefault(r["jeu"].split("/")[0], {"appels": 0, "tete": 0, "dix": 0})
        j["appels"] += 1; j["tete"] += r["tete_change"]; j["dix"] += r["dix_change"]
    sortie.write_text(json.dumps({"par_jeu": par_jeu, "changes": [r for r in res if r["dix_change"]]},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(par_jeu, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
