"""Rejeu hors ligne des brouillons enregistrés par l'éclaireur du 28/10 (5 tours, v2r9) sur les correctifs du
diagnostic (règle de même proposition étendue au bloc, libellé à parenthèse imbriquée). 0 USD.

Pour chaque tour : relevés du 1er brouillon tels qu'enregistrés, puis recalculés par `chiffres.controler` de ce code,
avec les valeurs de la conversation jusqu'au tour (celles de la trace, valeurs calculées comprises). Un tour « serait
réécrit » si un relevé reste (les autres déclencheurs, citations et autres, sont lus dans la trace : aucun ici).
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_brouillons_eclaireur.py
"""
import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

FICHIER = RACINE / "results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl"
CLES = ("chiffres_libres", "jetons_invalides", "lieux_concurrents", "valeurs_hors_phrase")


def main() -> int:
    par_id = Outils().par_id
    convs: dict = {}
    for ligne in FICHIER.read_text(encoding="utf-8").splitlines():
        x = json.loads(ligne)
        convs.setdefault(x["id"], []).append(x)
    total, sorties = Counter(), []
    for cid, tours in convs.items():
        valeurs, messages = [], []
        for x in sorted(tours, key=lambda z: z["turn"]):
            t = x["trace"]
            valeurs += [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            messages.append(x["question"])
            b1 = [y for y in t["brouillons"] if y][0]
            ids = list(dict.fromkeys(v["id"] for v in valeurs))
            avant = {k: len(t["verifications"][0].get(k) or []) for k in CLES}
            v = ch.controler(b1, valeurs, vf.chiffres_eleve(messages), ids, par_id)
            apres = {k: len(v[k]) for k in CLES}
            for k in CLES:
                total[f"avant_{k}"] += avant[k]
                total[f"apres_{k}"] += apres[k]
            total["tours"] += 1
            total["reecrits_avant"] += any(avant.values())
            total["reecrits_apres"] += any(apres.values())
            sorties.append({"tour": f"{cid}.{x['turn']}", "avant": avant, "apres": apres,
                            "restes": {k: [y.get("phrase") or y.get("ligne") or y.get("jeton") for y in v[k]][:6]
                                       for k in CLES if v[k]}})
    out = {"total": dict(total), "tours": sorties}
    (RACINE / "docs/chiffres/mesures/rejeu_brouillons_eclaireur.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
