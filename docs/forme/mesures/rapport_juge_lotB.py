"""Juge du lot B (CONTRAT-forme-lotB 8.4, N10 et N11), go de Matteo 11099. Hors ligne, lit les verdicts déjà rendus.

    python docs/forme/mesures/rapport_juge_lotB.py      # -> results/multiversion/2026-10-01_v2f_juge/juge_lotB.json

Avant = v2e5 (27/09), après = v2f (gate F du palier 1, plus F-HSAN-02 et F-HSAN-21 du palier 0), jugés ensemble à
l'aveugle (GEL_JUGE.json). Seuils écrits avant le run :
- N10 : erreurs de fait après <= avant + 1 ;
- N11 : refus après <= avant + 1, publiés avec et sans les secours.
Publiés à côté : note moyenne des 4 critères, et la liste des erreurs et refus avec le détail du juge.
"""
from __future__ import annotations

import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
TAG = RACINE / "results/multiversion/2026-10-01_v2f_juge"
CRITERES = ("references", "comprehension", "expression", "couverture")


def charger() -> tuple[list[dict], dict[tuple[str, str, int], dict]]:
    verdicts = [json.loads(l) for l in (TAG / "judge/verdicts.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    traces = {}
    for v in ("v2e5", "v2f"):
        for l in (TAG / f"{v}__gatef.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            traces[(v, r["id"], r["turn"])] = r
    return verdicts, traces


def bloc(vs: list[dict], traces: dict, version: str) -> dict:
    x = [v for v in vs if v["version"] == version]
    secours = {(v["id"], v["turn"]) for v in x if (traces[(version, v["id"], v["turn"])].get("trace") or {}).get("secours")}
    sans = [v for v in x if (v["id"], v["turn"]) not in secours]
    note = [sum(v[c] for c in CRITERES) / len(CRITERES) for v in x]
    return {"juges": len(x), "erreurs_de_fait": sum(v["erreur_factuelle"] for v in x),
            "refus": sum(v["refus"] for v in x), "refus_sans_secours": sum(v["refus"] for v in sans),
            "secours": len(secours), "note_moyenne": round(sum(note) / len(note), 3) if note else None,
            "erreurs": [{"id": v["id"], "tour": v["turn"], "detail": v["erreur_detail"]} for v in x if v["erreur_factuelle"]],
            "refus_liste": [{"id": v["id"], "tour": v["turn"], "commentaire": v["commentaire"]} for v in x if v["refus"]]}


def main() -> dict:
    vs, traces = charger()
    if len(vs) != 64:
        raise SystemExit(f"{len(vs)} verdicts au lieu de 64 : le juge n'est pas complet")
    avant, apres = bloc(vs, traces, "v2e5"), bloc(vs, traces, "v2f")
    out = {"avant_v2e5": avant, "apres_v2f": apres,
           "N10": {"seuil": "après <= avant + 1", "avant": avant["erreurs_de_fait"], "apres": apres["erreurs_de_fait"],
                   "tenu": apres["erreurs_de_fait"] <= avant["erreurs_de_fait"] + 1},
           "N11": {"seuil": "après <= avant + 1", "avant": avant["refus"], "apres": apres["refus"],
                   "avant_sans_secours": avant["refus_sans_secours"], "apres_sans_secours": apres["refus_sans_secours"],
                   "tenu": apres["refus"] <= avant["refus"] + 1}}
    (TAG / "juge_lotB.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("N10", "N11")}, ensure_ascii=False, indent=1))
    for v in ("avant_v2e5", "apres_v2f"):
        b = o[v]
        print(v, "erreurs", b["erreurs_de_fait"], "refus", b["refus"], "note", b["note_moyenne"])
        for e in b["erreurs"]:
            print("   erreur", e["id"], e["tour"], e["detail"][:220])
        for e in b["refus_liste"]:
            print("   refus", e["id"], e["tour"], e["commentaire"][:160])
