"""Écrit la consigne v11 depuis la v10, à l'octet (mémoire de l'élève, version v2w, ordre 2026-11-14-1900).

Un seul changement : trois puces ajoutées sous la règle « Quand l'élève dit quelque chose de lui [...] » (l.57 de la
v10), comme le dit PLAN-MOTEUR v1.1, 3.2. Leur texte n'est pas tapé ici : il est lu dans `src/v2/memoire_textes.json`,
recopié par script depuis PLAN-MOTEUR (docs/memoire/textes_valides.py). Validé par Matteo : puces 1 et 3 en 15372,
puce 2 réécrite par lui et validée mot pour mot en 15378 (relayée par Jarvis, ordre 2026-11-14-1815).

Usage : python docs/cerveau/v2/v11_depuis_v10.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
V10_SHA = "8c50fd5d24421a0c44b8979fb21acfe588c21c4dac5da62f23d7b3dac7c192b6"
ANCRE = ("- Quand l'élève dit quelque chose de lui (bac, spécialités, moyenne, ville, contraintes, envies), enregistre-le avec "
         "mettre_a_jour_profil. Ne redemande jamais ce qui est déjà dans son profil.\n")


def main() -> None:
    octets = (ICI / "prompt_conseiller_v10.txt").read_bytes()
    if hashlib.sha256(octets).hexdigest() != V10_SHA:
        raise SystemExit("v10 modifiée : sha256 attendu " + V10_SHA[:12])
    texte = octets.decode("utf-8")
    if texte.count(ANCRE) != 1:
        raise SystemExit("ancre de la l.57 introuvable ou multiple dans la v10")
    puces = json.loads((RACINE / "src/v2/memoire_textes.json").read_text(encoding="utf-8"))["v11"]
    v11 = texte.replace(ANCRE, ANCRE + "".join(p + "\n" for p in puces))
    cible = ICI / "prompt_conseiller_v11.txt"
    cible.write_bytes(v11.encode("utf-8"))
    print(cible, hashlib.sha256(cible.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
