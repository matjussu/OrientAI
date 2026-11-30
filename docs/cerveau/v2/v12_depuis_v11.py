"""Écrit la consigne v12 depuis la v11, à l'octet (ordre 2026-11-30-1950, Claudette 2). PROPOSITION : rien n'est servi
sans la validation par Matteo du texte exact.

Trois lignes changent, et elles seules :
- l.7 (B484, demande de Jarvis du 30/11) : l'exemple « 1 candidat sur 2 a reçu une proposition » est la lecture
  du taux d'accès que B484 corrige ; récrit dans les mots de la phrase validée. Variante proposée à Matteo : le
  supprimer et garder le seul exemple des diplômés.
- l.24 (B484) : le taux d'accès s'explique avec la phrase validée par Matteo le 30/11 (Telegram 16149, relayée par
  Jarvis dans l'ordre 2026-11-30-1950), recopiée ci-dessous dans PHRASE_TAUX. La v11 disait « c'est la part des
  candidats qui ont reçu une proposition » : 9 352 taux sur 13 170 à 5 points ou plus de cette lecture
  (`docs/catalogue/revue/relecture-prod/M9.md`, cité par B484).
- l.47 (B779) : la v11 dit que les seuls montants de metiers sont la rémunération d'une formation ; metiers rend aussi
  le salaire du débutant selon l'Onisep (gabarit `V06_SALAIRE`, `src/v2/metiers.py`), 885 métiers en portent un dans la
  base 9956b97769a3 (requête sur `fait_metier_lu`, indicateur `salaire_debutant_onisep`, 30/11).

B418 (résumé de conversation) n'est pas ici : sa phrase est dans la consigne du résumé (`src/v2/memoire_textes.json`,
clé `resume`), pas dans la consigne du conseiller. Voir `docs/memoire/textes_valides.py`.

Contrôle de recopie : `--verifier <note d'ordre>` exige que PHRASE_TAUX figure telle quelle dans la note d'ordre du vault.

Usage : python docs/cerveau/v2/v12_depuis_v11.py [--verifier <chemin de la note d'ordre>]
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V11_SHA = "b76f2e49189ea79747a4d71368e0ce15714f223e36652d6bea65345c2e961ee3"

PHRASE_TAUX = ("Sur tous les candidats qui ont postulé à cette formation, N % ont reçu une proposition d'admission, ou en "
               "auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont "
               "refusée.")

L24_V11 = ("- Le taux d'accès n'est pas une chance d'être admis : c'est la part des candidats qui ont reçu une "
           "proposition. Ne le transforme jamais en « tes chances ».\n")
L24_V12 = ("- Le taux d'accès n'est pas une chance d'être admis. Pour une formation de Parcoursup, explique-le avec ces "
           f"mots, N étant le taux de sa fiche : « {PHRASE_TAUX} » Pour un master, reprends la définition que donne sa "
           "fiche. Ne le transforme jamais en « tes chances ».\n")

L47_V11 = ("- Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel "
           "que l'outil l'écrit, par exemple [[m-3f2a91c0]]. Les seuls montants que rend metiers sont la rémunération "
           "d'une formation : cite-les comme tels, jamais comme un salaire de métier.\n")
L47_V12 = ("- Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel "
           "que l'outil l'écrit, par exemple [[m-3f2a91c0]]. metiers rend deux sortes de montants : le salaire du "
           "débutant d'un métier selon l'Onisep, à citer tel quel, avec sa précision et en nommant l'Onisep ; la "
           "rémunération perçue pendant une formation, à citer comme telle, jamais comme un salaire de métier.\n")

L7_V11 = ("- Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition », « 7 diplômés sur "
          "10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu "
          "par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.\n")
L7_V12 = ("- Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition d'admission, ou en "
          "aurait reçu une », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à "
          "l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en "
          "écarter de plus de 2 points et demi.\n")

REMPLACEMENTS = ((7, L7_V11, L7_V12), (24, L24_V11, L24_V12), (47, L47_V11, L47_V12))


def v12_depuis(texte_v11: str) -> str:
    lignes = texte_v11.splitlines(keepends=True)
    for numero, avant, apres in REMPLACEMENTS:
        if lignes[numero - 1] != avant:
            raise SystemExit(f"v11, ligne {numero} : texte inattendu")
        lignes[numero - 1] = apres
    return "".join(lignes)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier")
    a = ap.parse_args()
    if a.verifier:
        note = Path(a.verifier).read_text(encoding="utf-8")
        if f"« {PHRASE_TAUX} »" not in note:
            raise SystemExit("PHRASE_TAUX absente telle quelle de la note d'ordre")
        print("PHRASE_TAUX présente telle quelle dans", a.verifier)
    octets = (ICI / "prompt_conseiller_v11.txt").read_bytes()
    if hashlib.sha256(octets).hexdigest() != V11_SHA:
        raise SystemExit("v11 modifiée : sha256 attendu " + V11_SHA[:12])
    cible = ICI / "prompt_conseiller_v12.txt"
    cible.write_bytes(v12_depuis(octets.decode("utf-8")).encode("utf-8"))
    print(cible, hashlib.sha256(cible.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
