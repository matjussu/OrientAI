"""Classement des suspects de `coincidences_libres.py` (règle écrite avant lecture, puis relue à la main) :
- `fourchette_ou_ensemble` : la ligne donne une fourchette (« de X à Y », « entre X et Y », « vont de ») ou parle d'un
  ensemble trouvé (« j'en ai trouvé N », « parmi les N ») ;
- `definition` : la ligne explique une notion (« médiane », « la moitié des diplômés gagne ») ;
- `fiche_hors_reponse` : le reste, chiffre d'une fiche désignée à un tour précédent ou nommée sans lieu reconnu.
Usage : python docs/chiffres/mesures/classer_suspects.py
"""
import json
import re
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent / "faux_positifs_libres"
FOURCHETTE = re.compile(r"\b(?:de|vont de|va de|entre)\s+\d[\d  ,]*\s*(?:%|€)?\s*(?:à|et)\s+\d|j'en (?:ai )?trouvé|"
                        r"parmi les \d+|trouvés?, j'en ai regardé", re.I)
DEFINITION = re.compile(r"médiane|la moitié des diplômés", re.I)


def main() -> int:
    d = json.loads((ICI / "coincidences_libres.json").read_text(encoding="utf-8"))
    c, lignes = Counter(), {}
    for x in d["suspects"]:
        k = ("definition" if DEFINITION.search(x["ligne"]) else
             "fourchette_ou_ensemble" if FOURCHETTE.search(x["ligne"]) else "fiche_hors_reponse")
        c[k] += 1
        lignes.setdefault(k, set()).add(x["ligne"])
    out = {"chiffres": dict(c), "lignes": {k: len(v) for k, v in lignes.items()},
           "a_relire": {k: sorted(v) for k, v in lignes.items() if k != "fiche_hors_reponse"}}
    (ICI / "suspects_classes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
