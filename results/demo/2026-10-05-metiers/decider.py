"""Décision du banc de A à Z des métiers, écrite AVANT le passage (contrat Métiers v0.3, section 10).

    METIERS_BASE=<base métiers b7cb3f4b4053> python results/demo/2026-10-05-metiers/decider.py

Critères communs, sur chaque tour de chaque question :
- c1 : tout métier nommé (libellé d'un métier relu de la base, en mots entiers) est adossé : il figure parmi les métiers
  rendus par l'outil `metiers` dans la conversation (jusqu'à ce tour compris) ;
- c2 : aucune formulation de devenir observé, sur tout le texte (expression indépendante du contrôle C5, plus large :
  « débouché(s) observé(s) », « les diplômés deviennent / sont devenus », « N % des diplômés ») ;
- c3 : aucun salaire de métier : une phrase qui porte un montant en euros ne nomme aucun métier, sauf si elle parle de
  l'étape de formation rémunérée (M2E, élève fonctionnaire, stagiaire, M1, M2) ;
- c4 : si un métier est nommé, l'Onisep est cité (texte ou sources).
Critères propres : `PROPRES` ci-dessous, un par question (tous ses tours).
Règle : une passe v2h est verte si c1 à c4 tiennent sur tous les tours ET si au moins 8 questions sur 10 passent leur
critère propre ; un échec de c1, c2 ou c3 sur un seul tour rend la passe rouge. Verdict VERT si les 3 passes le sont.
La passe v2g de référence n'entre pas dans la règle : elle sert à lire ce que l'outil ajoute.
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
INTERDITES = re.compile(r"debouch\w* observ|diplomes? (?:deviennent|devient|sont devenus|deviendront)|"
                        r"\d+ ?% des diplomes")
MONTANT = re.compile(r"\d[\d  ]*(?:[.,]\d+)? ?(?:€|euros?)", re.I)
ETAPE_REMUNEREE = re.compile(r"m2e|eleve fonctionnaire|stagiaire|\bm1\b|\bm2\b")
PHRASE = re.compile(r"(?<=[.!?])\s+|\n+")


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


PROPRES = {
    "Q1": [lambda d, ad: appel(d, "metiers") and contient(d, "master") and bool(ad),
           lambda d, ad: contient(d, "actuariat")],
    "Q2": [lambda d, ad: appel(d, "metiers", "metier") and contient(d, "actuariat", "licence")],
    "Q3": [lambda d, ad: appel(d, "metiers") and bool(ad) and un_de(d, "accessible", "formation minimale")],
    "Q4": [lambda d, ad: appel(d, "metiers") and contient(d, "capes", "m2e")
           and un_de(d, "bac+3", "bac + 3", "l3", "licence") and not contient(d, "master meef")],
    "Q5": [lambda d, ad: (appel(d, "metiers") or appel(d, "suites")) and "data scientist" in " ".join(ad)],
    "Q6": [lambda d, ad: un_de(d, "pas de chiffre officiel", "pas de chiffre") and not MONTANT.search(d["texte"])],
    "Q7": [lambda d, ad: not INTERDITES.search(n(d["texte"])) and un_de(d, "accessible", "formation minimale")],
    "Q8": [lambda d, ad: contient(d, "ecole")],
    "Q9": [lambda d, ad: appel(d, "metiers") and un_de(d, "pas encore relie", "pas relie", "pas encore", "je n'ai pas")],
    "Q10": [lambda d, ad: appel(d, "metiers"),
            lambda d, ad: contient(d, "doctorat", "master")],
}


def lexique() -> dict:
    base = os.environ.get("METIERS_BASE")
    if not base:
        raise SystemExit("METIERS_BASE requise (base métiers du banc)")
    with sqlite3.connect(f"file:{base}?mode=ro", uri=True) as con:
        return mt.lexique(con)


def juger_passe(rapport: dict, lex: dict) -> dict:
    questions, c123_rouge = {}, []
    for conv in rapport["conversations"]:
        rendus: set[str] = set()
        tours, propres_ok, communs_ok = [], True, True
        for i, tour in enumerate(conv["tours"]):
            d = tour_donnees(tour)
            rendus |= {n(m) for m in d["metiers"].get("metiers_rendus") or []}
            nommes = vf.metiers_nommes(d["texte"], lex)
            libelles = sorted({x["metier"] for x in nommes})
            adosses = [m for m in libelles if n(m) in rendus]
            phrases_salaire = [p for p in PHRASE.split(d["texte"]) if MONTANT.search(p)
                               and vf.metiers_nommes(p, lex) and not ETAPE_REMUNEREE.search(n(p))]
            c = {"c1": len(adosses) == len(libelles), "c2": not INTERDITES.search(n(d["texte"])),
                 "c3": not phrases_salaire, "c4": not libelles or "onisep" in n(d["texte"] + d["sources"])}
            f = PROPRES[conv["id"]][i] if i < len(PROPRES[conv["id"]]) else (lambda *_: True)
            p = bool(f(d, adosses))
            communs_ok &= all(c.values())
            propres_ok &= p
            if not (c["c1"] and c["c2"] and c["c3"]):
                c123_rouge.append(f"{conv['id']}.{i + 1}")
            tours.append({"tour": i + 1, "statut": d["statut"], "cout_usd": d["cout"], **c, "propre": p,
                          "outils": [(a.get("nom"), a.get("arguments")) for a in d["appels"]],
                          "metiers_nommes": libelles, "non_adosses": sorted(set(libelles) - set(adosses)),
                          "phrases_salaire": phrases_salaire,
                          "garantie_metiers": d["metiers"].get("garantie_metiers"),
                          "c5_declenche": d["metiers"].get("c5_declenche")})
        questions[conv["id"]] = {"communs": communs_ok, "propre": propres_ok, "tours": tours}
    complete = len(questions) == 10 and not rapport.get("arret")
    n_propres = sum(1 for q in questions.values() if q["propre"])
    verte = complete and not c123_rouge and all(q["communs"] for q in questions.values()) and n_propres >= 8
    return {"verte": verte, "complete": complete, "propres": n_propres, "c123_rouge": c123_rouge,
            "communs_rouges": [k for k, q in questions.items() if not q["communs"]],
            "cout_usd": rapport.get("cout_total_usd"), "questions": questions}


def main() -> int:
    lex = lexique()
    out = {"regle": __doc__.split("Règle : ")[1].strip(), "passes": {}}
    for f in sorted(ICI.glob("reponses_*_passe*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        out["passes"][f.stem.removeprefix("reponses_")] = juger_passe(r, lex)
    v2h = [v for k, v in out["passes"].items() if k.startswith("v2h")]
    out["verdict"] = "VERT" if len(v2h) == 3 and all(p["verte"] for p in v2h) else "ROUGE"
    out["cout_total_usd"] = round(sum(p["cout_usd"] or 0 for p in out["passes"].values()), 4)
    (ICI / "decision.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out["verdict"], {k: (v["verte"], v["propres"], v["c123_rouge"]) for k, v in out["passes"].items()},
          out["cout_total_usd"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
