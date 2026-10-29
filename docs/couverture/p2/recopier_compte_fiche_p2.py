"""B261, train P2 (ordre 2026-10-28-0840, accord de Jarvis du 28/10) : le compte de la fiche « Comment je fonctionne » au
compte de la base P2 finale, lu par `src.v2.connaissance.compte_base` (fiches rangées en principal, plus les fiches
servies sans domaine), jamais tapé. Recopié dans la copie et le corpus, chaîne exacte par chaîne exacte (refus si la
chaîne d'avant n'est pas trouvée une fois), sha de la copie relevé dans `sources.json`. Seul le nombre change : le texte
relu par Matteo (13687) reste.

    python3 -I docs/couverture/p2/recopier_compte_fiche_p2.py <base.sqlite>
"""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import connaissance as cn  # noqa: E402

D = RACINE / "data/procedures"
AVANT = "Je connais 29 649 formations, tirées de Parcoursup et de MonMaster,"


def remplacer(chemin: Path, paires) -> None:
    s = chemin.read_text(encoding="utf-8")
    for avant, apres in paires:
        if s.count(avant) != 1:
            raise SystemExit(f"{chemin.name} : « {avant[:60]} » trouvée {s.count(avant)} fois")
        s = s.replace(avant, apres)
    chemin.write_text(s, encoding="utf-8")


def main(base: str) -> int:
    n = cn.compte_base(sqlite3.connect(f"file:{base}?mode=ro", uri=True))
    apres = f"Je connais {n:,} formations, tirées de Parcoursup et de MonMaster,".replace(",", " ", 1) \
        if n >= 1000 else f"Je connais {n} formations, tirées de Parcoursup et de MonMaster,"
    copie = D / "copies/clairiere-fonctionnement.txt"
    remplacer(copie, [(AVANT, apres)])
    remplacer(D / "sections.jsonl", [(AVANT, apres)])
    sha = hashlib.sha256(copie.read_bytes()).hexdigest()
    sources = D / "sources.json"
    (f,) = [x for x in json.loads(sources.read_text(encoding="utf-8")) if x["source_id"] == "clairiere-fonctionnement"]
    remplacer(sources, [(f'"sha256_copie": "{f["sha256_copie"]}"', f'"sha256_copie": "{sha}"'),
                        ("13687 (train P1 : domaines, compte, Scaleway))", "13687 (train P1 : domaines, compte, Scaleway), "
                         "compte au train P2 (accord de Jarvis du 28/10, B261))")])
    print(json.dumps({"compte": n, "phrase": apres, "sha_copie": sha[:12]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
