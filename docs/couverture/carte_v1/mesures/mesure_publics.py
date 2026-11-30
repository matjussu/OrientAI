"""Carte v1 (ordre 2026-11-30-1825), copie de carte_v0. ADAPTATIONS v1 :
- C1 lit mesure_base_<sha de la base>.json (mesure_base.py v1 écrit un fichier par base) ;
- C2 le fichier SCEI servi est prepas_scei_2026.json depuis le lot A après prépa (c9401252, 21/11) : 2025 n'existe plus
  dans src/v2 ; ses filières portent des banques et leurs écoles (« banques[].ecoles[] ») au lieu de « lignes_ecole ».
  Joué sur la base servie seulement ; pour le 16/11, le JSON de carte_v0 fait foi.
- C3 entrées après prépa : comptées au lieu d'un 0 écrit en dur.
Couverture par public (définitions : CONCEPTION.md, section 4). Lecture seule, hors ligne.

Usage : mesure_publics.py <onisep_es.csv> [base]
Lit mesure_base (familles) et compare_onisep (rapprocheur) pour ne pas redéfinir deux fois la même chose.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
sys.path.insert(0, str(ICI))
from compare_onisep import famille_onisep, rapprocheur  # noqa: E402

FAMILLES_RECONNUES_ECOLES = {
    "école spécialisée, titre RNCP", "école spécialisée, diplôme visé", "école spécialisée, grade de licence",
    "école spécialisée, grade de master", "école de commerce", "école d'ingénieurs",
    "bachelor (grade de licence ou visa)",
}


def main(onisep: Path, base: Path) -> dict:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    q = lambda s, *a: con.execute(s, a).fetchone()[0]  # noqa: E731
    es = list(csv.DictReader(open(onisep, encoding="utf-8-sig"), delimiter=";"))
    en_base = rapprocheur(base)
    sha_base = hashlib.sha256(base.read_bytes()).hexdigest()[:12]
    mb = json.loads((ICI / f"mesure_base_{sha_base}.json").read_text())["par_famille"]  # C1
    res = {}

    # Lycéen : Parcoursup
    res["lyceen"] = {
        "fiches_parcoursup": q("SELECT count(*) FROM formation WHERE espace IN ('psup','psup_app')"),
        "avec_taux_acces": q("SELECT count(DISTINCT id) FROM valeur WHERE champ='taux_acces' AND statut='disponible'"),
        "avec_places": q("SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE "
                         "f.espace IN ('psup','psup_app') AND v.champ='places' AND v.statut='disponible'"),
        "avec_cout": q("SELECT count(DISTINCT id) FROM valeur WHERE champ='cout' AND statut='disponible'"),
        "session_servie": q("SELECT group_concat(DISTINCT derniere_session) FROM formation WHERE espace='psup'"),
    }

    # Licence L1 à L3
    onisep_lp = [li for li in es if famille_onisep(li) == "licence professionnelle"]
    res["licence"] = {
        "entrees_L1_en_base": mb["licence"]["fiches"],
        "entrees_L2_L3_en_base": q("SELECT count(*) FROM formation WHERE type='licence' AND espace='univ'"),
        "licences_pro_onisep": len(onisep_lp),
        "licences_pro_en_base": sum(en_base(li) for li in onisep_lp),
        "insertion_ou_poursuite_L1": mb["licence"]["insertion"],
        "poursuite_nommee": mb["licence"]["poursuite_nommee"],
        "metier_par_diplome_national": mb["licence"]["metier"],
    }

    # Master M1 et M2
    res["master"] = {
        "entrees_M1_monmaster": q("SELECT count(*) FROM formation WHERE espace='mm'"),
        "entrees_M2_SISE_en_base": mb.get("M2 (SISE)", {}).get("fiches", 0),
        "entrees_M2_en_base": q("SELECT count(*) FROM formation WHERE espace='univ' AND type='master'"),
        "insertion": mb["master"]["insertion"], "salaire": mb["master"]["salaire"],
        "metier_par_diplome_national": mb["master"]["metier"],
        "admis_par_origine (part venant de licence, BUT...)": q(
            "SELECT count(DISTINCT id) FROM valeur WHERE champ='part_acceptes_licence_generale' AND statut='disponible'"),
    }

    # Prépa vers grandes écoles
    scei = json.loads((RACINE / "src/v2/prepas_scei_2026.json").read_text())  # C2
    res["prepa_grandes_ecoles"] = {
        "fiches_cpge_cupge": mb["CPGE et CUPGE"]["fiches"],
        "filieres_avec_integrations_par_ecole (SCEI)": sorted(scei["filieres"]),
        "lignes_ecole_par_filiere": {k: sum(len(b["ecoles"]) for b in v["banques"])
                                     for k, v in scei["filieres"].items()},  # C2
        # C3 : la v0 écrivait 0 en dur (« la base n'a que les écoles recrutant sur Parcoursup ») ; V3b a ajouté des
        # entrées après prépa ou bac+2/3 : on les compte, par le libellé du type.
        "fiches_entree_apres_prepa_ou_bac2_en_base": {r[0]: r[1] for r in con.execute(
            "SELECT type_libelle, count(*) FROM formation WHERE type_libelle LIKE 'École%admission après%' "
            "GROUP BY 1")},
        "actions_onisep_diplome_ingenieur": sum(li["FOR type"] == "diplôme d'ingénieur" for li in es),
        "actions_onisep_ecole_commerce_visee_bac4_5": sum(
            li["FOR type"] == "diplôme d'école de commerce visé de niveau bac + 4 ou 5" for li in es),
    }

    # Admissions parallèles : aucune donnée en base (aucun champ, aucun lien) ; mesuré par absence de champ.
    champs = [c for (c,) in con.execute("SELECT champ FROM champ")]
    res["admissions_paralleles"] = {
        "champs_de_la_base_qui_en_parlent": [c for c in champs if any(m in c for m in ("parallele", "ast", "passerelle"))],
        "note": "capacites_mmopk_*_passerelles (santé) seulement ; rien pour les écoles de commerce ou d'ingénieurs",
    }

    # Écoles reconnues
    ec = Counter()
    for li in es:
        fam = famille_onisep(li)
        if fam in FAMILLES_RECONNUES_ECOLES:
            ec[f"{fam} : actions"] += 1
            ec[f"{fam} : en base"] += en_base(li)
            ec[f"{fam} : privé"] += li["ENS statut"].startswith("privé")
    res["ecoles_reconnues"] = dict(sorted(ec.items()))

    # Alternance
    res["alternance"] = {
        "fiches_apprentissage_parcoursup": q("SELECT count(*) FROM formation WHERE espace='psup_app'"),
        "masters_ouverts_en_apprentissage": q("SELECT count(*) FROM formation WHERE espace='mm' AND apprentissage=1"),
        "liens_formation_vers_version_apprentissage": q("SELECT count(*) FROM alternance_lien"),
        "fiches_apprentissage_avec_insertion": q(
            "SELECT count(DISTINCT f.id) FROM formation f JOIN noeud n ON n.formation_id=f.id JOIN lien l ON l.de=n.noeud_id "
            "AND l.nature='releve_de' AND l.statut<>'rejete' JOIN fait t ON t.portee=l.vers AND t.famille='insertion' "
            "WHERE f.espace='psup_app'"),
        # Le fichier Onisep lu est celui de la formation initiale à temps plein (28 496 actions « temps plein » sur
        # 28 588, mesuré le 16/11) : il ne recense pas l'apprentissage, qui n'a donc pas de référence ici.
        "reference_onisep_apprentissage": "absente du fichier lu (temps plein seulement)",
    }
    return {"base_sha_fichier": sha_base,
            "onisep_sha": hashlib.sha256(onisep.read_bytes()).hexdigest()[:12], "publics": res}


if __name__ == "__main__":
    onisep = Path(sys.argv[1]).resolve()
    base = Path(sys.argv[2] if len(sys.argv) > 2 else "data/processed/base_etape_c.sqlite").resolve()
    r = main(onisep, base)
    (ICI / f"mesure_publics_{r['base_sha_fichier']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps(r, ensure_ascii=False, indent=1))
