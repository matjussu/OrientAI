"""Carte de couverture v0 (ordre 2026-11-16-1135) : ce que la base servie sait, par famille de formation.

Lecture seule. Lit la base dont le chemin est passé en argument (par défaut data/processed/base_etape_c.sqlite),
ouverte en mode=ro, et écrit un JSON de comptes à côté de ce script. Aucun réseau, aucun modèle.

Ce qui est compté, pour chaque fiche de formation :
- insertion : la fiche porte la valeur `insertion` disponible, OU un nœud dont elle relève (lien `releve_de` non
  rejeté) porte un fait de famille `insertion` ;
- salaire : idem, restreint à l'indicateur `salaire_median_net` ;
- poursuite : un nœud dont elle relève porte un fait de famille `poursuite` (un TAUX de poursuite d'études, qui ne
  dit pas vers quoi), OU elle a un lien `poursuite_site` ;
- poursuite_nommee : la base sait VERS QUOI on poursuit : lien `poursuite_site` de la fiche, ou lien
  `poursuite_possible` du diplôme national dont elle relève ;
- poursuite_vers_formation : elle a un lien formation vers formation (`poursuite_site`) ;
- metier : le diplôme national dont elle relève a un lien `accessible_avec` ou `rncp_vise` vers un métier (directement
  ou par une étape), OU la fiche porte `site_metiers` ;
- metier_precis : le métier est attaché à la fiche elle-même (`site_metiers`, `site_metiers_onisep`), et pas
  seulement au diplôme national.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent


def famille(espace: str, typ: str, filiere: str | None, type_libelle: str | None) -> str:
    """Famille d'affichage pour la carte. Règle écrite ici, appliquée à toutes les fiches, sans exception."""
    fil = (filiere or "").lower()
    if espace == "univ":
        return "univ_site (Dauphine)"
    if typ == "bts":
        return "BTS"
    if typ == "but":
        return "BUT"
    if typ == "licence":
        return "licence"
    if typ == "master":
        return "master"
    if typ in ("cpge", "cupge"):
        return "CPGE et CUPGE"
    if typ == "ecole_ingenieur":
        return "école d'ingénieurs post-bac"
    if "écoles de commerce" in fil:
        return "école de commerce post-bac"
    if "comptabilité et de gestion" in fil:
        return "DCG"
    if typ in ("pass", "las", "ifsi", "diplome_sante"):
        return "santé (PASS, LAS, IFSI, autres)"
    if typ in ("dn_made", "dna", "ecole_art", "dsp"):
        return "art et design"
    if typ in ("efts",):
        return "travail social"
    if typ in ("bpjeps", "dejeps"):
        return "sport (BPJEPS, DEJEPS)"
    if typ == "titre_pro":
        return "titre professionnel"
    if typ == "deust":
        return "DEUST"
    if typ == "iep":
        return "IEP"
    if typ == "fcil":
        return "FCIL"
    return "autre (CS, divers)"


