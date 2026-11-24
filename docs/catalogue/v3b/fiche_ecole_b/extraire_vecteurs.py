"""Fiche d'école, variante B (ordre 2026-11-21-1625) : vecteurs du contrat site-moteur, version 2, extraits de la base
servie par ce script, jamais tapés. C'est l'oracle : il lit la base et `data/reference/v3b_actions.json` directement, sans
`src/api/fiche_ecole.py` ni son fichier de référence. Le moteur doit rendre, pour chaque vecteur, le bloc `ecole` écrit
ici ; le site doit afficher `affichage` (titre, intitulé dessous, étiquette de reconnaissance, tuiles du bandeau).

Version 2 : relecture indépendante E1 et E2 du 21/11, constats classés par Jarvis (B1 à B5, C1 à C11).
Version 3 : contre-relecture du même soir (B1 : moment selon la colonne de la porte ; C1 : la tuile ne somme jamais ;
C2, C6 : étiquettes de deux lignes, portée et effectif dans la section ; C3 : track et cursus ; C7 : parcours « Non publié »).

Usage : PYTHONPATH=. .venv/bin/python docs/catalogue/v3b/fiche_ecole_b/extraire_vecteurs.py <base.sqlite> [<sortie.json>]
Sans sortie : imprime les mesures sur toutes les fiches d'école (étendue des règles).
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
from src.collect.controles_v3b import couverture
from src.v2 import rendu_v3b as R

VECTEURS = {
    "psup:26156": "ESSEC, bachelor, Parcoursup, devenir, grade de licence",
    "psup:26129": "PSB, titrée « Formation des écoles de commerce et de management », programme grande école, salaire, 62 500 € sur 5 ans (C11)",
    "psup:12043": "EGC Chalon, sans devenir, visé sans grade (repli du titre), parts sans campus d'une porte (egalite_partie)",
    "univ:e503246ef39": "ESSEC, programme grande école, fiche `univ:` d'école, entrée après une prépa",
    "psup:26125": "NEOMA Reims, école à plusieurs campus, devenir « tous campus confondus »",
    "univ:ef185526a77": "Clermont School of Business, porte BCE au campus de Clermont (40), Marrakech hors fiche (B597)",
    "univ:ed51e2fcf34": "ESSEC et CentraleSupélec, prix en fourchette, admission sur dossier, autre > 50 % (B5, C2, C5)",
    "univ:ea785331ae9": "TBS, entrée après un bac+3 : la tuile garde la seule porte AST2 (B1)",
    "psup:51917": "ISC Paris, parcours Sport-Études : titre avec le parcours, pas de tuile de places du programme (B4) ; dont 200 à Paris (C9)",
    "univ:eb39fbd029e": "GEM, prix publié pour 2 années sur 3 (C1), porte de la fiche en admission sur titres de 1re année (C3)",
    "psup:26268": "EM Strasbourg, gratuit en apprentissage (C6)",
    "univ:e4293d13080": "autre situation entre 40 et 50 % : le chiffre reste, la part non détaillée est dite (B2)",
    "psup_app:48138": "ASCENCIA en apprentissage : gratuit pour l'apprenti (R2)",
    "psup:12047": "EGC, prix de la 1re année seulement, suite du cursus",
    "univ:e622e70ead2": "Rennes, porte egalite dont une part entre à bac+4 : « Plusieurs voies » (C1 v3)",
    "univ:e264d66baf4": "ISC, deux portes de même nombre à l'entrée : jamais additionnées (C1 v3)",
    "psup:50683": "European track : précision du parcours (C3 v3)",
    "psup:26443": "ESRA, 28 diplômés et 47 % non détaillés : la part et l'effectif dans la tuile (B2, arbitrage du 21/11 au soir)",
    "univ:ebb1200083c": "HEC, diplôme délivré par l'École polytechnique : titre et lieu de la formation (B571, version 3)",
    "psup:43298": "UTC, fiche Parcoursup, diplôme délivré par EDHEC Business School (B571)",
    "univ:e3bd9db5c24": "Besign, diplôme de « L'École de design Nantes Atlantique » : article en minuscule (B571)",
}
TYPES = [("Bachelor", r"\bbachelor\b"), ("BBA", r"\bbba\b"), ("Programme grande école", r"programme grande [ée]cole"),
         ("MSc", r"\bmsc\b|master of science"), ("MBA", r"\bmba\b"), ("Master", r"\bmaster\b"), ("Diplôme d'ingénieur", r"ing[ée]nieur")]
REPLI = "Diplôme d'école visé par l'État"
# B571 (version 3) : délivrance par une autre école, lue dans la table RELUE (verdict `autre_ecole`), jamais dans la base.
TIERS = Path("data/reference/v3b_tiers.csv")
SEUIL_AUTRE = 50       # au-delà, le devenir n'est pas mis en avant (B578, B632) : décision de Matteo 15892 (21/11)
SEUIL_AUTRE_DIT = 10   # dès cette part, la tuile dit la part non détaillée (B2, proposition mesurée : 165 sur 166)
SEUIL_PETIT = 50       # sous ce nombre de diplômés, l'effectif est écrit dans la tuile (B577)


def type_lisible(*textes: str | None) -> tuple[str | None, str | None]:
    for source, t in zip(("onisep", "parcoursup", "rncp"), textes):
        for lab, rx in TYPES:
            if t and re.search(rx, t, re.I):
                return lab, source
    return None, None


def entree_porte(x: dict) -> int:
    m = re.match(r"ast_(\d)", x["colonne"])
    return int(x.get("debut_programme") or 0) + (int(m.group(1)) - 1 if m else 0)


def prix(con, id_: str, a: dict) -> dict:
    p = a.get("prix") or {}
    st, duree = p.get("statut") or "non_publie", a["duree_ans"]
    out = {"statut": st, "total_eur": None, "annees": None, "par_an_eur": None, "min_eur": None, "max_eur": None,
           "premiere_annee_eur": None, "annee_tarif": p.get("annee_tarif")}
    if st == "total":
        k = couverture(p, duree)
        if k:
            out.update(statut="partiel", total_eur=int(p["total"]), annees=k[0], par_an_eur=int(k[1]))
        else:
            out.update(total_eur=int(p["total"]), annees=duree, par_an_eur=int(p["total"] / duree / 100 + 0.5) * 100)
    elif st == "fourchette":
        out.update(min_eur=int(p["min"]), max_eur=int(p["max"]))
    elif st == "premiere_annee":
        out.update(premiere_annee_eur=int(p["premiere_annee"]))
    out["suite"] = (p.get("suite") or None) if st == "premiere_annee" else None
    g = {c for (c,) in con.execute("SELECT champ FROM valeur WHERE id = ? AND champ LIKE 'cout.gratuit%' AND statut = 'disponible'", (id_,))}
    out["gratuit_apprentissage"] = ("pour_l_apprenti" if id_.startswith("psup_app:") and g else
                                    "en_apprentissage" if "cout.gratuit_en_apprentissage" in g else None)
    return out


def article_minuscule(nom: str) -> str:
    """« L'École de design » devient « l'École de design » au milieu d'une phrase (CONTRACT.md, section 2, version 3)."""
    return re.sub(r"^(L'|Le |La |Les )", lambda m: m.group(1).lower(), nom.strip())


