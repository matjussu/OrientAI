"""Rejeu du vérificateur de chiffres sur toutes les réponses archivées : celui de main (avant le lot v2) contre celui de
la branche (fractions orales, phrase d'ouverture de liste, « toute la France »). Critère écrit avant le run (Jarvis,
13/10) : seuls les verdicts des formes orales changent.

Corpus : chaque ligne de `results/**/*.jsonl` qui porte une trace v2 (`trace.outils`) ; textes contrôlés : chaque
brouillon (`trace.brouillons`) et la réponse finale (`answer`). Valeurs : celles des outils de la conversation jusqu'à
ce tour (même fichier, même id, tours inférieurs ou égaux), comme `EtatConversation.valeurs`.
Usage : python docs/v2/mesures/rejeu_verificateur.py <verificateur_de_main.py>
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as neuf  # noqa: E402

spec = importlib.util.spec_from_file_location("verificateur_main", sys.argv[1])
ancien = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ancien)


def lecture(mod, texte, valeurs):
    r = mod.verifier(texte, valeurs)
    na = sorted((round(c["valeur"], 2), c["unite"], c["ligne"]) for c in r["non_adosses"])
    mn = sorted((round(c["valeur"], 2), c["unite"], c["ligne"]) for c in mod.mal_nommes(texte, r["adosses"], valeurs))
    return na, mn


def main() -> int:
    convs = defaultdict(list)
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        for k, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in l:
                continue
            try:
                x = json.loads(l)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if isinstance(t, dict) and isinstance(t.get("outils"), list):
                convs[(str(p.relative_to(RACINE)), x.get("id"))].append((x.get("turn") or 0, k, x))
    textes = diff = 0
    oraux = autres = 0
    sorties = []
    for (fichier, cid), tours in convs.items():
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            for texte in [*(t.get("brouillons") or []), x.get("answer") or ""]:
                if not texte:
                    continue
                textes += 1
                a, b = lecture(ancien, texte, valeurs), lecture(neuf, texte, valeurs)
                if a == b:
                    continue
                diff += 1
                lignes = {z[2] for z in (*a[0], *a[1], *b[0], *b[1])} - ({z[2] for z in (*a[0], *a[1])}
                                                                        & {z[2] for z in (*b[0], *b[1])})
                oral = any(neuf._fractions(lg) or neuf._NATIONAL.search(lg) and not ancien._NATIONAL.search(lg)
                           or neuf._intro_de_liste(lg, texte) for lg in lignes) or any(
                    neuf.est_fraction(z[1]) for z in (*b[0], *b[1]))
                oraux += oral
                autres += not oral
                sorties.append(f"[{'oral' if oral else 'AUTRE'}] {fichier} {cid} t{x.get('turn')}\n"
                               f"   main   : NA {[(v, u) for v, u, _ in a[0]]} MN {[(v, u) for v, u, _ in a[1]]}\n"
                               f"   branche: NA {[(v, u) for v, u, _ in b[0]]} MN {[(v, u) for v, u, _ in b[1]]}\n"
                               + "".join(f"   | {lg[:160]}\n" for lg in sorted(lignes)))
    print(f"conversations {len(convs)}, textes contrôlés {textes}, verdicts changés {diff} "
          f"(formes orales {oraux}, AUTRES {autres})\n")
    print("\n".join(sorties))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
