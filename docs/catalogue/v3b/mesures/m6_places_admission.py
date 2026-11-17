"""Mesure 6 : places par voie d'admission dans les écoles visées, d'après les publications du ministère.

Entrées (dans <bruts>/../textes/annexes, converties par `pdftotext -layout`) :
- places_2026.txt : « Nombre de places offertes au titre de la session de concours 2026, par les établissements
  d'enseignement supérieur techniques privés et consulaires », PDF statique du site du ministère (février 2026) ;
- spe701_partie1.txt : annexe « Liste des établissements » du BO spécial n° 1 du 16/01/2025 (liste au 01/09/2024).
Les annexes « Admissions », « Épreuves » et « Procédure » de ce BO spécial rendent 403, y compris par un clic dans un
navigateur fenêtré (17/11/2026) : non lues.

Ce sont des tableaux mis en page : les comptes sont faits par motif, ligne à ligne, et chaque motif est écrit. Le
rapprochement avec les 204 INF du BO n° 28 (m3) se fait au niveau de l'ÉCOLE, par le nom qu'InserSup donne à l'INF :
il ne dit pas que CE diplôme a des places publiées. Un compte nul fait échouer le script.
Sortie : m6_places_admission.json.
"""
from __future__ import annotations

import json
import re
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from communs import BRUTS

ICI = Path(__file__).resolve().parent
TEXTES = BRUTS.parent / "textes"
ANNEXES = TEXTES / "annexes"
INSERSUP = "https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/fr-esr-insersup/records"
# Mots trop communs pour identifier une école dans un nom (relevés sur les noms d'InserSup des 204 INF).
GENERIQUES = set("""ecole ecoles school business management superieure superieur superieures des de du la le les et en
institut international internationale commerce gestion groupe paris lyon france grande programme sciences
economiques commerciales etudes education group campus centre universite college the of and""".split())


