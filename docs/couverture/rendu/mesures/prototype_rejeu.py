"""Lot rendu propre, phase 1 : faisabilité des deux correctifs du rendu, par rejeu des archives (hors code de prod).

Ce script N'EST PAS le correctif : il prototype deux règles sur les textes archivés d'avant rendu (`brute`) et mesure
QUELS tours elles changent, pour vérifier que la portée du changement est exactement l'ensemble des tours touchés.

- P1 (B28, B40, B51) : un groupe de marqueurs de désignation en position de nom (règle `trous_designation` de
  `mesure_rendu.py`) est remplacé par le nom de sa fiche (`forme.nom_affiche` + option, le nom de la carte du front),
  plusieurs noms joints par « , » et « et » ; tout autre groupe est retiré comme aujourd'hui (`designation.retirer`).
- P2 (B52) : des marqueurs de citation séparés par `,` ou `;` forment un seul groupe (le séparateur part avec eux).
  Lu au niveau des groupes : spans du groupe actuel contre spans du groupe élargi.

Critère de portée : les tours changés par P1 sont exactement les tours à trou ; ceux changés par P2 exactement les tours
à séparateur ; aucun autre. Sortie : comptes, et l'avant/après de chaque tour changé par P1 (pour la décision D1).

    PYTHONPATH=. python docs/couverture/rendu/mesures/prototype_rejeu.py --base <base 9b47dad5f5e5> \\
        --mesure docs/couverture/rendu/mesures/mesure_rendu.json --sortie docs/couverture/rendu/mesures/prototype_rejeu.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives  # noqa: E402
import mesure_rendu as mr  # noqa: E402

from src.v2 import designation as des  # noqa: E402

_CIT = r"\[\[[A-Za-z0-9][A-Za-z0-9_.-]*\]\]"
GROUPE_CIT_ACTUEL = re.compile(rf"[ \t]*(?:{_CIT}[ \t]*)*{_CIT}")
GROUPE_CIT_ELARGI = re.compile(rf"[ \t]*(?:{_CIT}[ \t]*[,;]?[ \t]*)*{_CIT}")


def joindre(noms: list[str]) -> str:
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def p1(texte: str, nom) -> str:
    sortie = []
    for lg in texte.split("\n"):
        pris = {(m.start(), m.end()) for m in mr.groupes_en_position_de_nom(lg)}

        def un(m, lg=lg, pris=pris):
            if (m.start(), m.end()) not in pris:
                return ""
            gauche = lg[:m.start()].rstrip()
            ids = des.MARQUEUR.findall(m.group(0))
            noms = [nom(i) for i in ids]
            if not all(noms):
                return ""
            return " " + joindre(noms) if gauche and not gauche.endswith("(") else joindre(noms)
        sortie.append(des.GROUPE.sub(un, lg))
    return "\n".join(sortie)


def spans(rx: re.Pattern, texte: str) -> set[tuple[int, int]]:
    return {(m.start(), m.end()) for m in rx.finditer(texte)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--mesure", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    from src.api.forme import nom_affiche
    from src.v2.outils import Outils, _option
    o = Outils(chemin_base=a.base)

    def nom(i):
        f = o.par_id.get(i)
        return (nom_affiche(f) + _option(f)) if f else None

    m = json.loads(Path(a.mesure).read_text(encoding="utf-8"))
    trous = {(d["fichier"], d["conversation"], d["rang"]) for d in m["touches"] if d.get("trous_designation")}
    seps = {(d["fichier"], d["conversation"], d["rang"]) for d in m["touches"] if d.get("separateurs_citations")}
    vus, ch1, ch2, avant_apres, n = set(), set(), set(), [], 0
    for t in archives.tours():
        cle_doublon = (t["version"], t["question"], t["rang"], t["rendu"])
        if not (t["version"] or "").startswith("v2") or cle_doublon in vus:
            continue
        vus.add(cle_doublon)
        x = t["brute"] if t["brute"] is not None else (t["brouillons"][-1] if t["brouillons"] else None)
        if x is None:
            continue
        n += 1
        cle = (t["fichier"], t["conversation"], t["rang"])
        actuel, propose = des.retirer(x), des.retirer(p1(x, nom))
        if actuel != propose:
            ch1.add(cle)
            lignes = [(a_, b_) for a_, b_ in zip(actuel.split("\n"), propose.split("\n")) if a_ != b_]
            avant_apres.append({"fichier": t["fichier"], "conversation": t["conversation"], "rang": t["rang"],
                                "version": t["version"], "lignes": [{"avant": a_, "apres": b_} for a_, b_ in lignes]})
        if spans(GROUPE_CIT_ACTUEL, x) != spans(GROUPE_CIT_ELARGI, x):
            ch2.add(cle)
    sortie = {"tours_lus": n,
              "P1": {"changes": len(ch1), "trous": len(trous), "changes_hors_trous": sorted(map(list, ch1 - trous)),
                     "trous_non_changes": sorted(map(list, trous - ch1))},
              "P2": {"changes": len(ch2), "separateurs": len(seps), "changes_hors_separateurs": sorted(map(list, ch2 - seps)),
                     "separateurs_non_changes": sorted(map(list, seps - ch2))},
              "avant_apres_P1": avant_apres}
    Path(a.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in sortie.items() if k != "avant_apres_P1"}, ensure_ascii=False, indent=1))
    ok = not (ch1 ^ trous) and not (ch2 ^ seps)
    print("PORTEE EXACTE" if ok else "PORTEE NON EXACTE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
