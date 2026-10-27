"""Mesure du périmètre proposé pour le domaine économie-gestion (ordre 2026-10-22-1440).

Lecture seule : bruts du dépôt principal (`data/raw/`, hors git) et copie de la base C du 14/10
(empreinte fichier 8f1827b322de, celle que `docs/prod/empreintes_attendues.json` attend en prod).
N'écrit que `perimetre_2026-10-22.json` à côté de ce script. Aucune règle de la chaîne n'est touchée :
les règles ci-dessous sont des PROPOSITIONS, à valider par Matteo avant toute ligne de
`data/reference/domaines_parcoursup.csv`.

Usage : python3 -I docs/domaines/eco_gestion/mesures/mesurer_perimetre.py <racine_bruts> <base_c>
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE_DEPOT = ICI.parents[3]

LICENCE_COEUR = {"Economie", "Gestion", "Economie et gestion"}
LICENCE_LIMITES = {"Administration économique et sociale": "AES",
                   "Administration et Echanges internationaux": "AEI"}
BUT_COEUR = {"Techniques de commercialisation", "Gestion des entreprises et des administrations",
             "Gestion administrative et commerciale des organisations"}
BUT_LIMITES = {"Management de la Logistique et des Transports"}
BTS_COEUR = {"Comptabilité et gestion", "Management Commercial Opérationnel", "Gestion de la PME",
             "Négociation et digitalisation de la Relation Client", "Support à l'action managériale",
             "Commerce International", "Banque", "Assurance"}
BTS_LIMITES = {"Professions immobilières", "Tourisme", "Communication",
               "Conseil et commercialisation de solutions techniques", "Management en hôtellerie restauration",
               "Gestion des transports et logistique associée", "Collaborateur juriste notarial",
               "Management économique de la construction"}
CPGE_COEUR = re.compile(r"^(ECG|ECT|ENS Cachan D2)")
CPGE_LIMITES = re.compile(r"^ENS Rennes D1")
AUTRE_COEUR = {"Diplôme de Comptabilité et de Gestion"}
PREPA_ECO = re.compile(r"Classe préparatoire aux études supérieures - (Sciences économiques|Economie-Gestion)"
                       r"|Préparation aux concours des écoles de commerce|Grandes Écoles de commerce"
                       r"|Cycle pluridisciplinaire d'Études Supérieures - (Economie|Sciences pour l'ingénieur - Economie)",
                       re.I)
DAUPHINE_ORGA = re.compile(r"Formation valant grade de licence - Sciences des Organisations", re.I)
# Correction du 22/10 (ordre 2026-10-22-1450) : un intitulé peut finir par « - » sans suite (« Double licence - Droit /
# Economie et gestion - ») ; l'ancien motif `(?: - |$)` lisait alors la 2e mention « Economie et gestion - » et manquait
# 4 doubles (psup:42878, 23907, 28662, 47499).
DOUBLE = re.compile(r"^Double licence - (.+?) / (.+?)(?: -(?: |$)|$)")
# Jeu apprentissage : filière agrégée recodée (« 2_BUT », « 6_DCG »...) et suffixe « - en apprentissage » sur la filière
# détaillée. Correction du 22/10 : l'ancienne lecture appliquait `classer_psup` aux lignes brutes et rendait 0 sans le
# voir (aucune ligne n'a `fili` égal à « BUT » ou « Licence » dans ce jeu). Recodage repris de src/collect/alternance.py
# (FILI_APPRENTISSAGE, autre filière -> « Autre formation ») ; une licence de ce jeu (« 10_Autres », filière « Licence -
# ... ») est relue comme une licence.
FILI_APPRENTISSAGE = {"1_BTS": "BTS", "2_BUT": "BUT"}
SUFFIXE_APP = re.compile(r"\s*-\s*en apprentissage\s*$", re.I)


def ligne_apprentissage(x: dict) -> dict:
    fili = FILI_APPRENTISSAGE.get(x["fili"], "Autre formation")
    if fili == "Autre formation" and (x["form_lib_voe_acc"] or "").startswith("Licence - "):
        fili = "Licence"
    if fili == "Autre formation" and (x["form_lib_voe_acc"] or "") == "Formation des écoles de commerce et de management":
        fili = "Ecole de Commerce"
    return {**x, "fili": fili, "fil_lib_voe_acc": SUFFIXE_APP.sub("", x["fil_lib_voe_acc"] or "")}
MENTIONS_ECO = {"Economie", "Gestion", "Economie et gestion"}
MIASHS = re.compile(r"appliquées aux sciences humaines", re.I)

MM_COEUR = {"Sciences économiques", "Sciences de gestion", "Pluridisciplinaire sciences économiques et gestion"}
MM_LIMITES = {"Administration économique et sociale", "Pluridisciplinaire droit, sciences économiques, AES"}


def sha12(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def normer(s: str) -> str:
    """Casse, accents et ponctuation retirés : « Économie » et « ECONOMIE » se rejoignent."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\W+", " ", s).strip()


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def classer_psup(x: dict) -> tuple[str, str] | None:
    """(catégorie, statut) proposé pour une ligne Parcoursup, statut = coeur | limite."""
    fili, fil, lib = x["fili"], x["fil_lib_voe_acc"], x["lib_for_voe_ins"]
    m = DOUBLE.match(lib)
    if fili == "Licence" and m:
        a, b = m.group(1).strip(), m.group(2).strip()
        if a in MENTIONS_ECO or b in MENTIONS_ECO:
            autre = b if a in MENTIONS_ECO else a
            if autre in MENTIONS_ECO:
                return "licence_double_eco_gestion", "coeur"
            if autre == "Droit":
                return "licence_double_droit", "limite"
            if autre.startswith("Mathématiques"):
                return "licence_double_maths_ou_miashs", "limite"
            return "licence_double_autre", "coeur"
        return None
    if fili == "Licence":
        if fil in LICENCE_COEUR:
            return "licence_" + {"Economie": "economie", "Gestion": "gestion",
                                 "Economie et gestion": "economie_gestion"}[fil], "coeur"
        if fil in LICENCE_LIMITES:
            return "licence_" + LICENCE_LIMITES[fil].lower(), "limite"
        if MIASHS.search(fil):
            return "licence_miashs", "limite"
        if fil in ("Economie, Mathématiques",):
            return "licence_double_maths_ou_miashs", "limite"
        return None
    if fili == "Licence_Las" and (fil in LICENCE_COEUR or fil in LICENCE_LIMITES):
        return "las_majeure_eco", "limite"
    if fili == "BUT":
        if fil in BUT_COEUR:
            return "but", "coeur"
        if fil in BUT_LIMITES:
            return "but_mlt", "limite"
        return None
    if fili == "BTS":
        if fil in BTS_COEUR:
            return "bts", "coeur"
        if fil in BTS_LIMITES:
            return "bts_limite", "limite"
        return None
    if fili == "CPGE":
        if CPGE_COEUR.search(fil):
            return "cpge_ecg_ect_d2", "coeur"
        if CPGE_LIMITES.search(fil):
            return "cpge_d1", "limite"
        return None
    if fili == "Ecole de Commerce":
        return "ecole_commerce", "coeur"
    if fili == "Autre formation":
        if fil in AUTRE_COEUR:
            return "dcg", "coeur"
        if DAUPHINE_ORGA.search(lib):
            return "grade_licence_dauphine_organisations", "coeur"
        if PREPA_ECO.search(fil):
            return "prepa_eco_hors_cpge", "limite"
    return None


