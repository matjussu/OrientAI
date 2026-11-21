"""Lot A : verdict du test d'accès (sortie de acces_lot_a.py) contre le verdict PRÉVU par la conception (section 3 de
CONCEPTION-lot-a.md), cas par cas. Règle de verdict de mesures/tableau_acces.py, étendue à la chaîne de commerce
(« Places offertes en 2026 aux candidats de prépa ») et à la banque non trouvée qui liste les banques de la 2e année.

Case ROUGE : un cas du périmètre A dont le verdict n'est pas le verdict prévu, ou un cas hors périmètre qui rend une
chaîne (banques, écoles, places) au lieu de « pas encore le détail ». Sortie : tableau Markdown, code 1 s'il y a une case
rouge ou si aucun cas n'est lu (une preuve sur zéro cas échoue).

    python3 -I verdict_lot_a.py <acces.json> <sortie.md>
"""
import json
import sys
from collections import Counter

cas = json.load(open(sys.argv[1], encoding="utf-8"))["cas"]
SCI = {"PCSI", "PTSI", "TSI", "BCPST", "TB", "TPC"}
COMMERCE = {"ECG", "ECT"}
HORS = {"D1", "D2", "Lettres", "B/L"}


def verdict(x):
    t = x["texte"].lstrip()
    if x["erreur"] or t.lower().startswith("erreur"):
        return "ERREUR"
    if ("Banques de concours ouvertes à" in t or "Regroupements de la page SCEI de la" in t
            or "regroupement « " in t or "Places offertes en 2026 aux candidats de prépa" in t
            or "aucune banque de SCEI ne correspond" in t or "aucun regroupement de SCEI ne correspond" in t
            or ("recrutent pour" in t[:4000] and "SCEI" in t) or "» de SCEI recrute pour" in t
            or "» recrute pour" in t):
        return "CHAÎNE"
    if x["hors_lot"]:
        return "SUITE NON RELUE"
    if x["fiches_rendues"]:
        return "FICHES"
    return "AUTRE"


def prevu(x):
    v, f, o = x["voie"], x["formulation"], x["outil"]
    if o in ("lire_fiche", "trouver_formation", "chercher_formations"):
        return "FICHES"
    if o == "chercher_connaissance":
        return "AUTRE"
    if "pas la prépa" in f:                       # « mention TB », « bac TB », « j'ai eu TB au bac »
        return "ERREUR"
    if f == "« prépa véto » (nom d'usage)":       # voie non précisée : BCPST et TB préparent toutes deux les écoles véto
        return "SUITE NON RELUE"
    if v in SCI | COMMERCE | {"MPSI"}:
        return "CHAÎNE"
    if v == "Lettres":
        return {("suites", "sigle"): "AUTRE", ("metiers", "« ça mène où » (sigle)"): "ERREUR"}.get((o, f),
                                                                                                "SUITE NON RELUE")
    if v in HORS:
        return "SUITE NON RELUE"
    return "?"


lignes, rouges = [], []
for x in cas:
    obt, pre = verdict(x), prevu(x)
    rouge = (obt != pre) or (x["voie"] in HORS and obt == "CHAÎNE")
    if rouge:
        rouges.append(f"{x['voie']}/{x['outil']}/{x['formulation']}")
    debut = (x["erreur"] or x["texte"])[:120].replace("\n", " ").replace("|", "/")
    lignes.append(f"| {x['voie']} | {x['outil']} | {x['formulation']} | {pre} | {obt} | {'ROUGE' if rouge else ''} | "
                  f"{debut} |")
c = Counter(verdict(x) for x in cas)
tete = ["| Voie | Outil | Formulation | Prévu | Obtenu | Case | Début de la sortie |", "|---|---|---|---|---|---|---|"]
pied = ["", f"Total : {len(cas)} cas ; " + " ; ".join(f"{k} {n}" for k, n in sorted(c.items()))
        + f" ; cases rouges : {len(rouges)}"] + [f"- ROUGE : {r}" for r in rouges]
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(tete + lignes + pied) + "\n")
print("\n".join(pied))
sys.exit(1 if rouges or not cas else 0)
