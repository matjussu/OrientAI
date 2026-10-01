"""Trames SSE v1.1 des tours réels d'un run, rejouées par la vraie route sur la vraie base, 0 appel API.

    python docs/forme/mesures/trames_rejeu.py --tag 2026-10-01_v2f/palier0

Pour chaque tour joué (fichiers `<version>__<banc>.jsonl` du dossier), une doublure du pipeline rend ce que le
pipeline a rendu (texte affiché, trace, étapes avant et après chaque outil) et la route de prod construit les trames :
`sources`, `formations`, `token`, `done.verification`. Sortie : `<dossier>/trames_v11.jsonl`, une ligne par tour
`{id, turn, banc, trames: [...]}`. Elle sert à deux choses (CONTRAT-forme-lotB 8.6, gate du palier 0) :
- le front valide chaque trame avec son propre schéma (zod) ;
- le front rejoue ces trames dans l'interface locale pour les captures (verify-kit), sans appel au modèle.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
os.environ.pop("ORIENTIA_SABOTAGE_PROD", None)
os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
os.environ.pop("ORIENTIA_API_KEY", None)

from fastapi.testclient import TestClient  # noqa: E402

from src.api import server  # noqa: E402
from src.api import v2 as sv2  # noqa: E402
from src.v2.conversations import Memoire  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

R = RACINE / "results/multiversion"


class Releve:
    def par_modele(self):
        return {}


class ClientFaux:
    def nouveau_releve(self):
        return Releve()


class PipelineRejeu:
    """Rend le tour enregistré ; les étapes sont rejouées depuis `etapes_detail` de la trace."""

    def __init__(self, rec: dict):
        self.rec = rec

    def repondre(self, message, etat, on_etape=None):
        t = self.rec["trace"]
        for e in t.get("etapes_detail") or []:
            on_etape({"moment": "debut", "n": e["n"], "outil": e["outil"], "texte": e["texte"]})
            on_etape({"moment": "fin", "n": e["n"], "trouve": e.get("trouve"), "erreur": e.get("erreur"),
                      "texte": e.get("texte_fin") or ""})
        sources = {}
        for c in (t.get("verification_finale") or {}).get("adosses") or []:
            for p in c["porteurs"]:
                sources.setdefault((p["id"], p["source_id"]), {"id": p["id"], "source_id": p["source_id"]})
        return {"reponse": self.rec["answer"], "sources": list(sources.values()), "trace": t}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="dossier sous results/multiversion/, ex. 2026-10-01_v2f/palier0")
    a = ap.parse_args()
    dossier = R / a.tag
    outils = Outils(conversation=True)
    sortie = dossier / "trames_v11.jsonl"
    n = 0
    with sortie.open("w", encoding="utf-8") as fh:
        for f in sorted(dossier.glob("*__*.jsonl")):
            for ligne in f.read_text(encoding="utf-8").splitlines():
                rec = json.loads(ligne)
                if rec.get("error") or not rec.get("trace"):
                    continue
                server._rate_buckets.clear()
                server._v2 = sv2.ServiceV2(outils=outils, fabriquer=lambda rec=rec: (ClientFaux(), PipelineRejeu(rec)),
                                           memoire=Memoire(), empreinte={})
                r = TestClient(server.app).post("/v2/answer/stream", json={
                    "question": rec["question"], "conversation_id": f"rejeu-{rec['id']}-{rec['turn']}".replace(".", "-")})
                trames = [json.loads(b[len("data: "):]) for b in r.text.split("\n\n") if b.startswith("data: ")]
                fh.write(json.dumps({"id": rec["id"], "turn": rec["turn"], "banc": f.stem.split("__")[1],
                                     "question": rec["question"], "trames": trames}, ensure_ascii=False) + "\n")
                n += 1
    print(f"{n} tours -> {sortie.relative_to(RACINE)}")


if __name__ == "__main__":
    main()
