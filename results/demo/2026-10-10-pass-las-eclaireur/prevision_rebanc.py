"""Prévision de coût du rebanc unique PASS/LAS (plan `pass_las`, 3 passes), à partir des tours MESURÉS uniquement.

- Tours S1 à S12 et F-HSAN-02 : coûts facturés de l'éclaireur (10/10, code a76e834fce8c), où 10 brouillons sur 13 ont
  été réécrits. Avec le code final (d3d02d57d1fa), la mesure B47 (docs/couverture/pass_las/mesures/
  b47_brouillons_1eec2feb.json) ne prévoit de réécriture que pour S3, S5 et S7 : pour les 7 autres tours réécrits, on
  retire le coût de l'appel de réécriture (le dernier appel zai-glm-5-3 d'un tour à 2 brouillons), au tarif facturé de
  `comptage.cout_facture` (entrée en cache au tarif cache). C'est une hypothèse : le modèle peut prendre un autre chemin.
- S1.2 n'a jamais été joué (garde de l'éclaireur) : coût pris au maximum mesuré, faute de mieux.
- P1 à P11 : moyenne et maximum des trois passes du rebanc prépas (09/10, couts_tours_mesures.json).

    python3 -I prevision_rebanc.py <racine_du_depot> > prevision_rebanc.json
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from src.eval.battery.config import PRICES, PRICES_CACHE      # noqa: E402

ICI = Path(__file__).resolve().parent
couts = json.loads((ICI / "couts_tours_mesures.json").read_text(encoding="utf-8"))["tours"]
b47 = json.loads((ICI.parents[2] / "docs/couverture/pass_las/mesures/b47_brouillons_1eec2feb.json").read_text())
reecrits_prevus = {t["tour"] for t in b47["tours"] if t["non_adosses"]}
MAX = max(t["cout_facture_usd"] for t in couts)


def prix(appel: dict) -> float:
    pin, pout = PRICES[appel["modele"]]
    cache = min(appel.get("cache") or 0, appel["entree"])
    return ((appel["entree"] - cache) * pin + cache * PRICES_CACHE.get(appel["modele"], pin) + appel["sortie"] * pout) / 1e6


lignes = []
for f in ("reponses_eclaireur_pass_las_v2i.json", "reponses_eclaireur_pass_las_suite_v2i.json"):
    for c in json.loads((ICI / f).read_text(encoding="utf-8"))["conversations"]:
        for t in c["tours"]:
            tour = f"{c['id']}.{t['message']}"
            reecrit = len(t.get("brouillons") or []) >= 2
            glm = [a for a in t["releve_appels"] if a["modele"] == "zai-glm-5-3"]
            r = round(prix(glm[-1]), 6) if reecrit else 0.0
            garde = tour in reecrits_prevus
            lignes.append({"tour": tour, "mesure_usd": t["cout_facture_usd"], "reecrit_a_l_eclaireur": reecrit,
                           "cout_reecriture_usd": r, "reecriture_prevue": garde,
                           "prevu_usd": round(t["cout_facture_usd"] - (r if reecrit and not garde else 0.0), 6)})
lignes.append({"tour": "S1.2", "mesure_usd": None, "prevu_usd": MAX, "note": "jamais joué : maximum mesuré"})
for i in range(1, 12):
    xs = [t["cout_facture_usd"] for t in couts if t["tour"] == f"P{i}.1"]
    lignes.append({"tour": f"P{i}.1", "mesures_usd": xs, "prevu_usd": round(statistics.mean(xs), 6),
                   "max_usd": max(xs)})
par_passe = round(sum(x["prevu_usd"] for x in lignes), 6)
par_passe_brut = round(sum((x.get("mesure_usd") or x["prevu_usd"]) if x["tour"].startswith(("S", "F")) else x["prevu_usd"]
                           for x in lignes), 6)
json.dump({"tours_par_passe": len(lignes), "passes": 3, "tours": 3 * len(lignes),
           "reecritures_prevues": sorted(reecrits_prevus),
           "par_passe_prevu_usd": par_passe, "par_passe_mesures_bruts_usd": par_passe_brut,
           "total_prevu_moyenne_usd": round(3 * par_passe, 4),
           "total_si_chaque_tour_au_max_usd": round(3 * len(lignes) * MAX, 4), "max_tour_usd": MAX,
           "lignes": lignes}, sys.stdout, ensure_ascii=False, indent=1)
