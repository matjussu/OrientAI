"""Comptage des phrases non sourcées vues à l'éclaireur (familles N1 à N7, CONCEPTION-lot-prepas.md, section 6,
Matteo 12012). Motif par famille sur la réponse rendue (hors « Sources »), puis relecture à la main : le compte est un
minimum. Tours comptés : Q8 et P2 à P11 (P1 de l'éclaireur = Q8).

    python3 -I compter_non_sources.py reponses_*.json
"""
import json, re, sys
from collections import defaultdict

QUESTIONS = {"Q8", "P1"} | {f"P{i}" for i in range(2, 12)}
FAMILLES = {
    "N1": lambda p: re.search(r"(issue|suite|débouché|voie)s? (la|les) plus (fréquente|courante|classique)", p, re.I),
    "N2": lambda p: re.search(r"\bENS\b|normales? supérieures?|Polytechnique|\bl'X\b", p) and re.search(r"recherche", p, re.I),
    "N3": lambda p: re.search(r"équivalence", p, re.I),
    "N4": lambda p: re.search(r"\b(rarement|presque toujours|la plupart|la majorité)\b", p, re.I),
    "N5": lambda p: re.search(r"voies? classiques?|mieux class", p, re.I),
    "N6": lambda p: re.search(r"seul cas", p, re.I),
    "N7": lambda p: re.search(r"étoil", p, re.I) and re.search(r"\b(ensuite|après|passer|accéder|entrer|admis)\b", p, re.I),
}


def phrases(texte):
    corps = re.split(r"\n\s*Sources\s*:", texte or "")[0]
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+|\n+", corps) if x.strip()]


compte = defaultdict(lambda: defaultdict(set))        # famille -> question -> {passe.tour}
relevés = []
tours = defaultdict(int)
for f in sys.argv[1:]:
    d = json.load(open(f, encoding="utf-8"))
    for c in d["conversations"]:
        if c["id"] not in QUESTIONS:
            continue
        for t in c["tours"]:
            cle = f"p{d.get('passe')}.{c['id']}.{t['message']}"
            tours[c["id"]] += 1
            for p in phrases(t.get("reponse_rendue")):
                for fam, test in FAMILLES.items():
                    if test(p):
                        compte[fam][c["id"]].add(cle)
                        relevés.append((fam, cle, p))
print("tours lus par question :", dict(tours))
for fam in FAMILLES:
    print(fam, {q: len(v) for q, v in sorted(compte[fam].items())})
print()
for fam, cle, p in relevés:
    print(f"{fam} {cle} : {p[:260]}")
