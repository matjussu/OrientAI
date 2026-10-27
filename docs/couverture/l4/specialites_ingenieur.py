"""Spécialité des écoles d'ingénieurs du lot L4 (ordre 2026-10-27-1555, conception section 3). Lecture seule.

Parcoursup ne nomme pas la spécialité d'une formation d'ingénieur post-bac (« Formation d'ingénieur Bac + 5 »). Source :
les actions de formation Onisep de type « diplôme d'ingénieur » à la MÊME UAI que la fiche (`ideo_actions_es.csv`), dont
l'intitulé officiel porte la spécialité. Règle, écrite avant la mesure :
- un diplôme : la fiche mène à ce diplôme (sa spécialité) ;
- plusieurs : la fiche mène aux diplômes de l'école, tous listés, aucun choisi (le cycle post-bac débouche sur un choix) ;
- aucun : dit, jamais comblé ;
- un bachelor (« Formation Bac + 3 ») n'est pas un cycle d'ingénieur : compté à part, sans diplôme d'ingénieur attribué.
Rien n'est lu dans l'intitulé de la fiche.

    python3 -I docs/couverture/l4/specialites_ingenieur.py <base.sqlite> <dossier data/raw>

Écrit `mesures/specialites_ingenieur.csv` (une ligne par fiche) et `mesures/specialites_ingenieur.json` (comptes).
"""
import collections
import csv
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def main(base: str, raw: str) -> int:
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    fiches = c.execute("SELECT id, uai, filiere, intitule FROM formation WHERE domaine_regle LIKE 'SPEC:ecole_ingenieur:%' "
                       "ORDER BY id").fetchall()
    if not fiches:
        raise SystemExit("aucune école d'ingénieurs du lot dans la base : la mesure porterait sur zéro fiche")
    onisep = collections.defaultdict(dict)
    with open(f"{raw}/onisep/ideo_actions_es.csv", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["FOR type"] == "diplôme d'ingénieur":
                onisep[r["ENS code UAI"]][r["Formation (FOR) libellé"]] = r["FOR URL et ID Onisep"]
    lignes, comptes = [], collections.Counter()
    for fid, uai, filiere, intitule in fiches:
        bachelor = (filiere or "").startswith("Formation Bac + 3")
        diplomes = sorted(onisep.get(uai, {}).items())
        verdict = ("bachelor" if bachelor else "aucun" if not diplomes else "un" if len(diplomes) == 1 else "plusieurs")
        comptes[verdict] += 1
        lignes.append({"id": fid, "uai": uai, "niveau": "bac+3" if bachelor else "bac+5", "verdict": verdict,
                       "diplomes": " | ".join(d for d, _ in diplomes), "fiches_onisep": " | ".join(u for _, u in diplomes)})
    (ICI / "mesures").mkdir(exist_ok=True)
    with (ICI / "mesures/specialites_ingenieur.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    nb = collections.Counter(len(x["diplomes"].split(" | ")) for x in lignes if x["verdict"] == "plusieurs")
    sortie = {"base": base, "fiches": len(lignes), "verdicts": dict(comptes),
              "plusieurs_par_nombre_de_diplomes": dict(sorted(nb.items()))}
    (ICI / "mesures/specialites_ingenieur.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                            encoding="utf-8")
    print(json.dumps(sortie, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
