"""Étape 6 : assembler l'inventaire unique que Jarvis lit pour construire la page de Matteo.

Ordre 2026-10-22-1435. Aucune requête, aucune lecture de la base : fusion des sorties des étapes 1 à 5.
Usage :
    python scripts/universites/dauphine_inventaire.py

Sortie : docs/universites/dauphine/inventaire_dauphine.json, une entrée par formation du site avec ses champs (valeur,
URL de la page, date de consultation, portée), son statut dans la base et ses clés nationales.
"""

from __future__ import annotations

import json
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")


def lire(nom: str) -> dict:
    return json.loads((DOSSIER / nom).read_text(encoding="utf-8"))


def main() -> None:
    collecte = lire("collecte.json")
    inv = lire("inventaire_pages.json")
    ratt = lire("rattachement.json")
    met = lire("graphe_metiers.json")
    qt = lire("question_type_l1_mido.json")
    par_url = {r["url"]: r for r in ratt["formations"]}
    formations = []
    for f in inv["fiches"]:
        r = par_url.get(f["url"], {})
        formations.append({
            "url": f["url"], "intitule": f["intitule"], "rubrique": f["rubrique"], "sorte": f["sorte"],
            "annee": r.get("annee"), "parent": f["parent"], "consulte_le": f["consulte_le"], "sha256": f["sha256"],
            "statut_base": r.get("statut"), "raison": r.get("raison"), "voie": r.get("voie"),
            "relu": r.get("relu"), "domaine_estime": r.get("domaine_estime"),
            "identifiants": r.get("identifiants", {}), "diplome_national_base": r.get("diplome_national_base", []),
            "onglets": f["onglets"], "champs": f["champs"],
        })
    sortie = {
        "ordre": "2026-10-22-1435-claudette-orientai-cartographie-dauphine",
        "site": inv["site"],
        "reference": ratt["reference"],
        "collecte": collecte["resume"],
        "pages_interdites_par_robots": collecte.get("interdites", []),
        "effectifs_par_type": inv["effectifs_par_type"],
        "taux_de_presence": inv["taux_de_presence"],
        "statuts": ratt["statuts"],
        "statuts_par_rubrique": ratt["statuts_par_rubrique"],
        "absentes_resume": ratt["absentes_resume"],
        "absentes_avec_cles": ratt["absentes_avec_cles"],
        "comparaisons": ratt["comparaisons"],
        "monmaster_dauphine_non_apparies": ratt["monmaster_dauphine_non_apparies"],
        "parcoursup_dauphine_sans_fiche": ratt["parcoursup_dauphine_sans_fiche"],
        "metiers": met,
        "question_type": qt,
        "formations": formations,
        "alias_redirigees": inv["alias_redirigees"],
        "pages_hors_fiche": inv["pages_hors_fiche"],
    }
    (DOSSIER / "inventaire_dauphine.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                      encoding="utf-8")
    print(f"{len(formations)} formations, {len(met['graphe'])} fiches métier")


if __name__ == "__main__":
    main()
