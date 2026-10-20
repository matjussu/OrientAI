"""Banc éclaireur de la bascule du cerveau chez Scaleway (ordre 2026-10-20-1015, go de Matteo 13095).

Joue des questions par le chemin exact de la prod (`demarrer`, `lancer`, `flux` de `src/api/v2.py`, appels au modèle
sans flux), avec `ORIENTIA_CERVEAU=scaleway`, dans une copie jetable du code (git archive) qui porte la base de prod.
Relève, par tour : la trame `done` (latence, coût au tarif plein, fournisseur de chaque appel au cerveau), la ligne de
journal du tour, les trames reçues. Aucune clé n'est jamais écrite ni affichée : seules MISTRAL_API_KEY et
SCALEWAY_API_KEY sont lues dans le `.env` donné, par ce processus.

Usage :
    python eclaireur.py --moteur <copie> --env <.env> --sortie <fichier.jsonl> --questions Q1,Q2 \
        [--sabotage scaleway_en_panne] [--garde-usd 2.0]
Garde : avant chaque question, arrêt si le cumul des coûts (tarif plein, majorant) atteint --garde-usd.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import time
import uuid
from pathlib import Path

# Banc de démo du 03/10 (results/demo/2026-10-03/jouer.py, décision de Matteo 11339), questions à un seul message,
# recopiées depuis `_orientai-ref/diagnostic-latence-2026-10-20/mesure_latence.py` (PLAN).
PLAN = {
    "Q1": "J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ?",
    "Q2": "Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ?",
    "Q4": "BUT info ou licence info, et derrière ça mène à quoi ?",
    "Q5": "Je suis à Lyon, je veux faire médecine : PASS ou LAS ?",
    "Q7": "Infirmier : comment on y entre, et après ?",
    "Q8": "Quel master info a la meilleure insertion près de Bordeaux ?",
}
CLES = ("MISTRAL_API_KEY", "SCALEWAY_API_KEY")


def lire_cles(env: Path) -> None:
    for ligne in env.read_text(encoding="utf-8").splitlines():
        nom, _, valeur = ligne.partition("=")
        if nom.strip() in CLES and valeur.strip():
            os.environ[nom.strip()] = valeur.strip().strip('"').strip("'")
    manque = [c for c in CLES if not os.environ.get(c)]
    if manque:
        raise SystemExit(f"clés absentes du .env : {manque}")


class Journal(logging.Handler):
    def __init__(self):
        super().__init__()
        self.lignes: list[dict] = []

    def emit(self, record):
        try:
            o = json.loads(record.getMessage())
        except ValueError:
            return
        if o.get("route") == "/v2/answer/stream" and "latence_s" in o:
            self.lignes.append(o)


async def tour(sv2, service, question: str) -> tuple[list[dict], float]:
    cid = f"eclaireur-{uuid.uuid4().hex[:12]}"
    assert service.prendre(cid)
    t0 = time.perf_counter()
    t = sv2.lancer(service, question, cid, None)
    trames = []
    async for b in sv2.flux(service, t, cid, f"rid-{cid}", mesure_cout=True):
        if b.startswith(b"data: "):
            trames.append(json.loads(b[6:].decode("utf-8")))
    return trames, time.perf_counter() - t0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--moteur", required=True, type=Path)
    ap.add_argument("--env", required=True, type=Path)
    ap.add_argument("--sortie", required=True, type=Path)
    ap.add_argument("--questions", default=",".join(PLAN))
    ap.add_argument("--sabotage", default=None)
    ap.add_argument("--garde-usd", type=float, default=2.0)
    a = ap.parse_args()
    lire_cles(a.env)
    os.environ["ORIENTIA_CERVEAU"] = "scaleway"
    if a.sabotage:
        os.environ["ORIENTIA_SABOTAGE_CERVEAU"] = a.sabotage
    sys.path.insert(0, str(a.moteur.resolve()))
    os.chdir(a.moteur)
    from src.api import v2 as sv2
    journal = Journal()
    logging.getLogger("orientia.api.v2").addHandler(journal)
    logging.getLogger("orientia.api.v2").setLevel(logging.INFO)
    service = sv2.demarrer()
    sante = service.sante()
    print("cerveau :", json.dumps(sante["cerveau"], ensure_ascii=False), "src_v2_sha", sante["src_v2_sha"],
          "base", sante["base_sha_fichier"], flush=True)
    a.sortie.parent.mkdir(parents=True, exist_ok=True)
    with a.sortie.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"entete": True, "debut": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "sabotage": a.sabotage,
                            "sante": sante}, ensure_ascii=False) + "\n")
    cumul = 0.0
    for qid in a.questions.split(","):
        if cumul >= a.garde_usd:
            print(f"garde : {cumul:.4f} USD avant {qid}, arrêt")
            return 2
        n = len(journal.lignes)
        trames, secondes = asyncio.run(tour(sv2, service, PLAN[qid]))
        ligne_journal = journal.lignes[n] if len(journal.lignes) > n else None
        done = next((t for t in trames if t.get("type") == "done"), None)
        erreur = next((t for t in trames if t.get("type") == "error"), None)
        cout = (done or {}).get("cout_usd")
        if cout is None and ligne_journal:
            cout = ligne_journal.get("cout_usd")
        cumul += cout or 0.0
        texte = next((t.get("content") for t in trames if t.get("type") == "token"), "")
        fournisseurs = (ligne_journal or {}).get("cerveau") or []
        sortie = {"id": qid, "question": PLAN[qid], "secondes": round(secondes, 2), "erreur": erreur,
                  "latency_ms": (done or {}).get("latency_ms"), "secours": (done or {}).get("secours"),
                  "cout_usd": cout, "fournisseurs": fournisseurs, "journal": ligne_journal,
                  "garanties": (done or {}).get("garanties"), "reponse": texte,
                  "types_trames": [t.get("type") for t in trames]}
        with a.sortie.open("a", encoding="utf-8") as f:
            f.write(json.dumps(sortie, ensure_ascii=False, default=str) + "\n")
        resume = [(x["fournisseur"], x.get("echec") or ("secours" if x.get("secours") else "ok")) for x in fournisseurs]
        print(f"{qid} {secondes:6.1f} s  secours={sortie['secours']}  {len(texte)} car.  {cout} USD  cumul "
              f"{cumul:.4f}  appels {resume}  {(erreur or {}).get('code') or ''}", flush=True)
    print(f"fini : {cumul:.4f} USD ; {a.sortie}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