def norme(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def annexes_places(texte: str) -> dict[str, str]:
    reperes = [(m.start(), m.group(1)) for m in re.finditer(r"^ *Annexe (\d)\s*$", texte, re.M)]
    return {f"Annexe {n}": texte[d: (reperes[i + 1][0] if i + 1 < len(reperes) else len(texte))]
            for i, (d, n) in enumerate(reperes)}


def main() -> None:
    places = (ANNEXES / "places_2026.txt").read_text()
    liste = (ANNEXES / "spe701_partie1.txt").read_text()
    ann = annexes_places(places)
    assert len(ann) == 5, f"annexes attendues : 5, lues : {len(ann)}"

    banques = {"BCE": r"\bBCE\b", "Ecricome": r"ecricome", "Passerelle": r"passerelle", "Tremplin": r"tremplin",
               "Sésame": r"s[ée]same", "Accès": r"\bacc[èe]s\b", "EGC": r"\bEGC\b", "AST (admission sur titre)": r"\bAST\b",
               "admission sur dossier": r"dossier", "international": r"international"}
    par_annexe = {}
    for nom, t in ann.items():
        par_annexe[nom] = {
            "lignes_de_texte": t.count("\n"),
            "programmes « (Bac+N) »": len(re.findall(r"\(Bac\s?\+\s?\d\)", t)),
            "programmes « programme grande école »": len(re.findall(r"programme\s+grande", t, re.I)),
            "lignes citant chaque voie": {b: len(re.findall(m, t, re.I)) for b, m in banques.items()},
        }
    # Sommes par motif, colonne « banque » suivie de son nombre sur la même ligne (annexe 2, prépas).
    a2 = ann["Annexe 2"]
    # La colonne s'écrit « BCE 525 », « ECRICOME PREPA 560 », « Littéraires 90 » ; une 2e ligne « ECRICOME 15 » porte
    # d'autres prépas (D1/D2, littéraires), comptée à part. Un premier motif « Ecricome N » rendait 0.
    motifs = {"BCE": r"\bBCE\s+(\d+)\b", "ECRICOME PREPA": r"\bECRICOME PREPA\s+(\d+)\b",
              "ECRICOME (autre ligne)": r"\bECRICOME\s{2,}(\d+)\b", "Littéraires": r"\bLittéraires\s+(\d+)\b"}
    sommes = {b: sum(int(x) for x in re.findall(m, a2)) for b, m in motifs.items()}

    # Liste au 01/09/2024 (BO spécial 2025) : un diplôme = une mention « Niveau N » entre parenthèses.
    i12, i13 = liste.find("1.2. Autres secteurs"), liste.find("1.3. Diplômes délivrés conjointement")
    sections = {"1.1 commerce et gestion": liste[:i12], "1.2 autres secteurs": liste[i12:i13], "1.3 conjoints": liste[i13:]}
    diplomes_liste = {k: len(re.findall(r"Niveau\s?\d", v)) for k, v in sections.items()}

    # Rapprochement école par école : nom InserSup de chacun des 204 INF du BO n° 28.
    bo28 = (TEXTES / "bo_n28.txt").read_text()
    s28 = bo28[bo28.rfind("NOR : ESRS2617415A"):]
    s28 = s28[: s28.find("NOR : ", 20)]
    infs = sorted(set(re.findall(r"\b(77\d{5}[A-Z])\b", s28)))
    url = INSERSUP + "?" + urllib.parse.urlencode({"select": "inf,uo_lib", "where": 'inf like "77*"',
                                                   "group_by": "inf,uo_lib", "limit": 2000})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mesure-v3b"}), timeout=60) as r:
        nom_inf = {x["inf"]: x["uo_lib"] for x in json.load(r)["results"]}
    places_n, liste_n = norme(places), norme(liste)
    rappro = Counter()
    detail = {}
    for inf in infs:
        nom = nom_inf.get(inf)
        if not nom:
            rappro["INF sans nom (absent d'InserSup)"] += 1
            continue
        mots = [m for m in norme(nom).split() if m not in GENERIQUES and len(m) >= 3]
        cle = " ".join(mots[:2]) if mots else None
        dans_places = bool(cle) and re.search(rf"\b{re.escape(cle)}\b", places_n) is not None
        dans_liste = bool(cle) and re.search(rf"\b{re.escape(cle)}\b", liste_n) is not None
        rappro["école citée dans les places 2026" if dans_places else "école non retrouvée dans les places 2026"] += 1
        rappro["école citée dans la liste au 01/09/2024" if dans_liste else "école non retrouvée dans la liste au 01/09/2024"] += 1
        detail[inf] = {"uo_lib": nom, "cle": cle, "places_2026": dans_places, "liste_2024": dans_liste}

    # Relecture à la main du 17/11 : les écoles non retrouvées par leur nom long d'InserSup, cherchées par leur sigle
    # ou nom d'usage dans le texte des places 2026 (verdicts dans ../RELECTURE-places-2026.md).
    SIGLES_RELUS = {"Burgundy School of Business": r"\bBSB\b|burgundy", "EM Lyon Business School": r"emlyon|em lyon",
                    "Ecole supérieure de commerce d'Amiens Picardie": r"amiens", "European Business School Paris": r"\bEBS\b",
                    "GEM Alpine Business School": r"\bGEM\b", "INISUP": r"inisup|brive",
                    "Institut Supérieur de Gestion de Paris": r"\bISG\b", "Institut catholique de Lyon": r"esdes|ucly",
                    "Institut d'économie scientifique et de gestion": r"i[ée]seg",
                    "Institut des études économiques et commerciales de Paris": r"inseec",
                    "Institut européen d'administration des affaires": r"insead",
                    "Institut supérieur des sciences, techniques et économie commerciale de Paris": r"istec",
                    "Institut supérieur du commerce de Paris": r"\bISC\b", "Paris School of Business": r"\bPSB\b|paris school",
                    "Pôle universitaire Léonard-de-Vinci": r"emlv|l[ée]onard", "École de commerce et de gestion Centrest": r"centre est",
                    "École de commerce européenne Bordeaux": r"\bECE\b", "École des hautes études commerciales du nord": r"edhec",
                    "École supérieure des sciences économiques et commerciales": r"essec",
                    "École supérieure des technologies et des affaires de Belfort": r"esta|belfort",
                    "École supérieure du commerce extérieur": r"esce"}
    for inf, v in detail.items():
        if not v["places_2026"]:
            m = SIGLES_RELUS.get(v["uo_lib"])
            v["places_2026_par_sigle_relu"] = bool(m and re.search(m, places, re.I))
    rappro["école retrouvée par sigle relu (après le nom)"] = sum(1 for v in detail.values() if v.get("places_2026_par_sigle_relu"))
    rappro["école absente des places 2026 après relecture"] = sum(
        1 for v in detail.values() if not v["places_2026"] and not v.get("places_2026_par_sigle_relu"))
    assert infs and sum(diplomes_liste.values()) and all(sommes.values()), "compte nul : découpage à revoir"
    sortie = {
        "places 2026, par annexe": par_annexe,
        "annexe 2, sommes par motif « banque nombre » (prépas, non relues ligne à ligne)": sommes,
        "liste au 01/09/2024 (BO spécial 2025), diplômes par section (motif « Niveau N »)": diplomes_liste,
        "rapprochement des 204 INF du BO n° 28, par le nom d'école d'InserSup": dict(rappro),
        "INF du BO n° 28": len(infs),
        "detail": detail,
    }
    (ICI / "m6_places_admission.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in sortie.items() if k != "detail"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
