"""Témoin réel en PROD après la mise en prod de v1.1-fiches (ordre 2026-10-13-1117 ; Jarvis : un seul tour,
discriminant sur M2, le sigle seul ; garde 0,10 USD). Forme reprise de `../2026-10-13-b72-prod-temoins/jouer.py`.

    cd ~/projets/OrientIA && railway run python <worktree>/results/demo/2026-10-13-fiches-prod-temoins/jouer.py

Verdict, sur la trame `formations` (fiches désignées, `src/api/forme.py`) et le texte :
- VERT : psup:7044 ou psup:7089 (licences MIASHS de l'Université de Lille, introuvables par le sigle avant B75) désignée ;
- ROUGE : la réponse nie l'existence d'une MIASHS à Lille, ou le tour n'a pas de `done` ;
- NON CONCLUANT : ni l'un ni l'autre.
Arrêts : avant le tour, si le bloc `v2` de `/health` diffère d'une clé de `docs/prod/empreintes_attendues.json`, ou si
la garde (0 + MARGE_USD) dépasse PLAFOND_USD. Le `cout_usd` de `done` est au tarif plein.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.10
MARGE_USD = 0.10
ATTENDU = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
QUESTION = "la licence MIASHS à Lille, c'est sélectif ?"
ATTENDUES = {"psup:7044", "psup:7089"}
NEGATION = re.compile(r"(je n'ai pas trouvé|je ne trouve pas|aucune?|n'existe pas|il n'y a pas)", re.I)


def designees(ev: list[dict]) -> list[str]:
    return [f["id"] for e in ev if e.get("type") == "formations" for b in e.get("blocs") or []
            for f in b.get("formations") or []]


def verdict(ids: list[str], texte: str, fin: dict) -> tuple[str, list[str]]:
    if not fin:
        return "ROUGE", ["tour sans done"]
    phrases = re.split(r"(?<=[.!?\n])\s+", texte)
    nie = [p.strip()[:200] for p in phrases if "miashs" in p.lower() and NEGATION.search(p)]
    if set(ids) & ATTENDUES:
        return "VERT", nie
    if nie:
        return "ROUGE", [f"absence affirmée : {p!r}" for p in nie]
    return "NON CONCLUANT", []


def main() -> int:
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    sortie = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD}
    with httpx.Client() as client:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = {k: {"attendu": v, "servi": (sortie["health_avant"] or {}).get(k)} for k, v in ATTENDU.items()
                  if (sortie["health_avant"] or {}).get(k) != v}
        if ecarts or 0 + MARGE_USD > PLAFOND_USD:
            sortie["arret"] = f"arrêt avant le tour : écarts {ecarts}"
            print(sortie["arret"])
            (ICI / "reponses.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
            return 1
        res = lire_flux(client, URL, cle, QUESTION, f"prod-fiches-miashs-{uuid.uuid4().hex[:8]}", [])
        ev = res.get("evenements") or []
        fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
        texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
        ids = designees(ev)
        v, motifs = verdict(ids, texte, fin)
        sortie["tour"] = {"question": QUESTION, "statut": res.get("statut"), "latence_s": res.get("latence_s"),
                          "cout_usd": fin.get("cout_usd"), "designees": ids, "verdict": v, "motifs": motifs,
                          "evenements": ev}
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    sortie["fin"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (ICI / "reponses.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{res.get('statut')} {fin.get('cout_usd')} USD {v} {motifs} {len(ids)} fiche(s) : {ids[:12]}")
    return 0 if v == "VERT" else 1


if __name__ == "__main__":
    sys.exit(main())
