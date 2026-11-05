"""Lance le vrai moteur pour la chaîne réelle. Lit seulement deux clés dans .env, ne les affiche jamais."""
import os, sys
from pathlib import Path
for ligne in Path(os.path.expanduser("~/projets/OrientIA/.env")).read_text(encoding="utf-8").splitlines():
    if ligne.startswith(("MISTRAL_API_KEY=", "SCALEWAY_API_KEY=")):
        k, v = ligne.split("=", 1)
        os.environ[k] = v.strip().strip('"').strip("'")
os.chdir(sys.argv[1])
sys.path.insert(0, sys.argv[1])
import uvicorn
uvicorn.run("src.api.server:app", host="127.0.0.1", port=int(sys.argv[2]), workers=1, log_level="info")
