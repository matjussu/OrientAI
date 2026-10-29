"""Lecture du rejeu ciblé de D8 (avenant 2 de la REGLE de la recette v2s) : échéances (`trace.echeance`, la marque que lit
D8) par version et par passe, sur les tours joués par les DEUX versions dans la passe (« relu sur les mêmes tours des deux
côtés »). Lecture écrite d'avance : E(v2s) <= E(v2r) + 1 non imputable ; E(v2s) >= E(v2r) + 3 échec confirmé ; entre les
deux non concluant. Lignes refusées en 402 archivées à part (non lues). Aucun appel. Sortie : `rejeu.json`.
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
res = {"passes": {}}
tot = {"v2s": 0, "v2r": 0, "tours": 0}
for p in (1, 2):
    d = ICI.parent / f"2026-10-29_rejeu_v2s_d8_p{p}"
    lus = {}
    for v in ("v2s", "v2r"):
        f = d / f"{v}__vertical.jsonl"
        lus[v] = {(r["id"], r["turn"]): bool((r.get("trace") or {}).get("echeance"))
                  for r in map(json.loads, f.read_text(encoding="utf-8").splitlines()) if not r.get("error")} if f.exists() else {}
    communs = sorted(set(lus["v2s"]) & set(lus["v2r"]))
    e = {v: sum(lus[v][k] for k in communs) for v in ("v2s", "v2r")}
    seuls = {v: sorted(f"{a}.{b}" for a, b in set(lus[v]) - set(communs)) for v in ("v2s", "v2r")}
    res["passes"][p] = {"tours_communs": len(communs), "conversations_communes": sorted({a for a, _ in communs}),
                        "E": e, "tours_en_echeance": {v: [f"{a}.{b}" for a, b in communs if lus[v][(a, b)]] for v in e},
                        "hors_lecture_un_seul_cote": seuls}
    tot["v2s"] += e["v2s"]; tot["v2r"] += e["v2r"]; tot["tours"] += len(communs)
ecart = tot["v2s"] - tot["v2r"]
res["total"] = {**tot, "ecart": ecart,
                "verdict": "non imputable" if ecart <= 1 else ("échec confirmé" if ecart >= 3 else "non concluant")}
(ICI / "rejeu.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
