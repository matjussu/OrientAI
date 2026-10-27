"""Complétude des masters (lot L2, ordre 2026-10-27-1310) sur les critères de la définition du 07/10 : pour un master, M
(métier atteint) et I (insertion), pas de suite exigée (`docs/couverture/insertion/mesures/mesure.py`, TYPES_SUITE ne
compte pas le master). Deux états : construit (liens de tout statut sauf rejeté) et exposé (exact_code ou valide).
Groupes : masters déjà en base avant L2 (informatique, maths, éco-gestion) et masters neufs. Lecture seule.

    python docs/couverture/l2/completude_masters.py <base.sqlite>
"""
import json
import sqlite3
import sys
from collections import defaultdict

EXPOSES = ("exact_code", "valide")
ANCIENS = {"informatique", "sciences_fondamentales", "eco_gestion"}


def main(base: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    q = lambda s, *a: c.execute(s, a).fetchall()  # noqa: E731
    mm = dict(q("SELECT id, domaine FROM formation WHERE espace = 'mm'"))
    if not mm:
        raise ValueError("aucun master : la mesure porterait sur zéro fiche")
    dn = defaultdict(lambda: defaultdict(set))
    for de, vers, st in q("SELECT l.de, l.vers, l.statut FROM lien l JOIN formation f ON f.id = l.de WHERE f.espace = 'mm' "
                          "AND l.nature = 'releve_de' AND l.vers LIKE 'dn:master:%' AND l.statut <> 'rejete'"):
        dn["construit"][de].add(vers)
        if st in EXPOSES:
            dn["expose"][de].add(vers)
    met = {"construit": {r[0] for r in q("SELECT DISTINCT de FROM lien WHERE nature = 'accessible_avec' AND statut <> 'rejete'")},
           "expose": {r[0] for r in q(f"SELECT DISTINCT de FROM lien WHERE nature = 'accessible_avec' AND statut IN {EXPOSES}")}}
    ins = {"construit": {r[0] for r in q("SELECT DISTINCT de FROM lien WHERE regle_id = 'paysage_mention_master' AND statut <> 'rejete'")},
           "expose": {r[0] for r in q("SELECT DISTINCT id FROM insertion_lue")}}
    out = {}
    for groupe, ids in (("avant_l2", [i for i, d in mm.items() if d in ANCIENS]),
                        ("neufs_l2", [i for i, d in mm.items() if d not in ANCIENS])):
        g = {"fiches": len(ids), "reliees_a_une_mention": len([i for i in ids if dn["construit"][i]])}
        for etat in ("construit", "expose"):
            m = {i for i in ids if dn[etat][i] & met[etat]}
            i_ = {i for i in ids if i in ins[etat]}
            g[etat] = {"M": len(m), "I": len(i_), "M_et_I": len(m & i_)}
        out[groupe] = g
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
