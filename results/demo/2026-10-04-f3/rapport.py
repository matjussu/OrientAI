"""Assemble RAPPORT.md du re-banc F3 depuis reponses_passe{1,2,3}.json et decision.json (écrit par decider.py), au
format des tours du 03/10 (results/demo/2026-10-03/rapport.py, fonction tour_md, réutilisée), plus le bloc `fil` de la
v2g (C4, appels d'outils avec arguments). Aucun appel.

    .venv/bin/python results/demo/2026-10-04-f3/decider.py && .venv/bin/python results/demo/2026-10-04-f3/rapport.py
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("rapport_0310", ICI.parent / "2026-10-03" / "rapport.py")
r0310 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(r0310)


def fil_md(t: dict) -> list[str]:
    fin = next((e for e in reversed(t.get("evenements") or []) if e.get("type") == "done"), {})
    f = fin.get("fil") or {}
    appels = "; ".join(f"`{a.get('nom')}` {json.dumps(a.get('arguments'), ensure_ascii=False)}"
                       + (f" ERREUR {a['erreur']}" if a.get("erreur") else "") for a in f.get("appels") or [])
    return [f"- v2g : garantie des suites {f.get('garantie_suites')} ; c4_declenche {f.get('c4_declenche')} ; "
            f"c4_seul {f.get('c4_seul')} ; phrases retirées {len(f.get('phrases_retirees') or [])}",
            f"- Suites nommées dans la réponse : {', '.join(f.get('suites_nommees') or []) or 'aucune'}",
            f"- Appels avec arguments : {appels or 'aucun'}", ""]


def main():
    d = json.loads((ICI / "decision.json").read_text(encoding="utf-8"))
    passes = {p: json.loads((ICI / f"reponses_passe{p}.json").read_text(encoding="utf-8")) for p in (1, 2, 3)}
    c = d["criteres"]
    out = ["# Re-banc F3 du fil des maths : la v2g sur les 10 questions du banc démo (04/10/2026)", "",
           "Ordre 2026-10-04-1729 ; règle de décision écrite avant : `docs/debouches/fil_maths/CONTRAT-F2.md`, section 6 "
           "(seuil de C4 hors maths fixé par Matteo le 04/10 : 0 retrait d'une phrase juste). 3 passes sur une instance "
           "locale de `src/api` en v2g (`ORIENTIA_V2_VERSION=v2g`), même joueur et mêmes textes que le 03/10, sans juge, "
           "sans reformulation. Calcul : `decider.py` -> `decision.json`.", "",
           f"- Instance : {json.dumps(d['instance'], ensure_ascii=False)}",
           f"- Coût réel : {json.dumps(d['cout_reel_usd'], ensure_ascii=False)} USD (garde 0,95 par passe, 2,85 au total ; "
           "estimation avant le banc : 0,6 à 0,8 par passe).", "",
           f"## Verdict : {d['verdict']}", "",
           "| critère | verdict | ce qui l'établit |", "|---|---|---|",
           f"| 1. Q1 à Q3 : un outil qui lit la base ET une formation désignée, 3 passes sur 3 | {c['1_maths_lit_la_base_et_designe']['verdict']} | "
           + "; ".join(f"{k} {v['outils_base'] or 'aucun'} / {v['formations_designees']} désignée(s)"
                       for k, v in c['1_maths_lit_la_base_et_designe']['detail'].items()) + " |",
           f"| 2. Toute suite nommée adossée (C4), 0 exception | {c['2_suites_adossees']['verdict']} | "
           f"{len(c['2_suites_adossees']['tours_rouges'])} tour rouge sur {c['2_suites_adossees']['tours']} |",
           f"| 3. Chiffre d'insertion de master avec libellé et année | NON ÉPROUVÉ | "
           f"{len(c['3_insertion_master_libellee']['lignes'])} chiffre d'insertion de master cité dans les 36 réponses |",
           f"| 4. Q4 à Q10 inchangés (garanties, erreurs, coût +30 % au plus) | {c['4_hors_maths_inchange']['verdict']} | "
           f"garanties : {len(c['4_hors_maths_inchange']['garanties_ecarts'])} écart ; erreurs d'outil "
           f"{json.dumps(c['4_hors_maths_inchange']['appels_en_erreur'])} ; coût moyen par tour "
           f"{json.dumps(c['4_hors_maths_inchange']['cout_moyen_par_tour_usd'])} |",
           f"| 5. Réécritures dues à C4 (compte, pas un critère) | - | "
           f"{json.dumps(c['5_reecritures_c4']['declenchements'], ensure_ascii=False)} ; latence médiane de la même "
           f"question sans C4 : {c['5_reecritures_c4']['latence_mediane_meme_question_sans_c4_s']} s |",
           f"| 6. C4 hors maths : 0 retrait d'une phrase juste | {c['6_c4_hors_maths']['verdict']} | "
           f"{len(c['6_c4_hors_maths']['declenchements'])} déclenchement sur {c['6_c4_hors_maths']['tours']} tours |", "",
           f"Usage des nouveautés : `suites` appelé dans {', '.join(d['usage']['suites'])} ; filtre `domaines` : "
           + "; ".join(f"{x['tour']} {x['outil']} {x['domaines']}" for x in d["usage"]["filtre_domaines"]) + ".", ""]
    for qid in [conv["id"] for conv in passes[1]["conversations"]]:
        out += [f"## {qid}", ""]
        for p, rep in passes.items():
            conv = next(x for x in rep["conversations"] if x["id"] == qid)
            out += [f"### Passe {p}", ""]
            for t in conv["tours"]:
                lignes = r0310.tour_md(t)
                i = next(i for i, x in enumerate(lignes) if x.startswith("Appels d'outils"))
                out += lignes[:i] + fil_md(t) + lignes[i:]
    (ICI / "RAPPORT.md").write_text("\n".join(out), encoding="utf-8")
    print(ICI / "RAPPORT.md")


if __name__ == "__main__":
    main()
