"""Couverture du chemin licence vers master vers métier (contrat Métiers v0.5, section 15 ; Matteo 11579, plan 11585 et
11588). Lecture seule : base ouverte en `mode=ro`, aucun réseau, aucun modèle.

Mesure, sur la base de prod (`c44cb994d85e` au 06/10) :
- par mention de licence du fil : masters ouverts par l'arrêté du 29/06/2026 (`compatible_reglementaire`), masters
  branchés jusqu'au métier (au moins un lien de `metier_lu`), métiers atteints (même lecture que l'outil `metiers` :
  directs, masters compatibles, étapes) ;
- par master branché : métiers directs et par étape ;
- par type d'entrée bac+1 en domaine principal maths : fiches, et part qui atteint au moins un métier ;
- le **registre des passerelles** : pour chaque master ouvert à une licence du fil mais non branché, son domaine
  d'arrivée (domaine de rangement principal de ses formations dans la base ; « hors base » s'il n'y en a aucune), avec
  un compte par licence et par domaine.

    python docs/metiers/mesures/couverture.py                  # écrit couverture.json et couverture.md
    python docs/metiers/mesures/couverture.py --verifier       # garde : aucune baisse non annoncée

La garde compare la base à `couverture_reference.json` : toute valeur qui baisse, et tout master qui passe de complet à
en attente, sort en erreur, sauf s'il est écrit dans `couverture_baisses_annoncees.json` (valeur, ancienne, nouvelle,
motif, message de décision). Les cibles sont « à décider par Matteo » (contrat 15) : ce script ne les fixe pas.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
MONMASTER_BRUT = RACINE / "data/raw/monmaster_2025.json"
REFERENCE = ICI / "couverture_reference.json"
ANNONCEES = ICI / "couverture_baisses_annoncees.json"
# Cas relevés par Jarvis le 06/10 (contrat 15), relus à chaque passage dans le brut MonMaster 2025.
CAS_JARVIS = {"Statistique et économie du risque": 4, "Mathématiques, données et apprentissage": 0,
              "Mathématique physique": 0}


def norme(t: str | None) -> str:
    """Comme `src.collect.insertion.norme_libelle` (majuscules sans accents ni ponctuation), sans la coupure des BUT."""
    s = unicodedata.normalize("NFKD", t or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))


def lecture(chemin: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)


def atteints(con, mention: str) -> dict[str, set[str]]:
    """Métiers atteints depuis une mention, comme `src.v2.metiers.depuis_formation` (et l'audit E, commun.atteints)."""
    d = {r[0] for r in con.execute("SELECT metier FROM metier_lu WHERE de = ?", (mention,))}
    vm = set()
    if mention.startswith("dn:licence:"):
        for (s,) in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = 'compatible_reglementaire'",
                                (mention,)).fetchall():
            vm |= {r[0] for r in con.execute("SELECT metier FROM metier_lu WHERE de = ?", (s,))}
    ve, vus, pile = set(), set(), [mention]
    while pile:
        x = pile.pop()
        for (v,) in con.execute("SELECT vers FROM etape_lue WHERE de = ?", (x,)).fetchall():
            if v not in vus:
                vus.add(v)
                pile.append(v)
                ve |= {r[0] for r in con.execute("SELECT metier FROM metier_lu WHERE de = ?", (v,))}
    return {"direct": d, "via_master": vm, "via_etape": ve}


def licences_du_fil(con) -> list[str]:
    """Les 15 mentions de licence du fil : celles qui portent le lien vers le concours (contrat 5.2)."""
    return [r[0] for r in con.execute("SELECT de FROM lien WHERE vers = 'etape:capes_externe:mathematiques' AND "
                                      "nature = 'poursuite_possible' ORDER BY de")]


_DOMAINES: dict = {}          # connexion -> mention normée -> domaines (la connexion est gardée en clé)


def domaines_master(con, libelle: str) -> Counter:
    """Domaines de rangement principal des formations MonMaster de la base dont la mention est ce master (table
    calculée une fois par connexion)."""
    if con not in _DOMAINES:
        rang = defaultdict(list)
        for fid, cle in con.execute("SELECT n.formation_id, r.cle FROM rangement_lu r JOIN noeud n ON n.noeud_id = r.id "
                                    "WHERE r.role = 'principal' AND n.formation_id IS NOT NULL"):
            rang[fid].append(cle)
        par = defaultdict(Counter)
        for fid, filiere in con.execute("SELECT id, filiere FROM formation WHERE espace = 'mm' AND filiere IS NOT NULL"):
            par[norme(filiere)][(rang.get(fid) or ["non rangé"])[0]] += 1
        _DOMAINES[con] = par
    return _DOMAINES[con].get(norme(libelle), Counter())


