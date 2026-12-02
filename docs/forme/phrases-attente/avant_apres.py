"""Phrases d'attente avant et après B810, sur les appels réels de `src.eval.phrases_rejeu` (ordre 2026-12-02-1030).

Trois temps, chacun lancé avec la racine du code qui fait la phrase :
  1. appels  : python avant_apres.py appels --racine <arbre B810> --sortie appels.json
  2. avant   : python avant_apres.py avant  --racine <moteur/ = main = prod> --appels appels.json --sortie avant.json
  3. apres   : python avant_apres.py apres  --racine <arbre B810> --appels appels.json --sortie apres.json
  4. table   : python avant_apres.py table  --avant avant.json --apres apres.json --sortie AVANT-APRES.md
« avant » rejoue `phrase_etape` et `phrase_resultat` de main (début avant l'outil, règle « encore » sur l'étape
précédente du tour) ; « après » rejoue `src/v2/phrases.etape` (début après l'outil, rien sur une erreur).
"""
from __future__ import annotations

import argparse
import collections
import json
import sqlite3
import sys
from pathlib import Path


def _racine(r: str) -> Path:
    p = Path(r).resolve()
    sys.path.insert(0, str(p))
    return p


def _commune_de(racine: Path):
    base = racine / "data" / "processed" / "base_etape_c.sqlite"
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    from src.collect.communes import cle_nom
    table = dict(con.execute("SELECT cle, nom FROM commune"))
    return lambda nom: table.get(cle_nom(str(nom)))


def avant(liste: list[dict]) -> list[dict]:
    from src.v2.outils import Resultat
    from src.v2.pipeline import phrase_etape, phrase_resultat, trouve
    out, tour, prec = [], None, None
    for a in liste:
        if a["tour"] != tour:
            tour, prec = a["tour"], None
        debut = phrase_etape(a["nom"], a["arguments"], None, prec)
        prec = debut
        res = Resultat(texte="", ids=list(a["ids"]), meta=a["meta"], erreur=a["erreur"])
        out.append({"debut": debut, "fin": phrase_resultat(a["nom"], res, trouve(a["nom"], res))})
    return out


def apres(liste: list[dict], racine: Path) -> list[dict]:
    from src.v2 import phrases as ph
    from src.v2.outils import Resultat
    de = _commune_de(racine)
    out, tour, aff = [], None, None
    for a in liste:
        if a["tour"] != tour:
            tour, aff = a["tour"], ph.Affichage()
        e = ph.etape(a["nom"], a["arguments"], Resultat(texte="", ids=list(a["ids"]), meta=a["meta"], erreur=a["erreur"]),
                     aff, commune_de=de)
        out.append({"debut": e.texte if e else None, "fin": e.fin if e else None})
    return out


def table(av: list[dict], ap: list[dict], liste: list[dict]) -> str:
    paires = collections.Counter()
    exemples = {}
    for a, x, y in zip(liste, av, ap):
        cle = (a["nom"], x["debut"], x["fin"], y["debut"], y["fin"])
        paires[cle] += 1
        exemples.setdefault(cle, a["source"])
    def cel(t):
        return "(rien)" if t is None else ("(vide)" if t == "" else str(t).replace("|", "/"))
    lignes = ["# Phrases d'attente avant et après B810", "",
              f"{len(liste)} appels d'outils réels, {len({a['tour'] for a in liste})} tours (traces de novembre et "
              f"décembre de `results/`, `src/eval/phrases_rejeu.py`). « avant » : code de main (prod v2x) ; « après » : "
              f"`src/v2/phrases.py`. « (rien) » : aucune étape montrée (erreur d'outil, profil déjà dit). "
              f"{len(paires)} couples distincts, les plus fréquents d'abord.", "",
              "| n | outil | avant : début | avant : fin | après : début | après : fin |", "|---|---|---|---|---|---|"]
    for (nom, d1, f1, d2, f2), n in paires.most_common():
        lignes.append(f"| {n} | {nom} | {cel(d1)} | {cel(f1)} | {cel(d2)} | {cel(f2)} |")
    return "\n".join(lignes) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("temps", choices=["appels", "avant", "apres", "table"])
    ap.add_argument("--racine")
    ap.add_argument("--appels")
    ap.add_argument("--avant")
    ap.add_argument("--apres")
    ap.add_argument("--sortie", required=True)
    o = ap.parse_args()
    if o.temps == "appels":
        r = _racine(o.racine)
        from src.eval.phrases_rejeu import appels
        donnees = appels(r)
    elif o.temps in ("avant", "apres"):
        r = _racine(o.racine)
        liste = json.loads(Path(o.appels).read_text(encoding="utf-8"))
        donnees = avant(liste) if o.temps == "avant" else apres(liste, r)
    else:
        liste = json.loads(Path(o.appels).read_text(encoding="utf-8"))
        Path(o.sortie).write_text(table(json.loads(Path(o.avant).read_text(encoding="utf-8")),
                                        json.loads(Path(o.apres).read_text(encoding="utf-8")), liste), encoding="utf-8")
        sys.exit(0)
    Path(o.sortie).write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    print(o.temps, len(donnees))
