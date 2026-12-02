"""Appels d'outils RÉELS des traces de bancs, pour rejouer les phrases d'attente (ordre 2026-12-02-1030, B810).

Les journaux des séances simulées du 01/12 n'ont que le texte vu à l'écran, et le journal Railway ne trace pas les
arguments (inventaire du 02/12, section 5) : reconstruire des arguments à partir des phrases serait inventer l'entrée
du test. On rejoue donc les appels exécutés des traces de novembre et décembre 2026 de `results/` (fichiers suivis
par git), avec leurs arguments écrits par le modèle et le `meta` rendu par l'outil. Mesure du 02/12 : 22 fichiers,
728 appels exécutés dans 194 tours distincts (un tour rejoué par plusieurs rapports n'est compté qu'une fois).

Usage : `python -m src.eval.phrases_rejeu [--sortie fichier.json]` écrit la liste des appels (sans le texte rendu).
"""
from __future__ import annotations

import argparse
import json
from collections.abc import Iterator
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TAILLE_MAX = 80_000_000


def _traces(o) -> Iterator[dict]:
    if isinstance(o, dict):
        if isinstance(o.get("outils"), list) and isinstance(o.get("appels_modele"), list):
            yield o
        else:
            for v in o.values():
                yield from _traces(v)
    elif isinstance(o, list):
        for v in o:
            yield from _traces(v)


def fichiers(racine: Path = RACINE) -> list[Path]:
    out = []
    for f in sorted((racine / "results").rglob("*.json*")):
        nom = str(f.relative_to(racine))
        if ("2026-11" in nom or "2026-12" in nom) and f.stat().st_size <= TAILLE_MAX:
            out.append(f)
    return out


def appels(racine: Path = RACINE) -> list[dict]:
    """Un dict par appel exécuté : {source, tour, rang, nom, arguments, meta, ids, erreur}, dans l'ordre des tours."""
    vus: set[str] = set()
    out: list[dict] = []
    for f in fichiers(racine):
        try:
            brut = f.read_text(encoding="utf-8")
            objets = [json.loads(brut)] if f.suffix == ".json" else [json.loads(x) for x in brut.splitlines() if x.strip()]
        except (ValueError, OSError):
            continue
        for o in objets:
            for t in _traces(o):
                cle = json.dumps([a.get("secondes") for a in t["appels_modele"] if isinstance(a, dict)])
                if cle in vus:
                    continue
                vus.add(cle)
                tour = len(vus)
                for rang, x in enumerate(t["outils"]):
                    if not (isinstance(x, dict) and x.get("execute")):
                        continue
                    out.append({"source": str(f.relative_to(racine)), "tour": tour, "rang": rang, "nom": x.get("nom"),
                                "arguments": x.get("arguments") if isinstance(x.get("arguments"), dict) else {},
                                "meta": x.get("meta") or {}, "ids": x.get("ids_rendus") or [],
                                "erreur": x.get("erreur")})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie")
    a = ap.parse_args()
    liste = appels()
    print(f"{len(liste)} appels, {len({x['tour'] for x in liste})} tours")
    if a.sortie:
        Path(a.sortie).write_text(json.dumps(liste, ensure_ascii=False), encoding="utf-8")