def type_entree(con, fid: str, tf: str, intitule: str) -> str:
    """Type d'entrée bac+1, comme l'audit E (q1) : licence, double licence, licence MIASHS, puis le type de la fiche."""
    ments = [r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND "
                                       "type_vers = 'diplome_national'", (fid,))]
    if tf == "licence":
        if len(ments) >= 2 or "DOUBLE" in norme(intitule):
            return "double_licence"
        if any("SCIENCES HUMAINES ET SOCIALES" in m for m in ments):
            return "licence_MIASHS"
    return tf


def mesurer(chemin: Path = BASE) -> dict:
    con = lecture(chemin)
    lic = licences_du_fil(con)
    par_licence, registre, par_master = {}, [], {}
    branches_vus: dict[str, int] = {}
    for l in lic:
        lib_l = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (l,)).fetchone()[0]
        ouverts = [tuple(r) for r in con.execute(
            "SELECT vers, libelle_vers FROM lien_lu WHERE de = ? AND nature = 'compatible_reglementaire' ORDER BY "
            "libelle_vers", (l,))]
        complets, attente = [], defaultdict(list)
        for m, lib_m in ouverts:
            n = con.execute("SELECT count(DISTINCT metier) FROM metier_lu WHERE de = ?", (m,)).fetchone()[0]
            if n:
                complets.append(lib_m)
                branches_vus[m] = n
                registre.append({"licence": lib_l, "master": lib_m, "statut": "complet", "domaine": None})
            else:
                doms = domaines_master(con, lib_m)
                dom = doms.most_common(1)[0][0] if doms else "hors base"
                attente[dom].append(lib_m)
                registre.append({"licence": lib_l, "master": lib_m, "statut": "en attente", "domaine": dom,
                                 "formations_en_base": sum(doms.values())})
        a = atteints(con, l)
        par_licence[lib_l] = {"masters_ouverts": len(ouverts), "masters_branches": len(complets),
                              "masters_en_attente": sum(len(v) for v in attente.values()),
                              "en_attente_par_domaine": {k: len(v) for k, v in sorted(attente.items())},
                              "metiers_atteints": len(set().union(*a.values())), "cible": "à décider par Matteo"}
    for m in sorted(set(branches_vus) | {r[0] for r in con.execute(
            "SELECT DISTINCT de FROM metier_lu WHERE de LIKE 'dn:master:%'")}):
        lib = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (m,)).fetchone()[0]
        a = atteints(con, m)
        par_master[lib] = {"metiers_directs": len(a["direct"]), "metiers_par_etape": len(a["via_etape"]),
                           "cible": "à décider par Matteo"}
    par_type = defaultdict(lambda: {"fiches": 0, "atteignent_un_metier": 0})
    cache: dict[str, int] = {}
    for fid, tf, intitule in con.execute(
            "SELECT r.id, n.type_formation, f.intitule FROM rangement_lu r JOIN noeud n ON n.noeud_id = r.id JOIN "
            "formation f ON f.id = n.formation_id WHERE r.cle = 'maths' AND r.role = 'principal'").fetchall():
        t = type_entree(con, fid, tf, intitule)
        ments = [r[0] for r in con.execute("SELECT vers FROM lien_lu WHERE de = ? AND nature = 'releve_de' AND "
                                           "type_vers = 'diplome_national'", (fid,))]
        for m in ments:
            if m not in cache:
                cache[m] = len(set().union(*atteints(con, m).values()))
        par_type[t]["fiches"] += 1
        par_type[t]["atteignent_un_metier"] += any(cache[m] for m in ments)
    for v in par_type.values():
        v["part"] = round(v["atteignent_un_metier"] / v["fiches"], 4) if v["fiches"] else None
        v["cible"] = "à décider par Matteo"
    return {"base_sha256": _sha(chemin), "par_licence": par_licence, "par_master_branche": par_master,
            "par_type_entree": dict(sorted(par_type.items())), "registre_passerelles": registre,
            "cas_jarvis": cas_jarvis(con)}


def cas_jarvis(con) -> dict:
    """Les trois cas du contrat 15, relus dans le brut MonMaster 2025 (sans accents) et dans la base."""
    brut = json.loads(MONMASTER_BRUT.read_text(encoding="utf-8")) if MONMASTER_BRUT.exists() else None
    out = {}
    for lib, attendu in CAS_JARVIS.items():
        cle = norme(lib)
        if brut is None:
            out[lib] = {"brut": "brut MonMaster absent : non relu"}
            continue
        lignes = [x for x in brut if norme(x.get("mention")) == cle]
        ifc = {(x.get("eta_uai"), x.get("ifc")) for x in lignes}
        out[lib] = {"formations_brut": len(ifc), "attendu_jarvis": attendu, "retrouve": len(ifc) == attendu,
                    "secteurs": sorted({x.get("secteur_disci_lib") for x in lignes if x.get("secteur_disci_lib")}),
                    "etablissements": sorted({x.get("eta_nom") for x in lignes if x.get("eta_nom")}),
                    "formations_en_base": sum(domaines_master(con, lib).values())}
    temoin = norme("Actuariat")
    out["_temoin_actuariat"] = len({(x.get("eta_uai"), x.get("ifc")) for x in brut if norme(x.get("mention")) == temoin}) \
        if brut is not None else None
    return out


