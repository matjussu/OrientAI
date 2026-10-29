"""Nom plus court écrit par B285, sans règle de bloc (accord de Jarvis du 29/10, après B292) : mesure AVANT le code.
0 USD ; archives lues fichier par fichier, base en lecture seule (`falsification_paires.par_id_leger`).

Forme proposée (`distinctif`) pour une formation F parmi les formations désignées de la même réponse :
- le nom court de B253 (établissement, et la commune s'il ne la dit pas) si aucune autre formation désignée n'a le même ;
- sinon le dernier segment de l'intitulé de F (coupé sur « - ») qu'aucune formation rivale (même nom court) ne porte,
  suivi du nom court : « Parcours DEFI Mathématiques, Université de Rennes (EPE) » ;
- sinon (aucun segment propre) le nom complet, suivi de « (en apprentissage) » quand la fiche l'est et pas une rivale.
Comparée à la forme du lot (`actuel` : nom court s'il est unique, sinon le nom complet).
Forme `refus` (ajoutée après le 1er run, qui a montré 45 formations dans 19 réponses aux attributs publics identiques,
même au nom complet : EPITA x3, Lyon 2, PASS de Rennes, MIAGE de Nantes) : la forme `distinctif`, mais un nom qui reste
partagé avec une autre formation désignée n'est jamais écrit ; la valeur suit alors la règle stricte (suspecte :
réécriture, puis retrait). Comptés : formations dont le nom est refusé.

Critère de Jarvis, écrit avant le run : aucun nom ambigu, c'est-à-dire deux formations désignées de la même réponse qui
reçoivent le même nom rendu. 0 paire fausse en silence : le nom est écrit à chaque proposition quelle que soit sa forme
(B292) ; `falsification_bloc.py` le rejoue sur le code une fois la forme codée.
Mesuré : réponses, formations désignées, noms ambigus par forme, longueur des noms (médiane, 90e centile).
Usage : .venv/bin/python docs/chiffres/mesures/nom_distinctif.py
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from falsification_paires import par_id_leger, tours  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

SORTIE = Path(__file__).resolve().parent / "nom_distinctif.json"


def actuel(id_: str, designes: list[str], par_id: dict) -> str:
    court = ch.nom_court(par_id[id_])
    rivaux = [i for i in designes if i != id_ and ch.norme(ch.nom_court(par_id[i])) == ch.norme(court)]
    return court if court and not rivaux else ch.nom(id_, par_id)


def distinctif(id_: str, designes: list[str], par_id: dict) -> str:
    f = par_id[id_]
    court = ch.nom_court(f)
    rivaux = [i for i in designes if i != id_ and ch.norme(ch.nom_court(par_id[i])) == ch.norme(court)]
    if court and not rivaux:
        return court
    segs = [s.strip() for s in (f.get("intitule") or "").split(" - ") if s.strip()]
    autres = {ch.norme(s) for i in rivaux for s in (par_id[i].get("intitule") or "").split(" - ")}
    propres = [s for s in segs if ch.norme(s) not in autres]
    if propres and court:
        return f"{propres[-1]}, {court}"
    appr = f.get("apprentissage") and any(not par_id[i].get("apprentissage") for i in rivaux)
    return ch.nom(id_, par_id) + (" (en apprentissage)" if appr else "")


def refus(id_: str, designes: list[str], par_id: dict) -> str | None:
    n = distinctif(id_, designes, par_id)
    return None if any(ch.norme(distinctif(i, designes, par_id)) == ch.norme(n) for i in designes if i != id_) else n


def main() -> int:
    par_id = par_id_leger()
    import sqlite3
    from falsification_paires import BASE
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    for i, a in con.execute("SELECT id, apprentissage FROM formation"):
        if i in par_id:
            par_id[i]["apprentissage"] = a
    n = Counter()
    longueurs = {"actuel": [], "distinctif": [], "refus": []}
    ambigus = {"actuel": [], "distinctif": [], "refus": []}
    for x, b, _ in tours():
        designes = [i for i in dict.fromkeys(MARQUEUR.findall(b)) if i in par_id]
        if len(designes) < 1:
            continue
        n["reponses"] += 1
        n["formations_designees"] += len(designes)
        for forme, f in (("actuel", actuel), ("distinctif", distinctif), ("refus", refus)):
            noms = {i: f(i, designes, par_id) for i in designes}
            refuses = [i for i, v in noms.items() if v is None]
            n[f"formations_au_nom_refuse|{forme}"] += len(refuses)
            noms = {i: v for i, v in noms.items() if v is not None}
            longueurs[forme] += [len(v) for v in noms.values()]
            par_nom = Counter(ch.norme(v) for v in noms.values())
            doubles = [(i, v) for i, v in noms.items() if par_nom[ch.norme(v)] > 1]
            if doubles:
                n[f"reponses_avec_nom_ambigu|{forme}"] += 1
                n[f"formations_au_nom_ambigu|{forme}"] += len(doubles)
                if len(ambigus[forme]) < 15:
                    ambigus[forme].append({"version": x.get("version"), "conv": x.get("id"), "tour": x.get("turn"),
                                           "noms": doubles})
            n[f"noms_differents_du_court|{forme}"] += sum(
                1 for i, v in noms.items() if v != ch.nom_court(par_id[i]))
    out = {"comptes": dict(n),
           "longueur": {k: {"mediane": st.median(v), "p90": sorted(v)[int(0.9 * len(v))], "max": max(v)}
                        for k, v in longueurs.items() if v},
           "ambigus": ambigus}
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("comptes", "longueur")}, ensure_ascii=False, indent=1))
    for forme, xs in ambigus.items():
        for a in xs[:6]:
            print(forme, a["conv"], a["tour"], [v for _, v in a["noms"]][:4])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
