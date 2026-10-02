"""Confrontation des études de l'étape 2 au format de relevé du contrat (section 11).

    .venv/bin/python docs/debouches/mesures/confrontation.py

Lit les relevés hors dépôt (`~/projets/_orientai-ref/debouches/etudes/*.jsonl`, écrits par les agents de Jarvis) ;
lecture seule, 0 appel. Écrit `docs/debouches/mesures/confrontation.json`. Ne juge pas l'exactitude des valeurs (c'est
la relecture humaine) : compte ce que le format du contrat refuserait.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ETUDES = Path.home() / "projets/_orientai-ref/debouches/etudes"
SORTIE = Path(__file__).with_suffix(".json")


def main() -> None:
    out = {}
    for f in sorted(ETUDES.glob("*.jsonl")):
        lignes = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        ind = Counter(str(x.get("indicateur")) for x in lignes if "indicateur" in x)
        out[f.name] = {
            "lignes": len(lignes),
            "cles": sorted({k for x in lignes for k in x}),
            "uai_nul": sum(1 for x in lignes if not x.get("uai")),
            "indicateurs_distincts": len(ind),
            "indicateurs_autre": sum(n for k, n in ind.items() if k.startswith("autre")),
            "extraits_marques_paraphrase": sum(1 for x in lignes if "paraphrase" in str(x.get("extrait", "")).lower()),
            "sans_extrait": sum(1 for x in lignes if not x.get("extrait")),
            "effectif_reference_rempli": sum(1 for x in lignes if x.get("effectif_reference") is not None),
            "methode_nulle": sum(1 for x in lignes if "methode_texte" in x and not x.get("methode_texte")),
        }
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
