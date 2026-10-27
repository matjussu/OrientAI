"""Table des rangements du lot L4 (ordre 2026-10-27-1555) : `data/reference/domaines/specifiques_nsf.csv`, écrite par
script, jamais tapée. Une ligne par (type, spécialité), statut `propose` jusqu'à la relecture groupée de Matteo.

Deux règles (conception, section 2) :
- par type (`PAR_TYPE`) : un poste par type, pour les types d'un seul domaine ; la spécialité de la ligne vaut « * » ;
- par spécialité, par le RNCP : la spécialité Parcoursup est rapprochée des fiches de l'export RNCP de France compétences
  (`rncp_export_2026_10`, 05/10/2026, archivé et vérifié par son sha) par ÉGALITÉ de l'intitulé normé, dans les familles
  RNCP du type (`FAMILLES`) ; fiches actives d'abord, sinon toutes ; plusieurs fiches retenues ne valent que si elles
  donnent le même groupe NSF (3 premiers caractères du code NSF). Aucun rapprochement par ressemblance. Sans fiche, ou
  groupes différents : la spécialité reste dehors, comptée avec sa cause (`mesures/specifiques_dehors.csv`).

    PYTHONPATH=. python3 docs/couverture/l4/table_specifiques.py <base_avant.sqlite>

La base d'avant donne les fiches déjà en base (non lues ici) ; les fiches lues sont celles des jeux Parcoursup 2025.
"""
from __future__ import annotations

import collections
import csv
import io
import json
import re
import sqlite3
import sys
import unicodedata
import zipfile
from pathlib import Path

from src.collect import specifiques
from src.collect.sources_officielles import chemin_verifie

RACINE = Path(__file__).resolve().parents[3]
ICI = Path(__file__).resolve().parent
SORTIE = RACINE / "data/reference/domaines/specifiques_nsf.csv"
COLONNES = ["type", "specialite", "nomenclature", "niveau", "code", "fiches", "statut", "relu_par", "relu_le", "preuve",
            "note"]

# Type du lot -> (nomenclature, niveau, code, raison) : types d'un seul domaine.
PAR_TYPE = {
    "dn_made": ("nsf", "grp", "134", "arts ; groupe 134 (autres disciplines artistiques et spécialités artistiques "
                                     "plurivalentes), le DN MADE couvre plusieurs métiers d'art et du design"),
    "dna": ("nsf", "grp", "134", "arts ; groupe 134, comme le DN MADE"),
    "ecole_art": ("nsf", "grp", "134", "arts ; groupe 134, comme le DN MADE"),
    "iep": ("nsf", "grp", "128", "droit ; groupe 128 (droit, sciences politiques)"),
    "ecole_ingenieur": ("sise", "sect", "41", "ingénieur ; secteur SISE 41 (formation générale aux métiers de "
                                              "l'ingénieur) ; la spécialité de l'école est lue à part (conception, section 3)"),
}
# Type du lot -> familles RNCP (colonne Abrege_Libelle de l'export) où chercher la spécialité.
FAMILLES = {
    "cs": {"CS"},
    "titre_pro": {"TP", "Autre", ""},
    "deust": {"DEUST"},
    "bpjeps": {"BPJEPS"},
    "dejeps": {"DEJEPS"},
    "dsp": {"DSP"},
    "efts": {"DE"},
}
FICHIERS = (("parcoursup_2025.csv", "psup"), ("parcoursup_apprentissage_2025.csv", "psup_app"))


def type_l4(x: dict) -> str | None:
    """Type du lot d'une ligne Parcoursup brute : même définition que la construction (src/collect/specifiques.py)."""
    return specifiques.type_l4(x["form_lib_voe_acc"])


