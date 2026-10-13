"""Audit 3 (ordre 2026-10-13-1018) : d'où viennent les points perdus en couverture et en compréhension (v2i, banc de
recette du 12-13/10), et ce qui sépare la v2i de ChatGPT sur les 34 tours communs. Lecture seule, aucun modèle.
Rejouable :

    python3 docs/forme/audits_2026-10-13/couverture.py

Méthode, écrite avant l'agrégat :
- notes : `results/multiversion/2026-10-12_recette_v2i/judge_v2/verdicts.jsonl` (lecture S, une passe, Opus 5.5 effort
  low) ; v2i = 79 tours, chatgpt_web = 34 tours ;
- causes : `couverture_codage.json`, codé à la main depuis le commentaire du juge, une cause principale par critère ;
- point perdu = 5 - note ; on additionne les points perdus par cause ;
- complétude, contrôlée et bloquante : tout tour v2i noté sous 5 sur un critère DOIT avoir une cause pour ce critère,
  et aucune cause ne doit viser un critère noté 5 ; sinon le script échoue (un compte sur un codage troué ne prouve rien) ;
- écart avec ChatGPT : sur les 34 tours communs, (note ChatGPT - note v2i) par tour, additionné par cause v2i.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
VERDICTS = RACINE / "results/multiversion/2026-10-12_recette_v2i/judge_v2/verdicts.jsonl"
CRITERES = ("couverture", "comprehension")


def main() -> int:
    v = [json.loads(l) for l in VERDICTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    par = defaultdict(dict)
    for x in v:
        par[x["version"]][f"{x['id']}.{x['turn']}"] = x
    vi, cg = par["v2i"], par["chatgpt_web"]
    codage = json.loads((ICI / "couverture_codage.json").read_text(encoding="utf-8"))["codage"]
    trous = [(t, c) for t, x in vi.items() for c in CRITERES if x[c] < 5 and not (codage.get(t) or {}).get(c)]
    en_trop = [(t, c) for t, k in codage.items() for c in CRITERES if k.get(c) and vi[t][c] == 5]
    if trous or en_trop or len(vi) != 79 or len(cg) != 34:
        print(f"CODAGE INCOMPLET : trous {trous} ; en trop {en_trop} ; v2i {len(vi)} ; chatgpt {len(cg)}")
        return 1
    out = {"tours_v2i": len(vi), "tours_communs": len(cg)}
    for c in CRITERES:
        pertes, tours, ecart = Counter(), Counter(), Counter()
        for t, x in vi.items():
            if x[c] < 5:
                pertes[codage[t][c]] += 5 - x[c]
                tours[codage[t][c]] += 1
        for t in cg:
            d = cg[t][c] - vi[t][c]
            ecart[(codage.get(t) or {}).get(c) or "v2i_a_5"] += d
        out[c] = {"moyenne_v2i_79": round(sum(x[c] for x in vi.values()) / len(vi), 3),
                  "moyenne_v2i_34": round(sum(vi[t][c] for t in cg) / len(cg), 3),
                  "moyenne_chatgpt_34": round(sum(cg[t][c] for t in cg) / len(cg), 3),
                  "points_perdus_v2i_79": sum(pertes.values()), "par_cause": dict(pertes.most_common()),
                  "tours_par_cause": dict(tours.most_common()),
                  "ecart_chatgpt_moins_v2i_34": sum(ecart.values()), "ecart_par_cause_v2i": dict(ecart.most_common()),
                  "tours_ou_chatgpt_devant": sorted(t for t in cg if cg[t][c] > vi[t][c]),
                  "tours_ou_v2i_devant": sorted(t for t in cg if cg[t][c] < vi[t][c])}
    out["cause_echec_du_juge_v2i"] = dict(Counter(x["cause_echec"] for x in vi.values()).most_common())
    (ICI / "couverture.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
