"""Classe les 62 fiches à deux séries (groupes.json, sortie de groupes.py) par ce qui distingue les deux codes.
Ordre 2026-12-10-2010. Sources lues le 10/12/2026 (RAPPORT.md, section 1) :
- liste des diplômes professionnels (data.education.gouv.fr, jeu fr-en-liste-diplomes-professionnels) : le nouveau code
  « remplace » l'ancien, première session 2024 ou 2025 ; l'ancien n'est plus dans la liste ;
- effectifs de lycée par MEF (jeu fr-en-lycee_pro-effectifs-niveau-sexe-mef) : libellé des 6 premiers chiffres du MEFSTAT11
  (321110 « BTS en 1 an », 322110 « en 2 ans : 1re année », 322210 « en 2 ans : 2e année »).
Les remplacements ci-dessous sont recopiés par le script de la réponse de l'API (dp.json), pas tapés."""
import collections
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
REMPLACE = json.load(open(ICI / "remplacements.json"))["remplacements"]  # nouveau code -> {ancien, premiere_session}
ANCIEN = {v["ancien"]: k for k, v in REMPLACE.items()}
MEF6 = {"321110": "un_an", "322110": "deux_ans_1re", "322210": "deux_ans_2e"}


def diplome(code):
    """Code du diplôme : le code apprentissage l'est déjà ; dans un MEFSTAT11, « 320 » et les 5 derniers chiffres
    (mesuré sur 4 diplômes : 31408, 33107, 34502, 33001, RAPPORT section 1)."""
    return code if len(code) == 8 else "320" + code[-5:]


def classe(o):
    cs = [s["code"] for s in o["series"]]
    ds = [diplome(c) for c in cs]
    if len(set(ds)) == 2:
        neuf = next((d for d in ds if d in REMPLACE), None)
        if neuf and REMPLACE[neuf]["ancien"] in ds:
            return "programme" if REMPLACE[neuf]["premiere_session"] == 2024 else "non_etabli"
        return "non_etabli"
    niveaux = {MEF6.get(c[:6]) for c in cs}
    if niveaux == {"un_an", "deux_ans_2e"}:
        return "un_an_deux_ans"
    if niveaux == {"deux_ans_1re", "deux_ans_2e"}:
        return "premiere_deuxieme_annee"
    return "non_etabli"


g = json.load(open(ICI / "groupes.json"))
c, ex = collections.Counter(), collections.defaultdict(list)
for o in g:
    k = classe(o)
    c[k] += 1
    ex[k].append(o["id"])
assert sum(c.values()) == 62, c
json.dump({"comptes": dict(c), "ids": ex}, open(ICI / "classes.json", "w"), ensure_ascii=False, indent=1)
print(dict(c))
for k, v in ex.items():
    print(k, v[:2])
