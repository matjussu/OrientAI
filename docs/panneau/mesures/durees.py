"""Place de chaque formation sur la frise (années bac+1 à bac+5) : combien la règle proposée en place, combien restent
sans durée établie. Lot du panneau, phase A.

    .venv/bin/python docs/panneau/mesures/durees.py

Lecture seule, 0 appel API. Sortie : `docs/panneau/mesures/durees.json`.

La maquette (frise-retenue-ordi-telephone-2026-10-02.html, table SPAN) place par `type` seul. La base montre que ce
n'est pas assez : `ecole_ingenieur` mêle des bachelors (bac+3) et des cycles d'ingénieur (bac+5), et deux types
(`titre_pro`, `autre`) n'ont aucune ligne dans SPAN. La règle mesurée ici :
1. durée par type quand le type est un diplôme de durée unique (table TYPE) ;
2. sinon, la durée lue dans le libellé de type de la base quand il la donne (« recrutement post-bac (bac + 5) ») ;
3. sinon, « durée non établie » : la formation n'a pas de barre (le contrat dit comment elle s'affiche).
Un `titre_pro` porte un NIVEAU de sortie (« Bac +3 »), pas une durée : il reste en 3, la règle ne l'invente pas.
"""
from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
SORTIE = Path(__file__).with_suffix(".json")

# Années occupées [début, fin] sur l'axe bac+1..bac+5. Valeurs de la maquette, sources dans CONTRAT-panneau.md 5.2.
TYPE = {"bts": (1, 2), "but": (1, 3), "licence": (1, 3), "las": (1, 3), "pass": (1, 1), "cpge": (1, 2),
        "cupge": (1, 2), "ifsi": (1, 3), "diplome_sante": (1, 3), "master": (4, 5)}
BAC_PLUS = re.compile(r"recrutement post-bac \(bac \+ (\d)\)", re.I)


def place(type_: str, type_libelle: str | None) -> tuple[tuple[int, int] | None, str]:
    if type_ in TYPE:
        return TYPE[type_], "type"
    m = BAC_PLUS.search(type_libelle or "")
    if m and 1 <= int(m.group(1)) <= 5:
        return (1, int(m.group(1))), "libelle"
    return None, "non_etablie"


def main() -> None:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    par_regle: Counter = Counter()
    non_etablies: Counter = Counter()
    par_type: dict[str, Counter] = defaultdict(Counter)
    for type_, lib in con.execute("SELECT type, type_libelle FROM formation"):
        span, regle = place(type_, lib)
        par_regle[regle] += 1
        par_type[type_][f"{span[0]}-{span[1]}" if span else "non_etablie"] += 1
        if not span:
            non_etablies[f"{type_} | {lib}"] += 1
    sante = Counter(r[0] for r in con.execute("SELECT type_libelle FROM formation WHERE type = 'diplome_sante'"))
    sortie = {"formations": sum(par_regle.values()), "par_regle": dict(par_regle),
              "par_type": {t: dict(c) for t, c in sorted(par_type.items())},
              "non_etablies_par_libelle": dict(non_etablies.most_common()),
              "diplome_sante_libelles": dict(sante.most_common())}
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(sortie, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
