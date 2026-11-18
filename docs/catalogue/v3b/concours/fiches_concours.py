"""V3b : brouillon de ce qu'une fiche de concours commun peut dire à partir de l'annexe 1 du document du ministère SEULE
et de la table des places relue (demande de Jarvis du 18/11 ; aucune collecte, aucun mot hors de ces deux sources).

Annexe 1, « Banques et concours communs » (pages 1 et 2, `places_concours_2026.pdf`, sha 0a542fe190aa) : nom de chaque banque,
adresse, téléphone, et une phrase : « Les candidats sont invités à se reporter aux communications des banques d'épreuves
ou des écoles pour les modalités d'inscription et pour les dates de concours ». Aucune adresse web.
Pour chaque banque : les lignes de la table (`data/reference/v3b_places_2026.csv`, 252 lignes du document, tous statuts)
dont une porte la nomme, et la somme de ces portes. Sortie : `fiches_concours.json` et `FICHES-concours.md`.
"""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
# Noms de l'annexe 1 (pages 1 et 2), tapés d'après sa lecture du 18/11 ; `main` VÉRIFIE que chacun figure dans le texte de la
# page 1 du PDF (règle 13 iii : une liste tapée se contrôle contre sa source). Motif : reconnaissance dans les portes, à
# relire (« Passerelle Bachelor », EM Normandie, est-il le Concours Passerelle ? le document ne le dit pas).
BANQUES = {"BCE": r"\bBCE\b", "Ecricome Prépa": r"(?i)ecricome prepa|ecricome littéraires|ecricom littéraires",
           "ACCÈS": r"(?i)\bacc[eè]s\b", "Banque d'épreuves EGC": r"\bEGC\b", "Concours Passerelle": r"(?i)\bpasserelle\b",
           "Ecricome Bachelor": r"(?i)ecricome bachelor", "Ecricome Tremplin Bac+2 et Tremplin Bac+3": r"(?i)tremplin",
           "Sésame": r"(?i)s[ée]same"}


def main() -> None:
    import subprocess
    pdf = Path.home() / "projets/_orientai-ref/v3b-mesures-2026-11-17/textes/annexes/places_concours_2026.pdf"
    page1 = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", "2", str(pdf), "-"],
                                               capture_output=True, text=True, check=True).stdout)
    absents = [n for n in BANQUES if not all(m in page1 for m in re.split(r" et |\s", n) if len(m) > 2)]
    if absents:
        raise SystemExit(f"noms absents de l'annexe 1 : {absents}")
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as fh:
        table = list(csv.DictReader(fh, delimiter=";"))
    out = {}
    for nom, motif in BANQUES.items():
        rx = re.compile(motif)
        lignes = defaultdict(int)
        portes = 0
        for r in table:
            # Un total écrit (« 1072, toutes voies confondues », ligne 31) n'est pas une porte de la banque.
            if r["nombre"] and rx.search(r["porte_libelle"]) and r.get("role") != "total":
                lignes[r["ecole_programme"]] += int(r["nombre"])
                portes += 1
        out[nom] = {"lignes_du_document": len(lignes), "portes": portes, "places": sum(lignes.values()),
                    "ecoles_programmes": sorted(lignes)}
    (ICI / "fiches_concours.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = ["# Fiches de concours communs : ce que l'annexe 1 et la table des places permettent de dire (brouillon, 18/11)",
          "", "Rien d'autre que ces deux sources. Chaque fiche dirait : le nom de la banque (annexe 1), les écoles et "
          "programmes du document qui recrutent par elle, le total des places de ces portes à la session 2026, et la "
          "phrase de l'annexe 1 : « Les candidats sont invités à se reporter aux communications des banques d'épreuves "
          "ou des écoles pour les modalités d'inscription et pour les dates de concours ». Pas d'adresse web : l'annexe 1 "
          "n'en donne pas. Pas d'épreuves ni de dates : aucune source du lot.", ""]
    for nom, x in out.items():
        md += [f"## {nom}", "", f"- {x['lignes_du_document']} lignes du document (écoles et programmes), {x['portes']} "
               f"portes, {x['places']} places à la session 2026 (somme des portes qui nomment la banque).",
               "- " + " ; ".join(e[:70] for e in x["ecoles_programmes"]), ""]
    (ICI / "FICHES-concours.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({k: (v["lignes_du_document"], v["portes"], v["places"]) for k, v in out.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
