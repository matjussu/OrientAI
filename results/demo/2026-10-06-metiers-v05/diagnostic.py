"""Diagnostic du coût du banc v0.5 (demande de Jarvis du 06/10, après les 3 premiers tours de la passe 1) : pour chaque
tour joué, appels au modèle et tokens (par modèle, agrégés : le détail appel par appel n'était pas archivé en passe 1),
réécritures et familles de relevés qui les déclenchent (relevés du 1er brouillon), taille des sorties d'outil, latence
découpée ; en regard, les tours de la même question aux bancs du 05/10 (coût, latence, réécriture C4/C5, taille de la
sortie de `metiers`). Aucun appel.

    python results/demo/2026-10-06-metiers-v05/diagnostic.py reponses_passe1.json
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
HIER = ["results/demo/2026-10-05-metiers/reponses_v2h_passe{}.json", "results/demo/2026-10-05-metiers-cible/reponses_v2h_passe{}.json"]


def hier(qid: str, message: int) -> list[dict]:
    out = []
    for modele in HIER:
        for passe in (1, 2, 3):
            f = RACINE / modele.format(passe)
            if not f.exists():
                continue
            d = json.loads(f.read_text(encoding="utf-8"))
            for c in d["conversations"]:
                if c["id"] != qid or len(c["tours"]) < message:
                    continue
                t = c["tours"][message - 1]
                done = next((e for e in t["evenements"] if e.get("type") == "done"), {})
                out.append({"banc": f.parent.name, "passe": passe, "cout": t.get("cout_usd"),
                            "latence": t.get("latence_client_s"),
                            "c4": (done.get("fil") or {}).get("c4_declenche"),
                            "c5": (done.get("metiers") or {}).get("c5_declenche"),
                            "metiers_car": [a.get("caracteres") for a in (done.get("metiers") or {}).get("appels", [])]})
    return out


def tour(qid: str, t: dict) -> dict:
    v1 = (t.get("verifications") or [{}])[0]
    lat = t.get("latence_s") if isinstance(t.get("latence_s"), dict) else t.get("latence_s_pipeline") or {}
    return {"q": f"{qid}.{t['message']}", "cout": t.get("cout_usd"),
            "appels_par_modele": {m: {"appels": u["appels"], "entree": u["entree"], "sortie": u["sortie"]}
                                  for m, u in (t.get("usage") or {}).items()},
            "brouillons": len(t.get("brouillons") or []),
            "familles_1er_brouillon": sorted(k for k, v in v1.items() if v),
            "outils": [(o["nom"], len(o.get("texte") or "")) for o in t.get("outils", [])],
            "car_outils_total": sum(len(o.get("texte") or "") for o in t.get("outils", [])),
            "latence": lat, "c4": t.get("c4_declenche"), "c5": t.get("c5_declenche")}


def main() -> None:
    for f in sys.argv[1:]:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        for c in d["conversations"]:
            for t in c["tours"]:
                x = tour(c["id"], t)
                h = hier(c["id"], t["message"])
                x["hier"] = {"n": len(h), "cout_median": statistics.median([y["cout"] for y in h if y["cout"]]) if h else None,
                             "latence_mediane": statistics.median([y["latence"] for y in h if y["latence"]]) if h else None,
                             "reecrit_c4": sum(bool(y["c4"]) for y in h), "reecrit_c5": sum(bool(y["c5"]) for y in h),
                             "metiers_car": sorted({c for y in h for c in y["metiers_car"] if c})}
                print(json.dumps(x, ensure_ascii=False))


if __name__ == "__main__":
    main()
