"""Lot A : ENTREE_MAX des témoins de prod, mesuré au banc éclaireur (règle B473, décision de Jarvis du 18/11 : chaque lot
pose son seuil = plus haute entrée du 1er appel au cerveau mesurée + 150). Lit le `.jsonl` du banc (champ `appels`, 1er
appel au modèle du cerveau), écrit `entree_max.json` à côté, avec le seuil en vigueur pour comparaison (9 441, banc
« après » de la couche 1, results/multiversion/2026-11-19_v3b_apres/entree_max.json).
    .venv/bin/python docs/catalogue/apres-prepa/banc/entree_max.py results/multiversion/<tag>/v2w__apres_prepa_lot_a.jsonl
"""
import json
import sys
from pathlib import Path

MARGE, CERVEAU = 150, "zai-glm-5-3"
f = Path(sys.argv[1])
premiers = {}
for brut in f.read_text(encoding="utf-8").splitlines():
    l = json.loads(brut)
    c = [a for a in l.get("appels") or [] if a.get("modele") == CERVEAU]
    if not c or not isinstance(c[0].get("entree"), int):
        raise SystemExit(f"{l.get('id')} : aucun appel au cerveau mesuré")
    premiers[l["id"]] = c[0]["entree"]
if not premiers:
    raise SystemExit("aucune conversation : une mesure sur zéro élément échoue")
avant = json.loads((Path(__file__).resolve().parents[4] / "results/multiversion/2026-11-19_v3b_apres/entree_max.json")
                   .read_text(encoding="utf-8"))
d = {"version": "v2w", "mesure": str(f), "conversations": len(premiers), "entree_min": min(premiers.values()),
     "entree_max_mesuree": max(premiers.values()), "marge": MARGE, "entree_max": max(premiers.values()) + MARGE,
     "seuil_en_vigueur_couche1": avant["entree_max"], "par_question": dict(sorted(premiers.items()))}
(f.parent / "entree_max.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(d, ensure_ascii=False, indent=1))