def tiers_autre_ecole() -> dict[str, str]:
    import csv
    with TIERS.open(encoding="utf-8") as fh:
        return {r["cle"]: r["delivre_par"] for r in csv.DictReader(fh, delimiter=";") if r["verdict"] == "autre_ecole"}


def bloc(con, f: dict, act: dict, tiers: dict[str, str] | None = None) -> dict:
    v = {c: (n, t) for c, n, t in con.execute(
        "SELECT champ, valeur_num, valeur_texte FROM valeur WHERE id = ? AND champ LIKE 'ecole%'", (f["id"],))}
    a = act[v["ecole_cle"][1]]
    intitule = re.sub(r"\s*\([^)]*\)\s*$", "", a["intitule_onisep"].strip())
    typ, src = type_lisible(a["intitule_onisep"], f["nom"], a.get("rncp_intitule"))
    t = a["rncp_type"].lower()
    gr = "master" if "grade de master" in t else "licence" if "grade de licence" in t else None
    valeur = re.sub(r"\s*\(RNCP\d+\)", "", (v["ecole_valeur_diplome"][1] or "").split(" Mot officiel")[0])
    m = re.search(r"\s*\((Code de l'éducation[^)]*)\)", valeur)
    valeur = re.sub(r"\s*\((Code de l'éducation[^)]*)\)", "", valeur).strip()
    segs = [x.strip() for x in re.split(r"\s+[-–]\s+", f["nom"]) if x.strip()] if f["id"].startswith("psup") else []
    k = next((k for k in range(1, len(segs)) if re.search(r"\b(?:parcours|option|track|cursus)\b", segs[k], re.I)), None)
    precision = " ".join(segs[k:]) if k else None
    places = None
    if "ecole_places_2026" in v:
        brut = json.loads(v["ecole_places_2026"][1])
        places = {"portee": "programme", "session": 2026, "toute_ecole": any(x.get("toute_ecole") for x in brut),
                  "voies": [{"colonne": x["colonne"], "voie": x["libelle"] or None,
                             "nombre": int(x["nombre"]) if x.get("nombre") is not None else None,
                             "debut_programme": x.get("debut_programme", 0), "entree_bac_plus": entree_porte(x),
                             "role": x.get("role"), "internationale": "internation" in (x["libelle"] or "").lower(),
                             "campus": x.get("campus")} for x in brut]}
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
    nom_d = (tiers or {}).get(v["ecole_cle"][1])
    delivre = {"nom": article_minuscule(nom_d), "lieu": f["etablissement"]} if nom_d else None
    libelle = (f"{typ}, délivré par {delivre['nom']}" if typ else f"Diplôme délivré par {delivre['nom']}") if delivre else \
        f"{typ or REPLI}, {f['etablissement']}"
    return {"version": "3",
            "titre": {"type": typ, "type_source": src, "libelle": libelle,
                      "intitule": intitule[:1].upper() + intitule[1:], "precision": precision},
            "reconnaissance": {"vise": "visé" in t or "conférant" in t, "grade": gr, "rncp": v["ecole_rncp"][1],
                               "rncp_fin": v["ecole_rncp_fin"][1]},
            "niveau": {"entree_bac_plus": a["entree_bac_plus"], "sortie_bac_plus": a["sortie_bac_plus"], "duree_ans": a["duree_ans"]},
            "valeur": valeur, "valeur_reference": m.group(1) if m else None, "prix": prix(con, f["id"], a),
            "places": places, "devenir": devenir, "delivre_par": delivre}


