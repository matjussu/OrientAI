"""Témoins réels en PROD de la bascule du cerveau (ordre 2026-10-20-1015 ; procédure `docs/prod/PROCEDURE-cerveau-scaleway.md`).

    cd ~/projets/OrientIA && railway run .venv/bin/python <worktree>/results/demo/2026-10-20-eclaireur-scaleway/temoins_prod.py \
        --attendu mistral|scaleway --sortie <fichier.json>

`--attendu mistral` : après la fusion, avant les variables (le code neuf doit servir exactement comme avant).
`--attendu scaleway` : après la pose de ORIENTIA_CERVEAU=scaleway. La variable posée ne prouve pas que Scaleway sert :
le témoin est `/health` (v2.cerveau.actif, anomalie et levier vides) ET le fournisseur de chaque appel du tour réel
(`done.fournisseurs_cerveau`, rendu avec l'en-tête de mesure de coût).

Arrêts : avant chaque tour, si le bloc `v2` de `/health` diffère de `docs/prod/empreintes_attendues.json`, si
`v2.cerveau` n'est pas celui attendu, ou si total + MARGE_USD dépasse PLAFOND_USD.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.60
MARGE_USD = 0.258028   # le plus cher des 143 tours du banc v2l, au tarif plein (procédure v2l, section 6)
ATTENDU = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
TOURS = [
    ("court", "J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ?"),
    ("ordinaire", "la licence MIASHS à Lille, c'est sélectif ?"),
    ("chiffres", "Quel master info a la meilleure insertion près de Bordeaux ?"),
]


def ecarts_sante(v2: dict | None, attendu: str) -> list[str]:
    v2 = v2 or {}
    e = [f"v2.{k} = {v2.get(k)} au lieu de {v}" for k, v in ATTENDU.items() if v2.get(k) != v]
    c = v2.get("cerveau")
    if not isinstance(c, dict):
        return e + ["bloc v2.cerveau absent"]
    if c.get("actif") != attendu:
        e.append(f"cerveau actif {c.get('actif')!r} au lieu de {attendu!r}")
    if attendu == "scaleway" and not c.get("secours"):
        e.append("pas de secours déclaré")
    if c.get("anomalie"):
        e.append(f"anomalie : {c['anomalie']}")
    if c.get("sabotage"):
        e.append(f"levier posé : {c['sabotage']}")
    return e


def verdict(ev: list[dict], attendu: str) -> tuple[str, list[str]]:
    """VERT : tour abouti, sans secours de l'échéance, chaque appel au cerveau servi par le fournisseur attendu.
    ORANGE (Scaleway attendu) : tour abouti, mais au moins un appel servi par Mistral en secours : la prod répond, la
    bascule a joué, Scaleway n'a pas tout servi. ROUGE : le reste."""
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    if not fin:
        return "ROUGE", [f"tour sans done : {[e.get('type') for e in ev][-3:]}"]
    motifs = []
    if fin.get("secours") not in (None, "aucun"):
        motifs.append(f"secours de l'échéance : {fin.get('secours')}")
    if not all((fin.get("garanties") or {}).values()):
        motifs.append(f"garanties : {fin.get('garanties')}")
    f = fin.get("fournisseurs_cerveau")
    if attendu == "mistral":
        if f is not None:
            motifs.append(f"client du cerveau inattendu : {f}")
        return ("VERT" if not motifs else "ROUGE"), motifs
    if not f:
        return "ROUGE", motifs + ["aucun appel relevé par fournisseur (le client Scaleway ne sert pas)"]
    if motifs:
        return "ROUGE", motifs
    if any(x.get("fournisseur") != "scaleway" or x.get("echec") for x in f):
        return "ORANGE", [f"bascule : {[(x['fournisseur'], x.get('echec') or x.get('motif')) for x in f]}"]
    return "VERT", []


def main() -> int:
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    ap = argparse.ArgumentParser()
    ap.add_argument("--attendu", required=True, choices=("mistral", "scaleway"))
    ap.add_argument("--sortie", required=True, type=Path)
    a = ap.parse_args()
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    sortie = {"url": URL, "attendu": a.attendu, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "plafond_usd": PLAFOND_USD, "tours": []}
    total, pire = 0.0, "VERT"
    with httpx.Client() as client:
        for nom, question in TOURS:
            v2 = client.get(f"{URL}/health", timeout=30).json().get("v2")
            ecarts = ecarts_sante(v2, a.attendu)
            if ecarts or total + MARGE_USD > PLAFOND_USD:
                sortie["arret"] = f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
                print(sortie["arret"])
                pire = "ROUGE"
                break
            res = lire_flux(client, URL, cle, question, f"prod-cerveau-{nom}-{uuid.uuid4().hex[:8]}", [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MARGE_USD
            total += cout or 0.0
            v, motifs = verdict(ev, a.attendu)
            pire = max(pire, v, key=("VERT", "ORANGE", "ROUGE").index)
            sortie["tours"].append({"nom": nom, "question": question, "statut": res.get("statut"),
                                    "latence_s": res.get("latence_s"), "cout_usd": cout, "verdict": v, "motifs": motifs,
                                    "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"), "evenements": ev})
            print(f"{nom} : {res.get('statut')} {res.get('latence_s')} s {cout} USD {v} {motifs}")
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    sortie.update(total_usd=round(total, 6), verdict=pire, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    a.sortie.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    apres = ecarts_sante(sortie["health_apres"], a.attendu)
    print(f"verdict {pire} ; total {total:.6f} USD ; health après : {apres or 'conforme'}")
    return 0 if pire == "VERT" and not apres else 1


if __name__ == "__main__":
    sys.exit(main())
