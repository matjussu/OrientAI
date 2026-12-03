"""Sonde du chercheur rapide (REGLE.md) : appels directs à mistral-small-2603, hors du moteur.

    python3 -I sonde.py --a-sec      # construit les 44 requêtes, n'appelle rien, affiche leur taille
    python3 -I sonde.py              # appels payants, plafond 0,15 USD, écrit sonde.jsonl (refuse s'il existe)

Clé lue dans ~/projets/clairiere/moteur/.env par ce script, jamais affichée ni écrite.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from comparer import LOT_A  # noqa: E402

URL = "https://api.eu.mistral.ai/v1/chat/completions"
MODELE = "mistral-small-2603"
TEMPERATURE = 0.3                       # TEMPERATURE de src/v2/pipeline.py
PRIX = (0.15, 0.60)                     # USD par million, src/eval/battery/config.py
PLAFOND_USD = 0.15                      # go de Matteo, 16386
TIRAGES = 2
ROLE = ("Rôle de ce tour : tu choisis seulement les recherches. Tu n'écris pas la réponse : un autre modèle l'écrira "
        "avec ce que tu auras trouvé. Quand aucune autre recherche n'est utile, appelle l'outil fini.")
FINI = {"type": "function", "function": {
    "name": "fini",
    "description": ("Appelle cet outil quand aucune autre recherche n'est utile pour répondre : tu as ce qu'il faut, ou la "
                    "question n'en demande pas."),
    "parameters": {"type": "object", "properties": {}}}}


def requetes() -> list[dict]:
    d = json.loads((ICI / "entrees.json").read_text(encoding="utf-8"))
    par_id = {e["id"]: e for e in d["entrees"]}
    ordre = [f"n={n}" for n in LOT_A] + [e["id"] for e in d["entrees"] if e["lot"] == "B"]
    out = []
    for qid in ordre:
        e = par_id[qid]
        corps = {"model": MODELE, "temperature": TEMPERATURE, "tool_choice": "any",
                 "tools": d["catalogues"][e["catalogue_sha"]] + [FINI],
                 "messages": [{"role": "system", "content": d["systemes"][e["systeme_sha"]] + "\n\n" + ROLE},
                              *e["messages_apres_systeme"]]}
        for tirage in range(1, TIRAGES + 1):
            out.append({"lot": e["lot"], "id": qid, "tirage": tirage, "corps": corps})
    return out


def cle() -> str:
    for ligne in (Path.home() / "projets/clairiere/moteur/.env").read_text(encoding="utf-8").splitlines():
        if ligne.strip().startswith("MISTRAL_API_KEY="):
            return ligne.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("MISTRAL_API_KEY absente de .env")


def appeler(corps: dict, k: str) -> tuple[int, dict | str, float]:
    req = urllib.request.Request(URL, data=json.dumps(corps).encode("utf-8"), method="POST",
                                 headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json",
                                          "Accept": "application/json"})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            corps_rendu = json.loads(r.read().decode("utf-8"))
            return r.status, corps_rendu, time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:500], time.perf_counter() - t0
    except Exception as e:  # réseau
        return 0, f"{type(e).__name__}: {e}"[:500], time.perf_counter() - t0


def lire_reponse(r: dict) -> dict:
    ch = r["choices"][0]
    m = ch["message"]
    contenu = m.get("content")
    thinking = isinstance(contenu, list) and any(isinstance(c, dict) and c.get("type") == "thinking" for c in contenu)
    texte = contenu if isinstance(contenu, str) else json.dumps(contenu, ensure_ascii=False) if contenu else ""
    outils = []
    for tc in m.get("tool_calls") or []:
        f = tc["function"]
        a = f.get("arguments")
        try:
            a = json.loads(a) if isinstance(a, str) else (a or {})
        except json.JSONDecodeError:
            a = {"_illisible": a}
        outils.append({"nom": f["name"], "arguments": a})
    u = r.get("usage") or {}
    return {"model": r.get("model"), "finish_reason": ch.get("finish_reason"), "outils": outils, "texte": texte,
            "thinking": thinking, "usage": u}


def main():
    R = requetes()
    if "--a-sec" in sys.argv:
        for q in R[:: TIRAGES]:
            c = q["corps"]
            print(f"{q['lot']} {q['id']}: {len(json.dumps(c, ensure_ascii=False))} caractères, "
                  f"{len(c['tools'])} outils, {len(c['messages'])} messages")
        print(f"{len(R)} requêtes, aucun appel")
        return
    sortie = ICI / "sonde.jsonl"
    if sortie.exists():
        raise SystemExit("sonde.jsonl existe : la sonde a déjà tourné, rien n'est rejoué")
    k = cle()
    cumul, dernier, echecs = 0.0, 0.0, 0
    with sortie.open("w", encoding="utf-8") as f:
        f.write(json.dumps({"type": "debut", "heure": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "modele": MODELE,
                            "plafond_usd": PLAFOND_USD, "requetes": len(R)}, ensure_ascii=False) + "\n")
        for i, q in enumerate(R):
            if cumul + 1.2 * dernier > PLAFOND_USD:
                f.write(json.dumps({"type": "arret", "raison": "plafond", "cumul_usd": cumul, "fait": i}) + "\n")
                print(f"arrêt au plafond : {cumul:.4f} USD après {i} appels")
                return
            statut, r, duree = appeler(q["corps"], k)
            ligne = {"type": "appel", "lot": q["lot"], "id": q["id"], "tirage": q["tirage"], "statut": statut,
                     "duree_s": round(duree, 3), "ok": False, "cout_usd": 0.0}
            if statut == 200 and isinstance(r, dict):
                lu = lire_reponse(r)
                u = lu["usage"]
                cout = (u.get("prompt_tokens", 0) * PRIX[0] + u.get("completion_tokens", 0) * PRIX[1]) / 1e6
                ligne.update(lu, ok=True, cout_usd=round(cout, 6))
                dernier, echecs = cout, 0
            else:
                ligne["erreur"] = r
                echecs += 1
            cumul += ligne["cout_usd"]
            ligne["cumul_usd"] = round(cumul, 6)
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            f.flush()
            print(f"{i + 1}/{len(R)} {q['id']} t{q['tirage']} : {statut}, {duree:.2f} s, "
                  f"{len(ligne.get('outils', []))} outils, {cumul:.4f} USD")
            if i == 0:   # témoin d'instrument (REGLE.md, section 6)
                manque = []
                if statut != 200:
                    manque.append(f"statut {statut}")
                else:
                    if not str(ligne.get("model", "")).startswith(MODELE):
                        manque.append(f"modèle rendu {ligne.get('model')}")
                    if (ligne["usage"].get("prompt_tokens") or 0) < 5000:
                        manque.append(f"prompt_tokens {ligne['usage'].get('prompt_tokens')}")
                    if not ligne["outils"]:
                        manque.append("aucun appel d'outil")
                if manque:
                    f.write(json.dumps({"type": "arret", "raison": "temoin", "manque": manque}, ensure_ascii=False) + "\n")
                    print("TÉMOIN ROUGE, arrêt :", manque, "" if statut == 200 else r)
                    return
                print(f"témoin vert : {ligne['model']}, {ligne['usage']}")
            if echecs >= 3:
                f.write(json.dumps({"type": "arret", "raison": "3 échecs de suite", "cumul_usd": cumul}) + "\n")
                print("arrêt : 3 échecs de suite")
                return
        f.write(json.dumps({"type": "fin", "cumul_usd": cumul}) + "\n")
    print(f"fin : {cumul:.4f} USD")


if __name__ == "__main__":
    main()
