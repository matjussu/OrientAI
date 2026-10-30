"""Garde après chaque conversation des jeux à échéance longue (éclaireurs L2 et L3, banc commun ; décision de Jarvis du
30/10 après l'arrêt de L3) : sous `ORIENTIA_BANC_ECHEANCE_S`, aucun tour ne doit être coupé ; une échéance réelle
(`trace.echeance`) prouve que le banc mesure le débit du jour et non le code. Rend 1 au premier tour coupé.

Pourquoi une garde à part : le contrôle commun (`artefacts.manques_lanceur`) et la garde L2 exemptent un tour à
l'échéance (c'est juste ailleurs : D8 le compte), et la garde L3 ne regarde que l'appariement ; à l'éclaireur L3 du
30/10, 10 tours coupés sont passés avant qu'un 11e, coupé dès son 1er appel, fasse tomber l'appariement.
Usage : python3 garde_echeance.py <fichier jsonl> <conversation>     |     python3 garde_echeance.py temoins
"""
import json
import sys
from pathlib import Path


def coupes(lignes: list[dict]) -> list[str]:
    return [f"{x['id']}.{x['turn']} ({str((x.get('trace') or {})['echeance'].get('motif', ''))[:60]})"
            for x in lignes if (x.get("trace") or {}).get("echeance")]


def temoins() -> None:
    ici = Path(__file__).resolve().parent
    l2 = [json.loads(x) for f in ("v2t", "v2u") for x in (ici / f"{f}__vertical.jsonl").open(encoding="utf-8")]
    l3 = [json.loads(x) for x in (ici.parent / "2026-10-30_eclaireur_l3/v2t__vertical.jsonl").open(encoding="utf-8")]
    assert len(l2) == 30 and not coupes(l2), coupes(l2)                 # éclaireur L2 : 0 tour coupé sur 30
    premiere = [x for x in l3 if x["id"] == "V-SAN-10"]
    assert premiere and coupes(premiere), "la 1re conversation coupée de L3 doit arrêter"
    assert len(coupes(l3)) == 7, coupes(l3)                              # v2t de L3 : 7 tours coupés
    assert coupes([{"id": "T", "turn": 0, "trace": {"echeance": {"motif": "x"}}}])
    assert not coupes([{"id": "T", "turn": 0, "trace": {}}, {"id": "T", "turn": 1}])
    print("témoins : 0 arrêt sur L2, arrêt dès V-SAN-10 sur L3, 7 coupés en v2t")


if __name__ == "__main__":
    if sys.argv[1] == "temoins":
        temoins()
        sys.exit(0)
    fichier, conv = sys.argv[1], sys.argv[2]
    c = coupes([x for x in map(json.loads, open(fichier, encoding="utf-8")) if x["id"] == conv])
    if c:
        print(f"ARRÊT : échéance réelle sous échéance longue : {', '.join(c)}")
        sys.exit(1)
