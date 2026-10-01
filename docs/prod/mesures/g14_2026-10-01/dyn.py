"""Modules réellement chargés par l'import du serveur (comme uvicorn), et lesquels contiennent les clés visées.
Usage (01/10/2026) : env -u ANTHROPIC_API_KEY -u OPENAI_API_KEY -u ONISEP_APP_ID -u ONISEP_EMAIL -u ONISEP_PASSWORD \
  -u ONISEP_USERNAME -u AI_GATEWAY_API_KEY PYTHONPATH=. .venv/bin/python docs/prod/mesures/g14_2026-10-01/dyn.py
La ligne `__mp_main__` du résultat est ce script lui-même (il contient la liste des clés). Contrôle positif : remplacer
l'import par `import src.api.server, src.config`, les clés doivent apparaître dans `src.config`."""
import sys, os, pathlib
avant = set(sys.modules)
import src.api.server  # import tel que le fait uvicorn (src.api.server:app)
charges = {n: m for n, m in sys.modules.items() if n not in avant}
CIBLES = ["ANTHROPIC_API_KEY","OPENAI_API_KEY","ONISEP_APP_ID","ONISEP_EMAIL","ONISEP_PASSWORD","ONISEP_USERNAME","AI_GATEWAY_API_KEY"]
fichiers = {}
for n, m in charges.items():
    f = getattr(m, "__file__", None)
    if f and f.endswith(".py"): fichiers[n] = pathlib.Path(f)
src_mods = sorted(n for n in fichiers if n == "src" or n.startswith("src."))
print("modules charges a l'import:", len(charges), "| fichiers .py:", len(fichiers), "| dont src.*:", len(src_mods))
print("anthropic charge:", any(n.split(".")[0]=="anthropic" for n in charges), "| openai charge:", any(n.split(".")[0]=="openai" for n in charges))
for k in CIBLES + ["MISTRAL_API_KEY"]:
    h = sorted(n for n, f in fichiers.items() if k in f.read_text(errors="replace"))
    print(k, "->", len(h), h[:8])
