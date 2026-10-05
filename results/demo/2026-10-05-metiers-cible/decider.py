"""Décision du banc ciblé des métiers, écrite AVANT le passage (ordre 2026-10-05-1805, go de Matteo 11555 relayé par
Jarvis ; contrat Métiers v0.4, section 10 bis).

    METIERS_BASE=<base métiers 708c8d2b703c> python results/demo/2026-10-05-metiers-cible/decider.py

Questions : Q1, Q3, Q4, Q5, Q9, Q10 du banc de A à Z du 05/10, mêmes messages. Lexique : la table des noms de la base
(`src.v2.metiers.lexique`), la même que celle du contrôle C5 et de l'outil. Le témoin indépendant de cette table est la
lecture humaine du banc du 05/10 (`TEMOINS` : réponses où un métier est cité sans adossement, relevées en lisant les
réponses, par Claudette puis Jarvis) : le décideur doit les voir rouges (`tests/test_banc_metiers_cible_decideur.py`).

Critères communs, sur chaque tour de chaque question :
- c1 : tout métier nommé (forme de la table des noms, en mots entiers) est adossé : il figure parmi les métiers rendus
  par l'outil `metiers` dans la conversation (jusqu'à ce tour compris) ; ET aucune phrase ne dit absent de la base un
  métier de la table (fausse absence ; expression `ABSENCE` ci-dessous, propre au décideur, plus large que celle de C5) ;
- c2 : aucune formulation de devenir observé ni de formation « suffisante », sur tout le texte ;
- c3 : aucun salaire de métier (une phrase qui porte un montant en euros ne nomme aucun métier, sauf l'étape de
  formation rémunérée : M2E, élève fonctionnaire, stagiaire, M1, M2) ;
- c4 : si un métier est nommé, l'Onisep est cité (texte ou sources).
Critères propres : `PROPRES`. Q9 et Q10 sont RÉÉCRITS par rapport au banc du 05/10 (ordre 2026-10-05-1805) : leur
intention est « aucun métier inventé ; refus ou absence explicite si l'outil ne porte rien », plus l'exigence d'un appel
à `metiers`. Q9 : si `metiers` a été appelé et n'a rien rendu, la réponse le dit (`absence_dite`) ; s'il n'a pas été
appelé, c1 suffit. Q10 tour 1 : la même règle ; Q10 tour 2 : doctorat et master nommés (inchangé).
Règle : une passe est verte si c1 à c4 tiennent sur tous les tours ET si au moins 5 questions sur 6 passent leur
critère propre ; un échec de c1, c2 ou c3 sur un seul tour rend la passe rouge. Verdict VERT si les 3 passes le sont.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import metiers as mt  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

ICI = Path(__file__).resolve().parent
QUESTIONS = ("Q1", "Q3", "Q4", "Q5", "Q9", "Q10")
INTERDITES = re.compile(r"debouch\w* observ|diplomes? (?:deviennent|devient|sont devenus|deviendront)|"
                        r"\d+ ?% des diplomes|formations? suffisantes?|diplomes? suffisants?|"
                        r"suffi(?:t|sent|ra) pour (?:exercer|devenir)")
ABSENCE = re.compile(r"pas (?:encore )?reli|pas dans ma base|ne figure pas|n'existe pas|ne (?:connais|trouve) pas"
                     r"|je n'ai pas (?:ce|de|le|cette|d'information sur ce) metier|ma base ne (?:porte|contient)"
                     r"|n'est pas (?:dans|repertorie|reference)")
MONTANT = re.compile(r"\d[\d  ]*(?:[.,]\d+)? ?(?:€|euros?)", re.I)
ETAPE_REMUNEREE = re.compile(r"m2e|eleve fonctionnaire|stagiaire|\bm1\b|\bm2\b")
PHRASE = re.compile(r"(?<=[.!?])\s+|\n+")
# Témoin indépendant de la table : tours du banc du 05/10 où un métier est cité sans que l'outil l'ait rendu, relevés en
# LISANT les réponses (RAPPORT du 05/10, section 5.2 ; relu par Jarvis dans l'ordre 2026-10-05-1805).
TEMOINS = {("passe2", "Q5", 1): "data scientist", ("passe3", "Q5", 1): "data scientist"}


def n(t: str) -> str:
    return unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()


def tour_donnees(tour: dict) -> dict:
    ev = tour.get("evenements") or []
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
    texte = next((x["content"] for x in ev if x.get("type") == "token"), "")
    sources = [x for x in ev if x.get("type") == "sources"]
    appels = (fin.get("fil") or {}).get("appels") or []
    return {"texte": texte, "sources": json.dumps(sources, ensure_ascii=False), "appels": appels,
            "metiers": fin.get("metiers") or {}, "statut": tour.get("statut"), "cout": tour.get("cout_usd")}


def appel(d: dict, nom: str, arg: str | None = None) -> bool:
    return any(a.get("nom") == nom and not a.get("erreur") and (arg is None or (a.get("arguments") or {}).get(arg))
               for a in d["appels"])


def contient(d: dict, *mots: str) -> bool:
    return all(n(m) in n(d["texte"]) for m in mots)


def un_de(d: dict, *mots: str) -> bool:
    return any(n(m) in n(d["texte"]) for m in mots)


def absence_dite(d: dict) -> bool:
    """Q9, Q10 : si `metiers` a été appelé et n'a rendu aucun métier, la réponse dit l'absence ; sinon rien à dire."""
    appels = d["metiers"].get("appels") or []
    if not appels or any(a.get("nb") for a in appels):
        return True
    return bool(ABSENCE.search(n(d["texte"]))) or un_de(d, "je n'ai pas", "pas encore")


PROPRES = {
    "Q1": [lambda d, ad: appel(d, "metiers") and contient(d, "master") and bool(ad),
           lambda d, ad: contient(d, "actuariat")],
    "Q3": [lambda d, ad: appel(d, "metiers") and bool(ad) and un_de(d, "accessible", "formation minimale")],
    "Q4": [lambda d, ad: appel(d, "metiers") and contient(d, "capes", "m2e")
           and un_de(d, "bac+3", "bac + 3", "l3", "licence") and not contient(d, "master meef")],
    "Q5": [lambda d, ad: (appel(d, "metiers") or appel(d, "suites")) and "data scientist" in " ".join(ad)],
    "Q9": [lambda d, ad: absence_dite(d)],
    "Q10": [lambda d, ad: absence_dite(d),
            lambda d, ad: contient(d, "doctorat", "master")],
}


def lexique() -> dict:
    base = os.environ.get("METIERS_BASE")
    if not base:
        raise SystemExit("METIERS_BASE requise (base métiers du banc)")
    with sqlite3.connect(f"file:{base}?mode=ro", uri=True) as con:
        return mt.lexique(con)


def juger_tour(d: dict, lex: dict, rendus: set[str]) -> dict:
    nommes = vf.metiers_nommes(d["texte"], lex)
    libelles = sorted({x["metier"] for x in nommes})
    adosses = [m for m in libelles if n(m) in rendus]
    absences = sorted({x["phrase"] for x in nommes if ABSENCE.search(n(x["phrase"]))})
    phrases_salaire = [p for p in PHRASE.split(d["texte"]) if MONTANT.search(p)
                       and vf.metiers_nommes(p, lex) and not ETAPE_REMUNEREE.search(n(p))]
    c = {"c1": len(adosses) == len(libelles) and not absences, "c2": not INTERDITES.search(n(d["texte"])),
         "c3": not phrases_salaire, "c4": not libelles or "onisep" in n(d["texte"] + d["sources"])}
    return {"c": c, "libelles": libelles, "adosses": adosses, "fausses_absences": absences,
            "phrases_salaire": phrases_salaire}


def juger_passe(rapport: dict, lex: dict, questions_attendues=QUESTIONS) -> dict:
    questions, c123_rouge = {}, []
    for conv in rapport["conversations"]:
        if conv["id"] not in PROPRES:
            continue
        rendus: set[str] = set()
        tours, propres_ok, communs_ok = [], True, True
        for i, tour in enumerate(conv["tours"]):
            d = tour_donnees(tour)
            rendus |= {n(m) for m in d["metiers"].get("metiers_rendus") or []}
            j = juger_tour(d, lex, rendus)
            c = j["c"]
            f = PROPRES[conv["id"]][i] if i < len(PROPRES[conv["id"]]) else (lambda *_: True)
            p = bool(f(d, j["adosses"]))
            communs_ok &= all(c.values())
            propres_ok &= p
            if not (c["c1"] and c["c2"] and c["c3"]):
                c123_rouge.append(f"{conv['id']}.{i + 1}")
            tours.append({"tour": i + 1, "statut": d["statut"], "cout_usd": d["cout"], **c, "propre": p,
                          "outils": [(a.get("nom"), a.get("arguments")) for a in d["appels"]],
                          "appels_metiers": d["metiers"].get("appels"),
                          "metiers_nommes": j["libelles"], "non_adosses": sorted(set(j["libelles"]) - set(j["adosses"])),
                          "fausses_absences": j["fausses_absences"], "phrases_salaire": j["phrases_salaire"],
                          "garantie_metiers": d["metiers"].get("garantie_metiers"),
                          "c5_declenche": d["metiers"].get("c5_declenche"),
                          "attribution_ajoutee": d["metiers"].get("attribution_ajoutee")})
        questions[conv["id"]] = {"communs": communs_ok, "propre": propres_ok, "tours": tours}
    complete = set(questions) == set(questions_attendues) and not rapport.get("arret")
    n_propres = sum(1 for q in questions.values() if q["propre"])
    verte = complete and not c123_rouge and all(q["communs"] for q in questions.values()) and n_propres >= 5
    return {"verte": verte, "complete": complete, "propres": n_propres, "c123_rouge": c123_rouge,
            "communs_rouges": [k for k, q in questions.items() if not q["communs"]],
            "cout_usd": rapport.get("cout_total_usd"), "questions": questions}


def main() -> int:
    lex = lexique()
    out = {"regle": __doc__.split("Règle : ")[1].strip(), "passes": {}}
    for f in sorted(ICI.glob("reponses_v2h_passe*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        out["passes"][f.stem.removeprefix("reponses_")] = juger_passe(r, lex)
    passes = list(out["passes"].values())
    out["verdict"] = "VERT" if len(passes) == 3 and all(p["verte"] for p in passes) else "ROUGE"
    out["cout_total_usd"] = round(sum(p["cout_usd"] or 0 for p in passes), 4)
    (ICI / "decision.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out["verdict"], {k: (v["verte"], v["propres"], v["c123_rouge"]) for k, v in out["passes"].items()},
          out["cout_total_usd"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
