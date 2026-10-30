"""B75 (ordre 2026-10-13-1117, go de Matteo 12275) : sigles de diplôme tirés de la base, pour la recherche par intitulé.
L'élève dit « MIASHS » ou « STAPS », l'intitulé l'écrit en toutes lettres (« Mathématiques et informatique appliquées aux
sciences humaines et sociales ») : la recherche ne les reliait pas (docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md, M2).

Chaque lecture s'extrait de la base, jamais à la main : un intitulé ou une spécialité qui écrit « forme longue (SIGLE) »
donne le sigle et sa lecture, la plus courte fin de la forme longue dont les initiales des mots pleins (hors mots vides)
forment le sigle. Une lecture n'est gardée que si elle est écrite d'un seul tenant dans l'intitulé ou la spécialité d'au
moins une fiche (la règle de `sigles.json`). Un sigle déjà dans `sigles.json` (table relue à la main) est laissé à elle.
Un sigle écrit seul (hors de sa parenthèse) dans plus d'intitulés que sa forme longue désigne d'abord autre chose : il
est écarté et tracé (mesure du 13/10 sur la base 9b47dad5f5e5 : « PCSI » seul dans 139 intitulés de CPGE, sa forme
longue dans 8 licences ; ajouté, il aurait fait sortir ces licences pour un élève qui demande la prépa).

    python -m src.collect.sigles_base src/v2 [--base B]

Sortie, à plat dans `src/v2` (une donnée hors de `src/v2` échapperait à `src_v2_sha`) : `sigles_base.json`. La base
n'est pas modifiée.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
NOM = "sigles_base.json"
VIDES = {"et", "de", "des", "du", "la", "le", "l", "d", "aux", "au", "en", "a", "les"}
SIGLE = re.compile(r"\(([A-Z]{3,8})\)")


def _normaliser(texte: str) -> str:
    from src.v2.outils import normaliser   # la normalisation de la recherche, pas une copie
    return normaliser(texte)


def _lecture(avant: str, sigle: str) -> str | None:
    """La plus courte fin de `avant` (normalisée) dont les initiales des mots pleins forment le sigle."""
    segment = re.split(r" - |\(", avant)[-1]
    mots = _normaliser(segment).split()
    for k in range(len(mots) - 1, -1, -1):
        pleins = [w for w in mots[k:] if w not in VIDES]
        if mots[k] in VIDES:
            continue
        if "".join(w[0] for w in pleins) == sigle.lower():
            return " ".join(mots[k:])
    return None


def construire(base: str) -> dict:
    from src.v2.outils import SIGLES
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    # Lot Dauphine, v2t (30/10) : la table des sigles se tire des fiches NATIONALES seulement. Mesure du 30/10 sur la base
    # v2t : avec les 130 fiches nées du site de Dauphine, « miage » passait à 44 emplois seuls contre 41 en forme
    # longue et la règle d'ambiguïté le retirait, ce qui changeait la recherche des formations nationales. Les noms des
    # fiches du site passent par leurs alias relus (B332).
    fiches = con.execute("SELECT id, intitule, coalesce(specialite, '') FROM formation WHERE id NOT LIKE 'univ:%' "
                         "ORDER BY id").fetchall()
    textes = [f" {_normaliser(t)} " for _, i, s in fiches for t in (i, s)]
    vus: dict[str, dict[str, list[str]]] = {}
    for id_, intitule, specialite in fiches:
        for texte in (intitule or "", specialite):
            for m in SIGLE.finditer(texte):
                sigle = m.group(1)
                lec = _lecture(texte[:m.start()], sigle)
                if lec and sigle.lower() not in SIGLES:
                    vus.setdefault(sigle.lower(), {}).setdefault(lec, []).append(id_)
    intitules = [f" {_normaliser(SIGLE.sub(' ', i or ''))} " for _, i, _ in fiches]
    sigles, ecartes = {}, {}
    for sigle in sorted(vus):
        lectures = {lec: sorted(set(ids))[:3] for lec, ids in sorted(vus[sigle].items())
                    if any(f" {lec} " in t for t in textes)}
        if not lectures:
            continue
        seul = sum(f" {sigle} " in t for t in intitules)
        longue = sum(any(f" {lec} " in t for lec in lectures) for t in intitules)
        if seul > longue:
            ecartes[sigle] = {"seul": seul, "forme_longue": longue}
            continue
        sigles[sigle] = {"lectures": sorted(lectures), "vu_dans": lectures}
    with open(base, "rb") as fh:
        empreinte = hashlib.sha256(fh.read()).hexdigest()[:12]
    return {"_regle": __doc__.split("\n\n")[1].replace("\n", " "), "_base": empreinte, "_ecartes": ecartes,
            "sigles": sigles}


def main() -> int:
    from src.base_c import outils as bc
    ap = argparse.ArgumentParser()
    ap.add_argument("sortie", type=Path)
    ap.add_argument("--base", default=str(bc.BASE_DEFAUT))
    a = ap.parse_args()
    d = construire(a.base)
    (a.sortie / NOM).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(d['sigles'])} sigles, base {d['_base']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
