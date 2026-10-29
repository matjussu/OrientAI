"""Test d'accès de B278 (décision de Matteo 13784) : la chaîne du lot L4 est-elle rendue par `metiers` appelé avec un NOM
de métier, et par `lire_fiche` sur une fiche du type ? Hors ligne, aucun modèle. Noms : les 38 libellés de
`src/v2/metiers_chaines.json` (tirés de la base) et les noms réellement employés par le modèle à l'éclaireur P2 du 29/10
(`results/demo/2026-10-29-p2-eclaireur/reponses_eclaireur_p2_v2s.json`, arguments de `metiers`). Fiches : la plus petite
de chaque type d'une chaîne, tirée de la base. Joué sur l'arbre (après) et sur `git archive` d'avant le code (avant).

    python docs/couverture/p2/mesures/acces_b278.py <base> <sortie.json>      # lancé depuis la racine à mesurer
"""
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path.cwd()
sys.path.insert(0, str(RACINE))
from src.v2 import outils as o  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

base, sortie = sys.argv[1:3]
table = json.loads(Path(sys.argv[3] if len(sys.argv) > 3 else
                        "src/v2/metiers_chaines.json").read_text(encoding="utf-8"))["lignes"]
ecl = json.loads(Path("results/demo/2026-10-29-p2-eclaireur/reponses_eclaireur_p2_v2s.json").read_text(encoding="utf-8"))
noms_modele = sorted({(o_["arguments"] if isinstance(o_["arguments"], dict) else json.loads(o_["arguments"])).get("metier")
                      for c in ecl["conversations"] for t in c["tours"] for o_ in t["outils"]
                      if o_["nom"] == "metiers"} - {None})
def _chaines(r) -> list[str]:
    """Chaînes rendues, lues dans les enregistrements citables de la sortie (relation « regle_<chaîne> »), pas dans le
    texte : le 29/10, une fiche IEP portait « Instituts d'études politiques » dans son propre texte (faux vert)."""
    enrs = (r.meta or {}).get("enregistrements") or {}
    return sorted({e["relation"][len("regle_"):] for e in enrs.values() if str(e.get("relation", "")).startswith("regle_")})


x = o.Outils(chemin_base=base, conversation=True, fil=True, l4=True)
x.activer_metiers(v06=True)
cas = []
for nom, attendu in [(r["libelle"], r["chaine"]) for r in table] + [(n, None) for n in noms_modele]:
    t = x.executer("metiers", {"metier": nom}, EtatConversation())
    rendues = _chaines(t)
    cas.append({"outil": "metiers", "nom": nom, "attendu": attendu, "chaines": rendues, "erreur": t.erreur})
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
for typ, attendu in (("efts", "travail_social"), ("dn_made", "ecoles_art"), ("dna", "ecoles_art"),
                     ("ecole_art", "ecoles_art"), ("iep", "iep")):
    fid = con.execute("SELECT min(id) FROM formation WHERE type = ?", (typ,)).fetchone()[0]
    t = x.executer("lire_fiche", {"id": fid}, EtatConversation())
    cas.append({"outil": "lire_fiche", "nom": f"{typ} {fid}", "attendu": attendu,
                "chaines": _chaines(t), "erreur": t.erreur})
Path(sortie).write_text(json.dumps({"racine": str(RACINE), "cas": cas}, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"cas": len(cas), "avec_attendu_rendu": sum(c["attendu"] in c["chaines"] for c in cas if c["attendu"]),
                  "avec_attendu": sum(bool(c["attendu"]) for c in cas)}, ensure_ascii=False))
