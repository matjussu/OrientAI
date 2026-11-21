"""Fiche d'école, variante B (ordre 2026-11-21-1625) : vecteurs du contrat site-moteur, version 2, extraits de la base
servie par ce script, jamais tapés. C'est l'oracle : il lit la base et `data/reference/v3b_actions.json` directement, sans
`src/api/fiche_ecole.py` ni son fichier de référence. Le moteur doit rendre, pour chaque vecteur, le bloc `ecole` écrit
ici ; le site doit afficher `affichage` (titre, intitulé dessous, étiquette de reconnaissance, tuiles du bandeau).

Version 2 : relecture indépendante E1 et E2 du 21/11, constats classés par Jarvis (B1 à B5, C1 à C11).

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
    "psup:12047": "EGC, prix de la 1re année seulement",
}
TYPES = [("Bachelor", r"\bbachelor\b"), ("BBA", r"\bbba\b"), ("Programme grande école", r"programme grande [ée]cole"),
         ("MSc", r"\bmsc\b"), ("MBA", r"\bmba\b"), ("Master", r"\bmaster\b"), ("Diplôme d'ingénieur", r"ing[ée]nieur")]
REPLI = "Diplôme d'école visé par l'État"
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
            out.update(total_eur=int(p["total"]), annees=duree, par_an_eur=int(round(p["total"] / duree / 100) * 100))
    elif st == "fourchette":
        out.update(min_eur=int(p["min"]), max_eur=int(p["max"]))
    elif st == "premiere_annee":
        out.update(premiere_annee_eur=int(p["premiere_annee"]))
    g = {c for (c,) in con.execute("SELECT champ FROM valeur WHERE id = ? AND champ LIKE 'cout.gratuit%' AND statut = 'disponible'", (id_,))}
    out["gratuit_apprentissage"] = ("pour_l_apprenti" if id_.startswith("psup_app:") and g else
                                    "en_apprentissage" if "cout.gratuit_en_apprentissage" in g else None)
    return out


def bloc(con, f: dict, act: dict) -> dict:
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
    pr = re.search(r"\b((?:Parcours|Option)\b.*)$", f["nom"], re.I) if f["id"].startswith("psup") else None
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
    return {"version": "2",
            "titre": {"type": typ, "type_source": src, "libelle": f"{typ or REPLI}, {f['etablissement']}",
                      "intitule": intitule[:1].upper() + intitule[1:], "precision": pr.group(1).strip() if pr else None},
            "reconnaissance": {"vise": "visé" in t or "conférant" in t, "grade": gr, "rncp": v["ecole_rncp"][1],
                               "rncp_fin": v["ecole_rncp_fin"][1]},
            "niveau": {"entree_bac_plus": a["entree_bac_plus"], "sortie_bac_plus": a["sortie_bac_plus"], "duree_ans": a["duree_ans"]},
            "valeur": valeur, "valeur_reference": m.group(1) if m else None, "prix": prix(con, f["id"], a),
            "places": places, "devenir": devenir}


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


def sorte(x: dict) -> str:
    v = x["voie"] or ""
    return "dossier" if "dossier" in v.lower() else "concours" if x["colonne"] in ("principale", "prepa") or "concours" in v.lower() else "titres"


def affichage(f: dict, b: dict) -> dict:
    """Titre, étiquette et bandeau de quatre chiffres (CONTRACT.md, section 4), règle par règle."""
    n, p, d, r = b["niveau"], b["prix"], b["devenir"], b["reconnaissance"]
    t = []
    t.append({"valeur": f"Bac+{n['sortie_bac_plus']}", "libelle": f"en {n['duree_ans']} ans, après {moment(n['entree_bac_plus'])}"})
    app = ", gratuit en apprentissage" if p["gratuit_apprentissage"] == "en_apprentissage" else ""
    if p["gratuit_apprentissage"] == "pour_l_apprenti":
        t.append({"valeur": "Gratuit", "libelle": "pour l'apprenti, selon la fiche"})
    elif p["statut"] == "total":
        t.append({"valeur": eur(p["par_an_eur"]), "libelle": f"par an en moyenne, {p['annees']} ans{app}"})
    elif p["statut"] == "partiel":
        t.append({"valeur": eur(p["par_an_eur"]), "libelle": f"par an, {p['annees']} années sur {n['duree_ans']} publiées{app}"})
    elif p["statut"] == "fourchette":
        t.append({"valeur": f"{nb(p['min_eur'])} à {eur(p['max_eur'])}", "libelle": f"le cursus de {n['duree_ans']} ans, selon le parcours{app}"})
    elif p["statut"] == "premiere_annee":
        t.append({"valeur": eur(p["premiere_annee_eur"]), "libelle": f"la 1re année{app}"})
    else:
        t.append({"valeur": "Non publié", "libelle": "prix"})
    ps = f["rubriques"].get("places")
    if ps:
        t.append({"valeur": nb(ps["valeur"]), "libelle": f"places sur Parcoursup en {ps['session']}"})
    elif not b["titre"]["precision"] and b["places"]:
        ps_ = portes(b)
        if ps_:
            s = {sorte(x) for x in ps_}
            mot = "" if len(s) > 1 else {"dossier": " sur dossier", "titres": " sur titres", "concours": " au concours"}[s.pop()]
            c = {x["campus"] for x in ps_}
            ou = f", campus de {next(iter(c))}" if len(c) == 1 and None not in c else ", tous campus" if b["places"]["toute_ecole"] else ""
            t.append({"valeur": nb(sum(x["nombre"] for x in ps_)),
                      "libelle": f"places{mot} en {b['places']['session']}, entrée après {moment(n['entree_bac_plus'])}{ou}"})
    if not d:
        t.append({"valeur": "Non publié", "libelle": "devenir des diplômés"})
    elif d["parts_pct"]["autre"] > SEUIL_AUTRE:
        t.append({"valeur": "Devenir mal connu", "libelle": f"{d['parts_pct']['autre']} % dans une situation non détaillée"})
    else:
        e, s_, au = d["parts_pct"]["emploi_salarie_fr"], d["parts_pct"]["poursuite_etudes"], d["parts_pct"]["autre"]
        t.append({"valeur": f"{max(e, s_)} %",
                  "libelle": ("poursuivent leurs études en France" if s_ > e else "en emploi salarié en France")
                  + (f", {au} % non détaillés" if au >= SEUIL_AUTRE_DIT else "")
                  + (f", sur {nb(d['suivis'])} diplômés" if d["suivis"] < SEUIL_PETIT else "")
                  + (", toute l'école" if d["portee"] == "ecole_tous_campus" else "")})
    etiquette = f"Grade de {r['grade']}" if r["grade"] else (
        ("Visé, sans valeur de master" if n["sortie_bac_plus"] >= 5 else "Visé, sans valeur de licence") if r["vise"] else None)
    sous = ", ".join(x for x in (b["titre"]["precision"], b["titre"]["intitule"]) if x)
    return {"titre": b["titre"]["libelle"], "sous_titre": sous, "etiquette": etiquette, "bandeau": t}


def main() -> None:
    base = Path(sys.argv[1])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    act = {a["cle"]: a for a in json.loads(Path("data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    ec = [r[0] for r in con.execute("SELECT DISTINCT id FROM valeur WHERE champ = 'ecole_cle'")]
    fs = {}
    for i in range(0, len(ec), 50):
        fs.update({f["id"]: f for f in fiches.lire(con, ec[i:i + 50])["fiches"]})
    blocs = {i: bloc(con, f, act) for i, f in fs.items()}
    aff = {i: affichage(fs[i], b) for i, b in blocs.items()}
    print("titre, type retenu :", collections.Counter(b["titre"]["type"] or "repli" for b in blocs.values()).most_common())
    print("prix :", collections.Counter(b["prix"]["statut"] for b in blocs.values()).most_common())
    lib = lambda i, k: next((x["libelle"] for x in aff[i]["bandeau"] if x["libelle"].startswith(k)), None)  # noqa: E731
    print("places :", collections.Counter((lib(i, "places") or "absente").split(" en 20")[0].split(",")[0] for i in aff).most_common())
    print("devenir :", collections.Counter(aff[i]["bandeau"][-1]["valeur"] if not aff[i]["bandeau"][-1]["valeur"].endswith("%")
                                           else "pourcentage" for i in aff).most_common())
    if len(sys.argv) > 2:
        out = {"_origine": {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
                            "ecrit_par": "docs/catalogue/v3b/fiche_ecole_b/extraire_vecteurs.py (version 2)"},
               "seuils": {"autre_pct": SEUIL_AUTRE, "autre_dit_pct": SEUIL_AUTRE_DIT, "petit_effectif": SEUIL_PETIT},
               "vecteurs": [{"id": i, "pourquoi": why, "ecole": blocs[i], "places_parcoursup": fs[i]["rubriques"].get("places"),
                             "etablissement": fs[i]["etablissement"], "affichage": aff[i]} for i, why in VECTEURS.items()]}
        Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
