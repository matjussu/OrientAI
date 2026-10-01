"""Fermeture statique des imports src.* depuis src/api/server.py, y compris les imports
dans les fonctions (chemins servis à la requête, pas seulement le démarrage).
Usage (01/10/2026) : .venv/bin/python docs/prod/mesures/g14_2026-10-01/closure.py . src.api.server"""
import ast, sys, pathlib, re, json
ROOT = pathlib.Path(sys.argv[1]); entry = sys.argv[2]
CIBLES = ["ANTHROPIC_API_KEY","OPENAI_API_KEY","ONISEP_APP_ID","ONISEP_EMAIL","ONISEP_PASSWORD","ONISEP_USERNAME","AI_GATEWAY_API_KEY"]
TEMOIN = "MISTRAL_API_KEY"
def resolve(mod):
    p = ROOT / pathlib.Path(*mod.split("."))
    for c in (p.with_suffix(".py"), p / "__init__.py"):
        if c.exists(): return c
def parents(mod):
    parts = mod.split("."); return [".".join(parts[:i]) for i in range(1,len(parts))]
seen, todo, ext = {}, [entry], set()
while todo:
    m = todo.pop()
    if m in seen: continue
    f = resolve(m)
    if not f: continue
    seen[m] = f
    for pm in parents(m): todo.append(pm)
    tree = ast.parse(f.read_text())
    pkg = m if f.name == "__init__.py" else m.rsplit(".",1)[0]
    for n in ast.walk(tree):
        names = []
        if isinstance(n, ast.Import): names = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            base = n.module or ""
            if n.level:
                b = pkg.split(".");  b = b[:len(b)-(n.level-1)]
                base = ".".join(b + ([base] if base else []))
            names = [base] + [f"{base}.{a.name}" for a in n.names]
        for nm in names:
            if nm.split(".")[0] == "src": todo.append(nm)
            elif nm: ext.add(nm.split(".")[0])
print("modules src atteints:", len(seen))
print("paquets externes importes:", " ".join(sorted(ext)))
hits = {}
for m,f in sorted(seen.items()):
    t = f.read_text()
    for k in CIBLES + [TEMOIN, "load_config", "src.config", "from src import config"]:
        if k in t: hits.setdefault(k, []).append(m)
    for pat in [r"environ\[\s*[a-z_]", r"getenv\(\s*[a-z_]", r"environ\.get\(\s*[a-z_]"]:
        if re.search(pat, t): hits.setdefault("lecture_dynamique:"+pat, []).append(m)
print(json.dumps(hits, indent=1, ensure_ascii=False))