def main(chemin: Path) -> dict:
    con = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
    q = con.execute
    sha = hashlib.sha256(chemin.read_bytes()).hexdigest()[:12]

    fiches = q("SELECT id, espace, type, filiere, type_libelle, apprentissage FROM formation").fetchall()
    noeud_de_fiche = dict(q("SELECT formation_id, noeud_id FROM noeud WHERE type_noeud='formation'").fetchall())

    # nœuds dont relève chaque nœud-formation (liens non rejetés)
    releve = defaultdict(set)
    for de, vers in q("SELECT de, vers FROM lien WHERE nature='releve_de' AND statut <> 'rejete'"):
        releve[de].add(vers)

    fam_par_noeud = defaultdict(set)
    for portee, fam, ind in q("SELECT portee, famille, indicateur FROM fait"):
        fam_par_noeud[portee].add(fam)
        if ind == "salaire_median_net":
            fam_par_noeud[portee].add("salaire")

    # diplôme national ou étape -> métier
    vers_metier = defaultdict(set)
    for de, vers in q("SELECT l.de, l.vers FROM lien l JOIN noeud n ON n.noeud_id=l.vers "
                      "WHERE n.type_noeud='metier' AND l.nature IN ('accessible_avec','rncp_vise') "
                      "AND l.statut <> 'rejete'"):
        vers_metier[de].add(vers)
    for de, vers in q("SELECT de, vers FROM lien WHERE nature='poursuite_possible' AND statut <> 'rejete'"):
        if vers_metier.get(vers):
            vers_metier[de] |= vers_metier[vers]

    poursuite_site = {de for (de,) in q("SELECT de FROM lien WHERE nature='poursuite_site' AND statut <> 'rejete'")}
    poursuite_dn = {de for (de,) in q("SELECT de FROM lien WHERE nature='poursuite_possible' AND statut <> 'rejete'")}

    valeurs = defaultdict(set)
    for fid, champ in q("SELECT id, champ FROM valeur WHERE statut='disponible' AND champ IN "
                        "('insertion','site_metiers','site_metiers_onisep')"):
        valeurs[fid].add(champ)

    comptes = defaultdict(Counter)
    for fid, espace, typ, filiere, tlib, app in fiches:
        fam = famille(espace, typ, filiere, tlib)
        n = noeud_de_fiche.get(fid)
        cibles = releve.get(n, set()) if n else set()
        fams = set()
        for cible in cibles:
            fams |= fam_par_noeud.get(cible, set())
        metiers = set()
        for cible in cibles:
            metiers |= vers_metier.get(cible, set())
        c = comptes[fam]
        c["fiches"] += 1
        c["en_apprentissage"] += int(espace == "psup_app" or bool(app))
        a_ins = "insertion" in fams or "insertion" in valeurs[fid]
        c["insertion"] += a_ins
        c["salaire"] += "salaire" in fams
        a_pours = "poursuite" in fams or n in poursuite_site
        c["poursuite"] += a_pours
        c["poursuite_vers_formation"] += n in poursuite_site
        c["poursuite_nommee"] += (n in poursuite_site) or bool(cibles & poursuite_dn)
        c["insertion_ou_poursuite"] += a_ins or a_pours
        a_met_precis = bool(valeurs[fid] & {"site_metiers", "site_metiers_onisep"})
        c["metier"] += bool(metiers) or a_met_precis
        c["metier_precis"] += a_met_precis

    total = Counter()
    for c in comptes.values():
        total.update(c)

    metiers_noeuds = q("SELECT count(*) FROM noeud WHERE type_noeud='metier'").fetchone()[0]
    metiers_relies = q("SELECT count(DISTINCT l.vers) FROM lien l JOIN noeud n ON n.noeud_id=l.vers "
                       "WHERE n.type_noeud='metier' AND l.statut <> 'rejete'").fetchone()[0]
    metiers_indic = dict(q("SELECT f.indicateur, count(DISTINCT f.portee) FROM fait f JOIN noeud n "
                           "ON n.noeud_id=f.portee WHERE n.type_noeud='metier' GROUP BY 1").fetchall())
    dn_avec_metier = q("SELECT count(DISTINCT l.de) FROM lien l JOIN noeud n ON n.noeud_id=l.vers "
                       "WHERE n.type_noeud='metier' AND l.statut <> 'rejete'").fetchone()[0]
    dn_total = q("SELECT count(*) FROM noeud WHERE type_noeud='diplome_national'").fetchone()[0]

    return {
        "base": str(chemin), "base_sha_fichier": sha,
        "par_famille": {k: dict(v) for k, v in sorted(comptes.items(), key=lambda kv: -kv[1]["fiches"])},
        "total": dict(total),
        "metiers": {"noeuds_metier": metiers_noeuds, "metiers_relies_a_un_diplome": metiers_relies,
                    "indicateurs_portes_par_les_metiers": metiers_indic,
                    "diplomes_nationaux_avec_metier": dn_avec_metier, "diplomes_nationaux": dn_total},
    }


if __name__ == "__main__":
    chemin = Path(sys.argv[1] if len(sys.argv) > 1 else "data/processed/base_etape_c.sqlite").resolve()
    res = main(chemin)
    (ICI / "mesure_base.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    t = res["total"]
    cols = ["fiches", "insertion", "salaire", "poursuite", "poursuite_nommee", "poursuite_vers_formation", "metier", "metier_precis"]
    print("famille".ljust(34), *[k[:10].rjust(10) for k in cols])
    for fam, c in list(res["par_famille"].items()) + [("TOTAL", t)]:
        print(fam[:34].ljust(34), *[str(c.get(k, 0)).rjust(10) for k in cols])
    print(json.dumps(res["metiers"], ensure_ascii=False))
    print("base", res["base_sha_fichier"])
