"""D-3 : parmi les questions distinctes passées à `chercher_connaissance` dans les archives (results/**, hors éclaireur
PASS/LAS), celles que `sante.voie_demandee` lit comme PASS ou LAS, et qui reçoivent donc les règles de la chaîne.

    python -I d3_portee_archives.py <racine_code> > d3_portee_archives.json      (depuis le worktree)
"""
import glob, json, sys
sys.path.insert(0, sys.argv[1])
from src.v2 import sante as st      # noqa: E402

qs = {}


def marcher(x):
    if isinstance(x, dict):
        if x.get("nom") == "chercher_connaissance" and "arguments" in x:
            a = x["arguments"]
            try:
                a = json.loads(a) if isinstance(a, str) else a
            except json.JSONDecodeError:
                a = {}
            q = (a or {}).get("question")
            if q:
                qs[q] = qs.get(q, 0) + 1
        for v in x.values():
            marcher(v)
    elif isinstance(x, list):
        for v in x:
            marcher(v)


for f in sorted(glob.glob("results/**/*.json", recursive=True)):
    if "2026-10-10-pass-las-eclaireur" in f:
        continue
    try:
        marcher(json.load(open(f, encoding="utf-8")))
    except (json.JSONDecodeError, UnicodeDecodeError):
        pass
oui = {q: st.voie_demandee(q) for q in qs if st.voie_demandee(q)}
json.dump({"code": st.__file__, "questions_distinctes": len(qs), "lues_pass_las": len(oui), "liste": oui},
          sys.stdout, ensure_ascii=False, indent=1)