def norme(t: str) -> str:
    """Intitulé normé, des deux côtés (Parcoursup et RNCP). Ne retire que ce qui n'est pas le nom de la certification :
    marques de type (« D.E », « DSP - », « Titre professionnel - »), de niveau (« (Bac +2) »), de genre (« (ne) »), la
    mention « (fiche nationale) » du RNCP, et l'option (une option appartient à la fiche RNCP de sa certification :
    « Aéronautique option avionique » et « Aéronautique options Avionique, Avions à moteurs à pistons... »). Les deux
    côtés normés doivent ensuite être ÉGAUX."""
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\s*-?\s*en apprentissage\s*$", "", t)
    t = re.sub(r"\(fiche nationale\)", "", t)
    t = re.sub(r"^\s*(titre professionnel|tp|dsp)\s*[-:]\s*", "", t)
    t = re.sub(r"^\s*d\.\s?e\.?\s+", "", t)
    # BPJEPS, DEJEPS : l'intitulé RNCP porte le nom du diplôme avant « spécialité » (parfois collé : « du sportspécialité ») ;
    # Parcoursup commence par elle.
    t = re.sub(r"^.*?specialite", "", t)
    t = re.sub(r"\((ne|e|se|euse|trice)\)", "", t)
    t = re.sub(r"\(?\s*bac\s*\+\s*\d\s*\)?", "", t)
    t = re.sub(r"\btechn\.", "technicien", t)
    t = re.sub(r"\s+(options?|opt\.)(\s|$).*$", "", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def specialite(x: dict) -> str:
    return specifiques.specialite(x["fil_lib_voe_acc"])


def main(base_avant: str) -> int:
    con = sqlite3.connect(f"file:{base_avant}?mode=ro&immutable=1", uri=True)
    en_base = {r[0] for r in con.execute("SELECT id FROM formation")}
    z = zipfile.ZipFile(chemin_verifie("rncp_export_2026_10"))
    nom = {n.split("_CSV_")[1].rsplit("_2026", 1)[0]: n for n in z.namelist()}
    lire = lambda k: csv.DictReader(io.TextIOWrapper(z.open(nom[k]), encoding="utf-8-sig"), delimiter=";")  # noqa: E731
    nsf = collections.defaultdict(set)
    for r in lire("Nsf"):
        nsf[r["Numero_Fiche"]].add(r["Nsf_Code"][:3])
    par_nom = collections.defaultdict(list)
    for r in lire("Standard"):
        par_nom[(r["Abrege_Libelle"], norme(r["Intitule"]))].append(r)
    fiches = collections.defaultdict(list)
    for fichier, espace in FICHIERS:
        with (RACINE / "data/raw" / fichier).open(encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                t = type_l4(x)
                if t is None or f"{espace}:{x['cod_aff_form']}" in en_base:
                    continue
                fiches[(t, "*" if t in PAR_TYPE else specialite(x))].append(f"{espace}:{x['cod_aff_form']}")
    lignes, dehors = [], []
    for (t, spe), ids in sorted(fiches.items()):
        if t in PAR_TYPE:
            n, niv, code, raison = PAR_TYPE[t]
            lignes.append({"type": t, "specialite": "*", "nomenclature": n, "niveau": niv, "code": code, "fiches": len(ids),
                           "statut": "propose", "relu_par": "", "relu_le": "", "preuve": "type",
                           "note": f"par type : {raison}"})
            continue
        if t not in FAMILLES:
            dehors.append({"type": t, "specialite": spe, "fiches": len(ids), "cause": "type sans famille RNCP (certification "
                           "locale, aucune fiche nationale)"})
            continue
        cands = [r for fam in FAMILLES[t] for r in par_nom.get((fam, norme(spe)), [])]
        actives = [r for r in cands if r["Actif"] == "ACTIVE"]
        retenues = actives or cands
        groupes = {g for r in retenues for g in nsf.get(r["Numero_Fiche"], ())}
        if not retenues:
            dehors.append({"type": t, "specialite": spe, "fiches": len(ids), "cause": "aucune fiche RNCP de même intitulé"})
            continue
        if len(groupes) != 1:
            dehors.append({"type": t, "specialite": spe, "fiches": len(ids),
                           "cause": f"fiches RNCP aux groupes NSF {sorted(groupes) or 'absents'}"})
            continue
        numeros = sorted(r["Numero_Fiche"] for r in retenues)
        lignes.append({"type": t, "specialite": spe, "nomenclature": "nsf", "niveau": "grp", "code": groupes.pop(),
                       "fiches": len(ids), "statut": "propose", "relu_par": "", "relu_le": "",
                       "preuve": "rncp_export_2026_10:" + ",".join(numeros),
                       "note": f"intitulé égal, normé, dans {'/'.join(sorted(FAMILLES[t])) or 'sans famille'} "
                               f"({'fiches actives' if actives else 'fiches inactives seules'})"})
    if not lignes:
        raise ValueError("table vide : la preuve porterait sur zéro ligne")
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNES, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    (ICI / "mesures").mkdir(exist_ok=True)
    with (ICI / "mesures/specifiques_dehors.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["type", "specialite", "fiches", "cause"], delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(dehors)
    par_t = collections.defaultdict(lambda: [0, 0, 0, 0])
    for x in lignes:
        par_t[x["type"]][0] += 1
        par_t[x["type"]][1] += x["fiches"]
    for x in dehors:
        par_t[x["type"]][2] += 1
        par_t[x["type"]][3] += x["fiches"]
    print(json.dumps({t: {"lignes": v[0], "fiches_rangees": v[1], "specialites_dehors": v[2], "fiches_dehors": v[3]}
                      for t, v in sorted(par_t.items())}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
