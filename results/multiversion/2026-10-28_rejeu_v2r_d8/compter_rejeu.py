"""Comptage du rejeu ciblé de D1b (REGLE de la recette v2r, section 7), sans appel. Écrit avant le premier appel du rejeu.
Fonctions `echeances` et `latence_appariee` de `../2026-10-28_recette_v2r/controles_code_v2r.py` (écrites avant le banc).

E = tours à l'échéance sur les tours VISÉS (les 2 tours de la v2r en échéance au vertical), sommés sur les 2 passes.
Lecture écrite avant (REGLE, section 6) : E(v2r) <= E(v2p) + 1 : délais non imputables à la v2r ; E(v2r) >= E(v2p) + 3 :
imputables, échec confirmé ; entre les deux : non concluant, Matteo tranche. Les 4 tours joués par version sont publiés
à côté.

Usage (racine du worktree) : ~/projets/OrientIA/.venv/bin/python results/multiversion/2026-10-26_rejeu_v2r_d8/compter_rejeu.py
"""
import importlib.util
import json
import statistics as st
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
spec = importlib.util.spec_from_file_location("cc", ICI.parent / "2026-10-28_recette_v2r/controles_code_v2r.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
VISES = ["V-INF-14.0", "V-MAT-14.1"]
PASSES = ("p1", "p2")


def lire(tag, version):
    p = ICI.parent / f"2026-10-28_rejeu_v2r_d8_{tag}" / f"{version}__vertical.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def main() -> dict:
    out = {"vises": VISES, "passes": {}}
    tot = {"v2p": 0, "v2r": 0}
    for p in PASSES:
        res = {}
        for v in ("v2p", "v2r"):
            rs = lire(p, v)
            ech = cc.echeances(rs)
            e_vises = [t for t in ech if t in VISES]
            tot[v] += len(e_vises)
            res[v] = {"tours": len(rs), "erreurs": sum(bool(r.get("error")) for r in rs), "E_vises": len(e_vises),
                      "echeances": ech, "secours": sum(x["secours"] for x in ech.values()),
                      "latence_mediane_s": round(st.median(r["latency_s"] for r in rs), 2) if rs else None,
                      "cout_facture_usd": round(sum(r.get("cout_facture_usd") or 0 for r in rs), 6)}
        res["latence_appariee"] = cc.latence_appariee(lire(p, "v2r"), lire(p, "v2p"))
        out["passes"][p] = res
    e_p, e_l = tot["v2r"], tot["v2p"]
    out["E"] = {"v2r": e_p, "v2p": e_l}
    out["lecture"] = ("délais non imputables à la v2r" if e_p <= e_l + 1 else
                      "délais imputables à la v2r : échec confirmé" if e_p >= e_l + 3 else "non concluant : Matteo tranche")
    complet = all(out["passes"][p][v]["tours"] == 4 for p in PASSES for v in ("v2p", "v2r"))
    out["complet"] = complet
    if not complet:
        out["lecture"] = "INCOMPLET : " + out["lecture"]
    (ICI / "rejeu.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({"E": o["E"], "lecture": o["lecture"], "complet": o["complet"]}, ensure_ascii=False))
