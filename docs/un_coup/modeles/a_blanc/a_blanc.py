"""Essai à blanc de l'essai d'autres modèles (ordre 2026-11-02-1825) : 0 USD, réseau coupé.

Tout est réel sauf les fournisseurs et le filtre : service v2t (empreintes vérifiées), base, outils, SDK, transport en flux,
`ClientCerveau`, `ClientModeles`, lanceur. Les faux serveurs rendent le format relevé par la sonde du 02/11
(`docs/un_coup/modeles/sondes/`) : blocs `thinking` en liste, appels d'outils en fragments chez Flash. Le faux serveur Mistral
refuse en 422 un id d'appel d'outil hors de la forme à 9 caractères, et Scaleway rend des ids qui n'ont pas cette forme.

Lancement : `unshare -rn .venv/bin/python docs/un_coup/modeles/a_blanc/a_blanc.py` ; sortie : `a_blanc.txt` à côté.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))

import httpx  # noqa: E402

PLAN = [{"name": "mettre_a_jour_profil", "arguments": {"commune": "Clermont-Ferrand", "moyenne": 15}},
        {"name": "trouver_formation", "arguments": {"texte": "BUT informatique", "commune": "Aubière", "types": ["but"]}},
        {"name": "trouver_formation", "arguments": {"texte": "licence mathématiques informatique",
                                                    "commune": "Clermont-Ferrand", "types": ["licence"]}}]
RELANCE = [{"name": "chercher_formations", "arguments": {"texte": "informatique", "commune": "Clermont-Ferrand"}}]
TEXTE = ("Le BUT informatique d'Aubière [[psup:7596]] est sélectif. La licence de l'UCA [[psup:47455]] est une bonne "
         "piste pour aller en master.")


def flux_scaleway(appels, texte, modele):
    m = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}}]},
         {"choices": [{"index": 0, "delta": {"reasoning_content": "je réfléchis"}}]}]
    if texte:
        m.append({"choices": [{"index": 0, "delta": {"content": texte}}]})
    for i, tc in enumerate(appels):
        m.append({"choices": [{"index": 0, "delta": {"tool_calls": [
            {"index": i, "id": f"chatcmpl-tool-{i:04d}", "type": "function",
             "function": {"name": tc["name"], "arguments": json.dumps(tc["arguments"], ensure_ascii=False)}}]}}]})
    m.append({"choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls" if appels else "stop"}]})
    m.append({"choices": [], "usage": {"prompt_tokens": 9000, "completion_tokens": 300, "total_tokens": 9300,
                                       "completion_tokens_details": {"reasoning_tokens": 200}}})
    return m


def flux_mistral(appels, texte, modele):
    m = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": ""}}]},
         {"choices": [{"index": 0, "delta": {"content": [{"type": "thinking", "closed": False,
                                                          "thinking": [{"type": "text", "text": "je réfléchis"}]}]}}]}]
    if texte:
        moitie = len(texte) // 2
        m.append({"choices": [{"index": 0, "delta": {"content": texte[:moitie]}}]})
        m.append({"choices": [{"index": 0, "delta": {"content": [{"type": "text", "text": texte[moitie:]}]}}]})
    for i, tc in enumerate(appels):
        args = json.dumps(tc["arguments"], ensure_ascii=False)
        if modele == "zai-glm-5-3-flash":      # en fragments, comme à la sonde
            m.append({"choices": [{"index": 0, "delta": {"tool_calls": [
                {"index": i, "id": f"flash{i:04d}", "type": "function", "function": {"name": tc["name"], "arguments": ""}}]}}]})
            for k in range(0, len(args), 12):
                m.append({"choices": [{"index": 0, "delta": {"tool_calls": [
                    {"index": i, "function": {"arguments": args[k:k + 12]}}]}}]})
        else:
            m.append({"choices": [{"index": 0, "delta": {"tool_calls": [
                {"index": i, "id": f"large{i:04d}", "type": "function", "function": {"name": tc["name"], "arguments": args}}]}}]})
    m.append({"choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls" if appels else "stop"}],
              "usage": {"prompt_tokens": 9000, "completion_tokens": 300, "total_tokens": 9300,
                        "prompt_tokens_details": {"cached_tokens": 4000},
                        "completion_tokens_details": {"reasoning_tokens": 200}}})
    return m


class Serveur(httpx.BaseTransport):
    def __init__(self, format_, id_strict=False):
        self.format, self.id_strict, self.recues = format_, id_strict, []

    def handle_request(self, request):
        corps = json.loads(request.read())
        self.recues.append(corps)
        if self.id_strict:
            ids = [tc["id"] for m in corps["messages"] for tc in m.get("tool_calls") or []]
            ids += [m["tool_call_id"] for m in corps["messages"] if m.get("tool_call_id")]
            faux = [i for i in ids if not re.match(r"^[a-zA-Z0-9]{9}$", i)]
            if faux:
                return httpx.Response(422, json={"object": "error", "message": f"Tool call id invalide : {faux[:2]}",
                                                 "type": "invalid_request", "code": 3280}, request=request)
        modele = corps["model"]
        non_systeme = [m for m in corps["messages"] if m["role"] != "system"]
        if len(non_systeme) == 1:
            appels, texte = PLAN, None
        elif modele == "mistral-large-4" and corps.get("tools"):     # Large 4 relance, comme aux 3 essais de la sonde
            appels, texte = RELANCE, None
        else:
            appels, texte = [], TEXTE
        tete = {"id": "x", "object": "chat.completion.chunk", "created": 1, "model": modele}
        corps_sse = "".join(f"data: {json.dumps({**tete, **m}, ensure_ascii=False)}\n\n"
                            for m in self.format(appels, texte, modele)).encode() + b"data: [DONE]\n\n"
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=corps_sse, request=request)


def main():
    os.environ.setdefault("MISTRAL_API_KEY", "a-blanc")
    os.environ["SCALEWAY_API_KEY"] = "a-blanc"
    from mistralai.client import Mistral

    from src.api import cerveau
    from src.api.flux_scaleway import TransportFlux
    from src.un_coup import eclaireur as ec
    from src.un_coup import eclaireur_modeles as em
    from src.v2.pipeline import SERVEUR, TIMEOUT_MS
    from tests.test_v2 import FiltreFaux

    service, _, _ = ec.construire()
    s_scaleway, s_mistral = Serveur(flux_scaleway), Serveur(flux_mistral, id_strict=True)
    f_scaleway = TransportFlux(s_scaleway)
    client = cerveau.ClientCerveau(Mistral(api_key="a-blanc", server_url=SERVEUR, timeout_ms=TIMEOUT_MS),
                                   Mistral(api_key="a-blanc", server_url=cerveau.SERVEUR_SCALEWAY, timeout_ms=TIMEOUT_MS,
                                           client=httpx.Client(transport=f_scaleway)), flux=f_scaleway)
    f_mistral = TransportFlux(s_mistral, silence_s=em.SILENCE_S, options_flux={})
    c = em.ClientModeles(client, Mistral(api_key="a-blanc", server_url=SERVEUR, timeout_ms=TIMEOUT_MS,
                                         client=httpx.Client(transport=f_mistral)), f_mistral)
    _, base = service.fabriquer()
    base.client, base.classifieur = client, FiltreFaux()
    noms = tuple(em.BRAS)
    bras = em.bras_modeles(base, c, noms)
    q = [x for x in ec.questions() if x["id"] == "V-INF-01.0"]
    lignes = []
    with tempfile.TemporaryDirectory() as d:
        bilan = ec.jouer(c, bras, q, Path(d), plafond=em.PLAFOND_USD, log=lignes.append, noms=noms,
                         cout_garde=em.cout_garde, arret_externe=em.refus_mistral)
        tours = [json.loads(x) for x in (Path(d) / "tours.jsonl").read_text().splitlines()]
    lignes.append("")
    for t in tours:
        lignes.append(f"{t['bras']} : {[(a.get('role'), a.get('modele_rendu'), a.get('fournisseur'), a.get('effort'), a.get('premier_texte_s') is not None) for a in t['appels']]}")
        lignes.append(f"   manques {ec.manques(t)}, erreur {t['erreur']}, premier mot {t['premier_mot_s']}, coût {t['cout_facture_usd']}, garde {em.cout_garde(t)}")
        lignes.append(f"   usage {t['usage']}")
        lignes.append(f"   texte : {t['reponse_designee'][:100]!r} ; lectures {(t['trace'].get('un_coup') or {}).get('lectures_office')}")
    lignes.append("")
    outils_finaux = [("outils" if d.get("tools") else "sans outils", d["model"], d.get("reasoning_effort")) for d in s_mistral.recues]
    lignes.append(f"demandes chez Mistral : {outils_finaux}")
    lignes.append(f"demandes chez Scaleway : {[(d['model'], d.get('reasoning_effort')) for d in s_scaleway.recues]}")
    lignes.append(f"stream_options envoyé à Mistral : {any('stream_options' in d for d in s_mistral.recues)}")
    lignes.append(json.dumps({k: bilan[k] for k in ("tours_joues", "arret", "pannes", "depense_usd")}, ensure_ascii=False))
    (ICI / "a_blanc.txt").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
