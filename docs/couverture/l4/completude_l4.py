"""Complétude du lot L4 (ordre 2026-10-27-1555), par type, sur les critères de la définition du 07/10
(`docs/couverture/insertion/mesures/mesure.py`, repris par `docs/couverture/l3/completude_l3.py`). Lecture seule.

- S (suite) : liens `mene_a_*`, `alimente`, `poursuite_possible` depuis la fiche ou ses diplômes (`releve_de` vers dn:) ;
- M (métier) : métier d'un diplôme de la fiche (`accessible_avec`) ;
- I (insertion) : construit = un lien `releve_de` vers un noeud d'insertion (de:), de tout statut sauf rejeté ;
  exposé = une ligne d'`insertion_lue` avec un taux non nul.
Deux états : construit (tout statut sauf rejeté) et exposé (exact_code ou valide). Aucun critère n'est « exigé » pour ces
types (la définition du 07/10 ne les connaissait pas) : tout est mesuré, et chaque trou est dit avec sa cause.

    python3 -I docs/couverture/l4/completude_l4.py <base.sqlite> <sortie.json>
"""
import json
import sqlite3
import sys
from collections import Counter, defaultdict

EXPOSES = ("exact_code", "valide")
SUITE = ("mene_a_observe", "mene_a_reglementaire", "alimente", "poursuite_possible")


def main(base: str, sortie: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    q = lambda s, *a: c.execute(s, a).fetchall()  # noqa: E731
    groupes = defaultdict(list)
    for fid, regle in q("SELECT id, domaine_regle FROM formation WHERE domaine_regle LIKE 'SPEC:%'"):
        groupes[regle.split(":")[1]].append(fid)
    if not groupes:
        raise SystemExit("aucune fiche du lot : la mesure porterait sur zéro fiche")
    liens = defaultdict(list)
    for de, vers, nat, st in q("SELECT de, vers, nature, statut FROM lien WHERE nature IN ('releve_de', 'accessible_avec', "
                               "'poursuite_possible', 'mene_a_observe', 'mene_a_reglementaire', 'alimente')"):
        liens[de].append((vers, nat, st))
    taux = [r[1] for r in q("PRAGMA table_info(insertion_lue)") if r[1].startswith("taux_")]
    ins_expose = {r[0] for r in q(f"SELECT DISTINCT id FROM insertion_lue WHERE {' OR '.join(f'{t} IS NOT NULL' for t in taux)}")}
    raisons = dict(q("SELECT id, raison FROM valeur WHERE champ = 'insertion' AND statut = 'non_disponible'"))

    def ok(etat: str, st: str) -> bool:
        return st != "rejete" if etat == "construit" else st in EXPOSES

    out = {}
    for t, ids in sorted(groupes.items()):
        r = {"fiches": len(ids)}
        for etat in ("construit", "expose"):
            S = M = I = 0
            for fid in ids:
                noeuds = {fid} | {v for v, nat, st in liens.get(fid, ()) if nat == "releve_de" and v.startswith("dn:")
                                  and ok(etat, st)}
                S += any(nat in SUITE and ok(etat, st) for n in noeuds for v, nat, st in liens.get(n, ()))
                M += any(nat == "accessible_avec" and ok(etat, st) for n in noeuds for v, nat, st in liens.get(n, ()))
                I += (fid in ins_expose) if etat == "expose" else any(
                    nat == "releve_de" and v.startswith("de:") and ok(etat, st) for v, nat, st in liens.get(fid, ()))
            r[etat] = {"S": S, "M": M, "I": I}
        r["raisons_sans_insertion"] = dict(Counter(raisons.get(f, "aucune valeur d'insertion") for f in ids
                                                   if f not in ins_expose).most_common(4))
        out[t] = r
    with open(sortie, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    for t, r in out.items():
        print(f"{t:16} {r['fiches']:4}  construit {r['construit']}  exposé {r['expose']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
