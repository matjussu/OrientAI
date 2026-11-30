"""Carte v1 (ordre 2026-11-30-1825), copie de carte_v0 : le supérieur tel qu'Onisep le recense, contre la base servie.

ADAPTATIONS v1 (la base a pris des familles neuves depuis le 16/11, voir mesure_base.py A1) :
- B1 équivalences : une action Onisep « école de commerce » ou « école spécialisée, diplôme visé / grade » est aussi
  connue par une fiche « école hors Parcoursup (V3b) » ; « master » aussi par « M2 (SISE) » ; « bachelor » aussi par V3b.
  LIMITE : les 225 fiches d'écoles de Parcoursup qui portent leur visa depuis V3b ne comptent pas pour les actions
  « école spécialisée, diplôme visé / grade » (les relier par UAI à toute fiche « autre » serait trop lâche).
- B2 licences pro : rapprochées aussi par (département, mention), comme licences et masters en v0, parce que l'UAI des
  fiches SISE est celui de l'université et celui d'Onisep celui de la composante (même aveuglement que les masters).
  La mention d'une licence pro de Parcoursup se lit dans l'intitulé, après « Licence professionnelle - ».


Référence : Onisep, « Idéo-actions de formation initiale dans l'enseignement supérieur » (une ligne = une formation
dans un lieu d'enseignement, avec son code UAI). Chemin passé en argument.

Méthode de rapprochement, conservatrice : une action Onisep est « en base » si la base a au moins une fiche de la
MÊME famille dans le MÊME code UAI. Une seule fiche suffit, ce qui SURESTIME la couverture (une université qui a une
licence en base « couvre » toutes ses licences Onisep). Le grain plus fin (intitulé) est mesuré à part pour les
familles où il est fiable.

Témoin de la méthode : les familles que la base porte en entier depuis Parcoursup (BTS, BUT) doivent sortir près de
100 %. Si elles sortent bas, le rapprochement par UAI est aveugle (UAI de composante contre UAI d'université) et les
autres chiffres ne valent rien.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from mesure_base import famille as famille_base  # noqa: E402

ONISEP_VERS_FAMILLE = {
    "brevet de technicien supérieur": "BTS",
    "brevet de technicien supérieur agricole": "BTS",
    "master": "master",
    "licence": "licence",
    "licence pro": "licence professionnelle",
    "bachelor universitaire de technologie": "BUT",
    "prépa scientifique et technologique": "CPGE et CUPGE",
    "prépa littéraire et artistique": "CPGE et CUPGE",
    "prépa économique et commerciale": "CPGE et CUPGE",
    "diplôme d'ingénieur": "école d'ingénieurs",
    "diplôme d'ingénieur spécialisé": "école d'ingénieurs",
    "cycle préparatoire intégré": "école d'ingénieurs",
    "cycle préparatoire commun": "école d'ingénieurs",
    "diplôme d'école de commerce visé (bac + 3)": "école de commerce",
    "diplôme d'école de commerce visé de niveau bac + 4 ou 5": "école de commerce",
    "diplôme d'État du paramédical": "santé (PASS, LAS, IFSI, autres)",
    "diplôme d'État du médical": "santé (PASS, LAS, IFSI, autres)",
    "autre formation en santé": "santé (PASS, LAS, IFSI, autres)",
    "diplôme d'État du travail social": "travail social",
    "certificat d'aptitude (travail social)": "travail social",
    "diplôme national des métiers d'art et du design": "art et design",
    "diplôme national d'art": "art et design",
    "diplôme national supérieur d'expression plastique": "art et design",
    "diplôme d'État en art": "art et design",
    "diplôme d'établissement en art": "art et design",
    "diplôme supérieur d'arts appliqués": "art et design",
    "diplôme national supérieur professionnel": "art et design",
    "diplôme universitaire de musicien intervenant": "art et design",
    "diplôme d'État de la jeunesse, de l'éducation populaire et du sport": "sport (BPJEPS, DEJEPS)",
    "diplôme d'État supérieur de la jeunesse, de l'éducation populaire et du sport": "sport (BPJEPS, DEJEPS)",
    "diplôme professionnel de l'animation et du sport": "sport (BPJEPS, DEJEPS)",
    "certificat de spécialisation": "autre (CS, divers)",
    "formation complémentaire d'initiative locale": "FCIL",
    "diplôme d'études universitaires scientifiques et techniques": "DEUST",
    "diplôme d'IEP": "IEP",
    "diplôme des écoles d'architecture": "architecture",
    "mastère spécialisé": "label CGE (MS, MSc)",
    "Master of Science": "label CGE (MS, MSc)",
    "diplôme d'université": "diplôme d'université (DU)",
    "préparation à l'agrégation": "concours et fonction publique",
    "préparation aux concours de la fonction publique": "concours et fonction publique",
    "formation de fonctionnaires (après concours)": "concours et fonction publique",
    "classe de mise à niveau post bac": "classe de mise à niveau",
    "classe de mise à niveau (accès en STS)": "classe de mise à niveau",
    "magistère": "magistère",
    "bachelor en sciences et ingénierie": "bachelor (grade de licence ou visa)",
    "bachelor agro": "bachelor (grade de licence ou visa)",
    "titre professionnel": "titre professionnel",
    "autre diplôme d'État": "autre diplôme d'État",
}

# Une famille Onisep peut être portée en base sous une autre étiquette : on accepte ces équivalences.
EQUIV_BASE = {
    "école d'ingénieurs": {"école d'ingénieurs post-bac", "CPGE et CUPGE"},
    "école de commerce": {"école de commerce post-bac", "école hors Parcoursup (V3b)"},  # B1
    "bachelor (grade de licence ou visa)": {"école d'ingénieurs post-bac", "école de commerce post-bac",
                                            "univ_site (Dauphine)", "école hors Parcoursup (V3b)"},  # B1
    "autre (CS, divers)": {"autre (CS, divers)", "titre professionnel"},
    "classe de mise à niveau": {"autre (CS, divers)"},
    "autre diplôme d'État": {"santé (PASS, LAS, IFSI, autres)", "travail social", "art et design",
                             "autre (CS, divers)"},
    "master": {"master", "univ_site (Dauphine)", "M2 (SISE)"},  # B1
    "école spécialisée, diplôme visé": {"école hors Parcoursup (V3b)"},  # B1
    "école spécialisée, grade de licence": {"école hors Parcoursup (V3b)"},  # B1
    "école spécialisée, grade de master": {"école hors Parcoursup (V3b)"},  # B1
    "licence": {"licence", "univ_site (Dauphine)"},
}


def famille_onisep(ligne: dict) -> str:
    t = (ligne["FOR type"] or "").strip()  # le fichier du 20/10 porte des espaces de fin (« cycle préparatoire intégré »)
    if t == "formation d'école spécialisée":
        nat = ligne["FOR nature du certificat"]
        return {
            "Formation inscrite au RNCP": "école spécialisée, titre RNCP",
            "Certificat délivré par l'école": "école spécialisée, certificat d'école (non reconnu)",
            "Diplôme d'école revêtu d'un visa officiel": "école spécialisée, diplôme visé",
            "Diplôme conférant le grade de licence": "école spécialisée, grade de licence",
            "Diplôme conférant le grade de master": "école spécialisée, grade de master",
            "Label de la Conférence des grandes écoles (CGE)": "label CGE (MS, MSc)",
        }.get(nat, f"école spécialisée, {nat}")
    return ONISEP_VERS_FAMILLE.get(t, f"non classé : {t}")


def reconnu(ligne: dict) -> str:
    """Reconnaissance de l'État, lue dans « nature du certificat » (décision Matteo 15527 : privés reconnus seulement)."""
    nat = ligne["FOR nature du certificat"]
    if nat == "Certificat délivré par l'école":
        return "non reconnu (certificat d'école)"
    if nat in ("Label de la Conférence des grandes écoles (CGE)", "Label DSP"):
        return "label (CGE, DSP), pas un diplôme d'État"
    if nat == "Diplôme d'université (DU)":
        return "diplôme d'université (non national)"
    return "reconnu (diplôme national, d'État, visé, grade, CTI, RNCP)"


