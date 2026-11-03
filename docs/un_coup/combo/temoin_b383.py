"""Témoin de B383 (avenant 14101, règle 9) : le plan réel de V-INF-20.0 l4 du 02/11 (6 recherches), joué sur la VERSION FAUTIVE (pipeline.py de
72bf4a26, lu par `git show`, hors de l'arbre) puis sur la version corrigée. Aucun appel d'API. La doublure rejoue Large 4 tel que mesuré : quand la
consigne lui promet une recherche, il appelle des outils même non déclarés, et recommence à la relance (journal du 02/11) ; avec NOTE_FIN, il écrit
(sonde du 02/11, `docs/un_coup/modeles/REGLE.md`, section 2).
Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/combo/temoin_b383.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
sys.path.insert(0, str(Path(__file__).parent))

from src.eval.multiversion import comptage  # noqa: E402
from src.un_coup import eclaireur_modeles as em, pipeline as corrige  # noqa: E402
from src.v2.pipeline import EtatConversation, Pipeline  # noqa: E402
from temoin_version_fautive import version_fautive  # noqa: E402
from tests.test_v2 import FiltreFaux, _msg  # noqa: E402
from tests.un_coup.test_eclaireur_modeles import CerveauFaux  # noqa: E402
from tests.un_coup.test_pipeline_un_coup import OutilsTrouve  # noqa: E402


class Large4:
    def __init__(self, plan, module):
        self.plan, self.fin, self.demandes, self.chat, self.embeddings = plan, module.consigne(module.NOTE_FIN), [], self, object()

    def complete(self, **kw):
        self.demandes.append(kw)
        if len(self.demandes) == 1:
            r = _msg(appels=self.plan)
        elif kw["messages"][-1].get("content") == self.fin:
            r = _msg("Réponse de Large 4.")
        else:
            r = _msg(appels=[("chercher_formations", {"intitule_contient": "encore"})])
        r.model, r.usage = kw["model"], SimpleNamespace(prompt_tokens=1000, completion_tokens=100)
        return r


def jouer(module, plan, question):
    comptage.REFUS = comptage.RegistreRefus()
    brain, sdk = CerveauFaux(), Large4(plan, module)
    client = em.ClientModeles(brain, sdk)
    base = Pipeline(brain, outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM)
    client.nouveau_releve()
    p = module.PipelineUnCoup.depuis(base, modele_plan=em.LARGE, effort_plan="high", modele_redaction=em.LARGE, effort_redaction="high", client=client)
    r = p.repondre(question, EtatConversation())
    return {"appels": [a["role"] for a in r["trace"]["appels_modele"]], "reponse": r["reponse"], "secours": r["trace"].get("secours"),
            "recherches": sum(1 for o in r["trace"]["outils"] if o.get("execute"))}


def main() -> int:
    t = next(x for x in map(json.loads, (DEPOT / "results/un_coup/2026-11-02_modeles/tours.jsonl").read_text().splitlines()) if x["id"] == "V-INF-20.0" and x["bras"] == "l4")
    plan = [(o["nom"], o["arguments"]) for o in t["trace"]["outils"] if not o.get("par_le_code")][:6]
    assert not (t.get("reponse") or "").strip() and len(plan) == 6, "ce n'est plus le tour vide du 02/11 : le témoin ne prouverait rien"
    a, b = jouer(version_fautive(), plan, t["question"]), jouer(corrige, plan, t["question"])
    print("fautive", json.dumps(a, ensure_ascii=False))
    print("corrigée", json.dumps(b, ensure_ascii=False))
    temoins = {"fautive : réponse vide (rouge)": not a["reponse"].strip(), "corrigée : Large 4 écrit": b["reponse"] == "Réponse de Large 4.",
               "corrigée : un seul appel de rédaction": b["appels"] == ["plan", "redaction"]}
    for k, v in temoins.items():
        print("OK " if v else "NON", k)
    return 0 if all(temoins.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
