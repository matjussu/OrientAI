"""Relevé des journaux de prod du vérificateur (ordre 2026-11-02-1515) : ce que le mode a fait ou aurait fait, tour par tour,
lu dans le champ `verificateur` de la ligne de journal de chaque tour (`src/api/v2.py`, `_journal` ;
`src/v2/pipeline.py`, `resume_verificateur`). Ni question ni réponse : des noms de contrôles et des comptes.

Entrée : la sortie de `railway logs <projet> --json -n <N>` (une ligne JSON par message, le JSON du tour dans
`message`, comme `results/demo/2026-10-30-v2t-prod-temoins/temoins_prod.py`). Usage :
  python docs/verificateur/releve_journaux.py <logs.jsonl>
Rend, par mode : tours lus, tours sans brouillon contrôlé (court-circuit, échéance avant le brouillon), tours réécrits ou
qui l'auraient été, phrases retirées ou qui l'auraient été, fiches de lecture d'office, citations invalides servies, et
le compte de chaque motif. Un tour d'une version sans le champ (v2t et avant) est compté à part, jamais comme un zéro.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROUTE = "/v2/answer/stream"


def tours(lignes_brutes: list[str]) -> list[dict]:
    """Les lignes de tour (une par tour, plus une `fin_apres_le_flux` le cas échéant, qui est gardée : c'est le tour)."""
    out = []
    for brut in lignes_brutes:
        try:
            msg = json.loads(brut).get("message", "")
        except (json.JSONDecodeError, AttributeError):
            continue
        i = msg.find("{")
        if i < 0 or f'"route": "{ROUTE}"' not in msg:
            continue
        try:
            x = json.loads(msg[i:])
        except json.JSONDecodeError:
            continue
        if "request_id" in x and "latence_s" in x:
            out.append(x)
    return out


def releve(lignes: list[dict]) -> dict:
    par_mode: dict[str, dict] = {}
    sans_champ = 0
    for x in lignes:
        if "verificateur" not in x:
            sans_champ += 1
            continue
        v = x["verificateur"]
        mode = (v or {}).get("mode") or "sans_brouillon"
        m = par_mode.setdefault(mode, {"tours": 0, "reecriture": 0, "retraits": 0, "lecture_office": 0,
                                       "citation_invalide_servie": 0, "tours_avec_citation_invalide": 0,
                                       "motifs": Counter(), "latence_s": []})
        m["tours"] += 1
        m["latence_s"].append(x.get("latence_s"))
        if not v:
            continue
        m["reecriture"] += bool(v["reecriture"])
        m["retraits"] += v["retraits"]
        m["lecture_office"] += v["lecture_office"]
        m["citation_invalide_servie"] += v["citation_invalide_servie"]
        m["tours_avec_citation_invalide"] += bool(v["citation_invalide_servie"])
        m["motifs"].update(v["motifs"])
    for m in par_mode.values():
        lat = sorted(t for t in m.pop("latence_s") if isinstance(t, (int, float)))
        m["latence_mediane_s"] = lat[len(lat) // 2] if lat else None
        m["motifs"] = dict(m["motifs"].most_common())
    return {"tours_lus": len(lignes), "tours_sans_champ_verificateur": sans_champ, "par_mode": par_mode}


if __name__ == "__main__":
    r = releve(tours(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()))
    print(json.dumps(r, ensure_ascii=False, indent=1))
