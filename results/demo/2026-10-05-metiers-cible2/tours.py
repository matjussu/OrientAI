"""Détail par tour du rejeu Q3 + Q4, tiré de `decision.json` (rien n'est recopié à la main).

    python results/demo/2026-10-05-metiers-cible/tours.py

Écrit `TOURS.md` : pour chaque tour, les critères, chaque appel de l'outil `metiers` (arguments, nombre de métiers
rendus, candidats proposés, caractères rendus), les métiers cités et leur adossement, les fausses absences, et si
l'attribution a été ajoutée par le code. Compte aussi le coût recompté depuis les réponses brutes.
"""
from __future__ import annotations

import json
from pathlib import Path

ICI = Path(__file__).resolve().parent


def main() -> int:
    d = json.loads((ICI / "decision.json").read_text(encoding="utf-8"))
    lignes = [f"# Rejeu Q3 + Q4 des métiers : détail par tour (verdict {d['verdict']})", ""]
    recompte = 0.0
    for f in sorted(ICI.glob("reponses_v2h_passe*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        recompte += sum(t["cout_usd"] or 0 for c in r["conversations"] for t in c["tours"])
    lignes += [f"Coût recompté tour par tour depuis les réponses brutes : {recompte:.4f} USD "
               f"(décision : {d['cout_total_usd']} USD).", ""]
    for p, j in d["passes"].items():
        lignes += [f"## {p} : {'verte' if j['verte'] else 'rouge'}, critères propres {j["propres"]} sur 2, "
                   f"c1 à c3 rouges : {j['c123_rouge'] or 'aucun'}, {j['cout_usd']} USD", ""]
        for q, v in j["questions"].items():
            for t in v["tours"]:
                crit = " ".join(f"{k} {'ok' if t[k] else 'ROUGE'}" for k in ("c1", "c2", "c3", "c4"))
                lignes.append(f"- **{q}.{t['tour']}** ({t['cout_usd']} USD) : {crit} ; propre "
                              f"{'ok' if t['propre'] else 'ROUGE'} ; C5 déclenché : {bool(t['c5_declenche'])} ; "
                              f"attribution ajoutée par le code : {bool(t['attribution_ajoutee'])}")
                for a in t["appels_metiers"] or []:
                    cand = f", candidats {a['candidats']}" if a.get("candidats") else ""
                    lignes.append(f"  - metiers({json.dumps(a['arguments'], ensure_ascii=False)}) : {a['nb']} métier(s) "
                                  f"rendu(s){cand}, {a['caracteres']} caractères")
                autres = [o for o in t["outils"] if o[0] != "metiers"]
                if autres:
                    lignes.append("  - autres outils : " + ", ".join(o[0] for o in autres))
                lignes.append(f"  - métiers cités ({len(t['metiers_nommes'])}) : "
                              f"{', '.join(t['metiers_nommes']) or 'aucun'} ; non adossés : "
                              f"{', '.join(t['non_adosses']) or 'aucun'} ; fausses absences : "
                              f"{len(t['fausses_absences'])}")
        lignes.append("")
    (ICI / "TOURS.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"recompte {recompte:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