def _sha(chemin: Path) -> str:
    import hashlib
    return hashlib.sha256(chemin.read_bytes()).hexdigest()[:12]


def baisses(ref: dict, cur: dict) -> list[str]:
    """Valeurs qui baissent, et masters qui passent de complet à en attente (contrat 15, garde)."""
    out = []
    for section in ("par_licence", "par_master_branche", "par_type_entree"):
        for cle, vals in ref.get(section, {}).items():
            neuf = cur.get(section, {}).get(cle)
            for k, v in vals.items():
                if isinstance(v, (int, float)) and k not in ("masters_en_attente",):
                    n = (neuf or {}).get(k, 0)
                    if n < v:
                        out.append(f"{section}|{cle}|{k}|{v}->{n}")
    complets = {(x["licence"], x["master"]) for x in cur["registre_passerelles"] if x["statut"] == "complet"}
    for x in ref.get("registre_passerelles", []):
        if x["statut"] == "complet" and (x["licence"], x["master"]) not in complets:
            out.append(f"registre|{x['licence']}|{x['master']}|complet->en attente")
    return out


def markdown(m: dict) -> str:
    L = [f"# Couverture licence vers master vers métier (base `{m['base_sha256']}`)", "",
         "Écrit par `docs/metiers/mesures/couverture.py` ; cibles à décider par Matteo (contrat Métiers 15).", "",
         "## Par mention de licence du fil", "",
         "| Licence | Masters ouverts (arrêté) | Branchés jusqu'au métier | En attente, par domaine d'arrivée | Métiers atteints |",
         "|---|---:|---:|---|---:|"]
    for k, v in m["par_licence"].items():
        att = ", ".join(f"{d} {n}" for d, n in v["en_attente_par_domaine"].items())
        L.append(f"| {k} | {v['masters_ouverts']} | {v['masters_branches']} | {v['masters_en_attente']} : {att} | "
                 f"{v['metiers_atteints']} |")
    L += ["", "## Par master branché", "", "| Master | Métiers directs | Métiers par étape |", "|---|---:|---:|"]
    L += [f"| {k} | {v['metiers_directs']} | {v['metiers_par_etape']} |" for k, v in m["par_master_branche"].items()]
    L += ["", "## Par type d'entrée bac+1 (domaine principal maths)", "",
          "| Type | Fiches | Atteignent un métier | Part |", "|---|---:|---:|---:|"]
    L += [f"| {k} | {v['fiches']} | {v['atteignent_un_metier']} | {v['part']:.1%} |" for k, v in m["par_type_entree"].items()]
    L += ["", "## Registre des passerelles (masters ouverts à une licence du fil, non branchés)", "",
          "| Master | Domaine d'arrivée | Formations en base | Licences du fil qui l'ouvrent |", "|---|---|---:|---|"]
    par_master = defaultdict(lambda: {"licences": [], "domaine": None, "n": 0})
    for x in m["registre_passerelles"]:
        if x["statut"] == "en attente":
            p = par_master[x["master"]]
            p["licences"].append(x["licence"])
            p["domaine"], p["n"] = x["domaine"], x["formations_en_base"]
    for k, v in sorted(par_master.items(), key=lambda kv: (kv[1]["domaine"], kv[0])):
        L.append(f"| {k} | {v['domaine']} | {v['n']} | {len(v['licences'])} |")
    L += ["", "## Cas relevés par Jarvis le 06/10 (brut MonMaster 2025)", ""]
    for k, v in m["cas_jarvis"].items():
        L.append(f"- {k} : {json.dumps(v, ensure_ascii=False)}")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--ecrire-reference", action="store_true")
    a = ap.parse_args()
    m = mesurer(a.base)
    if a.verifier:
        ref = json.loads(REFERENCE.read_text(encoding="utf-8"))
        annoncees = {x["valeur"] for x in json.loads(ANNONCEES.read_text(encoding="utf-8"))["baisses"]} \
            if ANNONCEES.exists() else set()
        non_annoncees = [b for b in baisses(ref, m) if b.rsplit("|", 1)[0] not in annoncees and b not in annoncees]
        for b in non_annoncees:
            print("BAISSE NON ANNONCÉE :", b)
        print(f"garde couverture : {'ROUGE' if non_annoncees else 'verte'} (base {m['base_sha256']}, "
              f"référence {ref['base_sha256']})")
        return 1 if non_annoncees else 0
    (ICI / "couverture.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (ICI / "couverture.md").write_text(markdown(m), encoding="utf-8")
    if a.ecrire_reference:
        REFERENCE.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(markdown(m))
    return 0


if __name__ == "__main__":
    sys.exit(main())
