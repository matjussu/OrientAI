"""Essai à blanc de l'éclaireur du prototype A (ordre 2026-11-02-1500) : 0 USD, réseau coupé.

Tout est réel sauf le fournisseur : le service v2t (`demarrer()`, empreintes vérifiées), la base de prod, les outils, le
filtre remplacé par une doublure (il appelle Mistral), le client `ClientCerveau` et le SDK Scaleway avec son transport
en flux (`TransportFlux`). Sous ce transport, un faux serveur rend des réponses SSE écrites d'avance. On vérifie :
- que les demandes envoyées sont bien formées (le SDK valide les messages, dont les appels de lecture d'office écrits
  par le code) et portent le bon réglage de réflexion et la bonne liste d'outils, rôle par rôle ;
- que le lanceur (`src/un_coup/eclaireur.py`) écrit un tour complet pour chaque bras (contrôle d'artefacts 13779).

Lancement : `unshare -rn .venv/bin/python docs/un_coup/a_blanc/a_blanc.py` ; sortie : `a_blanc.txt` à côté.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path.insert(0, str(DEPOT))

import httpx  # noqa: E402

PLAN = [{"name": "mettre_a_jour_profil", "arguments": {"commune": "Clermont-Ferrand", "moyenne": 15}},
        {"name": "trouver_formation", "arguments": {"texte": "BUT informatique", "commune": "Aubière", "types": ["but"]}},
        {"name": "trouver_formation", "arguments": {"texte": "licence mathématiques informatique",
                                                    "commune": "Clermont-Ferrand", "types": ["licence"]}}]
TEXTE = ("Le BUT informatique d'Aubière [[psup:7596]] est sélectif. La licence de l'UCA [[psup:47455]] est une bonne "
         "piste pour aller en master.")


def sse(message: dict, fin: str) -> bytes:
    morceaux = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}}]},
                {"choices": [{"index": 0, "delta": {"reasoning_content": "je réfléchis"}}]}]
    if message.get("content"):
        morceaux.append({"choices": [{"index": 0, "delta": {"content": message["content"]}}]})
    for i, tc in enumerate(message.get("tool_calls") or []):
        morceaux.append({"choices": [{"index": 0, "delta": {"tool_calls": [
            {"index": i, "id": f"appel{i:04d}", "type": "function",
             "function": {"name": tc["name"], "arguments": json.dumps(tc["arguments"], ensure_ascii=False)}}]}}]})
    morceaux.append({"choices": [{"index": 0, "delta": {}, "finish_reason": fin}]})
    morceaux.append({"choices": [], "usage": {"prompt_tokens": 9000, "completion_tokens": 300, "total_tokens": 9300,
                                              "completion_tokens_details": {"reasoning_tokens": 200}}})
    tete = {"id": "x", "object": "chat.completion.chunk", "created": 1, "model": "glm-5.3"}
    return "".join(f"data: {json.dumps({**tete, **m}, ensure_ascii=False)}\n\n" for m in morceaux).encode() + \
        b"data: [DONE]\n\n"


class Serveur(httpx.BaseTransport):
    """Premier appel d'un tour (2 messages : système, élève) : le plan. Sinon : le texte."""

    def __init__(self):
        self.recues = []

    def handle_request(self, request):
        corps = json.loads(request.read())
        self.recues.append(corps)
        premier = sum(1 for m in corps["messages"] if m["role"] != "system") == 1
        msg = {"tool_calls": PLAN} if premier else {"content": TEXTE}
        return httpx.Response(200, headers={"content-type": "text/event-stream"},
                              content=sse(msg, "tool_calls" if premier else "stop"))


def main():
    os.environ.setdefault("MISTRAL_API_KEY", "a-blanc")
    os.environ["SCALEWAY_API_KEY"] = "a-blanc"
    from mistralai.client import Mistral

    from src.api import cerveau
    from src.api.flux_scaleway import TransportFlux
    from src.un_coup import eclaireur as ec
    from src.v2.pipeline import SERVEUR, TIMEOUT_MS
    from tests.test_v2 import FiltreFaux

    service, _, _ = ec.construire()
    serveur = Serveur()
    flux = TransportFlux(serveur)
    client = cerveau.ClientCerveau(Mistral(api_key="a-blanc", server_url=SERVEUR, timeout_ms=TIMEOUT_MS),
                                   Mistral(api_key="a-blanc", server_url=cerveau.SERVEUR_SCALEWAY, timeout_ms=TIMEOUT_MS,
                                           client=httpx.Client(transport=flux)), flux=flux)
    _, base = service.fabriquer()
    base.client, base.classifieur = client, FiltreFaux()
    from src.un_coup.pipeline import PipelineUnCoup
    bras = {"prod": base, "a1": PipelineUnCoup.depuis(base), "a2": PipelineUnCoup.depuis(base, effort_redaction="none")}
    q = [x for x in ec.questions() if x["id"] == "V-INF-01.0"]
    lignes = []
    with tempfile.TemporaryDirectory() as d:
        bilan = ec.jouer(client, bras, q, Path(d), log=lignes.append)
        tours = [json.loads(x) for x in (Path(d) / "tours.jsonl").read_text().splitlines()]
    lignes.append("")
    k = 0
    for t in tours:
        n = len(t["appels"])
        demandes = serveur.recues[k:k + n]
        k += n
        lignes.append(f"{t['bras']} : {n} appels, manques {ec.manques(t)}, premier mot {t['premier_mot_s']}, "
                      f"lectures d'office {(t['trace'].get('un_coup') or {}).get('lectures_office')}")
        for a, dm in zip(t["appels"], demandes):
            lecture = [m for m in dm["messages"] if m["role"] == "assistant" and any(
                (tc.get("id") or "").startswith("lecture") for tc in m.get("tool_calls") or [])]
            lignes.append(f"   {a.get('role') or '-':24} outils {'oui' if dm.get('tools') else 'non'}, "
                          f"reasoning_effort {dm.get('reasoning_effort')!r}, {len(dm['messages'])} messages, "
                          f"lecture d'office dans la demande : {len(lecture)}, premier_texte_s {a.get('premier_texte_s')}")
        lignes.append(f"   texte avant désignation : {t['reponse_designee'][:120]!r}")
        lignes.append(f"   valeurs {len(t['valeurs'])}, ids_rendus {len(t['ids_rendus'])}, ids_lus {t['ids_lus']}")
    lignes.append("")
    lignes.append(json.dumps({k: bilan[k] for k in ("tours_joues", "arret", "pannes", "depense_usd")}, ensure_ascii=False))
    (ICI / "a_blanc.txt").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
