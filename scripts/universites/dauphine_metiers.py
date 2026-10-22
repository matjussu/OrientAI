"""Étape 5 : graphe des métiers du site (métier -> formations), comparé aux liens métier de la base C.

Ordre 2026-10-22-1435. Lecture seule. Usage :
    python scripts/universites/dauphine_metiers.py --base <base_etape_c.sqlite>

Deux sources côté site :
- les 63 fiches /formations/metiers/<slug>, chacune avec ses liens vers des masters (graphe métier -> formation) ;
- la liste « Les métiers à la sortie du Master » des onglets carrières (texte libre, sans lien).
Côté base : les nœuds metier (fiches Onisep, MET.xxx) et leurs liens accessible_avec / rncp_vise vers les diplômes
nationaux.

Correspondance d'un métier du site avec un métier de la base : nom normalisé égal à l'un des noms de la fiche Onisep
(attributs_json.noms, libellés masculin et féminin) = « exact » ; sinon recouvrement de mots >= 0,6 = « supposé, à
relire ». Rien n'est écrit dans la base.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import unicodedata
from collections import Counter
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")
VIDES = {"de", "des", "du", "la", "le", "les", "en", "et", "d", "l", "a", "au", "aux", "dans", "un", "une"}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    t = re.sub(r"/(euse|trice|ere|ienne|ive|e)\b", "", t)  # « développeur/euse » -> « développeur »
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def jetons(t: str) -> set[str]:
    return {w for w in norm(t).split() if w not in VIDES}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    args = ap.parse_args()
    inv = json.loads((DOSSIER / "inventaire_pages.json").read_text(encoding="utf-8"))
    ratt = json.loads((DOSSIER / "rattachement.json").read_text(encoding="utf-8"))
    c = sqlite3.connect(f"file:{args.base}?mode=ro", uri=True)

    metiers_base = {}
    for nid, lib, attrs in c.execute("select noeud_id, libelle, attributs_json from noeud where type_noeud='metier'"):
        a = json.loads(attrs or "{}")
        noms = {norm(lib), norm(a.get("libelle_masculin", "")), norm(a.get("libelle_feminin", ""))}
        noms |= {norm(n) for n in a.get("noms", [])}
        metiers_base[nid] = {"libelle": lib, "noms": {n for n in noms if n}, "url_onisep": a.get("url_onisep")}
    lies_base = {}
    for de, vers in c.execute("select de, vers from lien where nature in ('accessible_avec','rncp_vise') "
                              "and vers like 'met:%'"):
        lies_base.setdefault(vers, set()).add(de)

    def correspondance(nom: str):
        n = norm(nom)
        exacts = [k for k, m in metiers_base.items() if n in m["noms"]]
        if exacts:
            return "exact", exacts
        jn = jetons(nom)
        meilleurs = []
        for k, m in metiers_base.items():
            for cand in m["noms"]:
                jc = set(cand.split()) - VIDES
                if jn and jc:
                    s = len(jn & jc) / len(jn | jc)
                    if s >= 0.6:
                        meilleurs.append((round(s, 2), k))
        if meilleurs:
            meilleurs.sort(reverse=True)
            return "suppose_a_relire", [k for _, k in meilleurs[:3]]
        return "absent_de_la_base", []

    statut_par_url = {r["url"]: r for r in ratt["formations"]}
    graphe = []
    for m in inv["metiers"]:
        nature, ids = correspondance(m["intitule"].replace("Comment devenir", "").strip(" ?"))
        cibles = []
        for lien in m["formations_liees"]:
            r = statut_par_url.get(lien["vers"])
            cibles.append({"vers": lien["vers"], "texte": lien["texte"], "collectee": lien["cible_collectee"],
                           "statut_base": r["statut"] if r else None,
                           "base_ids": r["identifiants"].get("base", []) if r else []})
        graphe.append({"metier_site": m["intitule"], "url": m["url"], "consulte_le": m["consulte_le"],
                       "correspondance_base": nature,
                       "metiers_base": [{"id": i, "libelle": metiers_base[i]["libelle"],
                                         "diplomes_lies_dans_la_base": sorted(lies_base.get(i, []))[:10]}
                                        for i in ids],
                       "formations_site": cibles})

    # Métiers en texte libre des onglets carrières
    libres = Counter()
    for f in inv["fiches"]:
        for nom in f["champs"].get("debouches_metiers", {}).get("valeur", []):
            libres[nom] += 1
    libres_corr = Counter(correspondance(n)[0] for n in libres)

    # Comparaison au niveau des trois mentions de master de Dauphine présentes dans la base : métiers cités par le site
    # (onglets carrières de la mention + fiches métier qui pointent vers elle), dédoublonnés sur le nom normalisé,
    # contre les métiers que la base relie au diplôme national.
    par_mention = {}
    for mention, dn in (("informatique", "dn:master:INFORMATIQUE"),
                        ("miage", "dn:master:METHODES INFORMATIQUES APPLIQUEES A LA GESTION DES ENTREPRISES MIAGE"),
                        ("mathematiques-et-applications", "dn:master:MATHEMATIQUES ET APPLICATIONS")):
        base = {v for (v,) in c.execute("select vers from lien where de=? and nature in ('accessible_avec','rncp_vise') "
                                        "and vers like 'met:%'", (dn,))}
        site: dict[str, str] = {}
        for f in inv["fiches"]:
            if f"/masters/{mention}/" in f["url"] + "/":
                for n in f["champs"].get("debouches_metiers", {}).get("valeur", []):
                    site.setdefault(norm(n), n)
        for g in graphe:
            if any(f"/masters/{mention}" in x["vers"] for x in g["formations_site"]):
                n = g["metier_site"].replace("Comment devenir", "").strip(" ?")
                site.setdefault(norm(n), n)
        exacts = {n: [k for k, m in metiers_base.items() if cle in m["noms"]] for cle, n in site.items()}
        par_mention[mention] = {
            "diplome_national": dn, "metiers_site": len(site),
            "reconnus_dans_la_base": sorted(n for n, k in exacts.items() if k),
            "relies_a_ce_diplome_dans_la_base": sorted(n for n, k in exacts.items() if set(k) & base),
            "absents_de_la_base": sorted(n for n, k in exacts.items() if not k),
            "metiers_du_diplome_dans_la_base": len(base),
        }

    resume = {
        "fiches_metier_site": len(graphe),
        "aretes_metier_formation": sum(len(g["formations_site"]) for g in graphe),
        "aretes_vers_page_non_collectee": sum(1 for g in graphe for x in g["formations_site"] if not x["collectee"]),
        "fiches_metier_sans_lien_formation": sum(1 for g in graphe if not g["formations_site"]),
        "correspondance_fiches": dict(Counter(g["correspondance_base"] for g in graphe)),
        "metiers_texte_libre_distincts": len(libres),
        "correspondance_texte_libre": dict(libres_corr),
        "aretes_vers_formation_presente_en_base": sum(1 for g in graphe for x in g["formations_site"]
                                                      if x["statut_base"] == "presente"),
    }
    sortie = {"resume": resume, "par_mention_presente": par_mention, "graphe": graphe,
              "metiers_texte_libre": [{"nom": n, "fiches": k, "correspondance": correspondance(n)[0]}
                                      for n, k in libres.most_common()]}
    (DOSSIER / "graphe_metiers.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(resume, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