def nb(v: int) -> str:
    """« 18 000 » avec l'espace insécable du site (lib/clairiere/fiche.ts, `nombre`)."""
    return f"{v:,}".replace(",", " ")


def eur(v: int) -> str:
    return f"{nb(v)} €"


def moment(n: int) -> str:
    return "le bac" if n == 0 else f"un bac+{n}"


def portes(b: dict) -> list[dict]:
    n = b["niveau"]
    return [x for x in (b["places"] or {"voies": []})["voies"]
            if x["entree_bac_plus"] == n["entree_bac_plus"] and x["nombre"] and not x["internationale"]
            and x["role"] not in ("partie", "egalite_partie", "total")]


def moment_fiche(b: dict) -> str:
    n = b["niveau"]
    ps = [x for x in (b["places"] or {"voies": []})["voies"] if x["entree_bac_plus"] == n["entree_bac_plus"] and not x["internationale"]]
    prepa, autre = any(x["colonne"] == "prepa" for x in ps), any(x["colonne"] != "prepa" for x in ps)
    return "une prépa" if prepa and not autre else f"une prépa ou {moment(n['entree_bac_plus'])}" if prepa else moment(n["entree_bac_plus"])


def nom_porte(x: dict) -> str:
    quand = "une prépa" if x["colonne"] == "prepa" else moment(x["entree_bac_plus"])
    v = x["voie"] or ""
    if x["colonne"] not in ("principale", "prepa"):
        return f"après {quand}, sur titres"
    if re.search(r"dossier", v, re.I):
        return f"sur dossier, après {quand}"
    if re.search(r"admission", v, re.I):
        return f"en {v.lower()}, après {quand}"
    return f"{'au concours' if not v else 'au ' + v[0].lower() + v[1:] if v.lower().startswith('concours') else 'au concours ' + v}, après {quand}"


