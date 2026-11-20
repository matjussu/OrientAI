"""Mesure 5 : dix écoles qu'un lycéen connaît de nom, ce que les sources OUVERTES en disent.

Aucun site d'école n'est lu (D3 reportée). Sources : Onisep 1a (actions) et 1d (fiches), RNCP (export du 17/11),
textes officiels lus en local (BO n° 10 du 05/03/2026, arrêté ESRS2604539A ; BO n° 28 du 09/07/2026, arrêté
ESRS2617415A ; arrêté CTI du 11/12/2025, JO du 21/01/2026), carte Parcoursup 2026 (UAI), InserSup et Atlas
(API data.enseignementsup-recherche.gouv.fr, par l'UAI du lieu Onisep). Un appel d'API refusé est écrit « non lu ».

La présence dans un texte officiel est cherchée par motif de nom dans le texte extrait du PDF : un nom coupé par la mise
en page peut manquer (faux négatif possible, jamais un faux positif sans relecture : chaque présence est écrite avec sa
ligne). Sortie : m5_dix_ecoles.json. Lancement : python m5_dix_ecoles.py
"""
from __future__ import annotations

import csv
import json
import re
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from communs import BRUTS, annees, bac_plus, fiches_xml, for_id, lire_csv, num_rncp

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
TEXTES = BRUTS.parent / "textes"
CARTO = DEPOT / "data/raw/cartographie_parcoursup_2026.csv"
API = "https://data.enseignementsup-recherche.gouv.fr/api/explore/v2.1/catalog/datasets/{}/records"

# Motif sur le libellé du lieu Onisep ; motif de nom dans les textes officiels ; pourquoi l'école est dans la liste.
ECOLES = {
    # nom : (motif du lieu Onisep, motif de nom dans les textes officiels, motif InserSup sur uo_lib, pourquoi)
    "Epitech": (r"École pour l.informatique et les nouvelles technologies|epitech", r"epitech", "*Epitech*", "banc (Q17)"),
    "ESSEC (bachelor)": (r"\bESSEC\b", r"essec", "*sciences économiques et commerciales*", "banc (Q18)"),
    # « 42 » seul rend des faux positifs dans les textes (« Article 4 », adresses) : motif restreint, relu à la main.
    "42": (r"^42 - |École 42", r"école 42|\b42 paris\b", "*École 42*", "école connue, sans diplôme d'État affiché"),
    "ISART Digital": (r"isart digital", r"isart", "*ISART*", "jeu vidéo"),
    # \b obligatoire : « strate » sans bornes trouve « adminiSTRATEur ».
    "Strate École de design": (r"strate", r"\bstrate\b", "*Strate*", "design"),
    "École de Condé": (r"^Condé\b|École de Condé", r"\bcond[ée]\b", "*Condé*", "art (arts appliqués, photo, illustration)"),
    "Gobelins": (r"^Gobelins", r"gobelins", "*Gobelins*", "image et animation (école de la CCI)"),
    "EFREI": (r"efrei", r"efrei", "*EFREI*", "ingénieurs privée"),
    "Vatel": (r"^Vatel", r"vatel", "*Vatel*", "hôtellerie"),
    "ISEG": (r"^ISEG\b", r"\bISEG\b", "*ISEG*", "commerce et communication post-bac, UAI absent de Parcoursup 2026"),
}


def api(jeu: str, **params) -> dict | None:
    url = API.format(jeu) + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "mesure-v3b"}), timeout=30) as r:
            return json.load(r)
    except Exception as e:  # noqa: BLE001 - on écrit l'échec, on ne l'avale pas
        return {"erreur": str(e)}


def presences(fichier: str, motif: str) -> list[str]:
    p = TEXTES / fichier
    if not p.exists():
        return [f"fichier absent : {fichier}"]
    rx = re.compile(motif, re.I)
    return [f"l.{i}: {l.strip()[:110]}" for i, l in enumerate(p.read_text().splitlines(), 1) if rx.search(l)][:6]


