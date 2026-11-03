"""Sonde du montage (ordre 2026-11-03-1644) : Large 4 dans la boucle de la prod contre le prototype A, et medium contre high, à l'heure même.

Accordée par Jarvis sous 1,50 USD. La garde compte au prix catalogue UE, le pire lu ; les entêtes (`sonde_entetes.json`, moins de 0,001 USD) ne
pèsent rien. Elle passe par `banc_large4.jouer_nuit`, donc c'est aussi le premier essai réel du lanceur de la nuit.

Les questions, et pourquoi, sur 5 pour tenir dans le budget à 4 montages :
- V-INF-05.0, écoles nommées : la lecture d'office ne suffit pas (EPITA 10 candidats, Efrei 13 à 24), la seconde série décide si l'élève a des chiffres ;
- V-SAN-07.0, filtre à corriger, DTS près de Lyon : un trou mesuré du 02/11 ;
- V-INF-17.0, orientation large : plan qui peut ne rien chercher (B384), c'est là que boucle et A peuvent différer le plus ;
- N-04.0, Sciences Po : le tour le plus lent de `l4` ce matin (129,3 s, dont 114,4 s sur une rédaction). Choisi pour la queue : retour à la moyenne attendu ;
- V-MAT-09.0, question simple : la boucle peut y coûter moins, A y paie un appel de plus s'il relance.
Pas de conversation à deux tours : le budget ne les porte pas, et le comportement de la boucle au tour 2 est celui de la prod.

Lancement : .venv/bin/python docs/un_coup/large4/sondes/sonde_montage.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))

from src.un_coup import banc_large4 as bl  # noqa: E402
from src.un_coup import eclaireur as ec  # noqa: E402
from src.un_coup import eclaireur_combo as ecc  # noqa: E402
from src.un_coup import eclaireur_modeles as em  # noqa: E402

PLAFOND_USD = 1.50
NOMS = ("bh", "ah", "bm", "am")
QUESTIONS = ("V-INF-05.0", "V-SAN-07.0", "V-INF-17.0", "N-04.0", "V-MAT-09.0")
TAG = "2026-11-03_sonde_large4"


def questions() -> list[dict]:
    par_id = {q["id"]: q for q in [*ec.questions(), *ecc.questions_neuves()]}
    return [{"id": i, "question": par_id[i]["question"], "conversation": i.rsplit(".", 1)[0], "tour": 0, "banc": "sonde", "bras": NOMS} for i in QUESTIONS]


def main() -> int:
    ec._cles()
    service, client, bras = bl.construire(NOMS)
    from src.eval.battery.runner import code_state
    entete = {"tag": TAG, "ordre": "2026-11-03-1644", "code": code_state(), "empreinte": service.empreinte, "date_figee": ec.DATE_FIGEE, "montages": {n: bl.MONTAGES[n] for n in NOMS}}
    print(f"src_v2_sha {service.empreinte['src_v2_sha']}, {len(QUESTIONS)} questions x {len(NOMS)} montages, plafond {PLAFOND_USD} USD au prix catalogue UE", flush=True)
    bilan = bl.jouer_nuit(client, bras, questions(), DEPOT / "results/un_coup" / TAG, PLAFOND_USD, entete=entete, arret_externe=em.refus_mistral, log=lambda s: print(s, flush=True))
    print(json.dumps({"arret": bilan["arret"]}, ensure_ascii=False))
    return 0 if not bilan["arret"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
