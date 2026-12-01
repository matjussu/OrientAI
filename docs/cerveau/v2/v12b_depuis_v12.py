"""Écrit la consigne v12b depuis la v12, à l'octet (ordre 2026-11-30-1950, Claudette 2). ÉCARTÉE par Matteo le 01/12
(16166 à 16170, pas de principes généraux) ; gardée pour la trace. Elle part de la v12 proposée du 30/11 (b426e2d6aa04,
`v12_depuis_v11.py --l24 fiche --l7 recrite`) et refuse la v12 validée. Raisons et mesures : `docs/cerveau/v2/CONCEPTION-v12-texte-du-modele.md`.

Deux principes, et eux seuls :
- l.25 réécrite (B772) : une absence se dit comme une absence de nos sources ; « non publié » seulement quand l'outil
  dit que sa source ne publie pas. La v11 disait « dis qu'il n'est pas publié » pour tout chiffre absent ; au banc
  vérité du 30/11, sur 3 phrases d'absence « publié », 1 la prête à l'établissement (Q5, Institut catholique), alors que
  la sortie disait « non disponible » (`results/demo/2026-11-30-banc-verite/LECTURE.md`, ligne A2).
- une ligne ajoutée après la l.31 (B38, B773, B780, et B49) : un jugement, une généralité ou une comparaison ne s'écrit
  que porté par un résultat d'outil, ou montré par les chiffres lus pour chaque formation qu'il couvre. Banc vérité :
  B38 3 fois sur 31 occasions, B773 1 sur 27, B780 1 cas hors groupe ; aucune de ces phrases n'était dans une sortie.

Usage : python docs/cerveau/v2/v12b_depuis_v12.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V12_SHA = "b426e2d6aa04711600f98a1f94ade753f8667000fd4d153af30653ddb525a293"

L25_V12 = ("- Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre non publié n'est jamais "
           "un zéro : dis qu'il n'est pas publié, et pourquoi si l'outil le dit.\n")
L25_V12B = ("- Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre absent n'est jamais un "
            "zéro : dis que tu ne l'as pas, et pourquoi si l'outil le dit. Ne dis qu'un chiffre n'est pas publié que si "
            "l'outil le dit, et de la source qu'il nomme, jamais d'un établissement à sa place.\n")
L31 = ("- La sélectivité, le statut (public ou privé), l'alternance, le coût d'une formation et la région d'une ville se "
       "lisent dans les outils, jamais de mémoire.\n")
L31_AJOUT = ("- Un jugement, une généralité ou une comparaison (« la plupart », « rarement », « la même pour tous », « sans "
             "sélection », « moins demandée ») ne s'écrit que si un résultat d'outil de cette conversation le dit, ou si "
             "les chiffres que tu as lus le montrent pour chaque formation qu'il couvre. Sinon, donne les faits, sans le "
             "jugement.\n")


def v12b_depuis(texte_v12: str) -> str:
    lignes = texte_v12.splitlines(keepends=True)
    if lignes[24] != L25_V12 or lignes[30] != L31:
        raise SystemExit("v12 : ligne 25 ou 31 inattendue")
    lignes[24] = L25_V12B
    lignes.insert(31, L31_AJOUT)
    return "".join(lignes)


def main() -> None:
    octets = (ICI / "prompt_conseiller_v12.txt").read_bytes()
    if hashlib.sha256(octets).hexdigest() != V12_SHA:
        raise SystemExit("v12 modifiée : sha256 attendu " + V12_SHA[:12])
    cible = ICI / "prompt_conseiller_v12b.txt"
    cible.write_bytes(v12b_depuis(octets.decode("utf-8")).encode("utf-8"))
    print(cible, hashlib.sha256(cible.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
