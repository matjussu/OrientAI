"""Point d'étape à la fin du vertical (REGLE §7, demande de Jarvis du 26/10) : D8, D9, plafond et repli, latence et
coût, tour par tour pour les échéances. Fonctions de `controles_code_v2o.py`, écrites avant le banc ; aucun appel.

Usage (racine du worktree) : .venv/bin/python results/multiversion/2026-10-26_recette_v2o/point_etape_vertical.py
"""
import importlib.util
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cc", ICI / "controles_code_v2o.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
o, l = cc.lire("v2o__vertical.jsonl"), cc.lire("v2l__vertical.jsonl")
g = cc.plafond_repli(o)
out = {"D8": {"v2o": cc.echeances(o), "v2l": cc.echeances(l)},
       "D9": {"v2o": cc.erreurs_parametres(o), "appels_executes": cc.appels_executes(o)},
       "g_plafond_repli": {k: v for k, v in g.items() if k != "tours_issus_d_un_repli"},
       "e_latence_appariee": cc.latence_appariee(o, l), "f_cout": {"v2o": cc.cout_par_tour(o), "v2l": cc.cout_par_tour(l)},
       "effort": {"v2o": cc.effort(o), "v2l": cc.effort(l)}, "echeances_detail": {}}
lv = {(r["id"], r["turn"]): r for r in l}
for r in o:
    t = r["trace"]
    if not t.get("echeance"):
        continue
    ap = [a for a in r["appels"] if a["modele"] == cc.CERVEAU]
    out["echeances_detail"][cc.tour(r)] = {
        "latence_v2o": r["latency_s"], "secours": t.get("secours"), "latence_v2l": lv[(r["id"], r["turn"])]["latency_s"],
        "echeance_v2l": bool(lv[(r["id"], r["turn"])]["trace"].get("echeance")),
        "appels": [{"sortie": a["sortie"], "s": s["secondes"], "fin": s["finish_reason"],
                    "coupe_par_plafond": bool(s.get("coupe_par_plafond")), "repli": bool(s.get("repli"))}
                   for a, s in zip(ap, t["appels_modele"])],
        "coupes_par_l_echeance_s": [c["secondes"] for c in t.get("appels_coupes", [])]}
(ICI / "point_etape_vertical.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"D8": {k: len(v) for k, v in out["D8"].items()}, "secours": {k: v["secours"] for k, v in out["effort"].items()}},
                 ensure_ascii=False))
