"""Sonde B685 (24/11, go de Jarvis, plafond 0,05 USD) : GLM 5.3 chez Mistral (point d'accès UE), même demande sans flux
(SDK de la prod) puis en flux brut SANS stream_options. Enregistre les corps bruts (JSON et SSE) pour les tests.
Clé : MISTRAL_API_KEY lue dans le fichier .env par ce script, jamais affichée ni écrite."""
import json, sys, time, pathlib
import httpx
from mistralai.client import Mistral

SORTIE = pathlib.Path(sys.argv[1]); SORTIE.mkdir(parents=True, exist_ok=True)
cle = next(l.split("=", 1)[1].strip().strip('"').strip("'") for l in open("/home/matteo_linux/projets/OrientIA/.env")
           if l.startswith("MISTRAL_API_KEY="))
SERVEUR, MODELE = "https://api.eu.mistral.ai", "zai-glm-5-3"
OUTIL = [{"type": "function", "function": {"name": "multiplier", "description": "Multiplie deux entiers.",
          "parameters": {"type": "object", "properties": {"a": {"type": "integer"}, "b": {"type": "integer"}},
                         "required": ["a", "b"]}}}]
MSGS = [{"role": "system", "content": "Utilise l'outil pour tout calcul. Réponds en une phrase."},
        {"role": "user", "content": "Combien font 17 fois 23 ?"}]
CAS = {"outil": {"tools": OUTIL, "tool_choice": "auto"},
       "texte": {}}


class Enregistreur(httpx.BaseTransport):
    def __init__(self): self.i, self.corps = httpx.HTTPTransport(), None
    def handle_request(self, req):
        r = self.i.handle_request(req); b = r.read(); self.corps = b
        h = [(k, v) for k, v in r.headers.multi_items() if k.lower() not in ("content-encoding", "content-length", "transfer-encoding")]
        return httpx.Response(r.status_code, headers=h, content=b, request=req)

rec = Enregistreur()
sdk = Mistral(api_key=cle, server_url=SERVEUR, timeout_ms=120000, client=httpx.Client(transport=rec))
usage_total = []
for nom, kw in CAS.items():
    msgs = MSGS if nom == "outil" else [{"role": "user", "content": "En une phrase : qu'est-ce qu'un BTS ?"}]
    # 1. sans flux, SDK de la prod
    t0 = time.time()
    r = sdk.chat.complete(model=MODELE, messages=msgs, temperature=0.3, max_tokens=2500, **kw)
    (SORTIE / f"{nom}_sans_flux.json").write_bytes(rec.corps)
    print(f"== {nom} sans flux {time.time()-t0:.1f}s fin={r.choices[0].finish_reason} usage={r.usage.prompt_tokens}/{r.usage.completion_tokens}")
    usage_total.append((r.usage.prompt_tokens, r.usage.completion_tokens))
    # 2. en flux brut, sans stream_options
    corps = {"model": MODELE, "messages": msgs, "temperature": 0.3, "max_tokens": 2500, "stream": True, **kw}
    t0, lignes, premier = time.time(), [], None
    with httpx.Client(timeout=httpx.Timeout(120, connect=10)) as c:
        with c.stream("POST", f"{SERVEUR}/v1/chat/completions", json=corps,
                      headers={"Authorization": f"Bearer {cle}", "Accept": "text/event-stream"}) as rs:
            print(f"   flux statut {rs.status_code} content-type {rs.headers.get('content-type')}")
            brut = b""
            for o in rs.iter_bytes():
                premier = premier or time.time() - t0
                brut += o
    (SORTIE / f"{nom}_flux.sse").write_bytes(brut)
    morceaux = [json.loads(l[5:]) for l in brut.decode().splitlines() if l.startswith("data:") and l[5:].strip() != "[DONE]"]
    us = [m["usage"] for m in morceaux if m.get("usage")]
    print(f"   flux {time.time()-t0:.1f}s premier octet {premier:.2f}s morceaux {len(morceaux)} [DONE] {b'[DONE]' in brut} usage {us[-1] if us else None}")
    if us: usage_total.append((us[-1]["prompt_tokens"], us[-1]["completion_tokens"]))
cout = sum(e * 1.4 + s * 4.4 for e, s in usage_total) / 1e6
print(f"== cout estime {cout:.4f} USD (plein tarif)")
