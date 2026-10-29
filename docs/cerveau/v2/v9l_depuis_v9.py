"""Écrit la consigne v9 allégée (« v9l ») depuis la v9 b403fa4aefd9, à l'octet. EXPÉRIMENTALE : bras C de la recette du
lot du vérificateur (`docs/chiffres/PROPOSITION-recette-lot.md`, section 2), texte validé par Jarvis le 29/10 comme bras
C seulement ; s'il est retenu, Matteo le voit avant toute prod. Son sha n'est pas dans `src/v2/prompt.py::VALIDES`.

Un changement : les deux lignes qui demandent au modèle ce que le code fait déjà (B285 nomme une valeur hors de sa
proposition, nom distinctif, jamais ambigu ; un chiffre national est hors règle) sont remplacées par une seule. Mesure
qui le motive (`docs/chiffres/mesures/latence_v9.json`, 29/10) : le raisonnement de la 1re rédaction est 1,65 fois plus
long en v9 qu'en v8 à débit égal, peu lié au nombre de jetons ; qu'une consigne plus courte le réduise est supposé, et
c'est ce que le bras C mesure.

Usage : python docs/cerveau/v2/v9l_depuis_v9.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V9_SHA = "b403fa4aefd94d86f3c6375bedf8ec4a57f46afd4027f81ba586827a0f4cc24f"
AVANT = ("- La phrase qui porte un jeton de valeur désigne sa formation par son identifiant, et aucune autre formation : "
         "dans une liste, chaque puce qui porte un chiffre reprend l'identifiant, par exemple « - BUT de Rodez [[psup:2495]] "
         ": [[psup:2495#Places]] » ; un intertitre ou une phrase précédente ne suffit pas. Pour comparer deux formations, fais "
         "deux phrases, ou sépare-les par un point-virgule, chacune avec son identifiant.\n"
         "- Dans une liste, sous un intertitre ou après un point-virgule, chaque partie qui porte un chiffre reprend "
         "l'identifiant de sa formation ; sinon le code écrit le nom de la formation à côté du chiffre.\n")
APRES = ("- Ne place jamais le jeton de valeur d'une formation dans une phrase qui en désigne une autre ; ailleurs, le code "
         "écrit le nom de la formation à côté du chiffre.\n")


def main() -> int:
    octets = (ICI / "prompt_conseiller_v9.txt").read_bytes()
    assert hashlib.sha256(octets).hexdigest() == V9_SHA, "la v9 lue n'est pas b403fa4aefd9"
    texte = octets.decode("utf-8")
    assert texte.count(AVANT) == 1
    texte = texte.replace(AVANT, APRES)
    (ICI / "prompt_conseiller_v9l.txt").write_bytes(texte.encode("utf-8"))
    print(hashlib.sha256(texte.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
