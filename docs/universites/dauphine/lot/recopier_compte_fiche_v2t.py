"""Lot Dauphine, v2t (Matteo 13863, formulation accordée par Jarvis le 30/10) : le compte de la fiche « Comment je
fonctionne » au compte de la base v2t, lu par `src.v2.connaissance.compte_base` (qui compte désormais les fiches nées du
site d'une université), jamais tapé ; et la source dite juste : « tirées de Parcoursup, de MonMaster et des sites
d'universités ». Même méthode que B261 (docs/couverture/p2/recopier_compte_fiche_p2.py) : chaîne exacte par chaîne
exacte, refus si la chaîne d'avant n'est pas trouvée une fois, sha de la copie relevé dans `sources.json`. L'index
sémantique se recalcule UNE fois, au gel du back (plafond 0,05 USD, Jarvis 30/10), pas ici.

    python3 -I docs/universites/dauphine/lot/recopier_compte_fiche_v2t.py <base.sqlite>
"""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.v2 import connaissance as cn  # noqa: E402

D = RACINE / "data/procedures"
AVANT = "Je connais 33 501 formations, tirées de Parcoursup et de MonMaster,"


def remplacer(chemin: Path, paires) -> None:
    s = chemin.read_text(encoding="utf-8")
    for avant, apres in paires:
        if s.count(avant) != 1:
            raise SystemExit(f"{chemin.name} : « {avant[:60]} » trouvée {s.count(avant)} fois")
        s = s.replace(avant, apres)
    chemin.write_text(s, encoding="utf-8")


def main(base: str) -> int:
    n = cn.compte_base(sqlite3.connect(f"file:{base}?mode=ro", uri=True))
    nombre = f"{n:,}".replace(",", " ")
    apres = f"Je connais {nombre} formations, tirées de Parcoursup, de MonMaster et des sites d'universités,"
    copie = D / "copies/clairiere-fonctionnement.txt"
    remplacer(copie, [(AVANT, apres)])
    remplacer(D / "sections.jsonl", [(AVANT, apres)])
    sha = hashlib.sha256(copie.read_bytes()).hexdigest()
    sources = D / "sources.json"
    (f,) = [x for x in json.loads(sources.read_text(encoding="utf-8")) if x["source_id"] == "clairiere-fonctionnement"]
    remplacer(sources, [(f'"sha256_copie": "{f["sha256_copie"]}"', f'"sha256_copie": "{sha}"'),
                        ("compte au train P2 (accord de Jarvis du 28/10, B261))",
                         "compte au train P2 (accord de Jarvis du 28/10, B261), compte et sources au lot Dauphine (Matteo "
                         "13863, formulation accordée par Jarvis le 30/10))")])
    print(json.dumps({"compte": n, "phrase": apres, "sha_copie": sha[:12]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
