"""Fiche d'école, variante B (ordre 2026-11-21-1625) : vecteurs du contrat site-moteur, extraits de la base servie par ce
script, jamais tapés. Il est la référence écrite des règles de CONTRACT.md : l'implémentation du moteur (étape 2) doit
rendre, pour chaque vecteur, le bloc `ecole` écrit ici, et le site doit afficher ce que dit `affichage`.

Usage : PYTHONPATH=. .venv/bin/python docs/catalogue/v3b/fiche_ecole_b/extraire_vecteurs.py <base.sqlite> [<sortie.json>]
Sans sortie : imprime aussi les mesures sur toutes les fiches d'école (étendue des règles).
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

from src.api import fiches
from src.v2 import rendu_v3b as R

VECTEURS = {
    "psup:26156": "ESSEC, bachelor, Parcoursup, devenir, grade de licence",
    "psup:26129": "PSB, titrée « Formation des écoles de commerce et de management », programme grande école, salaire",
    "psup:12043": "EGC Chalon, sans devenir, visé sans grade (repli du titre), places pour toute l'école",
    "univ:e503246ef39": "ESSEC, programme grande école, fiche `univ:` d'école, sans Parcoursup",
    "psup:26125": "NEOMA Reims, école à plusieurs campus, devenir « tous campus confondus »",
    "univ:ef185526a77": "Clermont School of Business, porte BCE au campus de Clermont (40), Marrakech hors fiche (B597)",
    "univ:ed51e2fcf34": "ESSEC et CentraleSupélec, prix en fourchette (pas de total ni de prix par an), autre > 50 %",
}
TYPES = [("Bachelor", r"\bbachelor\b"), ("BBA", r"\bbba\b"), ("Programme grande école", r"programme grande [ée]cole"),
         ("MSc", r"\bmsc\b"), ("MBA", r"\bmba\b"), ("Master", r"\bmaster\b"), ("Diplôme d'ingénieur", r"ing[ée]nieur")]
SEUIL_AUTRE = 50     # au-delà, le bandeau ne met pas le devenir en avant (B578, B632) : décision de Matteo 15892 (21/11)
SEUIL_PETIT = 50     # proposition : sous ce nombre de diplômés suivis, l'effectif est écrit à côté du chiffre (B577)


def type_lisible(*textes: str | None) -> tuple[str | None, str | None]:
    for source, t in zip(("onisep", "parcoursup", "rncp"), textes):
        for lab, rx in TYPES:
            if t and re.search(rx, t, re.I):
                return lab, source
    return None, None


def grade(rncp_type: str) -> str | None:
    t = rncp_type.lower()
    return "master" if "grade de master" in t else "licence" if "grade de licence" in t else None


def bloc(con, f: dict, act: dict) -> dict:
    v = {c: (n, t) for c, n, t in con.execute(
        "SELECT champ, valeur_num, valeur_texte FROM valeur WHERE id = ? AND champ LIKE 'ecole%'", (f["id"],))}
    a = act[v["ecole_cle"][1]]
    intitule = re.sub(r"\s*\([^)]*\)\s*$", "", a["intitule_onisep"].strip())
    typ, src = type_lisible(a["intitule_onisep"], f["nom"], a.get("rncp_intitule"))
    gr = grade(a["rncp_type"])
    affiche = typ or "Diplôme visé par l'État"
    valeur = re.sub(r"\s*\(RNCP\d+\)", "", (v["ecole_valeur_diplome"][1] or "").split(" Mot officiel")[0]).strip()
    prix_txt = v.get("ecole_prix", (None, None))[1]
    prix = None if not prix_txt and "ecole_prix_total" not in v else {
        "total_eur": int(v["ecole_prix_total"][0]) if "ecole_prix_total" in v else None,
        "par_an_eur": int(v["ecole_prix"][0]) if v.get("ecole_prix", (None,))[0] is not None else None,
        "texte": prix_txt or None}
    places = None
    if "ecole_places_2026" in v:
        voies = [{"colonne": x["colonne"], "voie": x["libelle"] or None, "nombre": int(x["nombre"]) if x.get("nombre") is not None else None,
                  "debut_programme": x.get("debut_programme", 0), "campus": x.get("campus")}
                 for x in json.loads(v["ecole_places_2026"][1])]
        places = {"portee": "programme", "session": 2026, "toute_ecole": any(x.get("toute_ecole") for x in
                  json.loads(v["ecole_places_2026"][1])), "voies": voies}
    devenir = None
    if "ecole_devenir_12m" in v:
        d = json.loads(v["ecole_devenir_12m"][1])
        suivis, parts = R.parts_devenir(d)
        sal = d.get("salaire_median_12")
        devenir = {"portee": "ecole_tous_campus" if d.get("mention") else "diplome", "suivis": suivis,
                   "parts_pct": {"emploi_salarie_fr": parts[0], "poursuite_etudes": parts[1], "autre": parts[2]},
                   "promotion": ", ".join(d.get("promo") or []),
                   "salaire_median_net_eur": int(sal["valeur"]) if sal else None,
                   "salaire_promotion": sal["promo"] if sal else None}
    return {"version": "1",
            "titre": {"type": typ, "type_source": src, "libelle": f"{affiche}, {f['etablissement']}", "intitule": intitule[:1].upper() + intitule[1:]},
            "reconnaissance": {"vise": "visé" in a["rncp_type"].lower() or "conférant" in a["rncp_type"].lower(),
                               "grade": gr, "rncp": v["ecole_rncp"][1], "rncp_fin": v["ecole_rncp_fin"][1]},
            "niveau": {"entree_bac_plus": a["entree_bac_plus"], "sortie_bac_plus": a["sortie_bac_plus"], "duree_ans": a["duree_ans"]},
            "valeur": valeur, "prix": prix, "places": places, "devenir": devenir}


def nb(v: int) -> str:
    """« 18 000 » avec l'espace insécable du site (lib/clairiere/fiche.ts, `nombre`)."""
    return f"{v:,}".replace(",", "\u00a0")


