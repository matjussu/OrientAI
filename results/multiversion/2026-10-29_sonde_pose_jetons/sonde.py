"""Sonde de l'appel qui pose les jetons (REGLE.md de ce dossier, décision de Matteo 13790) : deux candidats chez
Scaleway sur les 6 mêmes réponses v8 (`entrees.json`), mesurés sur la durée, le coût et le taux de sorties rejetées par
le contrôle mot pour mot (`src/v2/pose_jetons.py`). Une réponse à la fois, l'ordre des candidats alterné.

Arrêts : après le 1er appel, si l'artefact attendu manque (sortie vide, usage absent, contrôle non joué ; règle de Matteo
13779) ; avant chaque appel, si le coût cumulé plus la borne d'un appel dépasse le plafond. Le coût est compté au tarif
de glm-5.3 pour les deux candidats (`src/eval/battery/config.py`) : une borne haute pour mistral-small, dont le tarif
chez Scaleway n'est pas dans le dépôt.
À lancer sous `railway run` (clé SCALEWAY_API_KEY de la prod), depuis la racine du worktree.
Usage : .venv/bin/python results/multiversion/2026-10-29_sonde_pose_jetons/sonde.py
"""
from __future__ import annotations

import json
import os
import statistics as st
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
from types import SimpleNamespace  # noqa: E402

import httpx  # noqa: E402
from mistralai.client import Mistral  # noqa: E402

from src.eval.battery.config import PRICES  # noqa: E402
from src.v2 import pose_jetons as pj  # noqa: E402

ICI = Path(__file__).resolve().parent
PLAFOND_USD = 0.30
BORNE_APPEL_USD = 0.06          # entrée 8 000 et sortie 4 000 jetons au tarif de glm-5.3 : au-dessus de tout appel prévu
CANDIDATS = [("glm-5.3", {"reasoning_effort": "low", "max_tokens": 4000}),
             ("mistral-small-3.2-24b-instruct-2506", {"temperature": 0.0, "max_tokens": 4000})]
PRIX_ENTREE, PRIX_SORTIE = PRICES["glm-5.3"]
SERVEUR = "https://api.scaleway.ai"
# Passage 1 (29/10) : glm-5.3 appelé par le SDK Mistral, qui jette `reasoning_effort="low"` sans erreur (B296) ; arrêt
# sur l'artefact au 1er appel (4 000 jetons de raisonnement, aucun texte). Sa dépense reste comptée dans le plafond.
DEJA_DEPENSE_USD = 0.030530


class ClientHTTP:
    """Client compatible OpenAI, en HTTP brut : le corps envoyé porte tous les réglages, `reasoning_effort` compris
    (B296). Rend la même forme que le SDK pour ce que `pose_jetons.poser` lit."""

    def __init__(self, cle: str, transport: httpx.BaseTransport | None = None):
        self.http = httpx.Client(base_url=SERVEUR, headers={"Authorization": f"Bearer {cle}"}, transport=transport)
        self.chat = self
        self.dernier_corps: dict | None = None

    def complete(self, model, messages, timeout_ms=90_000, **reglages):
        self.dernier_corps = {"model": model, "messages": messages, **reglages}
        r = self.http.post("/v1/chat/completions", json=self.dernier_corps, timeout=timeout_ms / 1000)
        r.raise_for_status()
        j = r.json()
        u = j["usage"]
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=j["choices"][0]["message"].get("content")))],
            usage=SimpleNamespace(prompt_tokens=u["prompt_tokens"], completion_tokens=u["completion_tokens"],
                                  completion_tokens_details=u.get("completion_tokens_details") or {}))


def temoin_corps() -> None:
    """Avant tout appel : le corps que ce client envoie porte bien `reasoning_effort: low` (B296)."""
    vu = {}

    def h(req):
        vu.update(json.loads(req.content))
        return httpx.Response(200, json={"choices": [{"message": {"content": "x"}}],
                                         "usage": {"prompt_tokens": 1, "completion_tokens": 1}})
    ClientHTTP("x", httpx.MockTransport(h)).complete("glm-5.3", [{"role": "user", "content": "q"}],
                                                     reasoning_effort="low", max_tokens=10)
    if vu.get("reasoning_effort") != "low":
        raise SystemExit(f"ARRÊT : le corps envoyé ne porte pas reasoning_effort=low ({vu})")


