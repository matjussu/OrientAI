"""Taille de la sortie de l'outil `metiers` sur les appels réels du banc de A à Z du 05/10 (ordre 2026-10-05-1805).

    METIERS_BASE=<base> python docs/metiers/mesures/sortie_outil.py <etiquette>

Rejoue, sans modèle, chaque appel `metiers` des trois passes v2h (`results/demo/2026-10-05-metiers/reponses_v2h_*`),
dans l'ordre et avec ses arguments tels quels, sur le code du dépôt et la base donnée. Écrit
`sortie_outil_<etiquette>.json` : par appel, le nombre de caractères rendus, `nb` et les métiers rendus ; en tête, le
total et le maximum. Mesure prise avant le correctif (« avant ») puis après (« apres »), même liste d'appels.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2.outils import Outils  # noqa: E402

BANC = RACINE / "results/demo/2026-10-05-metiers"


def appels() -> list[dict]:
    out = []
    for f in sorted(BANC.glob("reponses_v2h_passe*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        for conv in r["conversations"]:
            for i, tour in enumerate(conv["tours"]):
                fin = (tour.get("evenements") or [{}])[-1]
                for a in ((fin.get("fil") or {}).get("appels") or []):
                    if a.get("nom") == "metiers":
                        out.append({"passe": f.stem[-6:], "tour": f"{conv['id']}.{i + 1}", "arguments": a["arguments"]})
    return out


def main() -> int:
    etiquette = sys.argv[1]
    base = Path(os.environ["METIERS_BASE"])
    o = Outils(base, fil=True)
    o.activer_metiers()
    lignes = []
    for a in appels():
        res = o.executer("metiers", json.dumps(a["arguments"], ensure_ascii=False))
        lignes.append({**a, "caracteres": len(res.texte or ""), "erreur": res.erreur,
                       "nb": (res.meta or {}).get("nb"), "metiers": (res.meta or {}).get("metiers"),
                       "texte": res.texte})
    sortie = {"base_sha256_12": hashlib.sha256(base.read_bytes()).hexdigest()[:12], "appels": len(lignes),
              "caracteres_total": sum(x["caracteres"] for x in lignes),
              "caracteres_max": max(x["caracteres"] for x in lignes),
              "rendus_vides": sum(1 for x in lignes if not x["nb"]), "detail": lignes}
    p = Path(__file__).with_name(f"sortie_outil_{etiquette}.json")
    p.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in sortie.items() if k != "detail"})
    return 0


if __name__ == "__main__":
    sys.exit(main())
