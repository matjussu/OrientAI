"""Lot rendu propre, phase 2 : bilan des rejeux (portée, leviers, étiquettes), écrit dans un JSON versionné.

Entrées (régénérables, non versionnées, 4 Mo chacune ; leur sha256 est écrit dans le bilan) : les sorties de
`rejeu_rendu.py` pour main, la branche et la branche sous chaque levier, celles de `b57_etiquettes.py` pour main et la
branche, et celle de `compare_rejeu.py`.

    python bilan_phase2.py --dossier <dossier des sorties> --sortie docs/couverture/rendu/mesures/bilan_phase2.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesure_rendu as mr  # noqa: E402

LEVIERS = {"nom_efface": "R1", "separateurs_laisses": "R2", "sources_doublees": "R3", "limite_redite": "R3"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dossier", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    d = Path(a.dossier)
    lire = lambda n: json.loads((d / n).read_text(encoding="utf-8"))  # noqa: E731
    main_, br, cmp_ = lire("rejeu_main.json"), lire("rejeu_branche.json"), lire("compare.json")
    leviers = {}
    for lev, r in LEVIERS.items():
        lv = lire(f"rejeu_lev_{lev}.json")
        assert lv["sabotage"] == lev and lv["src_v2_sha"] == br["src_v2_sha"]
        ch = {k for k in br["rendus"] if lv["rendus"][k] != br["rendus"][k]}
        leviers[lev] = {"correctif": r, "tours_changes_par_le_levier": len(ch),
                        "identiques_a_main": sum(1 for k in ch if lv["rendus"][k] == main_["rendus"][k]),
                        "hors_tours_attendus": sorted(ch - set(cmp_["avant_apres"]))}
    b_main, b_br = lire("b57_main.json"), lire("b57_OrientIA-wt-rendu.json")
    etiquettes = [{"outil": x["outil"], "arguments": x["arguments"], "avant": x.get("etiquette"),
                   "apres": y.get("etiquette")}
                  for x, y in zip(b_main["appels"], b_br["appels"]) if x.get("etiquette") != y.get("etiquette")]
    bilan = {
        "src_v2_sha": {"main": main_["src_v2_sha"], "branche": br["src_v2_sha"]},
        "entrees_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:12] for p in sorted(d.glob("*.json"))
                           if p.name.startswith(("rejeu_", "b57_main", "b57_OrientIA", "compare"))},
        "portee": {k: cmp_[k] for k in ("attendus", "attendus_union", "changes", "changes_hors_attendus",
                                        "attendus_non_changes", "r3_phase1_rendu_archive",
                                        "r3_rejeu_main_hors_phase1", "signatures_avant", "signatures_apres")},
        "signatures_apres_types": sorted({x for v in cmp_["signatures_apres_detail"].values() for x in v}),
        "leviers": leviers,
        "etiquettes_r4": {"appels": b_br["appels_distincts"], "changees": etiquettes,
                          "identiques": b_br["appels_distincts"] - len(etiquettes)},
    }
    Path(a.sortie).write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