def norm(texte: str | None) -> str:
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", (texte or "").lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = re.sub(r"^(master|licence professionnelle|licence pro|licence)( mention)?\s*", "", t.strip())  # B2
    t = re.sub(r"^mention\s*", "", t)
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


MENTION_FAMILLES = {"master", "licence", "licence professionnelle"}  # B2


def dep_de_cp(cp: str | None) -> str:
    """Code département depuis le code postal Onisep (la base porte code_departement, MonMaster n'a pas le nom)."""
    cp = (cp or "").strip().zfill(5)
    if cp.startswith("97") or cp.startswith("98"):
        return cp[:3]
    if cp.startswith("20"):
        return "2A" if cp < "20200" else "2B"
    return cp[:2]


def rapprocheur(base: Path):
    """Rend une fonction ligne Onisep -> bool (« en base »), selon la méthode décrite en tête de fichier."""
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fam_par_uai = defaultdict(set)
    for espace, typ, fil, tlib, uai, src in con.execute("SELECT espace, type, filiere, type_libelle, uai, "
                                                        "identifiant_source FROM formation"):
        if uai:
            fam_par_uai[uai.strip().upper()].add(famille_base(espace, typ, fil, tlib, src))

    # Second rapprochement, pour licences et masters : (département, mention). L'UAI d'Onisep est celui du lieu
    # d'enseignement (composante), celui de la base est souvent celui de l'université : le rapprochement par UAI y est
    # aveugle (témoin : il sort 7 % sur les masters, alors que la base porte les 8 167 parcours de MonMaster).
    mention_dep = set()
    for typ, fil, dep in con.execute("SELECT f.type, f.filiere, l.code_departement FROM formation f JOIN lieu l "
                                     "ON l.id = f.id WHERE f.type IN ('master', 'licence')"):
        mention_dep.add((typ, (dep or "").upper(), norm(fil)))
    for fil, intit, dep in con.execute("SELECT f.filiere, f.intitule, l.code_departement FROM formation f JOIN lieu l "
                                       "ON l.id = f.id WHERE f.type_libelle = 'Licence professionnelle'"):  # B2
        m = fil if fil and fil != "Licence professionnelle" else (intit or "").split(" - ", 1)[-1]
        mention_dep.add(("licence professionnelle", (dep or "").upper(), norm(m)))

    def en_base(li: dict) -> bool:
        fam = famille_onisep(li)
        uai = (li["ENS code UAI"] or "").strip().upper()
        ok = bool(uai) and bool(fam_par_uai.get(uai, set()) & EQUIV_BASE.get(fam, {fam}))
        if fam in MENTION_FAMILLES and not ok:
            ok = (fam, dep_de_cp(li["ENS code postal"]), norm(li["Formation (FOR) libellé"])) in mention_dep
        return ok

    return en_base


