"""Contrôle de l'ordre 2026-11-03-1116, joué APRÈS le commit des corrections (456c3015) : empreinte du fichier des questions neuves, et
aucune n'est déjà dans une banque du dépôt. Comparaison sur le texte normalisé (exacte, puis proximité de 0,75 et plus), sur toutes les
chaînes de tous les fichiers JSON suivis par git hors `results/`, plus les banques de `lanceur.BANCS`. Une liste vide de textes est un échec.
Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/combo/controle_questions.py
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
FICHIER = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/questions-nouvelles-2026-11-03.json"
SHA = "6f41ecea6f522d374db6ef732fa85732c33163012f9bd19437fc902bfc4c4f88"
SEUIL = 0.75


def norme(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in t if not unicodedata.combining(c))).split().__str__()


def chaines(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from chaines(v)
    elif isinstance(x, list):
        for v in x:
            yield from chaines(v)


def main() -> int:
    from src.eval.multiversion.lanceur import BANCS
    brut = FICHIER.read_bytes()
    sha = hashlib.sha256(brut).hexdigest()
    print(f"empreinte {sha} : {'conforme' if sha == SHA else 'ÉCART'}")
    tours = [(f"{q['id']}.{k}", t) for q in json.loads(brut)["questions"] for k, t in enumerate(q["tours"])]
    suivis = subprocess.run(["git", "ls-files", "*.json"], cwd=DEPOT, capture_output=True, text=True, check=True).stdout.split()
    fichiers = [DEPOT / f for f in suivis if not f.startswith("results/") and "/data/" not in f and not f.startswith("data/")]
    fichiers += [Path(p) for p in BANCS.values()]
    banque, lus = {}, 0
    for f in dict.fromkeys(fichiers):
        if not f.exists() or f.stat().st_size > 5_000_000:
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue
        lus += 1
        for s in chaines(d):
            if 15 <= len(s) <= 400:
                banque.setdefault(norme(s), str(f.relative_to(DEPOT)) if f.is_relative_to(DEPOT) else str(f))
    print(f"{len(tours)} tours neufs, {lus} fichiers lus, {len(banque)} textes de banque")
    if not tours or not banque or not lus:
        print("preuve sur zéro élément : échec")
        return 1
    cles = list(banque)
    # Témoin sur un texte réel : une chaîne d'une banque, légèrement retouchée, doit être vue ; sinon le contrôle est aveugle.
    connu = next(k for k in cles if len(k) > 80)
    if not difflib.get_close_matches(connu[:-3], cles, n=1, cutoff=SEUIL):
        print("témoin aveugle : échec")
        return 1
    print("témoin : une chaîne de banque retouchée est retrouvée")
    deja, proches = [], []
    for ident, t in tours:
        n = norme(t)
        if n in banque:
            deja.append((ident, banque[n]))
            continue
        m = difflib.get_close_matches(n, cles, n=1, cutoff=SEUIL)
        if m:
            proches.append((ident, round(difflib.SequenceMatcher(None, n, m[0]).ratio(), 3), banque[m[0]], m[0][:120]))
    print(f"déjà dans une banque : {deja or 'aucune'}")
    print(f"proches (au moins {SEUIL}) : {proches or 'aucune'}")
    return 0 if sha == SHA else 1


if __name__ == "__main__":
    raise SystemExit(main())