def main() -> None:
    actions = lire_csv("actions")
    fiches = fiches_xml()
    std = {r["Numero_Fiche"]: r for r in lire_csv("rncp_standard")}
    certif: dict[str, list[str]] = {}
    for r in lire_csv("rncp_certificateurs"):
        certif.setdefault(r["Numero_Fiche"], []).append(r["Nom_Certificateur"])
    carto = list(csv.DictReader(open(CARTO, encoding="utf-8-sig"), delimiter=";"))
    uai_carto = Counter(r["etab_uai"] for r in carto)

    sortie = {}
    for nom, (motif_lieu, motif_texte, motif_insersup, pourquoi) in ECOLES.items():
        rx = re.compile(motif_lieu, re.I)
        lignes = [r for r in actions if rx.search(r["Lieu d'enseignement (ENS) libellé"])]
        uais = sorted({r["ENS code UAI"] for r in lignes if r["ENS code UAI"]})
        formations = {}
        for r in lignes:
            f = for_id(r["FOR URL et ID Onisep"])
            s, d = bac_plus(r["FOR niveau de sortie"]), annees(r["AF durée cycle standard"])
            code = num_rncp(r["FOR URL référentiel"])
            e = formations.setdefault(f, {
                "intitule": r["Formation (FOR) libellé"], "type": (r["FOR type"] or "").strip(),
                "nature": r["FOR nature du certificat"], "sortie": r["FOR niveau de sortie"],
                "duree": r["AF durée cycle standard"],
                "entree_calculee": (f"bac+{s - d}" if s - d else "après le bac") if s is not None and d is not None else None,
                "rncp": code, "lieux": 0, "couts": set(), "alternance_mentionnee": False,
                "fiche_onisep": f in fiches,
                "acces_decrit_1d": bool(f in fiches and (fiches[f].findtext("descriptif_acces") or "").strip()),
            })
            e["lieux"] += 1
            if r["AF coût scolarité"]:
                e["couts"].add(r["AF coût scolarité"][:90])
            if re.search(r"apprenti|alternance", (r["AF modalités scolarité"] or "") + (r["AF coût scolarité"] or ""), re.I):
                e["alternance_mentionnee"] = True
            if code and code in std:
                e["rncp_fiche"] = {"type": std[code]["Abrege_Intitule"] or "(vide : titre sur demande)",
                                   "niveau": std[code]["Nomenclature_Europe_Niveau"],
                                   "fin": std[code]["Date_Fin_Enregistrement"], "actif": std[code]["Actif"],
                                   "certificateurs": certif.get(code, [])}
        for e in formations.values():
            e["couts"] = sorted(e["couts"])[:2]

        insersup, atlas = {}, {}
        for u in uais[:8]:
            d = api("fr-esr-insersup", where=f'etablissement="{u}"', select="count(*) as n,count(salaire_q2_12) as avec_salaire", limit=1)
            insersup[u] = (d.get("results") or [d])[0] if d else None
            a = api("fr-esr-atlas_regional-effectifs-d-etudiants-inscrits-detail_etablissements",
                    where=f'id_etablissement="{u}" and rentree=2025', select="sum(effectifhdccpge) as inscrits", limit=1)
            atlas[u] = (a.get("results") or [a])[0] if a else None

        # InserSup par le NOM : l'UAI du lieu Onisep n'est pas toujours celui qu'InserSup emploie (ESSEC : lieu
        # 0951266K, InserSup 0951214D), une absence par l'UAI ne prouve donc rien.
        par_nom = api("fr-esr-insersup", where=f'uo_lib like "{motif_insersup}"',
                      select="uo_lib,etablissement,count(*) as lignes,count(salaire_q2_12) as champ_salaire_12_mois_non_vide",
                      group_by="uo_lib,etablissement", limit=10)
        sortie[nom] = {
            "pourquoi": pourquoi,
            "onisep_actions": len(lignes),
            "onisep_formations_distinctes": len(formations),
            "statut": dict(Counter(r["ENS statut"] for r in lignes)),
            "nature_du_certificat": dict(Counter(r["FOR nature du certificat"] for r in lignes)),
            "uai": uais,
            "parcoursup_2026_formations_par_uai": {u: uai_carto.get(u, 0) for u in uais},
            "insersup_par_uai": insersup,
            "insersup_par_nom": par_nom.get("results", par_nom) if par_nom else None,
            "atlas_inscrits_rentree_2025_par_uai": atlas,
            "bo_n10_2026_grade_ou_visa (ESRS2604539A)": presences("bo_n10_2026.txt", motif_texte),
            "bo_n28_2026_visa_et_grade (ESRS2617415A)": presences("bo_n28.txt", motif_texte),
            "arrete_CTI_2025 (ESRS2529305A)": presences("cti_arrete_2025.txt", motif_texte),
            "formations": formations,
        }
    (ICI / "m5_dix_ecoles.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    for nom, s in sortie.items():
        print(f"== {nom}: {s['onisep_actions']} actions, {s['onisep_formations_distinctes']} formations, "
              f"nature {s['nature_du_certificat']}, Parcoursup {sum(s['parcoursup_2026_formations_par_uai'].values())}")


if __name__ == "__main__":
    main()
