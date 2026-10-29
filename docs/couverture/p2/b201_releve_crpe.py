"""B201, train P2 (ordre 2026-10-28-0840) : la voie du professorat des écoles, relevée sur devenirenseignant.gouv.fr.

Usage : python docs/couverture/p2/b201_releve_crpe.py <dossier des pages brutes>

Les deux pages ont été relevées le 28/10/2026 par curl (statut 200, HTML brut, pied de page « Sauf mention contraire, tous
les contenus de ce site sont sous licence etalab-2.0 »), dans un dossier à part. Ce script :
- copie les pages dans `data/reference/metiers/sources/` et écrit leur sha dans `releves.json` (R6) ;
- vérifie que chaque extrait se relit mot pour mot dans le texte de sa page (`graphe_metiers.texte_page`, le contrôle
  T-ETAPE-EXTRAIT de la construction) ; un extrait absent arrête tout, rien n'est écrit ;
- ajoute à `etapes_relevees.csv` les lignes de la voie, au statut « propose » : rien n'est montré avant la relecture de
  Matteo (P6, « un relevé n'est pas une validation »).

Voie, sur le modèle du CAPES (11546) : masters MEEF 1er degré -> concours externe de recrutement de professeurs des
écoles (CRPE) -> métier professeur/e des écoles (MET.557, Onisep). Le CRPE à bac+5 reste organisé pendant les deux années
de montée en charge (sessions 2026 et 2027) ; depuis la session 2026, il est accessible à bac+3 (faits de l'étape).
Les licences ne sont pas reliées ici (« toutes les licences permettent de s'inscrire » : décision à prendre à la
relecture, elle ajouterait le métier à chaque licence de la base).
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_metiers import texte_page  # noqa: E402

MET = RACINE / "data/reference/metiers"
PAGES = {
    "devenirenseignant_enseigner-de-la-maternelle-a-l-elementaire-le-crpe-1377.html":
        "https://www.devenirenseignant.gouv.fr/enseigner-de-la-maternelle-a-l-elementaire-le-crpe-1377",
    "devenirenseignant_etre-professeur-des-ecoles-67.html": "https://www.devenirenseignant.gouv.fr/etre-professeur-des-ecoles-67",
}
CRPE, PE = list(PAGES)
ETAPE = "etape:crpe_externe"
SOURCE = "devenirenseignant_2026"
NOTE = "B201, relevé du 28/10/2026 (ordre 2026-10-28-0840), proposé à la relecture de Matteo"
LIGNES = [
    {"ligne_id": "L9", "objet": "lien", "de": "*masters_meef_1er_degre", "vers": ETAPE, "regle_id": "crpe_externe_2026",
     "page": CRPE, "periode_debut": "2026", "periode_fin": "2027",
     "extrait": "Le concours à bac+5 continue d’être organisé pendant les deux années de montée en charge de la réforme, "
                "afin de permettre aux étudiants en cours de master et de préparation de s’y présenter."},
    {"ligne_id": "L10", "objet": "lien", "de": ETAPE, "vers": "met:MET.557", "regle_id": "regle_relue_metier", "page": PE,
     "periode_debut": "", "periode_fin": "", "extrait": "Comment devenir professeur des écoles ? En réussissant un concours"},
    {"ligne_id": "F20", "objet": "fait", "de": ETAPE, "vers": "etape_condition_acces", "regle_id": "crpe_externe_2026",
     "page": CRPE, "periode_debut": "", "periode_fin": "",
     "extrait": "Depuis la session 2026, le concours externe de recrutement de professeur des écoles (CRPE) est accessible "
                "à bac+3."},
    {"ligne_id": "F21", "objet": "fait", "de": ETAPE, "vers": "etape_transition", "regle_id": "crpe_externe_2026",
     "page": CRPE, "periode_debut": "2026", "periode_fin": "2027",
     "extrait": "Le concours à bac+5 continue d’être organisé pendant les deux années de montée en charge de la réforme, "
                "afin de permettre aux étudiants en cours de master et de préparation de s’y présenter."},
]


def main(bruts: str) -> int:
    src = Path(bruts)
    for nom in PAGES:
        texte = texte_page(src / nom)
        for x in LIGNES:
            if x["page"] == nom and x["extrait"] not in texte:
                raise ValueError(f"{nom} : extrait absent de la page : {x['extrait'][:60]}")
    with (MET / "etapes_relevees.csv").open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        colonnes, lignes = list(r.fieldnames or []), list(r)
    deja = {x["ligne_id"] for x in lignes}
    if deja & {x["ligne_id"] for x in LIGNES}:
        raise ValueError(f"etapes_relevees.csv : lignes déjà présentes {sorted(deja & {x['ligne_id'] for x in LIGNES})}")
    releves = json.loads((MET / "sources/releves.json").read_text(encoding="utf-8"))
    for nom, url in PAGES.items():
        if nom in releves:
            raise ValueError(f"releves.json : {nom} déjà relevée")
        shutil.copyfile(src / nom, MET / "sources" / nom)
        releves[nom] = {"source_id": SOURCE, "url": url, "date_releve": "2026-10-28", "mode": "html_brut (curl)",
                        "sha256": hashlib.sha256((MET / "sources" / nom).read_bytes()).hexdigest()}
    (MET / "sources/releves.json").write_text(json.dumps(releves, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lignes += [{**x, "source_id": SOURCE, "statut": "propose", "relu_par": "", "relu_le": "", "note": NOTE} for x in LIGNES]
    with (MET / "etapes_relevees.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(json.dumps({"pages": len(PAGES), "lignes": [x["ligne_id"] for x in LIGNES]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
