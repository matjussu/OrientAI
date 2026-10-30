"""Chantier vitesse, L3 « savoir d'office » : déclencheur des sections de santé, mesuré sur les 165 tours. 0 USD.

Question : une expression sur les messages de l'élève (question et messages précédents) peut-elle dire au code quand
rendre d'office les sections de la réforme des études de santé (`sp-reforme-sante-*`) et de l'admission en IFMK
(`legi-arrete-admission-ifmk-*`, `legi-csp-d4321-*`), que le modèle reconstruit de mémoire au 1er appel (savoir.txt) ?
On compte, par domaine : déclencheur posé ou non, et sections cherchées par le modèle dans le tour ou non.
Sortie : `declencheur_sante.txt`.
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
from commun import tours_banc  # noqa: E402
from phase0 import JEUX  # noqa: E402

SANTE = re.compile(r"\b(PASS|L\.?AS)\b|kin[ée]|masseur|m[ée]decin|ma[ïi]eutique|sage[- ]femme|odonto|dentaire|dentiste"
                   r"|pharma|MMOPK?|PACES|[ée]tudes de sant[ée]", re.I)
SECTIONS = re.compile(r"sp-reforme-sante|legi-arrete-admission-ifmk|legi-csp-d4321")


def main() -> None:
    compte, manques = Counter(), []
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            if t["appels"] is None:
                continue
            dom = t["id"].split("-")[1]
            texte = " ".join([t["question"] or ""] + [h.get("content", "") for h in t["history"] or []
                                                       if h.get("role") == "user"])
            pose = bool(SANTE.search(texte))
            cherchees = any(SECTIONS.search(s) for o in t["outils"] if o["nom"] == "chercher_connaissance"
                            for s in (o.get("meta") or {}).get("sections", []))
            compte[(dom, pose, cherchees)] += 1
            if cherchees and not pose:
                manques.append(f"{t['id']} : {(t['question'] or '')[:100]}")
    out = ["# Déclencheur des sections de santé, sur les 165 tours (domaine, déclencheur posé, sections cherchées)\n"]
    out += [f"{d} déclencheur={p!s:5s} cherchées={c!s:5s} : {n}" for (d, p, c), n in sorted(compte.items())]
    out += ["", "Sections cherchées sans déclencheur :"] + manques
    open(os.path.join(ICI, "declencheur_sante.txt"), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
