"""Preuve hors ligne (0 USD) : le SDK de la prod lit-il le même objet depuis la réponse sans flux et depuis le flux
rassemblé ? Compare la forme (clés, types, sortes de morceaux), le texte étant différent d'un appel à l'autre."""
import json, sys, pathlib
import httpx
from mistralai.client import Mistral
sys.path.insert(0, '/home/matteo_linux/projets/OrientIA-wt-vitesse2')
from src.eval.multiversion.comptage import detail_appel
B = pathlib.Path(sys.argv[1])

def rassembler(morceaux):
    tete = next((m for m in morceaux if m.get("choices") is not None), {})
    pense, texte, outils, fin, usage = [], [], {}, None, None
    for m in morceaux:
        usage = m.get("usage") or usage
        for ch in m.get("choices") or []:
            fin = ch.get("finish_reason") or fin
            d = ch.get("delta") or {}
            c = d.get("content")
            if isinstance(c, str):
                texte.append(c)
            elif isinstance(c, list):
                for p in c:
                    if p.get("type") == "thinking":
                        pense += [x.get("text", "") for x in p.get("thinking") or [] if x.get("type") == "text"]
                    elif p.get("type") == "text":
                        texte.append(p.get("text") or "")
            for i, tc in enumerate(d.get("tool_calls") or []):
                k = tc.get("index", i)
                a = outils.setdefault(k, {"id": None, "type": "function", "function": {"name": None, "arguments": ""}, "index": k})
                a["id"] = tc.get("id") or a["id"]
                f = tc.get("function") or {}
                a["function"]["name"] = f.get("name") or a["function"]["name"]
                if isinstance(f.get("arguments"), str):
                    a["function"]["arguments"] += f["arguments"]
    contenu = ([{"type": "thinking", "thinking": [{"type": "text", "text": "".join(pense)}], "closed": True}] if pense else []) \
        + ([{"type": "text", "text": "".join(texte)}] if "".join(texte) else [])
    return {"id": tete.get("id"), "created": tete.get("created"), "model": tete.get("model"), "usage": usage,
            "object": "chat.completion",
            "choices": [{"index": 0, "finish_reason": fin, "message": {"role": "assistant",
                         "tool_calls": [outils[k] for k in sorted(outils)] or None, "content": contenu or None}}]}

def par_sdk(corps: bytes):
    t = httpx.MockTransport(lambda req: httpx.Response(200, headers={"content-type": "application/json"}, content=corps))
    return Mistral(api_key="x", server_url="https://api.eu.mistral.ai", client=httpx.Client(transport=t)).chat.complete(
        model="zai-glm-5-3", messages=[{"role": "user", "content": "x"}])

def forme(o):
    if isinstance(o, dict): return {k: forme(v) for k, v in o.items()}
    if isinstance(o, list): return [forme(x) for x in o]
    return type(o).__name__

ok = True
for nom in ("outil", "texte"):
    a = par_sdk((B / f"{nom}_sans_flux.json").read_bytes())
    ms = [json.loads(l[5:]) for l in (B / f"{nom}_flux.sse").read_text().splitlines() if l.startswith("data:") and l[5:].strip() != "[DONE]"]
    b = par_sdk(json.dumps(rassembler(ms)).encode())
    fa, fb = forme(a.model_dump()), forme(b.model_dump())
    meme = fa == fb
    ok &= meme
    print(f"== {nom} : forme SDK identique : {meme}")
    if not meme:
        print("  sans flux", json.dumps(fa)[:800]); print("  flux     ", json.dumps(fb)[:800])
    print("  types content :", type(a.choices[0].message.content).__name__, [type(p).__name__ for p in a.choices[0].message.content or []],
          "|", [type(p).__name__ for p in b.choices[0].message.content or []])
    print("  tool_calls :", [(t.function.name, t.function.arguments, type(t.function.arguments).__name__) for t in a.choices[0].message.tool_calls or []],
          "|", [(t.function.name, t.function.arguments, type(t.function.arguments).__name__) for t in b.choices[0].message.tool_calls or []])
    da, db = detail_appel(a), detail_appel(b)
    print("  detail_appel :", da, "|", db, "cles identiques", da.keys() == db.keys() and all((da[k] is None) == (db[k] is None) for k in da))
    ok &= da.keys() == db.keys() and all((da[k] is None) == (db[k] is None) for k in da)
print("VERDICT", "VERT" if ok else "ROUGE")
