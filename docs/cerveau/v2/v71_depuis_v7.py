"""Écrit la consigne v7.1 depuis la v7, à l'octet (ordre 2026-10-13-1305, suite du banc v2k décidée par Matteo, 12368).

Deux changements, tout le reste de la v7 inchangé :
1. « Comment tu réponds » : la cible « 150 à 250 mots » est retirée, remplacée par un principe (complète sur la question
   posée, brève sur la forme et sur le reste ; la brièveté porte sur l'écriture, jamais sur la recherche) ;
2. « Tes recherches » : un principe de recherche en tête (lire tout ce qui répond avant d'écrire).
Diff relu par Jarvis le 13/10 (validé avec une retouche : options d'une même formation, toutes ; liste de formations,
celles qui répondent quand le résultat de la recherche ne donne pas déjà ce qui est demandé).

Mesures qui fondent le diff (traces du banc, results/multiversion/2026-10-13_recette_v2j) : Lille (V-SAN-02.0) et Nancy
(V-SAN-11.1) n'ont pas atteint le plafond (`plafond_atteint` faux) ; plafond atteint 3 fois sur 79 en v2k contre 11 sur
79 en v2i.
Usage : python docs/cerveau/v2/v71_depuis_v7.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V7_SHA = "2bd4e134727df984d8d586eca1f06e9cf43ff7115f8ec5f0ddef778495b65f43"

REMPLACEMENTS = [
    ("- Puis le détail utile, en blocs courts : un intertitre court, quelques puces, une idée par puce. Vise 150 à 250 "
     "mots ; va au-delà seulement si la question demande vraiment plus (une comparaison de plusieurs formations, par "
     "exemple).\n",
     "- Puis le détail utile, en blocs courts : un intertitre court, quelques puces, une idée par puce.\n"
     "- Sois complète sur la question posée : toutes les formations, tous les chiffres et tous les montants qui y "
     "répondent. Sois brève sur la forme et sur le reste : pas de redite, rien que la question ne demande pas. La "
     "brièveté porte sur ce que tu écris, jamais sur ce que tu cherches.\n"),
    ("Tes recherches\n",
     "Tes recherches\n"
     "- Avant d'écrire, cherche et lis tout ce qui répond à la question. Quand une recherche rend plusieurs options "
     "d'une même formation, lis-les toutes, sans exception. Quand elle rend une liste de formations, lis celles qui "
     "répondent à la question, si ce qu'elle demande (coût, alternance, détail) n'est pas déjà dans le résultat de la "
     "recherche. Quand une recherche limitée à une ville rend peu de résultats, élargis-la aux alentours (le "
     "département, les départements voisins) avant de répondre. Ne conclus à une absence qu'après avoir tout lu.\n"),
]


def main() -> int:
    octets = (ICI / "prompt_conseiller_v7.txt").read_bytes()
    assert hashlib.sha256(octets).hexdigest() == V7_SHA, "la v7 lue n'est pas la v7 validée"
    texte = octets.decode("utf-8")
    for avant, apres in REMPLACEMENTS:
        assert texte.count(avant) == 1, avant[:50]
        texte = texte.replace(avant, apres)
    (ICI / "prompt_conseiller_v7_1.txt").write_bytes(texte.encode("utf-8"))
    print(hashlib.sha256(texte.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