def cout(u) -> float:
    return (u.prompt_tokens * PRIX_ENTREE + u.completion_tokens * PRIX_SORTIE) / 1e6


def main() -> int:
    entrees = json.loads((ICI / "entrees.json").read_text(encoding="utf-8"))
    temoin_corps()
    clients = {"glm-5.3": ClientHTTP(os.environ["SCALEWAY_API_KEY"]),
               "mistral-small-3.2-24b-instruct-2506": Mistral(api_key=os.environ["SCALEWAY_API_KEY"], server_url=SERVEUR,
                                                              timeout_ms=90_000)}
    sortie = (ICI / "sonde.jsonl").open("a", encoding="utf-8")
    depense, premier = DEJA_DEPENSE_USD, True
    for i, e in enumerate(entrees):
        for modele, reglages in (CANDIDATS if i % 2 == 0 else CANDIDATS[::-1]):
            if depense + BORNE_APPEL_USD > PLAFOND_USD:
                print(f"ARRÊT : plafond ({depense:.4f} + {BORNE_APPEL_USD} > {PLAFOND_USD})")
                return 2
            ligne = {"tour": e["tour"], "modele": modele, "reglages": reglages}
            try:
                r = pj.poser(clients[modele], modele, e["reponse"], e["valeurs"], timeout_ms=90_000, **reglages)
            except Exception as exc:  # noqa: BLE001 - une panne est gardée et comptée
                ligne |= {"erreur": f"{type(exc).__name__}: {exc}"[:300]}
                sortie.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                sortie.flush()
                print(e["tour"], modele, "ERREUR", ligne["erreur"][:120])
                if premier:
                    print("ARRÊT : le 1er appel n'a pas rendu l'artefact attendu")
                    return 3
                continue
            u = r["reponse_sdk"].usage
            d = getattr(u, "completion_tokens_details", None)
            raisonnement = (d.get("reasoning_tokens") if isinstance(d, dict) else getattr(d, "reasoning_tokens", None))
            c = pj.controler(e["reponse"], r["sortie"], e["valeurs"], e["ids_rendus"])
            depense += cout(u)
            ligne |= {"secondes": r["secondes"], "entree": u.prompt_tokens, "sortie_jetons": u.completion_tokens,
                      "raisonnement": raisonnement, "cout_borne_usd": round(cout(u), 6), "ok": c["ok"],
                      "motif": c["motif"], "jetons_poses": len(c["paires"]),
                      "discordants": [{k: p[k] for k in ("jeton", "ecrit", "valeur")} for p in c["paires"]
                                      if not p["concorde"]],
                      "texte": r["sortie"]}
            sortie.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            sortie.flush()
            print(e["tour"], modele, f"{r['secondes']:.1f} s", u.prompt_tokens, u.completion_tokens, raisonnement,
                  "OK" if c["ok"] else f"REJET ({c['motif'][:80]})", f"{len(c['paires'])} jetons",
                  f"cumul {depense:.4f}")
            if premier:
                premier = False
                if not r["sortie"] or u.completion_tokens is None or "ok" not in c:
                    print("ARRÊT : le 1er appel n'a pas rendu l'artefact attendu")
                    return 3
    lignes = [json.loads(x) for x in (ICI / "sonde.jsonl").read_text(encoding="utf-8").splitlines()]
    for modele, _ in CANDIDATS:
        m = [x for x in lignes if x["modele"] == modele and "secondes" in x]
        if m:
            print(modele, "durée médiane", st.median(x["secondes"] for x in m), "rejets", sum(not x["ok"] for x in m),
                  "sur", len(m), "coût borne", round(sum(x["cout_borne_usd"] for x in m), 4))
    print("fini, dépense (borne)", round(depense, 6))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
