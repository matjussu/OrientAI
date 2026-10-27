"""Complétude du lot L3 (ordre 2026-10-27-1345) sur les critères de la définition du 07/10
(`docs/couverture/insertion/mesures/mesure.py`) : S (suite) exigée pour la licence et la CPGE, I (insertion) pour la
licence et le BUT, M (métier) mesuré pour tous. Lecture seule.

- S : depuis les mentions de la fiche et la fiche elle-même, masters compatibles d'une mention de licence (annexe 2026),
  étapes, liens `mene_a_*` et `alimente` (`suites_0710`).
- M : métier d'une mention de la fiche (direct) ; et, comme la définition du 07/10 (`atteints_0710`), par les masters
  compatibles et les étapes.
- I : une ligne d'insertion avec un taux non nul.
Deux états : construit (liens de tout statut sauf rejeté) et exposé (vues de lecture : `lien_lu`, `metier_lu`,
`etape_lue`, `insertion_lue`). Groupes : licences et BUT entrés par leur mention (domaine_regle « MENTION:... »), CPGE
littéraires (règles L01 à L03).

    python docs/couverture/l3/completude_l3.py <base.sqlite>
"""
import json
import sqlite3
import sys
from collections import defaultdict

EXPOSES = ("exact_code", "valide")
NATURES_SUITE = ("mene_a_observe", "mene_a_reglementaire", "alimente")


def main(base: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    q = lambda s, *a: c.execute(s, a).fetchall()  # noqa: E731
    groupes = {
        "licence": [r[0] for r in q("SELECT id FROM formation WHERE type = 'licence' AND domaine_regle LIKE 'MENTION:%'")],
        "but": [r[0] for r in q("SELECT id FROM formation WHERE type = 'but' AND domaine_regle LIKE 'MENTION:%'")],
        "cpge_litteraire": [r[0] for r in q("SELECT id FROM formation WHERE domaine_regle IN ('L01', 'L02', 'L03')")],
    }
    if not all(groupes.values()):
        raise ValueError(f"groupe vide : la mesure porterait sur zéro fiche ({ {k: len(v) for k, v in groupes.items()} })")
    exige = {"licence": "SMI", "but": "MI", "cpge_litteraire": "S"}

    def statut_ok(etat: str, st: str) -> bool:
        return st != "rejete" if etat == "construit" else st in EXPOSES

    liens = defaultdict(list)                     # de -> [(vers, nature, statut)]
    for de, vers, nat, st in q("SELECT de, vers, nature, statut FROM lien WHERE nature IN ('releve_de', "
                               "'accessible_avec', 'compatible_reglementaire', 'poursuite_possible', 'mene_a_observe', "
                               "'mene_a_reglementaire', 'alimente')"):
        liens[de].append((vers, nat, st))
    taux = [r[1] for r in q("PRAGMA table_info(insertion_lue)") if r[1].startswith("taux_")]
    ins_expose = {r[0] for r in q(f"SELECT DISTINCT id FROM insertion_lue WHERE {' OR '.join(f'{t} IS NOT NULL' for t in taux)}")}
    ins_construit = {de for de, l in liens.items() for v, nat, st in l
                     if nat == "releve_de" and v.startswith("de:") and st != "rejete"}

    def suivants(n: str, natures: tuple, etat: str) -> set:
        return {v for v, nat, st in liens.get(n, ()) if nat in natures and statut_ok(etat, st)}

    def metiers(n: str, etat: str) -> set:
        return suivants(n, ("accessible_avec",), etat)

    out = {}
    for g, ids in groupes.items():
        r = {"fiches": len(ids), "exige": exige[g]}
        for etat in ("construit", "expose"):
            S = M = M0710 = I = 0
            sans = defaultdict(int)
            for fid in ids:
                ments = {v for v, nat, st in liens.get(fid, ()) if nat == "releve_de" and v.startswith("dn:")
                         and statut_ok(etat, st)}
                suite, met, met_0710 = set(), set(), set()
                for n in ments | {fid}:
                    compat = suivants(n, ("compatible_reglementaire",), etat) if n.startswith("dn:licence:") else set()
                    etapes = suivants(n, ("poursuite_possible",), etat)
                    suite |= compat | etapes | suivants(n, NATURES_SUITE, etat)
                    met |= metiers(n, etat)
                    met_0710 |= metiers(n, etat)
                    for x in compat | etapes:
                        met_0710 |= metiers(x, etat)
                i = fid in (ins_expose if etat == "expose" else ins_construit)
                S += bool(suite)
                M += bool(met)
                M0710 += bool(met_0710)
                I += i
                for crit, ok in (("S", suite), ("M", met), ("I", i)):
                    if crit in exige[g] and not ok:
                        sans[crit] += 1
            r[etat] = {"S": S, "M_direct": M, "M_0710": M0710, "I": I, "manque_exige": dict(sans)}
        out[g] = r
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
