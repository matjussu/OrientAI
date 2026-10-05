"""Relevé des étapes génériques de la voie vers le professorat de maths et du doctorat (contrat Métiers v0.2, 5).

    .venv/bin/python docs/metiers/releve_etapes.py

Outil de relevé, pas une étape de la construction : il lit les pages archivées dans `data/reference/metiers/sources/`
(sha contrôlé contre `releves.json`), découpe chaque extrait entre une borne de début et une borne de fin prises dans le
texte de la page (jamais recopié à la main), et écrit `data/reference/metiers/etapes_relevees.csv`. Toutes les lignes
naissent `propose` : Matteo les valide sur la page de revue (R4). N'écrase pas un fichier qui porte déjà une relecture.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_metiers import ETAPES, REFERENCES, SOURCE_FICHES, Sources, texte_source  # noqa: E402

CAPES = "devenirenseignant_enseigner-au-college-ou-au-lycee-general-le-capes-1394.html"
M2E = "devenirenseignant_le-master-m2e-une-formation-professionnalisante-pour-les-futurs-enseignants-et-conseillers-d-1527.html"
AFFECT = "devenirenseignant_master-enseignement-et-education-m2e-principes-d-affectation-et-carte-des-formations-1654.html"
DOCT = "legifrance_JORFTEXT000032587086_art11.txt"
ENS, LEGI = "devenirenseignant_2026", "arrete_doctorat_2016"
C, M, D = ETAPES["concours"], ETAPES["m2e"], ETAPES["doctorat"]

# (ligne_id, objet, de, vers ou indicateur, regle_id, source_id, page, début, fin, periode_debut, periode_fin)
LIGNES = [
    ("L1", "lien", "*licences_fil", C, "capes_externe_bac3_2026", ENS, CAPES,
     "Depuis la session 2026, le concours externe du Capes est accessible à bac+3.", None, "", ""),
    ("L2", "lien", C, M, "m2e_laureats_2026", ENS, M2E, "Le master M2E s’adresse aux étudiants titulaires", "désormais accessibles à bac + 3.", "", ""),
    ("L3", "lien", M, "met:MET.85", "regle_relue_metier", ENS, M2E,
     "Une mention \"Professeur du second degré\"", "compétences en interdisciplinarité.", "", ""),
    ("L4", "lien", "*masters_fil", D, "doctorat_apres_master", LEGI, DOCT,
     "Pour être inscrit en doctorat, le candidat doit être titulaire", "son aptitude à la recherche.", "", ""),
    # R3 (Matteo 11546) : MET.880 n'a aucune formation minimale requise, comme MET.85 ; l'extrait vient du brut Onisep.
    ("L5", "lien", D, "met:MET.880", "regle_relue_metier", SOURCE_FICHES,
     f"{SOURCE_FICHES}:MET.880:acces_metier_description",
     "Pour accéder aux postes de maîtres de conférences", "(Conseil national des universités).", "", ""),
    ("F1", "fait", C, "etape_condition_acces", "capes_externe_bac3_2026", ENS, CAPES,
     "Depuis la session 2026, le concours externe du Capes est accessible à bac+3.", None, "", ""),
    ("F2", "fait", C, "etape_condition_acces", "capes_externe_bac3_2026", ENS, CAPES,
     "Si toutes les licences permettent de s’inscrire aux concours", "pour devenir professeur.", "", ""),
    ("F3", "fait", C, "etape_transition", "capes_externe_bac3_2026", ENS, CAPES,
     "Le concours à bac+5 continue d’être organisé", "de s’y présenter.", "2026", "2027"),
    ("F4", "fait", C, "etape_modalite", "capes_externe_bac3_2026", ENS, CAPES,
     "Le Capes est un concours qui peut être organisé dans les sections suivantes", "sciences de la vie et de la Terre,", "", ""),
    ("F5", "fait", M, "etape_duree", "m2e_laureats_2026", ENS, M2E,
     "Les deux années de master, aboutissant à l'obtention de 120 crédits ECTS", "conseiller principal d'éducation.", "", ""),
    ("F6", "fait", M, "etape_remuneration", "m2e_laureats_2026", ENS, M2E,
     "En M1, en tant qu' élève fonctionnaire", "1 800 € nets/mois", "", ""),
    ("F7", "fait", M, "etape_modalite", "m2e_laureats_2026", ENS, M2E,
     "À leur titularisation, les lauréats ayant suivi ces deux années de formation", "dans la fonction publique .", "", ""),
    ("F8", "fait", M, "etape_modalite", "m2e_laureats_2026", ENS, AFFECT,
     "Cette formation diplômante est assurée par les instituts nationaux supérieurs", "intégrés aux universités.", "", ""),
    ("F9", "fait", M, "etape_modalite", "m2e_laureats_2026", ENS, AFFECT,
     "L’affectation se fait en fonction des vœux", "et du classement au concours.", "", ""),
    ("F10", "fait", D, "etape_condition_acces", "doctorat_apres_master", LEGI, DOCT,
     "Pour être inscrit en doctorat, le candidat doit être titulaire", "son aptitude à la recherche.", "", ""),
]
COLONNES = ["ligne_id", "objet", "de", "vers", "regle_id", "source_id", "page", "extrait", "periode_debut",
            "periode_fin", "statut", "relu_par", "relu_le", "note"]


def extrait(t: str, debut: str, fin: str | None) -> str:
    i = t.find(debut)
    if i < 0 or t.find(debut, i + 1) >= 0:
        raise SystemExit(f"borne de début absente ou ambiguë : {debut!r}")
    if fin is None:
        return debut
    j = t.find(fin, i)
    if j < 0:
        raise SystemExit(f"borne de fin absente après le début : {fin!r}")
    return t[i:j + len(fin)]


def main() -> None:
    sortie = REFERENCES / "etapes_relevees.csv"
    # Une relecture existante est gardée pour la même ligne au même extrait ; un extrait qui change repart à relire.
    anciennes = ({r["ligne_id"]: r for r in csv.DictReader(sortie.open(encoding="utf-8"), delimiter=";")}
                 if sortie.exists() else {})
    pages = Sources.charger_pages()
    with sortie.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(COLONNES)
        for lid, objet, de, vers, regle, source, page, debut, fin, p0, p1 in LIGNES:
            x = extrait(texte_source(page, pages), debut, fin)
            a = anciennes.get(lid)
            garde = a if a and a["extrait"] == x and a["page"] == page else None
            w.writerow([lid, objet, de, vers, regle, source, page, x, p0, p1,
                        *(([garde[k] for k in ("statut", "relu_par", "relu_le", "note")]) if garde
                          else ["propose", "", "", ""])])
    print(f"écrit {sortie.relative_to(RACINE)} : {len(LIGNES)} lignes")


if __name__ == "__main__":
    main()
