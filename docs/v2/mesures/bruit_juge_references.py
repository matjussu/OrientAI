"""Bruit du juge sur la note « références » : les MÊMES réponses du lot C (v2c, 79 tours, cartes S) jugées deux fois,
le 26/09 et le 12/10 (passe de la recette v2i). Lecture seule. Mesure le bruit du juge seul, pas celui de la
génération (aucun banc n'a joué deux fois la même version sur le vertical).
Usage : python docs/v2/mesures/bruit_juge_references.py"""
import json
import statistics as st
from pathlib import Path

R = Path(__file__).resolve().parents[3] / "results/multiversion"


def notes(fichier, version):
    out = {}
    for l in fichier.read_text(encoding="utf-8").splitlines():
        v = json.loads(l)
        if v.get("version") == version and v.get("banc", "vertical") == "vertical":
            out[(v["id"], v["turn"])] = v
    return out


a = notes(R / "2026-09-26_v2c/judge_v2/verdicts.jsonl", "v2c")
b = notes(R / "2026-10-12_recette_v2i/judge_v2/verdicts.jsonl", "v2c")
com = sorted(set(a) & set(b))
print(f"tours jugés deux fois : {len(com)}")
for k in ("references", "comprehension", "expression", "couverture"):
    ma, mb = st.mean(a[t][k] for t in com), st.mean(b[t][k] for t in com)
    diff = [b[t][k] - a[t][k] for t in com]
    print(f"  {k:13s} 26/09 {ma:.3f}  12/10 {mb:.3f}  écart des moyennes {mb - ma:+.3f}  tours changés "
          f"{sum(d != 0 for d in diff)}/{len(com)}")

# Bruit tour à tour sur un écart de moyennes entre deux lots de réponses jugés dans la même passe : chaque tour jugé
# deux fois porte deux tirages du bruit, donc var(écart d'un tour) = 2 s² ; l'écart des moyennes de deux lots
# indépendants de 79 tours a pour écart type sqrt(2 s² / 79) = sd(écarts) / sqrt(79).
d = [b[t]["references"] - a[t]["references"] for t in com]
se = st.pstdev(d) / len(com) ** 0.5
print(f"références : écart type des écarts tour à tour {st.pstdev(d):.3f} ; écart type estimé d'un écart de moyennes "
      f"v2j - v2i jugées dans la même passe : {se:.3f} (2 écarts types : {2 * se:.3f}). Bruit de génération : non mesuré.")
