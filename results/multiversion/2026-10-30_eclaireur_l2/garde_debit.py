"""Sonde du débit par la 1re conversation d'un jeu (protocole accordé par Jarvis le 30/10 pour le rejeu de L3) : rend 1 si
la médiane des jetons de sortie par seconde des appels au cerveau de la conversation est sous le seuil (140 par défaut).
Mesure du 30/10 : 182/s pendant l'éclaireur L2 (débit normal), 95/s pendant L3 (creux à 27/s). Appels de plus de 3 s
seulement (les plus courts sont dominés par la latence de départ). Aucun appel : une conversation sans appel mesurable
rend 1 (une sonde sur zéro appel ne prouve rien).
Usage : python3 garde_debit.py <jsonl> <conversation> [seuil]     |     python3 garde_debit.py temoins
"""
import json
import statistics
import sys
from pathlib import Path


def debits(lignes: list[dict]) -> list[float]:
    return [a["sortie"] / a["secondes"] for x in lignes for a in x.get("appels") or []
            if "glm" in (a.get("modele") or "") and (a.get("secondes") or 0) > 3 and a.get("sortie")]


def trop_lent(lignes: list[dict], seuil: float = 140.0) -> str | None:
    d = debits(lignes)
    if not d:
        return "aucun appel mesurable"
    m = statistics.median(d)
    return f"médiane {m:.0f} jetons/s sous {seuil:.0f} ({len(d)} appels)" if m < seuil else None


def temoins() -> None:
    m = Path(__file__).resolve().parent.parent
    def conv(tag, f, c):
        return [x for x in map(json.loads, (m / tag / f"{f}__vertical.jsonl").open(encoding="utf-8")) if x["id"] == c]
    assert trop_lent(conv("2026-10-30_eclaireur_l2", "v2t", "V-INF-13")) is None          # 1re conversation de L2
    assert trop_lent(conv("2026-10-30_eclaireur_l3", "v2t", "V-SAN-10"))                  # 1re conversation de L3
    assert trop_lent(conv("2026-10-30_eclaireur_l3", "v2u", "V-INF-08"))                  # le creux à 27/s
    assert trop_lent([]) == "aucun appel mesurable"
    print("témoins : L2 passe, L3 s'arrête dès V-SAN-10, zéro appel rend 1")


if __name__ == "__main__":
    if sys.argv[1] == "temoins":
        temoins()
        sys.exit(0)
    f, c = sys.argv[1], sys.argv[2]
    r = trop_lent([x for x in map(json.loads, open(f, encoding="utf-8")) if x["id"] == c],
                  float(sys.argv[3]) if len(sys.argv) > 3 else 140.0)
    if r:
        print(f"ARRÊT : débit du jour trop bas après {c} : {r}")
        sys.exit(1)