def affichage(f: dict, b: dict) -> dict:
    """Le bandeau de quatre chiffres (variante B), règle par règle (CONTRACT.md, section 4)."""
    n, p, d = b["niveau"], b["prix"], b["devenir"]
    t1 = {"valeur": f"Bac+{n['sortie_bac_plus']}", "libelle": "visé, grade de " + b["reconnaissance"]["grade"]
          if b["reconnaissance"]["grade"] else "visé, sans grade" if b["reconnaissance"]["vise"] else "non visé"}
    t2 = {"valeur": f"{nb(p['par_an_eur'])}\u00a0€", "libelle": "par an environ"} if p and p["par_an_eur"] else \
        {"valeur": "Selon le parcours", "libelle": "prix, voir le coût"} if p and p["texte"] else \
        {"valeur": "Non publié", "libelle": "prix"}
    ps = f["rubriques"].get("places")
    voies = [x for x in (b["places"] or {"voies": []})["voies"] if x["colonne"] in ("principale", "prepa") and x["nombre"]]
    principal = sum(x["nombre"] for x in voies)
    campus = {x["campus"] for x in voies}
    portee = f"campus de {campus.pop()}" if len(campus) == 1 and None not in campus else "tout le programme"
    t3 = {"valeur": nb(ps["valeur"]), "libelle": f"places sur Parcoursup en {ps['session']}"} if ps else \
        {"valeur": nb(principal), "libelle": f"places au concours, {portee}"} if principal else None
    if not d:
        t4 = {"valeur": "Non publié", "libelle": "devenir des diplômés"}
    elif d["parts_pct"]["autre"] > SEUIL_AUTRE:
        t4 = {"valeur": "Peu suivi", "libelle": f"{d['parts_pct']['autre']}\u00a0% en situation non détaillée"}
    else:
        e, s = d["parts_pct"]["emploi_salarie_fr"], d["parts_pct"]["poursuite_etudes"]
        t4 = {"valeur": f"{max(e, s)}\u00a0%", "libelle": ("poursuivent leurs études" if s > e else "en emploi 12 mois après")
              + (f", sur {nb(d['suivis'])} diplômés" if d["suivis"] < SEUIL_PETIT else "")}
    return {"titre": b["titre"]["libelle"], "sous_titre": b["titre"]["intitule"], "bandeau": [x for x in (t1, t2, t3, t4) if x]}


def main() -> None:
    base = Path(sys.argv[1])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    act = {a["cle"]: a for a in json.loads(Path("data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    ec = [r[0] for r in con.execute("SELECT DISTINCT id FROM valeur WHERE champ = 'ecole_cle'")]
    fs = {}
    for i in range(0, len(ec), 50):
        fs.update({f["id"]: f for f in fiches.lire(con, ec[i:i + 50])["fiches"]})
    blocs = {i: bloc(con, f, act) for i, f in fs.items()}
    c = collections.Counter(b["titre"]["type"] or "repli" for b in blocs.values())
    print("titre, type retenu :", c.most_common())
    print("repli par grade :", collections.Counter(b["reconnaissance"]["grade"] for b in blocs.values() if not b["titre"]["type"]).most_common())
    print("bandeau, 4e chiffre :", collections.Counter(affichage(fs[i], b)["bandeau"][-1]["valeur"] if not affichage(fs[i], b)["bandeau"][-1]["valeur"].endswith("%") else "pourcentage" for i, b in blocs.items()).most_common())
    print("bandeau, 2e chiffre :", collections.Counter(affichage(fs[i], b)["bandeau"][1]["libelle"] for i, b in blocs.items()).most_common())
    print("bandeau, chiffre de places :", collections.Counter((affichage(fs[i], b)["bandeau"][2]["libelle"] if len(affichage(fs[i], b)["bandeau"]) == 4 else "absent") for i, b in blocs.items()).most_common())
    if len(sys.argv) > 2:
        out = {"_origine": {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
                            "ecrit_par": "docs/catalogue/v3b/fiche_ecole_b/extraire_vecteurs.py"},
               "seuils": {"autre_pct": SEUIL_AUTRE, "petit_effectif": SEUIL_PETIT},
               "vecteurs": [{"id": i, "pourquoi": why, "ecole": blocs[i], "places_parcoursup": fs[i]["rubriques"].get("places"),
                             "etablissement": fs[i]["etablissement"], "affichage": affichage(fs[i], blocs[i])}
                            for i, why in VECTEURS.items()]}
        Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
