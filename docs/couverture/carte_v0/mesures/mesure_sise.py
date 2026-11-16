"""Carte v0, vague 2 : volume du cursus intérieur (L2, L3, M2, licence pro, DU) selon SISE, par l'API ouverte.

Jeu : `fr-esr-principaux-diplomes-et-formations-prepares-etablissements-publics` (Licence Ouverte v2.0, 531 062 lignes,
modifié le 07/11/2025, relu le 16/11/2026). Une ligne = un diplôme préparé dans un établissement public sous tutelle
du MESR, une année universitaire, un niveau (année d'études) quand il est connu. Public sous tutelle seulement.
Lecture réseau seule (agrégats de l'API), aucun téléchargement. Usage : mesure_sise.py [annee]
"""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent
JEU = "fr-esr-principaux-diplomes-et-formations-prepares-etablissements-publics"
URL = f"https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/{JEU}/records"
UA = {"User-Agent": "OrientAI-cartographie/0.2 (+https://clairiere.eu)"}


def lire(params: dict) -> dict:
    req = urllib.request.Request(URL + "?" + urllib.parse.urlencode(params), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main(annee: str) -> dict:
    res = lire({"select": "typ_diplome_lib,niveau_lib,count(*)", "where": f'annee_universitaire="{annee}"',
                "group_by": "typ_diplome_lib,niveau_lib", "limit": 200})["results"]
    lignes = {f"{r['typ_diplome_lib']} | {r['niveau_lib']}": r["count(*)"] for r in res}
    g = lambda k: lignes.get(k, 0)  # noqa: E731
    return {
        "jeu": JEU, "annee": annee, "relu_le": "2026-11-16",
        "lignes_par_type_et_niveau": dict(sorted(lignes.items(), key=lambda kv: -kv[1])),
        "synthese": {
            "licence_L1": g("Licence LMD | 1ère année"), "licence_L2": g("Licence LMD | 2ème année"),
            "licence_L3": g("Licence LMD | 3ème année"),
            "master_M1": g("Master LMD | 1ère année") + g("Master enseignement | 1ère année"),
            "master_M2": g("Master LMD | 2ème année") + g("Master enseignement | 2ème année"),
            "licence_pro": g("Licence professionnelle | Sans précision") + g("Licence professionnelle en 2 ou 3 ans | Sans précision"),
            "diplome_universite": g("Diplôme d'université générique | Sans précision"),
        },
    }


if __name__ == "__main__":
    r = main(sys.argv[1] if len(sys.argv) > 1 else "2024-25")
    (ICI / "mesure_sise.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps(r["synthese"], ensure_ascii=False, indent=1))
