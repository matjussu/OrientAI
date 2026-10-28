"""Débit et service du cerveau chez Scaleway (AVENANT-reprise.md, sections 2 et 3).

- Débit : médiane des jetons de sortie par seconde d'appel, sur les appels `glm-5.3` de plus de 200 jetons de sortie
  (même définition que la mesure de la pause).
- Tours en panne : tours (hors court-circuit du filtre) sans aucun appel `glm-5.3` abouti, ou dont un appel a été servi
  par Mistral en secours (`zai-glm-5-3`). Incident du 27/10 : de 11h00 à 11h34, aucun appel n'aboutit (délai dépassé,
  pas de bascule) ; à partir de 11h36, Scaleway rend 502 et tout est servi par Mistral.

    python -I debit.py <dossier>              -> « <médiane> <appels mesurés> <tours en panne> » sur tout le dossier
    python -I debit.py <dossier> <id,id,...>  -> la même chose sur ces seules conversations (la reprise lui passe les
                                                 3 dernières qu'elle a jouées elle-même, jamais celles d'avant la pause)
"""
from __future__ import annotations

import json
import statistics as st
import sys
from pathlib import Path

def recs(dossier: Path, ids: set[str] | None = None) -> list[dict]:
    rs = [json.loads(x) for f in sorted(dossier.glob("*__vertical.jsonl"))
          for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [r for r in rs if ids is None or r["id"] in ids]


def en_panne(r: dict) -> bool:
    if (r.get("trace") or {}).get("court_circuit"):
        return False
    mods = [a.get("modele") for a in r.get("appels") or []]
    return "glm-5.3" not in mods or "zai-glm-5-3" in mods


def mesure(rs: list[dict]) -> tuple[float | None, int, int]:
    x = [a["sortie"] / a["secondes"] for r in rs for a in r.get("appels") or []
         if a.get("modele") == "glm-5.3" and a.get("secondes") and (a.get("sortie") or 0) > 200]
    return (round(st.median(x), 1) if x else None), len(x), sum(en_panne(r) for r in rs)


if __name__ == "__main__":
    m, n, p = mesure(recs(Path(sys.argv[1]), set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None))
    print(f"{m if m is not None else 'nan'} {n} {p}")
