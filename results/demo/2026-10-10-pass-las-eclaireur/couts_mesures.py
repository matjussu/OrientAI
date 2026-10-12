"""Coût facturé de chaque tour mesuré des questions du rebanc PASS/LAS (plan `pass_las` : S1 à S12, F-HSAN-02, puis P1
à P11 du lot prépas), extrait des JSON de réponses. Le lanceur en tire sa marge par tour (condition 3 de Jarvis,
10/10 : la garde réservait 0,06 USD par tour, et S1.1 en a coûté 0,1645).

    python3 -I couts_mesures.py > couts_tours_mesures.json
"""
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
SOURCES = [ICI / "reponses_eclaireur_pass_las_v2i.json", ICI / "reponses_eclaireur_pass_las_suite_v2i.json"] + [
    ICI.parent / f"2026-10-09-prepas-eclaireur/reponses_rebanc_prepas_v2i_passe{i}.json" for i in (1, 2, 3)]
# P1 du plan `pass_las` est la question Q8 du rebanc prépas (« Quels métiers avec une prépa MPSI ? », relu le 10/10).
GARDER_PREPAS = {f"P{i}": f"P{i}" for i in range(2, 12)} | {"Q8": "P1"}

tours = []
for f in SOURCES:
    d = json.loads(f.read_text(encoding="utf-8"))
    for c in d["conversations"]:
        if "prepas" in f.name and c["id"] not in GARDER_PREPAS:
            continue
        for t in c["tours"]:
            if t.get("cout_facture_usd") is None:
                sys.exit(f"{f.name} {c['id']}.{t['message']} : coût absent")
            nom = GARDER_PREPAS.get(c["id"], c["id"]) if "prepas" in f.name else c["id"]
            tours.append({"fichier": f.name, "passe": d.get("passe"), "tour": f"{nom}.{t['message']}",
                          "cout_facture_usd": t["cout_facture_usd"], "latence_s": t.get("latence_s")})
if not tours:
    sys.exit("aucun tour mesuré")
json.dump({"sources": [f.name for f in SOURCES], "tours": tours,
           "max_facture_usd": max(t["cout_facture_usd"] for t in tours)}, sys.stdout, ensure_ascii=False, indent=1)
