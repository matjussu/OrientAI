"""Audit du cache contre robots.txt (incident du 22/10, ordre 2026-10-22-1435).

Usage :
    python scripts/universites/audit_robots.py              # constat seul
    python scripts/universites/audit_robots.py --purger     # retire du cache toute page interdite

1. Relit robots.txt EN DIRECT (une requête, autorisée par définition) et compare son empreinte à la copie du test
   (tests/universites/robots_dauphine_2026-10-22.txt) : le test hors ligne ne vaut que si la copie est le fichier servi.
2. Passe chaque ligne de index.jsonl au nouvel analyseur (RFC 9309) et à l'ancien (urllib.robotparser), et compte les
   URL interdites par règle.
3. Avec --purger : supprime les pages interdites du cache et de index.jsonl. La trace de l'incident (URL, date de
   consultation, statut, sans le contenu) est écrite dans docs/universites/dauphine/incident_robots_2026-10-22.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.robotparser
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from collecte import CACHE_RACINE, UA, Collecteur, Robots  # noqa: E402

BASE = "https://dauphine.psl.eu"
COPIE_TEST = Path("tests/universites/robots_dauphine_2026-10-22.txt")
TRACE = Path("docs/universites/dauphine/incident_robots_2026-10-22.json")


def regle(robots: Robots, url: str) -> str:
    from urllib.parse import urlsplit
    s = urlsplit(url)
    chemin = (s.path or "/") + (f"?{s.query}" if s.query else "")
    meilleures = [(len(m), n == "allow", n, m) for n, m in robots.regles if robots._rx(m).match(chemin)]
    return max(meilleures)[2] + ": " + max(meilleures)[3] if meilleures else "(aucune)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--purger", action="store_true")
    args = ap.parse_args()
    c = Collecteur("dauphine", BASE)
    direct = c.lire(f"{BASE}/robots.txt", rafraichir=True, verifier_robots=False)
    texte = direct.texte()
    sha_direct = hashlib.sha256(direct.chemin.read_bytes()).hexdigest()
    sha_copie = hashlib.sha256(COPIE_TEST.read_bytes()).hexdigest()
    nouveau = Robots(texte, UA)
    ancien = urllib.robotparser.RobotFileParser()
    ancien.parse(texte.splitlines())

    index_path = CACHE_RACINE / "dauphine" / "index.jsonl"
    lignes = [json.loads(x) for x in index_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    interdites = [e for e in lignes if not e["url"].endswith("/robots.txt") and not nouveau.autorise(e["url"])]
    par_regle = Counter(regle(nouveau, e["url"]) for e in interdites)
    ancien_laissait = sum(1 for e in interdites if ancien.can_fetch(UA, e["url"]))
    resume = {
        "robots_direct_sha256": sha_direct, "copie_du_test_sha256": sha_copie, "identiques": sha_direct == sha_copie,
        "lignes_index": len(lignes), "interdites": len(interdites), "par_regle": dict(par_regle),
        "laissees_passer_par_l_ancien_analyseur": ancien_laissait,
        "premiere": min((e["consulte_le"] for e in interdites), default=None),
        "derniere": max((e["consulte_le"] for e in interdites), default=None),
    }
    print(json.dumps(resume, ensure_ascii=False, indent=1))
    if args.purger and interdites:
        a_retirer = {e["url"] for e in interdites}
        for e in interdites:
            Path(e["chemin"]).unlink(missing_ok=True)
        gardees = [x for x in index_path.read_text(encoding="utf-8").splitlines()
                   if x.strip() and json.loads(x)["url"] not in a_retirer]
        index_path.write_text("\n".join(gardees) + "\n", encoding="utf-8")
        TRACE.parent.mkdir(parents=True, exist_ok=True)
        TRACE.write_text(json.dumps({
            "resume": resume,
            "requetes": [{"url": e["url"], "consulte_le": e["consulte_le"], "statut": e["statut"]}
                         for e in sorted(interdites, key=lambda e: e["consulte_le"])],
            "contenu": "supprimé du cache le jour même, jamais lu par l'inventaire",
        }, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"purgé : {len(a_retirer)} pages ; index : {len(gardees)} lignes ; trace : {TRACE}")


if __name__ == "__main__":
    main()
