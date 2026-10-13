"""B72, portée stricte : garde une fiche gagnée par variante seulement si son intitulé contient la variante, ne contient
pas le mot d'origine, et contient tous les autres mots du motif (règle de chercher_formations). Retire les effets de
classement de trouver_formation. Les paires sont rangées à la main : FAUX (autre sens), ANGL (intitulé anglais).
usage : python -I stricte_b72.py <racine_depot> <base.sqlite> <portee.json> <sortie.json>"""
import collections
import json
import sys

racine, base, f_in, f_out = sys.argv[1:5]
sys.path.insert(0, racine)
from src.v2.outils import Outils, _contient, termes  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True)
R = json.load(open(f_in, encoding="utf-8"))
FAUX = {"informatique -> information", "economie -> econometrie", "electric -> electronique", "orthophon -> orthoptie",
        "orthophon -> orthoptiste", "universite -> universitaire"}
ANGL = {"informatique -> informatics", "economie -> economic", "economie -> economics", "cybersecurite -> cybersecurity"}


def classe(p):
    return "faux_sens" if p in FAUX else "anglais" if p in ANGL else "meme_sens"


def strict(fid, motif, w, v):
    t = o.par_id[fid]["intitule_norm"]
    if not _contient(t, v) or _contient(t, w):
        return False
    autres = [x for x in termes(motif) if not any(lec == [w] for lec in x)]
    return all(any(_contient(t, " ".join(lec)) for lec in terme) for terme in autres)


out = []
for r in R:
    g = {}
    for p, ids in r["gains"].items():
        w, v = p.split(" -> ")
        k = [i for i in ids if strict(i, r["motif"], w, v)]
        if k:
            g[p] = k
    out.append({**r, "gains": g})
json.dump(out, open(f_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for c in ("meme_sens", "anglais", "faux_sens"):
    for lieu in (True, False):
        rr = [r for r in out if r["lieu"] == lieu and any(classe(p) == c for p in r["gains"])]
        f = {i for r in rr for p, ids in r["gains"].items() if classe(p) == c for i in ids}
        print(f"{c:10s} lieu={lieu!s:5s} appels {len(rr):3d} occurrences {sum(r['occurrences'] for r in rr):4d} fiches {len(f)}")
P = collections.Counter((classe(p), p, r["lieu"]) for r in out for p in r["gains"])
for (c, p, lieu), n in sorted(P.items(), key=lambda x: (x[0][0], -x[1])):
    print(f"  {c:10s} lieu={lieu!s:5s} {n:3d}  {p}")
