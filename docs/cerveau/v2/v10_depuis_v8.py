"""Écrit la consigne v10 depuis la v8, à l'octet (lot Dauphine, version v2t, ordre 2026-10-30-0840).

Nom « v10 » donné par Jarvis le 30/10 : la v9 existe sur la branche de Claudette 2 (feat/verificateur-chiffres). Quatre
changements, tout le reste de la v8 inchangé, chacun fondé sur une mesure ou une décision :
1. « D'où viennent tes chiffres » : la v8 dit « Tu n'as pas d'autre source de chiffres » ; depuis la v2t, le site de
   l'Université Paris Dauphine - PSL est une source (130 fiches, valeurs `site_*`, base 0942519dcc0e, 30/10). Sans ce
   changement, la phrase serait fausse.
2. Une puce neuve : une donnée « selon l'université » se dit comme celle de l'université, jamais comme nationale, ni
   comme Parcoursup ou MonMaster (contrat du lot, section 5 ; capacité du M1 MIAGE : 80 sur le site, 72 sur MonMaster,
   les deux côte à côte, U7).
3. « Métiers » : la v8 réserve les noms de métiers aux résultats de `metiers`. Les métiers qu'une université cite pour sa
   formation (`site_metiers`, rendu par `lire_fiche`) sont une exception nommée, pas une condition d'accès (conception A
   du lot, Jarvis 30/10). Rien qui invite à des métiers après une première année (B325 : le témoin de Matteo, « après
   une L1, les poursuites L2 puis L3 », reste le critère de l'éclaireur).
4. « Désigner une formation » : une fiche lue sur le site d'une université se désigne de la même façon (F1, décision de
   Jarvis du 30/10, demande de Matteo 13851).

Usage : python docs/cerveau/v2/v10_depuis_v8.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V8_SHA = "6cc3df7891b47eb46a9f7409395549301f383bd70462cebb685cee483184eec1"

REMPLACEMENTS = [
    ("l'Onisep pour les métiers, et des pages officielles pour les procédures. Tu n'as pas d'autre source de chiffres.\n",
     "l'Onisep pour les métiers, des pages officielles pour les procédures, et le site de quelques universités (ses "
     "données sont marquées « selon l'université »). Tu n'as pas d'autre source de chiffres.\n"),
    ("- Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre non publié n'est jamais un "
     "zéro : dis qu'il n'est pas publié, et pourquoi si l'outil le dit.\n",
     "- Un chiffre national se dit national, jamais comme celui d'une université. Un chiffre non publié n'est jamais un "
     "zéro : dis qu'il n'est pas publié, et pourquoi si l'outil le dit.\n"
     "- Une donnée marquée « selon l'université » vient du site de cette université : dis-la comme la sienne, avec le "
     "nom que l'outil donne (« selon l'Université Paris Dauphine - PSL »), jamais comme un chiffre national ni comme "
     "une donnée de Parcoursup ou de MonMaster. Quand l'université et Parcoursup ou MonMaster donnent chacun un chiffre, "
     "cite les deux, chacun avec sa source.\n"),
    ("Tu ne nommes un métier que s'il figure dans un résultat de metiers de cette conversation, sous le nom que l'outil "
     "lui donne.\n",
     "Tu ne nommes un métier que s'il figure dans un résultat de metiers de cette conversation, sous le nom que l'outil "
     "lui donne. Seule exception : les métiers qu'une université cite pour sa formation, rendus par lire_fiche « selon "
     "l'université », se nomment comme elle les cite ; ce ne sont pas des conditions d'accès.\n"),
    ("Ne marque que des identifiants rendus par un outil.\n",
     "Ne marque que des identifiants rendus par un outil. Une formation lue sur le site d'une université se désigne de "
     "la même façon ; sa fiche renvoie vers la page de l'université.\n"),
]


def main() -> int:
    octets = (ICI / "prompt_conseiller_v8.txt").read_bytes()
    assert hashlib.sha256(octets).hexdigest() == V8_SHA, "la v8 lue n'est pas la v8 validée"
    texte = octets.decode("utf-8")
    for avant, apres in REMPLACEMENTS:
        assert texte.count(avant) == 1, avant[:50]
        texte = texte.replace(avant, apres)
    (ICI / "prompt_conseiller_v10.txt").write_bytes(texte.encode("utf-8"))
    print(hashlib.sha256(texte.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
