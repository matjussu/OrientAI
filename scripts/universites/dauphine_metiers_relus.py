"""Lot Dauphine, U5 = C (Matteo 13835) : relecture à la main des 63 fiches métier du site contre les métiers de la base.

La correspondance automatique du 22/10 (`dauphine_metiers.py`, nom exact) se trompe dans les deux sens, mesuré le 30/10 :
« actuaire » classé absent alors que la base a « actuaire » ; « ingénieur de recherche » proposé vers « histologiste ».
Les verdicts ci-dessous sont des JUGEMENTS de relecture (Claudette 1, 30/10), pas une source : chaque lien cite le libellé
de la base ou l'alias Onisep (`attributs_json.noms`) qui le fonde. Une fiche sans lien devient un nœud « selon
l'université » (U5, partie A).
Usage : python scripts/universites/dauphine_metiers_relus.py --base <base.sqlite>
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")
# Fin d'URL de la fiche métier du site -> [(libellé exact du métier dans la base, motif)].
RELUS: dict[str, list[tuple[str, str]]] = {
    "actuaire-en-assurance-et-reassurance": [("actuaire", "même métier, le site précise le secteur")],
    "analyste-developpeur": [("développeur/euse informatique", "alias Onisep ANALYSTE PROGRAMMEUR")],
    "analyste-esg": [("analyste financier/ère et ESG", "libellé de la base")],
    "analyste-financier": [("analyste financier/ère et ESG", "libellé de la base")],
    "analyste-quantitatif": [("ingénieur/e financier/ère", "alias Onisep ANALYSTE QUANTITATIF")],
    "asset-manager": [("gérant/e de portefeuille", "alias Onisep ASSET MANAGER")],
    "assistant-parlementaire": [("attaché/e parlementaire", "même fonction auprès d'un parlementaire")],
    "auditeur-interne-ou-externe": [("auditeur/trice interne", "le site couvre les deux"),
                                    ("auditeur/trice externe", "le site couvre les deux")],
    "charge-de-recrutement": [("responsable du recrutement", "alias Onisep CHARGE DE RECRUTEMENT")],
    "chef-de-projet-it": [("chef/fe de projet informatique", "libellé de la base")],
    "conseiller-en-gestion-de-patrimoine": [("gestionnaire de patrimoine", "alias Onisep CONSEILLER EN GESTION DE PATRIMOINE")],
    "consultant-business-intelligence": [("consultant/e en informatique décisionnelle", "BI = informatique décisionnelle")],
    "consultant-en-management-et-en-organisation": [("consultant/e", "fiche Onisep générique du conseil")],
    "consultant-informatique-pour-la-finance": [("consultant/e informatique", "même métier, le site précise le secteur")],
    "consultant-sirh": [("consultant/e en systèmes d'information", "SIRH = système d'information RH")],
    "controleur-de-gestion": [("contrôleur/euse de gestion", "libellé de la base")],
    "data-analyst": [("data analyst (analyste de données)", "libellé de la base")],
    "data-scientist": [("data scientist (experte en mégadonnées)", "libellé de la base")],
    "data-scientist-en-assurance-ou-banque": [("data scientist (experte en mégadonnées)", "même métier, secteur précisé")],
    "demand-planner": [("demand planner (prévisionniste des ventes)", "libellé de la base")],
    "human-resources-manager": [("responsable des ressources humaines", "traduction")],
    "inspecteur-de-banque": [("inspecteur/trice de banque", "libellé de la base")],
    "juriste-dentreprise": [("juriste d'entreprise", "libellé de la base")],
    "product-owner": [("product owner (responsable de produit numérique)", "libellé de la base")],
    "risk-manager": [("manager/euse de risques (risk manager)", "libellé de la base")],
    "trader": [("trader (opérateur/trice de marché)", "libellé de la base")],
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    args = ap.parse_args()
    con = sqlite3.connect(f"file:{args.base}?mode=ro", uri=True)
    par_libelle = {l: i for i, l in con.execute("SELECT noeud_id, libelle FROM noeud WHERE type_noeud = 'metier'")}
    graphe = json.loads((DOSSIER / "graphe_metiers.json").read_text(encoding="utf-8"))["graphe"]
    fins = {x["url"].rstrip("/").rsplit("/", 1)[1]: x for x in graphe}
    inconnues = sorted(set(RELUS) - set(fins))
    if inconnues:
        raise SystemExit(f"RELUS : fiches absentes du graphe : {inconnues}")
    lignes = []
    for fin, x in sorted(fins.items()):
        for libelle, motif in RELUS.get(fin, [(None, "aucun métier de la base ne correspond : nœud selon l'université")]):
            if libelle is not None and libelle not in par_libelle:
                raise SystemExit(f"RELUS : métier absent de la base : {libelle!r}")
            lignes.append({"fiche_site": x["metier_site"], "url": x["url"], "auto_22_10": x["correspondance_base"],
                           "verdict": "relie" if libelle else "selon_universite",
                           "metier_base": par_libelle.get(libelle, ""), "libelle_base": libelle or "", "motif": motif})
    sortie = DOSSIER / "lot" / "metiers_relus.csv"
    with sortie.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    fiches_reliees = {l["url"] for l in lignes if l["verdict"] == "relie"}
    print(json.dumps({"fiches": len(fins), "reliees": len(fiches_reliees), "liens": sum(l["verdict"] == "relie" for l in lignes),
                      "selon_universite": len(fins) - len(fiches_reliees)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
