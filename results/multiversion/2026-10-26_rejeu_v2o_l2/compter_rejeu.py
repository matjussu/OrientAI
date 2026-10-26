"""Comptage du rejeu ciblé (CRITERE.md de ce dossier, sections 3 et 4), sans appel. Fonctions de
`../2026-10-26_recette_v2o/controles_code_v2o.py` (écrites avant le banc v2o).

Usage (racine du worktree) : .venv/bin/python results/multiversion/2026-10-26_rejeu_v2o_l2/compter_rejeu.py
"""
import importlib.util
import json
import statistics as st
from pathlib import Path

ICI = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cc", ICI.parent / "2026-10-26_recette_v2o/controles_code_v2o.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
VISES = sorted(json.loads((ICI.parent / "2026-10-26_recette_v2o/point_etape_vertical.json").read_text())["echeances_detail"])
assert len(VISES) == 16


def lire(nom):
    p = ICI / nom
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def debit(rs):
    """Médiane des jetons de sortie par seconde d'appel au cerveau (appels aboutis de plus de 500 jetons)."""
    v = [a["sortie"] / s["secondes"] for r in rs
         for a, s in zip([a for a in r.get("appels") or [] if a["modele"] == cc.CERVEAU],
                         (r.get("trace") or {}).get("appels_modele") or [])
         if s.get("secondes", 0) > 1 and a["sortie"] > 500]
    return round(st.median(v), 1) if v else None


def mesure(rs):
    ech = cc.echeances(rs)
    return {"tours": len(rs), "erreurs": sum(bool(r.get("error")) for r in rs), "E": len(ech),
            "secours_fiches_ou_vide": sum((r.get("trace") or {}).get("secours") in ("fiches", "vide") for r in rs),
            "echeances": ech, "debit_par_appel_mediane": debit(rs), "cout": cc.cout_par_tour(rs),
            "latence_mediane_s": round(st.median(r["latency_s"] for r in rs), 2) if rs else None}


l, o = lire("v2l__vertical.jsonl"), lire("v2o__vertical.jsonl")
vise = lambda rs: [r for r in rs if cc.tour(r) in VISES]  # noqa: E731
res = {"vises": VISES,
       "seize": {"v2l": mesure(vise(l)), "v2o_L2": mesure(vise(o)), "latence_appariee": cc.latence_appariee(vise(o), vise(l))},
       "tous": {"v2l": mesure(l), "v2o_L2": mesure(o), "latence_appariee": cc.latence_appariee(o, l)},
       "v2l_13_10_sur_les_seize": mesure(vise(lire("../2026-10-26_recette_v2o/v2l__vertical.jsonl"))),
       "v2o_L2L3_26_10_sur_les_seize": mesure(vise(lire("../2026-10-26_recette_v2o/v2o__vertical.jsonl")))}
el, eo = res["seize"]["v2l"]["E"], res["seize"]["v2o_L2"]["E"]
complet = len(vise(l)) == 16 and len(vise(o)) == 16
res["lecture"] = {
    "complet": complet,
    "L2": ("non mise en cause" if eo <= el + 1 else "suspecte" if eo >= el + 3 else "non concluant") if complet
    else "NON MESURÉ (rejeu incomplet)",
    "inverse_le_jour": (el >= 5) if complet else "NON MESURÉ"}
(ICI / "rejeu.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({"E_seize": {"v2l": el, "v2o_L2": eo}, "lecture": res["lecture"],
                  "secours_seize": {k: res["seize"][k]["secours_fiches_ou_vide"] for k in ("v2l", "v2o_L2")},
                  "debit": {k: res["seize"][k]["debit_par_appel_mediane"] for k in ("v2l", "v2o_L2")},
                  "ecart_apparie_seize": res["seize"]["latence_appariee"].get("ecart_apparie_s")}, ensure_ascii=False))