def main(racine: Path, base: Path) -> None:
    out: dict = {"entrees": {}, "parcoursup_2025": {}, "apprentissage_2025": {}, "monmaster_2025": {},
                 "base_c": {}, "annexe_licence_master": {}, "insersup": {}, "dauphine": {}}
    for nom in ("parcoursup_2025.csv", "parcoursup_apprentissage_2025.csv", "monmaster_2025.json",
                "insersup_diplomes_ensemble_2023_2024.csv"):
        out["entrees"][nom] = sha12(racine / nom)
    out["entrees"]["base_c"] = sha12(base)
    annexe = RACINE_DEPOT / "data/reference/debouches/sources/compat_licence_master_2026.csv"
    out["entrees"]["compat_licence_master_2026.csv"] = sha12(annexe)

    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    en_base = {r[0]: (r[1], r[2]) for r in con.execute("select id, domaine, type from formation")}

    # Parcoursup 2025 (fichier principal)
    psup = lire_csv(racine / "parcoursup_2025.csv")
    comptes = collections.Counter()
    detail = collections.defaultdict(collections.Counter)
    deja = collections.defaultdict(collections.Counter)
    ids_coeur = []
    for x in psup:
        c = classer_psup(x)
        if not c:
            continue
        cat, statut = c
        comptes[(cat, statut)] += 1
        detail[cat][x["fil_lib_voe_acc"]] += 1
        idf = "psup:" + x["cod_aff_form"]
        if idf in en_base:
            deja[cat][en_base[idf][0]] += 1
        if statut == "coeur":
            ids_coeur.append(idf)
    out["parcoursup_2025"] = {
        "lignes_total": len(psup),
        "par_categorie": {f"{k[0]} ({k[1]})": v for k, v in sorted(comptes.items())},
        "coeur_total": sum(v for k, v in comptes.items() if k[1] == "coeur"),
        "limite_total": sum(v for k, v in comptes.items() if k[1] == "limite"),
        "detail_filiere": {k: dict(v.most_common()) for k, v in detail.items()},
        "deja_en_base_par_domaine": {k: dict(v) for k, v in deja.items()},
    }

    # Apprentissage 2025 : lignes éco hors fichier principal
    app = lire_csv(racine / "parcoursup_apprentissage_2025.csv")
    ids_psup = {x["cod_aff_form"] for x in psup}
    ca = collections.Counter()
    ids_app = []
    for x in app:
        c = classer_psup(ligne_apprentissage(x))
        if c and x["cod_aff_form"] not in ids_psup:
            ca[f"{c[0]} ({c[1]})"] += 1
            if not c[0].startswith("bts"):   # les BTS (lot 2) sont comptés, pas listés
                ids_app.append([x["cod_aff_form"], c[0], c[1]])
    out["apprentissage_2025"] = {"lignes_eco_absentes_du_principal": dict(sorted(ca.items())),
                                 "total": sum(ca.values()),
                                 "cod_aff_form_communs_avec_le_principal": sum(1 for x in app if x["cod_aff_form"] in ids_psup),
                                 "lignes": ids_app}

    # MonMaster 2025
    mm = json.loads((racine / "monmaster_2025.json").read_text(encoding="utf-8"))
    cm = collections.Counter()
    mentions = collections.defaultdict(set)
    for r in mm:
        s = r["secteur_disci_lib"]
        if s in MM_COEUR:
            cm[(s, "coeur")] += 1
            mentions["coeur"].add(r["mention"])
        elif s in MM_LIMITES:
            cm[(s, "limite")] += 1
            mentions["limite"].add(r["mention"])
    pluri = collections.Counter(r["mention"] for r in mm
                                if r["secteur_disci_lib"] == "Pluridisciplinaire droit, sciences économiques, AES")
    deja_mm = collections.Counter(en_base.get("mm:" + r["ifc"], ("absent",))[0] for r in mm
                                  if r["secteur_disci_lib"] in MM_COEUR | MM_LIMITES)
    out["monmaster_2025"] = {
        "lignes_total": len(mm),
        "par_secteur": {f"{k[0]} ({k[1]})": v for k, v in sorted(cm.items())},
        "coeur_total": sum(v for k, v in cm.items() if k[1] == "coeur"),
        "mentions_distinctes": {k: len(v) for k, v in mentions.items()},
        "mentions_pluri_droit_eco_aes": dict(pluri.most_common()),
        "deja_en_base_par_domaine": dict(deja_mm),
        "dauphine_0750736T": sum(1 for r in mm if r["eta_uai"] == "0750736T"),
        # Les masters de Dauphine sont portés par PSL (eta_uai 0756036D) ; Dauphine ne se lit que dans `lieux`.
        "psl_0756036D": sum(1 for r in mm if r["eta_uai"] == "0756036D"),
        "dauphine_par_lieux": sum(1 for r in mm if r["eta_uai"] == "0756036D" and "auphine" in (r["lieux"] or "")),
        "dauphine_par_lieux_eco": [[r["ifc"], r["secteur_disci_lib"], r["mention"]] for r in mm
                                   if r["eta_uai"] == "0756036D" and "auphine" in (r["lieux"] or "")
                                   and (r["secteur_disci_lib"] in MM_COEUR | MM_LIMITES)],
    }

    # Annexe licence -> master (BO ESR 2026 n°29)
    ann = lire_csv(annexe)
    mentions_mm = {r["mention"].strip().lower() for r in mm}
    mentions_mm_norm = {normer(r["mention"]) for r in mm}
    ca2 = {}
    for lic in sorted({a["licence"] for a in ann}):
        if re.search(r"conomi|gestion|AES|administration économique|MIASHS|appliquées aux sciences humaines", lic, re.I):
            masters = [a["master"] for a in ann if a["licence"] == lic]
            ca2[lic] = {"masters_compatibles": len(masters),
                        "dont_mention_trouvee_telle_quelle_dans_monmaster": sum(
                            1 for m in masters if m.strip().lower() in mentions_mm),
                        "dont_mention_trouvee_normee": sum(1 for m in masters if normer(m) in mentions_mm_norm),
                        "absentes_normees": [m for m in masters if normer(m) not in mentions_mm_norm]}
    out["annexe_licence_master"] = ca2

    # InserSup : lignes du domaine éco-gestion par type de diplôme
    ins = lire_csv(racine / "insersup_diplomes_ensemble_2023_2024.csv")
    ci = collections.Counter(r["type_diplome"] for r in ins
                             if r["sectdis_lib"] in ("Sciences économiques", "Sciences de gestion",
                                                     "Pluridisciplinaire sciences économiques et gestion",
                                                     "Administration économique et sociale"))
    out["insersup"] = {"lignes_eco_gestion_par_type": dict(ci.most_common()),
                       "dauphine_lignes": sum(1 for r in ins if r["etablissement"] == "0750736T"),
                       "dauphine_eco_gestion": sum(1 for r in ins if r["etablissement"] == "0750736T"
                                                   and r["discipli_lib"] == "Sciences économiques, gestion")}

    # Dauphine dans la base et dans Parcoursup
    # Dauphine a trois UAI dans Parcoursup 2025 (Paris, campus de Madrid et de Londres) ; ses masters sont sous PSL.
    uai_dauphine = {x["cod_uai"] for x in psup if re.search(r"Paris[- ]Dauphine", x["g_ea_lib_vx"], re.I)}
    ids_psup_dauphine = {"psup:" + x["cod_aff_form"] for x in psup if x["cod_uai"] in uai_dauphine}
    out["dauphine"] = {
        "uai_parcoursup": sorted(uai_dauphine),
        "parcoursup_2025": [[x["cod_uai"], x["cod_aff_form"], x["lib_for_voe_ins"]] for x in psup
                            if x["cod_uai"] in uai_dauphine],
        "base_c_psup": [[i, d, t] for i, (d, t) in en_base.items() if i in ids_psup_dauphine],
        "base_c_mm_psl": [[i, d, t] for i, (d, t) in en_base.items() if i.startswith("mm:") and i[3:] in
                          {r["ifc"] for r in mm if r["eta_uai"] == "0756036D"}],
    }
    out["base_c"] = {"fiches": len(en_base),
                     "par_domaine": dict(collections.Counter(d for d, _ in en_base.values()))}
    out["coeur_parcoursup_ids_deja_en_base"] = sum(1 for i in ids_coeur if i in en_base)

    (ICI / "perimetre_2026-10-22.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("entrees", "parcoursup_2025", "apprentissage_2025", "monmaster_2025",
                                          "annexe_licence_master", "insersup", "dauphine",
                                          "coeur_parcoursup_ids_deja_en_base")},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
