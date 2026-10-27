"""Retire des sorties du banc les conversations touchées par la panne de Scaleway du 27/10 (AVENANT-reprise.md, section 4),
pour qu'elles soient rejouées à la reprise. Touchée : au moins un tour, de l'une ou l'autre version, sans aucun appel
`glm-5.3` abouti ou servi en partie par Mistral (`debit.en_panne`). Les lignes retirées sont gardées à l'octet dans
`panne_scaleway_2026-10-27/` ; leur coût reste au registre (`budget.json` n'est pas touché). Refuse de tourner deux fois.

    .venv/bin/python -I results/multiversion/2026-10-27_banc_v2q/retirer_panne.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from debit import en_panne  # noqa: E402

ARCHIVE = ICI / "panne_scaleway_2026-10-27"

if ARCHIVE.exists():
    raise SystemExit(f"{ARCHIVE} existe déjà : retrait déjà fait")
lignes = {v: (ICI / f"{v}__vertical.jsonl").read_text(encoding="utf-8").splitlines(keepends=True) for v in ("v2p", "v2q")}
touchees = sorted({json.loads(x)["id"] for v in lignes for x in lignes[v] if x.strip() and en_panne(json.loads(x))})
ARCHIVE.mkdir()
bilan = {"touchees": touchees}
for v, ls in lignes.items():
    sortent = [x for x in ls if x.strip() and json.loads(x)["id"] in touchees]
    restent = [x for x in ls if x not in sortent]
    (ARCHIVE / f"{v}__vertical.jsonl").write_text("".join(sortent), encoding="utf-8")
    (ICI / f"{v}__vertical.jsonl").write_text("".join(restent), encoding="utf-8")
    bilan[v] = {"avant": len(ls), "retirees": len(sortent), "gardees": len(restent),
                "cout_retire_usd": round(sum(json.loads(x).get("cout_facture_usd") or 0 for x in sortent), 6)}
(ARCHIVE / "bilan.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(bilan, ensure_ascii=False))
