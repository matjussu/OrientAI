# Image Python 3.12-slim — léger (~150 MB base) suffit pour CPU-only FAISS.
# Build pour Railway Pro $20/mois (8 GB RAM target, single worker).
FROM python:3.12-slim

WORKDIR /app

# Deps OS minimales pour faiss-cpu / numpy / pandas (compilation)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Deps Python — copie séparée pour profiter du cache Docker
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock

# Code application
COPY src/ ./src/

# MIGRATION VOLUME — Approche A (ordre 2026-06-14-1501, 2026-06-14) : les INDEX FAISS
# (formations.index + 4 quad sub-indexes + manifest + golden_qa, ~412MB) vivent sur le
# VOLUME Railway DÉJÀ monté à /app/data/embeddings -> ils ne sont PLUS COPY dans l'image
# (sinon `railway up` baker ~410MB tape la limite Cloudflare 413). Mis à jour 1×
# (`railway volume files upload --overwrite`), plus jamais de 413 à l'upload.
#
# Le CORPUS (formations.json + golden_qa_meta.json, ~107MB) RESTE dans l'image : le
# volume ne couvre que /app/data/embeddings, pas /app/data/processed. railway up upload
# ~corpus seul ~35MB compressé -> sous la limite, plus de 413.
#
# Anti-shadow-mount : l'image ne COPY AUCUN data/embeddings -> rien à masquer sous le
# volume (le volume EST la seule source d'index). Le manifest quad se résout via
# parents[2]=/app + chemins relatifs (data/embeddings/...) = /app/data/embeddings = volume.
# Fail-fast au boot si index/corpus absent (_require_artifacts dans server.py).
# Ordre 2026-09-28-1525, lot 2 : formations.json (ignoré par git) n'est plus copié. Un build depuis GitHub ne l'a jamais
# eu (« /data/processed/formations.json: not found », journal du build b3c42a6b du 28/09) : il vit sur le volume, et
# ORIENTIA_FICHES_PATH pointe vers lui. golden_qa_meta.json, lui, est suivi par git.
COPY data/processed/golden_qa_meta.json ./data/processed/golden_qa_meta.json

# Cerveau v2 (docs/prod/CONTRAT-prod.md, 3.2) : le corpus de procédures (suivi, 6,5 Mo) et les prompts validés, que
# src/v2/prompt.py lit dans docs/cerveau/ avec leur sha256 figé. La base C (61 Mo, hors git) vit sur le volume
# (ORIENTIA_BASE_C_PATH), vérifiée par empreinte au démarrage (src/api/v2.py).
COPY data/procedures/ ./data/procedures/
COPY docs/cerveau/etape3/prompt_conseiller_v0.txt ./docs/cerveau/etape3/
COPY docs/cerveau/etape4/prompt_conseiller_v1.txt ./docs/cerveau/etape4/
COPY docs/cerveau/etape6/prompt_conseiller_v2.txt ./docs/cerveau/etape6/
COPY docs/cerveau/etape5/prompt_conseiller_v3.txt ./docs/cerveau/etape5/
COPY docs/cerveau/forme/prompt_conseiller_v4.txt ./docs/cerveau/forme/
COPY docs/cerveau/metiers/prompt_conseiller_v5.txt ./docs/cerveau/metiers/
COPY docs/cerveau/metiers/prompt_conseiller_v6.txt ./docs/cerveau/metiers/
COPY docs/cerveau/v2/prompt_conseiller_v7.txt ./docs/cerveau/v2/
COPY docs/cerveau/v2/prompt_conseiller_v7_1.txt ./docs/cerveau/v2/
COPY docs/cerveau/v2/prompt_conseiller_v8.txt ./docs/cerveau/v2/
COPY docs/cerveau/v2/prompt_conseiller_v10.txt ./docs/cerveau/v2/
COPY docs/cerveau/v2/prompt_conseiller_v11.txt ./docs/cerveau/v2/
COPY docs/cerveau/v2/prompt_conseiller_v12.txt ./docs/cerveau/v2/

# Railway injecte $PORT automatiquement
ENV PYTHONPATH=/app \
    PYTHONUNBUFFERED=1

COPY scripts/build_quad_subindexes.py ./scripts/build_quad_subindexes.py

EXPOSE 8000

# --workers 1 OBLIGATOIRE : la mémoire des conversations du v2 vit dans le processus (src/v2/conversations.py) ; deux
# workers ou deux instances la couperaient en deux sans erreur visible (CONTRAT-prod, 3.3). Garder numReplicas = 1.
CMD ["sh", "-c", "uvicorn src.api.server:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
