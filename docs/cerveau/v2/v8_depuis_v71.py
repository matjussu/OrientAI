"""Écrit la consigne v8 depuis la v7.1, à l'octet (lot 1 éco-gestion, ordre 2026-10-22-1450, B119).

Un seul changement, tout le reste de la v7.1 inchangé : la section « Hors des maths, de l'informatique et de la santé »
ne nomme plus les domaines couverts. Sa première puce commence par l'emplacement {{PERIMETRE}}, rempli par le code avec
la phrase calculée depuis la base (`src/v2/perimetre.py`) : la liste des domaines couverts, puis celle des domaines non
couverts, le droit compris. Règle de Matteo (ordre 2026-10-22-1450) : la phrase de périmètre se fait par mécanisme, pas
par un micro-correctif du prompt. Mesure qui fonde le changement : la v7.1 dit « les maths, l'informatique, le numérique
et la santé » (l. 58-59) ; avec l'économie-gestion en base, la phrase serait fausse, et elle devrait être réécrite à
chaque domaine.

Usage : python docs/cerveau/v2/v8_depuis_v71.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V71_SHA = "e1c46652af9e684381b79b3e5e96169114701045a2925ff6f4a76df9d6ae65f1"

REMPLACEMENTS = [
    ("Hors des maths, de l'informatique et de la santé\n"
     "- Tes sources couvrent en détail les maths, l'informatique, le numérique et la santé. Pour un autre domaine, donne "
     "une réponse générale honnête, sans chiffres, et dis que ce domaine n'est pas encore couvert en détail.\n",
     "Hors des domaines couverts\n"
     "- {{PERIMETRE}} Pour un autre domaine, donne une réponse générale honnête, sans chiffres, et dis que ce domaine "
     "n'est pas encore couvert en détail.\n"),
]


def main() -> int:
    octets = (ICI / "prompt_conseiller_v7_1.txt").read_bytes()
    assert hashlib.sha256(octets).hexdigest() == V71_SHA, "la v7.1 lue n'est pas la v7.1 validée"
    texte = octets.decode("utf-8")
    for avant, apres in REMPLACEMENTS:
        assert texte.count(avant) == 1, avant[:50]
        texte = texte.replace(avant, apres)
    (ICI / "prompt_conseiller_v8.txt").write_bytes(texte.encode("utf-8"))
    print(hashlib.sha256(texte.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
