"""Réécrit V12 à V15 en v1.2 et ajoute V16 (lot du panneau, docs/panneau/CONTRAT-panneau.md v1.0, section 4).

    .venv/bin/python docs/panneau/mesures/vecteurs_panneau.py

La v1.2 n'ajoute que `type`, `type_libelle` et `domaine` à chaque formation de la trame `formations` : les flux de V12
et V13 changent donc (V14 n'a pas de trame `formations`). Le script rejoue d'abord le générateur du lot B
(`docs/forme/mesures/vecteurs_lotB.py`, flux émis par la route sur les scénarios de `tests/api/scenarios_forme.py`),
puis ajoute V16 : le flux V12 en v1.2, à jouer par le front contre le client de prod inchangé. Relire le diff du
fichier avant de le commiter : écrire un vecteur depuis le code ne prouve rien sur le code.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/forme/mesures"))

import vecteurs_lotB  # noqa: E402

V16 = {"id": "V16", "nom": "flux V12 en v1.2 (type, type_libelle, domaine par formation) contre le client de prod inchange",
       "back": "identique a V12 : chaque formation de la trame formations porte type, type_libelle et domaine",
       "front_actuel": ("client du lot B (dpl_7F7x4S81) inchange : FormationBlocSchema est en passthrough, les trois cles "
                        "sont gardees sans effet ; reponse affichee, message enregistre non vide, flux termine par done. "
                        "C'est la preuve que le back du lot du panneau se deploie seul"),
       "front_v2": "front du lot du panneau : le signet range la formation sur la frise avec type et domaine, sans appel reseau"}


def main() -> None:
    vecteurs_lotB.main()
    fichier = vecteurs_lotB.FICHIER
    d = json.loads(fichier.read_text(encoding="utf-8"))
    d["contrat"] = ("docs/prod/CONTRAT-interface-v2.md v1.2 (ajouts du lot B : docs/forme/CONTRAT-forme-lotB.md, section 3 ; "
                    "du lot du panneau : docs/panneau/CONTRAT-panneau.md, section 4)")
    v12 = next(v for v in d["vecteurs"] if v["id"] == "V12")
    d["vecteurs"] = [v for v in d["vecteurs"] if v["id"] != "V16"] + [
        {**V16, "requete": v12["requete"], "flux": v12["flux"]}]
    fichier.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{fichier.relative_to(RACINE)} : {len(d['vecteurs'])} vecteurs")


if __name__ == "__main__":
    main()
