"""Complétude des fiches BTS sur les trois critères de la définition (S suite sourcée, M métier atteint, I insertion), lot
L1 (ordre 2026-10-27-1200, avenant 13636). Lecture seule.

Deux états, comme la mesure c5 des lots 1-2 : « construit » (liens de tout statut sauf rejeté) et « exposé » (liens
exact_code ou valide, ce que voit le modèle). Groupes : BTS déjà en base (entrés par leur domaine) et BTS neufs (entrés
par groupe NSF). S : aucun lien de suite n'existe pour un BTS (mesure du 27/10 : 0 sur 987), compté pour le dire.

    python docs/couverture/l1/completude_bts.py <base.sqlite>
"""
import json
import sqlite3
import sys
from collections import defaultdict

EXPOSES = ("exact_code", "valide")


def main(base: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    q = lambda s, *a: c.execute(s, a).fetchall()  # noqa: E731
    bts = {i: (r or "") for i, r in q("SELECT id, domaine_regle FROM formation WHERE type = 'bts'")}
    if not bts:
        raise ValueError("aucun BTS : la mesure porterait sur zéro fiche")
    dn = defaultdict(lambda: defaultdict(set))       # état -> fiche -> diplômes
    for de, vers, st in q("SELECT l.de, l.vers, l.statut FROM lien l JOIN formation f ON f.id = l.de WHERE f.type = 'bts' "
                          "AND l.nature = 'releve_de' AND l.vers LIKE 'dn:%' AND l.statut <> 'rejete'"):
        dn["construit"][de].add(vers)
        if st in EXPOSES:
            dn["expose"][de].add(vers)
    met = {"construit": {r[0] for r in q("SELECT DISTINCT de FROM lien WHERE nature = 'accessible_avec' AND statut <> 'rejete'")},
           "expose": {r[0] for r in q(f"SELECT DISTINCT de FROM lien WHERE nature = 'accessible_avec' AND statut IN {EXPOSES}")}}
    ins = {r[0] for r in q("SELECT DISTINCT id FROM insertion_lue")}
    suites = {r[0] for r in q("SELECT DISTINCT de FROM lien WHERE nature IN ('poursuite_possible', 'mene_a_observe', "
                              "'mene_a_reglementaire', 'compatible_reglementaire') AND statut <> 'rejete'")}
    out = {}
    for groupe, ids in (("deja_en_base", [i for i, r in bts.items() if not r.startswith("NSF:")]),
                        ("neufs_par_nsf", [i for i, r in bts.items() if r.startswith("NSF:")])):
        g = {"fiches": len(ids)}
        for etat in ("construit", "expose"):
            m = {i for i in ids if dn[etat][i] & met[etat]}
            s = {i for i in ids if i in suites or dn[etat][i] & suites}
            i_ = {i for i in ids if i in ins}
            g[etat] = {"S": len(s), "M": len(m), "I": len(i_), "M_et_I": len(m & i_), "S_M_I": len(s & m & i_)}
        out[groupe] = g
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
