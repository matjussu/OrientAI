#!/usr/bin/env python3
"""Sondes de B414 et B415 (15/11, sans modèle) sur les traces des bancs de `results/multiversion/*/v2*__*.jsonl`.

B414 (mot coupé, « À Gren même ») : pour chaque tour qui garde ses brouillons, cherche dans la réponse finale un mot
suivi du même mot qu'un mot plus long du brouillon (« Gren même » contre « Grenoble même ») : un mot coupé par le code
entre le brouillon et la réponse. Ce qui est coupé dans le brouillon lui-même (le modèle) n'est pas vu.

B415 (taux d'emploi lu comme une part de tous les diplômés) : dans les tours dont un outil a rendu la paire « N diplômés
sortis des études, sur lesquels porte le taux d'emploi ; M autres diplômés ont poursuivi », les phrases de la réponse
qui citent un taux d'emploi et les poursuivants sans nommer la population du taux. Motif seul, non relu.

Usage : python docs/memoire/mesures/sonde_b414_b415.py
"""
from __future__ import annotations

import glob
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
POPULATION = re.compile(r"sorti|parmi (les|ces|ceux)|sur les \d+|ne compt|hors poursuite|des \d+ (diplômés )?(qui|ayant)", re.I)


def tours():
    for f in sorted(glob.glob(str(RACINE / "results/multiversion/*/v2*__*.jsonl"))):
        for ligne in open(f, encoding="utf-8"):
            try:
                yield f.split("/")[-2], json.loads(ligne)
            except json.JSONDecodeError:
                continue


def b414() -> tuple[int, list]:
    n, out = 0, []
    for tag, r in tours():
        b = (r.get("trace") or {}).get("brouillons") or []
        a = r.get("answer") or ""
        if not b or not a:
            continue
        n += 1
        src = " ".join(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in b)
        mots = set(re.findall(r"[A-Za-zÀ-ÿ]+", src))
        for m in re.finditer(r"([A-Za-zÀ-ÿ]{2,}) ([A-Za-zÀ-ÿ]{2,})", a):
            w, suiv = m.group(1), m.group(2)
            if w in mots:
                continue
            longs = {x for x in re.findall(r"([A-Za-zÀ-ÿ]+) " + re.escape(suiv) + r"\b", src) if x.startswith(w) and len(x) > len(w)}
            if longs:
                out.append((tag, r["id"], r["turn"], w, sorted(longs), a[max(0, m.start() - 40):m.end() + 20]))
    return n, out


def b415() -> tuple[int, list]:
    n, out = 0, []
    for tag, r in tours():
        outils = " ".join((o.get("texte") or "") for o in (r.get("trace") or {}).get("outils") or [])
        if "sur lesquels porte le taux" not in outils:
            continue
        for p in re.split(r"(?<=[.!?])\s+|\n", r.get("answer") or ""):
            if (re.search(r"emploi", p, re.I) and re.search(r"poursuivi|poursuivent|poursuite", p, re.I)
                    and re.search(r"\d+(,\d+)? ?%|\bsur (10|3)\b", p)):
                n += 1
                if not POPULATION.search(p):
                    out.append((tag, r["id"], r["turn"], p[:260]))
    return n, out


if __name__ == "__main__":
    n, c = b414()
    print(f"B414 : {n} tours avec brouillons, {len(c)} candidats (mot coupé entre brouillon et réponse)")
    for x in c:
        print("  ", x)
    n, c = b415()
    print(f"B415 : {n} phrases citant un taux d'emploi et les poursuivants, {len(c)} sans la population du taux")
    for x in c:
        print("  ", x)
