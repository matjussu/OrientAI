"""B47 (correctif B2) : pour chaque phrase des réponses archivées (results/**, champs de réponse, brouillons, phrases retirées), les
effectifs que lit `chiffres` du code chargé (racine en argument). Sortie : {phrase: [valeurs effectif]}, plus le lot à part.

    python -I b47_effectifs_archives.py <racine_code> <depot> > sortie.json
"""
import glob, json, re, sys
racine, depot = sys.argv[1:3]
sys.path.insert(0, racine)
from src.v2 import verificateur as vf      # noqa: E402
assert vf.__file__.startswith(racine), vf.__file__
CHAMPS = ("reponse_brute", "reponse_rendue", "reponse")
LOT = "2026-10-10-pass-las-eclaireur"
out = {"code": vf.__file__, "hors_lot": {}, "lot": {}, "reponses": {"hors_lot": 0, "lot": 0}, "fichiers": 0}

def phrases(t):
    return [p.strip() for l in t.splitlines() for p in re.split(r"(?<=[.!?])\s+", l) if p.strip()]

def noter(textes, cle):
    for t in textes:
        for p in phrases(t):
            if p not in out[cle]:
                out[cle][p] = sorted(c.value for c in vf.chiffres(p) if c.unit == "effectif")

def marcher(x, cle):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in CHAMPS and isinstance(v, str):
                out["reponses"][cle] += 1; noter([v], cle)
            elif k in ("brouillons", "phrases_retirees") and isinstance(v, list):
                noter([s for s in v if isinstance(s, str)], cle)
            else:
                marcher(v, cle)
    elif isinstance(x, list):
        for v in x:
            marcher(v, cle)

for f in sorted(glob.glob(f"{depot}/results/**/*.json", recursive=True)):
    try:
        d = json.load(open(f, encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        continue
    out["fichiers"] += 1
    marcher(d, "lot" if LOT in f else "hors_lot")
json.dump(out, sys.stdout, ensure_ascii=False)
