"""Mesure 3 : les listes officielles de reconnaissance, ce qu'elles contiennent et ce qu'elles relient.

Entrées : PDF officiels téléchargés le 17/11/2026 et convertis par `pdftotext -layout` dans <bruts>/../textes :
- bo_n28.txt : BO n° 28 du 09/07/2026 (copie du site de la CEFDG), arrêté du 25/06/2026 ESRS2617415A, diplômes visés
  des écoles techniques privées et consulaires, avec leur INF (identifiant national de formation) ;
- bo_n10_2026.txt : BO n° 10 du 05/03/2026, arrêté du 12/02/2026 ESRS2604539A (grade de licence ou de master, visa) ;
- cti_arrete_2025.txt : arrêté du 11/12/2025 ESRS2529305A (JO du 21/01/2026), écoles accréditées par la CTI au 01/09/2025.

Comptes faits par motif dans le texte extrait : ce sont des comptes de lignes, pas une lecture de tableau. Chaque compte
dit son motif. La jointure INF vers InserSup passe par l'API data.enseignementsup-recherche.gouv.fr (lecture seule).
Sortie : m3_textes_officiels.json.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from communs import BRUTS

ICI = Path(__file__).resolve().parent
TEXTES = BRUTS.parent / "textes"
INSERSUP = "https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/fr-esr-insersup/records"


def section(texte: str, nor: str) -> str:
    """Du corps de l'arrêté (DERNIÈRE occurrence de son NOR : la première est au sommaire) au NOR suivant."""
    i = texte.rfind(f"NOR : {nor}")
    j = texte.find("NOR : ", i + 20)
    return texte[i: j if j > 0 else len(texte)]


def main() -> None:
    bo28 = (TEXTES / "bo_n28.txt").read_text()
    s28 = section(bo28, "ESRS2617415A")
    infs = sorted(set(re.findall(r"\b(77\d{5}[A-Z])\b", s28)))
    # Le grade (licence ou master) est dans une colonne que la mise en page coupe sur plusieurs lignes : il n'est PAS
    # comptable par motif (un premier essai rendait 0 « grade Licence »). Non compté ici.

    # InserSup : toutes les INF commençant par 77 (celles des écoles privées et consulaires visées), groupées.
    url = INSERSUP + "?" + urllib.parse.urlencode({
        "select": "inf,count(*) as lignes,count(salaire_q2_12) as champ_salaire_non_vide",
        "where": 'inf like "77*"', "group_by": "inf", "limit": 2000})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mesure-v3b"}), timeout=60) as r:
        ins = {x["inf"]: x for x in json.load(r)["results"]}
    # « non vide » compte aussi « nd » (non diffusé) : on recompte les salaires réellement chiffrés.
    url2 = INSERSUP + "?" + urllib.parse.urlencode({
        "select": "inf,count(*) as lignes_salaire_chiffre",
        "where": 'inf like "77*" and salaire_q2_12 is not null and salaire_q2_12!="nd"', "group_by": "inf", "limit": 2000})
    with urllib.request.urlopen(urllib.request.Request(url2, headers={"User-Agent": "mesure-v3b"}), timeout=60) as r:
        chiffre = {x["inf"] for x in json.load(r)["results"]}
    trouvees = [i for i in infs if i in ins]

    bo10 = (TEXTES / "bo_n10_2026.txt").read_text()
    s10 = section(bo10, "ESRS2604539A")
    lignes_niveau_10 = len(re.findall(r"Bac\s?\+\s?\d", s10))

    cti = (TEXTES / "cti_arrete_2025.txt").read_text()
    t1 = cti[: cti.find("TABLEAU 2")]
    # Une preuve portant sur zéro élément doit échouer (règle 9) : un découpage raté rendait 0 INF et 0 ligne.
    assert infs and lignes_niveau_10, "section vide : découpage des arrêtés à revoir"
    sortie = {
        "BO n28 2026, arrêté ESRS2617415A (visas, privés et consulaires)": {
            "INF distincts (motif 77NNNNNX)": len(infs),
            "INF retrouvés dans InserSup": f"{len(trouvees)} / {len(infs)}",
            "INF retrouvés avec au moins un salaire médian à 12 mois chiffré (hors « nd »)": sum(1 for i in trouvees if i in chiffre),
            "INF 77* présents dans InserSup (toutes écoles)": len(ins),
            "lignes citant l'école, par nom (écoles de gestion, puis d'autres secteurs)": {
                n: len(re.findall(n, s28, re.I)) for n in ("kedge", "audencia", r"\bHEC\b", "essec", "edhec", "escp",
                                                           "gobelins", "rubika", r"\bstrate\b", "ferrandi")},
        },
        "BO n10 2026, arrêté ESRS2604539A (grade ou visa, session)": {
            "lignes portant un niveau « Bac + N » (une par diplôme, compte par motif)": lignes_niveau_10,
            "titres de tableaux": re.findall(r"Tableau \d \u2013 [^\n]+", s10)[:4],
        },
        "Arrêté CTI du 11/12/2025 ESRS2529305A (situation au 01/09/2025)": {
            "occurrences « Ingénieur diplômé de » (tableau 1, une par titre et partenariat)": len(re.findall(r"Ingénieur diplômé de", t1)),
            "voies « statut d'étudiant »": len(re.findall(r"statut\s+d.étudiant", t1)),
            "voies « statut d'apprenti »": len(re.findall(r"statut\s+d.apprenti", t1)),
            "voies « Formation continue »": len(re.findall(r"Formation continue", t1)),
        },
    }
    (ICI / "m3_textes_officiels.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    print(json.dumps(sortie, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