def affichage(f: dict, b: dict) -> dict:
    """Titre, étiquette et bandeau de quatre chiffres (CONTRACT.md, section 4, version 3), règle par règle."""
    n, p, d, r = b["niveau"], b["prix"], b["devenir"], b["reconnaissance"]
    t = [{"valeur": f"Bac+{n['sortie_bac_plus']}", "libelle": f"en {n['duree_ans']} ans, après {moment_fiche(b)}"}]
    app = ", gratuit en apprentissage" if p["gratuit_apprentissage"] == "en_apprentissage" else ""
    if p["statut"] == "non_publie":
        t.append({"valeur": "Non publié", "libelle": "prix"})
    elif p["gratuit_apprentissage"] == "pour_l_apprenti":
        t.append({"valeur": "Gratuit", "libelle": "pour l'apprenti"})
    elif p["statut"] == "total":
        t.append({"valeur": eur(p["par_an_eur"]), "libelle": f"par an{app}" if app else "par an en moyenne"})
    elif p["statut"] == "partiel":
        t.append({"valeur": eur(p["par_an_eur"]), "libelle": f"par an, {p['annees']} années sur {n['duree_ans']} publiées"})
    elif p["statut"] == "fourchette":
        t.append({"valeur": f"{nb(p['min_eur'])} à {eur(p['max_eur'])}", "libelle": "le cursus, selon le parcours"})
    elif p["statut"] == "premiere_annee":
        t.append({"valeur": eur(p["premiere_annee_eur"]), "libelle": "la 1re année"})
    ps = f["rubriques"].get("places")
    if ps:
        t.append({"valeur": nb(ps["valeur"]), "libelle": f"places sur Parcoursup en {ps['session']}"})
    elif b["titre"]["precision"]:
        t.append({"valeur": "Non publié", "libelle": "places de ce parcours"})
    else:
        po = portes(b)
        voies = (b["places"] or {"voies": []})["voies"]
        total = any(x["role"] == "egalite" for x in po) and any(
            x["role"] == "egalite_partie" and x["entree_bac_plus"] != n["entree_bac_plus"] for x in voies)
        if len(po) == 1 and not total:
            t.append({"valeur": nb(po[0]["nombre"]), "libelle": f"places {nom_porte(po[0])}"})
        elif po:
            t.append({"valeur": "Plusieurs voies", "libelle": "d'entrée, voir Places"})
        else:
            t.append({"valeur": "Non publié", "libelle": "places"})
    if not d:
        t.append({"valeur": "Non publié", "libelle": "devenir des diplômés"})
    elif d["parts_pct"]["autre"] > SEUIL_AUTRE:
        t.append({"valeur": "Devenir mal connu", "libelle": f"{d['parts_pct']['autre']}\u00a0% dans une situation non détaillée"})
    else:
        e, s_, au = d["parts_pct"]["emploi_salarie_fr"], d["parts_pct"]["poursuite_etudes"], d["parts_pct"]["autre"]
        tete = "poursuivent leurs études en France" if s_ > e else "en emploi salarié en France"
        reserve = ((f", {au}\u00a0% non détaillés" if au >= SEUIL_AUTRE_DIT else "")
                   + (f", sur {nb(d['suivis'])} diplômés" if d["suivis"] < SEUIL_PETIT else ""))
        t.append({"valeur": f"{max(e, s_)}\u00a0%", "libelle": tete + reserve})
    etiquette = f"Grade de {r['grade']}" if r["grade"] else (
        ("Visé, sans valeur de master" if n["sortie_bac_plus"] >= 5 else "Visé, sans valeur de licence") if r["vise"] else None)
    sous = ", ".join(x for x in (b["titre"]["precision"], b["titre"]["intitule"]) if x)
    lieu = f"Lieu de la formation : {b['delivre_par']['lieu']}" if b.get("delivre_par") else None
    return {"titre": b["titre"]["libelle"], "sous_titre": sous, "lieu": lieu, "etiquette": etiquette, "bandeau": t}


def main() -> None:
    base = Path(sys.argv[1])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    act = {a["cle"]: a for a in json.loads(Path("data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    ec = [r[0] for r in con.execute("SELECT DISTINCT id FROM valeur WHERE champ = 'ecole_cle'")]
    fs = {}
    for i in range(0, len(ec), 50):
        fs.update({f["id"]: f for f in fiches.lire(con, ec[i:i + 50])["fiches"]})
    tiers = tiers_autre_ecole()
    blocs = {i: bloc(con, f, act, tiers) for i, f in fs.items()}
    print("délivré par une autre école :", sum(1 for b in blocs.values() if b["delivre_par"]))
    aff = {i: affichage(fs[i], b) for i, b in blocs.items()}
    print("titre, type retenu :", collections.Counter(b["titre"]["type"] or "repli" for b in blocs.values()).most_common())
    print("prix :", collections.Counter(b["prix"]["statut"] for b in blocs.values()).most_common())
    lib = lambda i, k: next((x["libelle"] for x in aff[i]["bandeau"] if x["libelle"].startswith(k)), None)  # noqa: E731
    pl = lambda i: next((x for x in aff[i]["bandeau"] if x["libelle"].startswith(("places", "d'entrée"))), None)  # noqa: E731
    print("places :", collections.Counter(("Parcoursup" if "Parcoursup" in x["libelle"] else x["valeur"] if not x["valeur"][0].isdigit()
                                           else "une porte") if x else "absente" for x in map(pl, aff)).most_common())
    print("moment :", collections.Counter(aff[i]["bandeau"][0]["libelle"].split("après ")[1] for i in aff).most_common(6))
    print("devenir :", collections.Counter(aff[i]["bandeau"][-1]["valeur"] if not aff[i]["bandeau"][-1]["valeur"].endswith("%")
                                           else "pourcentage" for i in aff).most_common())
    if len(sys.argv) > 2:
        out = {"_origine": {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
                            "ecrit_par": "docs/catalogue/v3b/fiche_ecole_b/extraire_vecteurs.py (version 4)"},
               "seuils": {"autre_pct": SEUIL_AUTRE, "autre_dit_pct": SEUIL_AUTRE_DIT, "petit_effectif": SEUIL_PETIT},
               "vecteurs": [{"id": i, "pourquoi": why, "ecole": blocs[i], "places_parcoursup": fs[i]["rubriques"].get("places"),
                             "etablissement": fs[i]["etablissement"], "affichage": aff[i]} for i, why in VECTEURS.items()]}
        Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
