"""Témoin de la lecture S : avec les cartes figées, `prompt_juge` reconstruit À L'OCTET les prompts lus par le juge le 26/09
pour les 79 tours du lot C (mêmes réponses, même graine, consigne de nommage). Contrôle positif : avec les cartes rendues
aujourd'hui (base et corpus locaux), les mêmes prompts diffèrent. Aucun appel d'API.
    .venv/bin/python -I results/multiversion/2026-10-12_recette_v2i/temoin_cartes_figees.py"""
import glob
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.eval import juge_d as jd  # noqa: E402
from src.eval.multiversion import juge  # noqa: E402
from src.eval.multiversion.lanceur import charger_banc  # noqa: E402

J = RACINE / "results/multiversion/2026-09-26_v2c/judge_v2"
GRAINE = (J / "seed.txt").read_text().strip()
archives = {t["oid"]: t["prompt"] for lj in glob.glob(str(J / "lots/vertical_*.json"))
            for t in json.loads(Path(lj).read_text(encoding="utf-8"))["taches"]}
items = {i["id"]: i for i in charger_banc("vertical")[0]}
recs = [json.loads(x) for x in (RACINE / "results/multiversion/2026-09-26_v2c/v2c__vertical.jsonl").read_text().splitlines()]
figees = juge.charger_cartes_figees(Path(__file__).with_name("cartes_lotC_2026-09-26.json"))
du_jour = juge._cartes_vertical()
res = {}
for nom, cartes in (("figees", figees), ("du_jour", du_jour)):
    egaux = differents = absents = 0
    for r in recs:
        oid = jd.opaque(GRAINE, "v2c|vertical", r["id"], r["turn"])
        if oid not in archives:
            absents += 1
            continue
        p = juge.prompt_juge(r, items[r["id"]], cartes.get(r["id"]) or None, consigne=True)
        egaux += p == archives[oid]
        differents += p != archives[oid]
    res[nom] = {"egaux": egaux, "differents": differents, "absents_des_lots": absents}
print(json.dumps({"graine": GRAINE, "taches_archivees": len(archives), **res}, ensure_ascii=False))
ok = res["figees"]["differents"] == 0 and res["figees"]["egaux"] == len(archives) and res["du_jour"]["differents"] > 0
sys.exit(0 if ok else 1)
