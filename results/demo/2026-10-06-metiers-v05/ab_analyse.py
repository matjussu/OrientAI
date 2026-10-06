"""Lecture de `ab_appels.jsonl` (mesure A/B appel par appel, candidat contre prod) : par tour et par code, coût, durée,
appels au modèle par motif (outil, réponse, réécriture) avec tokens d'entrée et de sortie, caractères de texte et de
raisonnement, et le détail des tokens de raisonnement si l'API les expose dans `usage`. Aucun appel.

    python results/demo/2026-10-06-metiers-v05/ab_analyse.py > ab_analyse.md
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
PRIX_GLM = (1.4, 4.4)          # USD par million de tokens, entrée et sortie (src/eval/battery/config.py, PRICES)


def raisonnement(u) -> int | None:
    """Tokens de raisonnement si l'objet usage les détaille (champ variable selon l'API), sinon None."""
    if not isinstance(u, dict):
        return None
    for cle in ("reasoning_tokens", "completion_tokens_details"):
        v = u.get(cle)
        if isinstance(v, int):
            return v
        if isinstance(v, dict) and isinstance(v.get("reasoning_tokens"), int):
            return v["reasoning_tokens"]
    return None


def main() -> None:
    toutes = [json.loads(l) for l in (ICI / "ab_appels.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    perdus = [x for x in toutes if x.get("perdu") or "appels" not in x]
    lignes = [x for x in toutes if x not in perdus]
    print("# Mesure A/B appel par appel : candidat `6d7baa92f6eb` contre prod `1bcaad534375`\n")
    for x in perdus:
        print(f"- Tour perdu : {x['code']} {x['tour']} : {x.get('erreur')} (compté {x.get('compte_par_la_garde_usd', 0.2)} "
              "USD par la garde)")
    print(f"Tours joués : {len(lignes)} ; coût total : {sum(x['cout_usd'] or 0 for x in lignes):.4f} USD.\n")
    print("| Tour | Code | Coût | Durée (s) | Brouillons | Appels GLM | Outil (n, sortie tok) | Réponse (n, sortie tok) | "
          "Réécriture (n, sortie tok) | Entrée tok totale | Car. raisonnement | Car. outils | Relevés du 1er brouillon |")
    print("|---|---|---:|---:|---|---:|---|---|---|---:|---:|---:|---|")
    for x in sorted(lignes, key=lambda x: (x["tour"], x["code"])):
        par = defaultdict(lambda: [0, 0])
        for a in x["appels"]:
            par[a["motif"]][0] += 1
            par[a["motif"]][1] += a["sortie"] or 0
        f = lambda m: f"{par[m][0]}, {par[m][1]}" if par[m][0] else "-"
        print(f"| {x['tour']} | {x['code']} | {x['cout_usd']} | {x['duree_s']} | {x['brouillons']} | {len(x['appels'])} | "
              f"{f('outil')} | {f('réponse')} | {f('réécriture')} | {sum(a['entree'] or 0 for a in x['appels'])} | "
              f"{sum(a['car_raisonnement'] for a in x['appels'])} | {sum(o['car'] for o in x['outils'])} | "
              f"{', '.join(x['releves_brouillon1']) or '-'} |")
    print("\n## Appel par appel\n")
    for x in sorted(lignes, key=lambda x: (x["tour"], x["code"])):
        print(f"### {x['tour']}, {x['code']}" + (f" (ERREUR {x['erreur']})" if x.get("erreur") else ""))
        print("| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement "
              "| Raisonnement tok (usage) |")
        print("|---:|---|---|---:|---:|---:|---:|---:|---:|---:|")
        glm_usages = [u for u in x["usage_brut"] if isinstance(u, dict) and u.get("prompt_tokens", 0) > 3000] or x["usage_brut"]
        for i, a in enumerate(x["appels"]):
            u = glm_usages[i] if i < len(glm_usages) else None
            print(f"| {a['n']} | {a['phase']} | {a['motif']} | {a['secondes']} | {a['entree']} | {a['sortie']} | "
                  f"{(a['sortie'] or 0) * PRIX_GLM[1] / 1e6:.4f} | {a['car_texte']} | {a['car_raisonnement']} | "
                  f"{raisonnement(u)} |")
        print(f"\nOutils : {[(o['nom'], o['car']) for o in x['outils']]}\n")
    print("## Champs de `usage` rendus par l'API (premier appel)\n")
    for x in lignes[:1]:
        print("```\n" + json.dumps(x["usage_brut"][:2], ensure_ascii=False, indent=1) + "\n```")


if __name__ == "__main__":
    main()