def main(onisep: Path, base: Path) -> dict:
    lignes = list(csv.DictReader(open(onisep, encoding="utf-8-sig"), delimiter=";"))
    est_en_base = rapprocheur(base)
    par_fam = defaultdict(Counter)
    par_reconnu = defaultdict(Counter)
    exemples_manque = defaultdict(list)
    for li in lignes:
        fam = famille_onisep(li)
        uai = (li["ENS code UAI"] or "").strip().upper()
        en_base = est_en_base(li)
        c = par_fam[fam]
        c["actions"] += 1
        c["en_base"] += en_base
        c[f"statut:{li['ENS statut']}"] += 1
        c[f"niveau:{li['FOR niveau de sortie']}"] += 1
        rec = reconnu(li)
        par_reconnu[rec]["actions"] += 1
        par_reconnu[rec]["en_base"] += en_base
        if not en_base and len(exemples_manque[fam]) < 6:
            exemples_manque[fam].append(f"{li['Formation (FOR) libellé'][:90]} | {li['Lieu d\'enseignement (ENS) libellé'][:60]} | {uai}")

    tot = Counter()
    for c in par_fam.values():
        tot["actions"] += c["actions"]
        tot["en_base"] += c["en_base"]
    return {
        "onisep": {"chemin": str(onisep), "sha256": hashlib.sha256(onisep.read_bytes()).hexdigest()[:12],
                   "lignes": len(lignes)},
        "base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
        "total": dict(tot),
        "par_famille": {k: dict(v) for k, v in sorted(par_fam.items(), key=lambda kv: -kv[1]["actions"])},
        "par_reconnaissance": {k: dict(v) for k, v in par_reconnu.items()},
        "exemples_manque": exemples_manque,
    }


if __name__ == "__main__":
    onisep = Path(sys.argv[1]).resolve()
    base = Path(sys.argv[2] if len(sys.argv) > 2 else "data/processed/base_etape_c.sqlite").resolve()
    res = main(onisep, base)
    (ICI / f"compare_onisep_{res['base_sha_fichier']}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"{'famille Onisep':58} {'actions':>8} {'en base':>8} {'%':>5}")
    for fam, c in res["par_famille"].items():
        print(f"{fam[:58]:58} {c['actions']:>8} {c['en_base']:>8} {100 * c['en_base'] / c['actions']:>5.0f}")
    t = res["total"]
    print(f"{'TOTAL':58} {t['actions']:>8} {t['en_base']:>8} {100 * t['en_base'] / t['actions']:>5.0f}")
    for k, c in res["par_reconnaissance"].items():
        print(f"  {k:60} {c['actions']:>6} en base {c['en_base']:>6}")
    print("onisep", res["onisep"]["sha256"], "base", res["base_sha_fichier"])
