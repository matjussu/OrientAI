"""Carte v1 : tableaux du rapport, générés depuis les JSON de mesure (aucun chiffre tapé à la main).

Usage : tableaux.py  (lit les JSON de ce dossier et du banc, écrit tableaux.md à côté)
Avant = base du 16/11 (2e86c1b31161), après = base servie le 30/11 (9956b97769a3), même instrument (v1) des deux côtés.
"""
from __future__ import annotations

import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
AV, AP = "2e86c1b31161", "9956b97769a3"

# Regroupement d'affichage, celui du tableau de la section 2 de la v0 (« Autres » = tout le reste).
LIGNES = [
    ("BTS", ["BTS"]),
    ("Master (M1, MonMaster)", ["master"]),
    ("Licence (L1)", ["licence"]),
    ("Licence pro", ["licence professionnelle"]),
    ("M2 hors MonMaster (SISE)", ["M2 (SISE)"]),
    ("Santé (PASS, LAS, IFSI...)", ["santé (PASS, LAS, IFSI, autres)"]),
    ("CPGE", ["CPGE et CUPGE"]),
    ("BUT", ["BUT"]),
    ("Écoles d'ingénieurs post-bac", ["école d'ingénieurs post-bac"]),
    ("Écoles de commerce post-bac", ["école de commerce post-bac"]),
    ("Écoles hors Parcoursup (visa ou grade)", ["école hors Parcoursup (V3b)"]),
    ("Dauphine (site de l'université)", ["univ_site (Dauphine)"]),
]
COLS = [("fiches", "Formations"), ("insertion", "Insertion chiffrée"), ("salaire", "Salaire"),
        ("poursuite_nommee", "Sait vers quoi on poursuit"), ("metier", "Métier (par le diplôme)")]


def charge(nom: str) -> dict:
    return json.loads((ICI / nom).read_text())


def table_base() -> str:
    av, ap = charge(f"mesure_base_{AV}.json"), charge(f"mesure_base_{AP}.json")
    pris = {f for _, fs in LIGNES for f in fs}
    lignes = LIGNES + [("Autres (travail social, art, sport, titres pro, DCG, DEUST, IEP, FCIL, CS...)",
                        sorted((set(av["par_famille"]) | set(ap["par_famille"])) - pris))]

    def somme(res, fams, k):
        return sum(res["par_famille"].get(f, {}).get(k, 0) for f in fams)

    def cell(a, b):
        return f"{a:,}".replace(",", " ") if a == b else f"{a:,} → **{b:,}**".replace(",", " ")

    out = ["| Famille | " + " | ".join(t for _, t in COLS) + " |", "|---|" + "---|" * len(COLS)]
    for nom, fams in lignes:
        out.append(f"| {nom} | " + " | ".join(cell(somme(av, fams, k), somme(ap, fams, k)) for k, _ in COLS) + " |")
    out.append("| **Total** | " + " | ".join(cell(av["total"].get(k, 0), ap["total"].get(k, 0)) for k, _ in COLS) + " |")
    return "\n".join(out)


def table_onisep() -> str:
    av, ap = charge(f"compare_onisep_{AV}.json"), charge(f"compare_onisep_{AP}.json")
    out = ["| Famille Onisep | Formations | Connues le 16/11 | Connues le 30/11 |", "|---|---|---|---|"]
    for fam, c in ap["par_famille"].items():
        a = av["par_famille"][fam]["en_base"]
        b = c["en_base"]
        if c["actions"] >= 30:
            pct = lambda x: f"{x} ({100 * x / c['actions']:.0f} %)"  # noqa: E731
            out.append(f"| {fam} | {c['actions']} | {pct(a)} | {pct(b) if a == b else '**' + pct(b) + '**'} |")
    ra, rb = av["par_reconnaissance"], ap["par_reconnaissance"]
    k = "reconnu (diplôme national, d'État, visé, grade, CTI, RNCP)"
    out.append(f"| **Reconnues par l'État, toutes familles** | {rb[k]['actions']} | {ra[k]['en_base']} | "
               f"**{rb[k]['en_base']}** |")
    return "\n".join(out)


def table_banc() -> str:
    av = {li["id"]: li for li in charge(f"../banc_a_sec/resultats_{AV}.json")["lignes"]}
    ap = {li["id"]: li for li in charge(f"../banc_a_sec/resultats_{AP}.json")["lignes"]}
    out = ["| | Question | 16/11 | 30/11 | Preuve du 30/11 (extrait) |", "|---|---|---|---|---|"]
    for i, li in ap.items():
        a, b = av[i]["verdict"], li["verdict"]
        out.append(f"| {i} | {li['texte'][:70]} | {a} | {b if a == b else '**' + b + '**'} | "
                   f"{li['preuve'][:110].replace('|', '/')} |")
    ca, cb = charge(f"../banc_a_sec/resultats_{AV}.json")["compte"], charge(f"../banc_a_sec/resultats_{AP}.json")["compte"]
    out.append(f"| | **Compte (oui, partiel, non)** | {ca['oui']}, {ca['partiel']}, {ca['non']} | "
               f"**{cb['oui']}, {cb['partiel']}, {cb['non']}** | |")
    return "\n".join(out)


if __name__ == "__main__":
    md = ("<!-- généré par tableaux.py, ne pas éditer à la main -->\n\n## Ce que Claire sait, par famille\n\n"
          + table_base() + "\n\n## Onisep : ce qui existe, connu avant et après\n\n" + table_onisep()
          + "\n\n## Banc à sec\n\n" + table_banc() + "\n")
    (ICI / "tableaux.md").write_text(md)
    print(md)
