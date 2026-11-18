"""V3b couche 1 : où sont les fiches Parcoursup rattachées, par rapport au lieu de l'action Onisep (demande de Jarvis du
18/11, après R-30 : une fiche ne s'enrichit avec les données d'une action que si elle est au lieu de cette action).

Trois positions par fiche : coordonnées Onisep du lieu, coordonnées du catalogue Parcoursup 2026 (`etab_gps`), et
l'adresse Onisep du lieu géocodée par la Géoplateforme IGN (Base Adresse Nationale), brut
`geocodage_lieux_rattaches_2026-11-18.json`. Le géocodage est le témoin indépendant : mesure du 18/11, les coordonnées
Onisep d'emlyon (144 avenue Jean Jaurès, Lyon 7e) sont à 9,1 km de leur propre adresse, et le catalogue donne souvent un
seul point par établissement (Excelia Tours : trois fiches au même point, à 1,6 km de l'adresse).

Classes, lues sans décision : `pres_onisep` (≤ 300 m des coordonnées Onisep), `pres_adresse` (≤ 300 m de l'adresse
géocodée), `moins_1km`, puis au-delà d'un km : `meme_commune` (commune du catalogue = commune Onisep, accents ignorés) ou
`autre_commune`. Plus la modalité du catalogue (`amg`) « entièrement à distance ». Les décisions sont dans
`relire_rattachements.py` (`HORS_LIEU`). Lecture seule. Sortie : `mesure_lieux_fiches.json`.
"""
from __future__ import annotations

import csv
import json
import math
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
from communs import BRUTS, lire_csv  # noqa: E402


def dist(a: tuple[float, float], b: tuple[float, float]) -> int:
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return round(2 * 6371000 * math.asin(math.sqrt(h)))


def sans_accent(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def main() -> None:
    onisep = {(r["Action de Formation (AF) identifiant Onisep"], r["ENS code UAI"].strip()): r for r in lire_csv("actions")}
    geo = json.loads((BRUTS / "geocodage_lieux_rattaches_2026-11-18.json").read_text(encoding="utf-8"))["lieux"]
    with open(DEPOT / "data/raw/cartographie_parcoursup_2026.csv", encoding="utf-8-sig", newline="") as fh:
        cat = {r["gta"]: r for r in csv.DictReader(fh, delimiter=";")}
    actions = {x["cle"]: x for x in json.loads((DEPOT / "data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    with open(DEPOT / "data/reference/v3b_rattachements.csv", encoding="utf-8") as fh:
        rat = [r for r in csv.DictReader(fh, delimiter=";") if r["statut"] in ("rattache_nomme", "rattache_probable")]
    sortie = []
    for r in rat:
        a = actions[r["cle"]]
        o = onisep[(a["AF"], a["uai"])]
        g = geo[o["ENS code UAI"].strip() + "|" + o["ENS adresse"]]["reponse"]
        on = (float(o["ENS latitude"]), float(o["ENS longitude"]))
        gp = (g["geometry"]["coordinates"][1], g["geometry"]["coordinates"][0]) if g else None
        for f in (r["fiches"] + " " + r.get("fiches_hors_lieu", "")).split():
            c = cat[f.split(":")[1]]
            cp = tuple(float(x) for x in c["etab_gps"].split(","))
            d_on, d_adr = dist(on, cp), (dist(gp, cp) if gp else None)
            if d_on <= 300:
                classe = "pres_onisep"
            elif d_adr is not None and d_adr <= 300:
                classe = "pres_adresse"
            elif d_adr is not None and d_adr <= 1000:
                classe = "moins_1km"
            else:
                classe = "meme_commune" if sans_accent(c["commune"]) == sans_accent(o["ENS commune"]) else "autre_commune"
            sortie.append({"cle": r["cle"], "fiche": f, "classe": classe, "distance_onisep_m": d_on,
                           "distance_adresse_m": d_adr, "onisep_vs_adresse_m": dist(on, gp) if gp else None,
                           "geocodage": {"type": g["properties"]["type"], "score": round(g["properties"]["score"], 2)}
                           if g else None,
                           "onisep": f"{o['ENS adresse']}, {o['ENS code postal']} {o['ENS commune']}",
                           "catalogue_commune": c["commune"], "catalogue_nom": c["etab_nom"],
                           "entierement_a_distance": "entièrement à distance" in c["amg"].lower(),
                           "onisep_modalites": o["AF modalités scolarité"]})
    (ICI / "mesure_lieux_fiches.json").write_text(json.dumps({"fiches": sortie}, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    print(json.dumps({"fiches": len(sortie), "classes": dict(Counter(x["classe"] for x in sortie)),
                      "plus_de_300m_onisep": sum(1 for x in sortie if x["distance_onisep_m"] > 300),
                      "autre_commune": [x["fiche"] for x in sortie if x["classe"] == "autre_commune"],
                      "entierement_a_distance": [x["fiche"] for x in sortie if x["entierement_a_distance"]]},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
