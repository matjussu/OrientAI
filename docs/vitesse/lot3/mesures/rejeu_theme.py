"""Chantier vitesse, L3 marche M2 : retirer `theme` de `chercher_connaissance` change-t-il ce qui est rendu ? 0 USD.

Rejeu hors ligne des appels à `chercher_connaissance` des 165 tours (`phase0.JEUX`), sur le corpus de procédures
versionné (`data/procedures`, sans la base C), avec le thème choisi par le modèle et sans thème :
- liste lexicale complète (`Corpus._lexicale`, où le thème départage à score bm25 égal) ;
- sections rendues en mode lexical (`Corpus.chercher` sans vecteur).
Ce que ce rejeu ne couvre pas : en mode mixte (la prod), le thème départage aussi à score fusionné égal ; sans les
embeddings des questions (appel payant), ce cas n'est pas rejoué. Si les listes lexicales sont identiques, la seule
différence possible en mixte est cette égalité de score fusionné.
Sortie : `rejeu_theme.txt`.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
sys.path.insert(0, DEPOT)
from commun import tours_banc  # noqa: E402
from phase0 import JEUX  # noqa: E402
from src.v2.connaissance import Corpus, termes_requete  # noqa: E402


def main() -> None:
    c = Corpus()
    n = lex_diff = rendu_diff = cites_touches = 0
    themes = Counter()
    rangs = Counter()
    exemples = []
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            cites = set((t["trace"].get("citations") or []))
            for o in t["outils"]:
                if o["nom"] != "chercher_connaissance" or o.get("par_le_code"):
                    continue
                a = o.get("arguments")
                a = json.loads(a) if isinstance(a, str) else (a or {})
                q, th = a.get("question") or "", a.get("theme")
                if not q:
                    continue
                n += 1
                themes[th] += 1
                termes = termes_requete(q)
                l1, l2 = c._lexicale(termes, th), c._lexicale(termes, None)
                if l1 != l2:
                    lex_diff += 1
                    rangs[next(k for k, (x, y) in enumerate(zip(l1, l2)) if x != y) + 1] += 1
                avec = [s["id"] for s in c.chercher(q, th).sections]
                sans = [s["id"] for s in c.chercher(q, None).sections]
                if avec != sans:
                    rendu_diff += 1
                    touche = (set(avec) ^ set(sans)) & cites
                    cites_touches += bool(touche)
                    if len(exemples) < 5:
                        exemples.append(f"{t['id']} « {q[:70]} » {th} : avec {avec} ; sans {sans}"
                                        + (f" ; CITÉE touchée {sorted(touche)}" if touche else ""))
    out = ["# Rejeu du thème de chercher_connaissance, en lexical (165 tours)\n",
           f"Appels rejoués : {n} ; thèmes choisis : {dict(themes.most_common())}",
           f"Listes lexicales complètes différentes avec et sans thème : {lex_diff} sur {n} ; rang de la 1re "
           f"divergence (1 = en tête) : {sorted(rangs.items())}",
           f"Sections rendues (lexical, 4 au plus) différentes : {rendu_diff} sur {n}, dont {cites_touches} où une "
           f"section citée dans la réponse entre ou sort", "", "Exemples :"] + exemples
    open(os.path.join(ICI, "rejeu_theme.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
