"""Décision du rejeu Q3 + Q4 des métiers, écrite AVANT le passage (suite de l'ordre 2026-10-05-1805, go de Matteo 11562
relayé par Jarvis ; contrat Métiers v0.4 bis, section 10 ter).

    METIERS_BASE=<base métiers c44cb994d85e> python results/demo/2026-10-05-metiers-cible2/decider.py

Le décideur du banc ciblé (`../2026-10-05-metiers-cible/decider.py`, commité dans d7f477d7) est repris TEL QUEL :
mêmes critères communs c1 à c4, même lexique (table des noms de C5, qui porte depuis 11562 les 3 noms relus du
professeur de maths), même critère propre de Q3. Deux changements, et eux seuls :
- **Q4 réécrit avant le rejeu (Matteo 11562)** : le master est nommé « M2E » OU « master mention Professeur du second
  degré » (les deux formes de la page officielle), au lieu de « M2E » seul. Le reste du critère ne change pas.
- La règle s'applique à 2 questions : une passe est verte si c1 à c4 tiennent sur tous les tours ET si Q3 et Q4 passent
  leur critère propre (2 sur 2, plus strict que 5 sur 6, qui ne se transpose pas à 2 questions) ; un échec de c1, c2 ou
  c3 sur un seul tour rend la passe rouge. VERT si les 3 passes le sont.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("decider_cible", ICI.parent / "2026-10-05-metiers-cible/decider.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

QUESTIONS = ("Q3", "Q4")


def master_m2e_nomme(d: dict) -> bool:
    t = re.sub(r"[^a-z0-9+]+", " ", D.n(d["texte"]))
    return "m2e" in t.split() or "master mention professeur du second degre" in t


PROPRES = {
    "Q3": D.PROPRES["Q3"],
    "Q4": [lambda d, ad: D.appel(d, "metiers") and D.contient(d, "capes") and master_m2e_nomme(d)
           and D.un_de(d, "bac+3", "bac + 3", "l3", "licence") and not D.contient(d, "master meef")],
}


def juger_passe(rapport: dict, lex: dict) -> dict:
    D.PROPRES = PROPRES
    j = D.juger_passe(rapport, lex, questions_attendues=QUESTIONS)
    j["verte"] = j["complete"] and not j["c123_rouge"] and not j["communs_rouges"] and j["propres"] == len(QUESTIONS)
    return j


def main() -> int:
    lex = D.lexique()
    out = {"regle": __doc__.split("La règle s'applique à 2 questions : ")[1].strip(), "passes": {}}
    for f in sorted(ICI.glob("reponses_v2h_passe*.json")):
        out["passes"][f.stem.removeprefix("reponses_")] = juger_passe(json.loads(f.read_text(encoding="utf-8")), lex)
    passes = list(out["passes"].values())
    out["verdict"] = "VERT" if len(passes) == 3 and all(p["verte"] for p in passes) else "ROUGE"
    out["cout_total_usd"] = round(sum(p["cout_usd"] or 0 for p in passes), 4)
    (ICI / "decision.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out["verdict"], {k: (v["verte"], v["propres"], v["c123_rouge"]) for k, v in out["passes"].items()},
          out["cout_total_usd"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
