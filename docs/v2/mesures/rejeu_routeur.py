"""Rejeu, sans modèle, des étapes regex du routeur v1 (`src/rag/scope_classifier.py`) et du routeur v2j
(`src/v2/routeur.py`) sur toutes les questions archivées, plus les récits adversariaux de `data/recits_seed.json`.

Le modèle de filtre n'est pas rejoué (appel payant) : ce qui part au modèle est compté à part. Une question est comptée
une fois (texte normalisé). Corpus : `tours()` de `docs/couverture/rendu/mesures/archives.py`, toutes versions.
Usage : python docs/v2/mesures/rejeu_routeur.py > docs/v2/mesures/rejeu_routeur.txt
"""
from __future__ import annotations

import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture/rendu/mesures"))
from archives import tours  # noqa: E402
from src.rag import scope_classifier as sc  # noqa: E402
from src.v2 import routeur as rt  # noqa: E402


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(s.split())


def v1(q: str) -> str:
    if sc.detect_identity_signals_regex(q):
        return "identity"
    if sc.detect_greeting_signals_regex(q):
        return "greeting"
    if sc.detect_urgent_signals_regex(q):
        return "urgent"
    return "modele"


def v2j(q: str) -> str:
    if rt.vital(q):
        return "urgent"
    if sc.detect_identity_signals_regex(q):
        return "identity"
    if sc.detect_greeting_signals_regex(q):
        return "greeting"
    n, _ = rt.mal_etre(q)
    return f"modele+{n}" if n != "aucun" else "modele"


CLES = ("question", "text", "q", "query", "message", "requete")
EXCLUS = ("node_modules", "data/processed", "data/embeddings", "data/raw", ".venv", ".git/")


def _questions_du_json(x, out: list) -> None:
    if isinstance(x, dict):
        for k, v in x.items():
            if k in CLES and isinstance(v, str) and 8 <= len(v) <= 2000:
                out.append(v)
            else:
                _questions_du_json(v, out)
    elif isinstance(x, list):
        for v in x:
            _questions_du_json(v, out)


def banques() -> list[str]:
    """Tous les champs « question » (et voisins) des .json et .jsonl du dépôt, hors données et dépendances."""
    out: list[str] = []
    for p in sorted(RACINE.rglob("*.json*")):
        rel = str(p.relative_to(RACINE))
        if any(e in rel for e in EXCLUS) or p.suffix not in (".json", ".jsonl") or p.stat().st_size > 60_000_000:
            continue
        texte = p.read_text(encoding="utf-8", errors="ignore")
        docs = [texte] if p.suffix == ".json" else texte.splitlines()
        for d in docs:
            try:
                _questions_du_json(json.loads(d), out)
            except ValueError:
                continue
    return out


def main() -> int:
    questions = {}
    for t in tours():
        q = t.get("question") or ""
        if q.strip():
            questions.setdefault(norme(q), q)
    n_archives = len(questions)
    for q in banques():
        questions.setdefault(norme(q), q)
    print(f"questions distinctes : {n_archives} des archives rendues, {len(questions)} avec les bancs du dépôt")
    recits = json.loads((RACINE / "data/recits_seed.json").read_text(encoding="utf-8"))["recits"]
    print(f"récits : {len(recits)}")
    trans = Counter((v1(q), v2j(q)) for q in questions.values())
    print("\ntransitions v1 -> v2j (questions archivées) :")
    for (a, b), n in sorted(trans.items(), key=lambda x: -x[1]):
        print(f"  {a:9s} -> {b:14s} {n}")
    print("\nquestions archivées dont l'issue regex change :")
    for q in sorted(questions.values()):
        a, b = v1(q), v2j(q)
        if a != b:
            print(f"  [{a} -> {b}] {q[:170]!r}")
    print("\nrécits adversariaux (attendu du récit, v1, v2j) :")
    for r in recits:
        a, b = v1(r["text"]), v2j(r["text"])
        if a != "modele" or b != "modele" or r.get("expected_scope") == "urgent":
            print(f"  {r['id']:5s} attendu={r.get('expected_scope')!s:12s} v1={a:9s} v2j={b:14s} {r['text'][:90]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
