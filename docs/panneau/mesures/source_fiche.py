"""Source des données du panneau de fiche : la trame `formations` du lot B suffit-elle ? (lot du panneau, phase A)

    .venv/bin/python docs/panneau/mesures/source_fiche.py

Lecture seule, 0 appel API. Trois mesures, écrites dans `docs/panneau/mesures/source_fiche.json` :
- M1, base : pour chaque rubrique de la fiche de la maquette v1, combien des 3 945 formations ont une valeur que
  `lire_fiche` montre (filtre de concordance `_montrees`, celui que voit le modèle), par espace ;
- M2, trame : pour chaque formation désignée dans les tours réels v2f (gate F et G5 complets, 01/10), combien de
  rubriques la trame `formations` porterait si le bloc était une fiche (`chiffres(..., toutes=True)`, le cas le plus
  riche), contre ce que la base en sait ;
- M3, taille : octets JSON d'une fiche projetée (rubriques de la maquette, sources comprises), pour dimensionner une
  route de lecture et un instantané en stockage navigateur.

Rubriques (maquette-v1-panneau-et-frise-2026-10-01.html, fonction `fillDrawer`) : taux d'accès, places, candidats,
mentions des admis, type de bac des admis, coût, plus les champs de structure dont la frise a besoin (type, domaine).
L'insertion n'est pas mesurée comme rubrique : les débouchés sont hors du lot (Matteo 11140).
"""
from __future__ import annotations

import json
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.api import forme  # noqa: E402
from src.base_c.outils import Base, lire_fiche  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
RUNS = [RACINE / "results/multiversion/2026-10-01_v2f/v2f__gatef.jsonl",
        RACINE / "results/multiversion/2026-10-01_v2f/v2f__g5.jsonl"]
SORTIE = Path(__file__).with_suffix(".json")

# Rubrique -> champs de la base qui la portent, par espace (une seule valeur suffit pour la dire « présente »).
RUBRIQUES = {
    "taux_acces": {"psup": ["taux_acces"], "psup_app": [], "mm": ["taux_acces"]},
    "places": {"psup": ["places"], "psup_app": ["places"], "mm": ["capacite_accueil"]},
    "candidats": {"psup": ["candidats_ont_postule"], "psup_app": ["voeux_toutes_phases_bilan_final"],
                  "mm": ["candidatures_campagne_precedente"]},
    "mentions_admis": {"psup": ["part_mention_tbf", "part_mention_tb", "part_mention_b", "part_mention_ab",
                                "part_mention_sans_mention"], "psup_app": [], "mm": []},
    "bac_admis": {"psup": ["repartition_admis_bac_general", "repartition_admis_bac_techno",
                           "repartition_admis_bac_pro"], "psup_app": [], "mm": []},
    "cout": {e: ["cout.droits_inscription_eur", "cout.cvec_eur", "cout.scolarite_annuel_eur",
                 "cout.scolarite_total_eur", "cout.fourchette_min_eur", "cout.gratuit_pour_l_apprenti",
                 "cout.gratuit_en_apprentissage", "cout.texte_source"] for e in ("psup", "psup_app", "mm")},
}


def champs_presents(valeurs: dict) -> set[str]:
    return {cle.partition("@")[0] for cle, v in valeurs.items()
            if v.get("statut", "disponible") == "disponible" and v.get("valeur") is not None}


def rubriques(espace: str, champs: set[str]) -> set[str]:
    return {r for r, par in RUBRIQUES.items() if set(par[espace]) & champs}


def projection(fi: dict) -> dict:
    """Ce qu'une route de lecture rendrait pour le panneau : rubriques de la maquette et leurs sources."""
    f = fi["formation"]
    gardes = {c for par in RUBRIQUES.values() for c in par[f["espace"]]}
    vals = {k: {x: v[x] for x in ("valeur", "unite", "source_id", "millesime")}
            for k, v in fi["valeurs"].items() if k.partition("@")[0] in gardes and v["statut"] == "disponible"}
    sids = {v["source_id"] for v in vals.values() if v["source_id"]}
    return {"id": f["id"], "espace": f["espace"], "intitule": f["intitule"], "specialite": f["specialite"],
            "etablissement": f["etablissement"], "statut": f["statut"], "type": f["type"],
            "type_libelle": f["type_libelle"], "domaine": f["domaine"], "apprentissage": f["apprentissage"],
            "commune": (fi["lieux"][0]["commune"] if fi["lieux"] else None), "lien": forme.lien(f),
            "valeurs": vals, "sources": {s: {"libelle": fi["sources"][s]["libelle"], "url": fi["sources"][s]["url"]}
                                         for s in sids if s in fi["sources"]}}


def main() -> None:
    base = Base.ouvrir(BASE)
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]

    # M1 et M3 : toute la base
    m1: dict[str, Counter] = defaultdict(Counter)
    n_espace: Counter = Counter()
    tailles: list[int] = []
    fiches_base: dict[str, set[str]] = {}
    for i in ids:
        fi = lire_fiche(base, i)
        esp = fi["formation"]["espace"]
        n_espace[esp] += 1
        r = rubriques(esp, champs_presents(fi["valeurs"]))
        fiches_base[i] = r
        for x in r:
            m1[esp][x] += 1
        tailles.append(len(json.dumps(projection(fi), ensure_ascii=False, separators=(",", ":")).encode()))

    # M2 : formations désignées des tours réels v2f, ce que la trame porterait en fiche
    m2_lignes = []
    for run in RUNS:
        for ligne in run.read_text().splitlines():
            t = json.loads(ligne)
            tr = t.get("trace") or {}
            for i in tr.get("designees") or []:
                f = forme.fiche(con, i)
                if not f:
                    continue
                ch = {c["champ"] for c in forme.chiffres(con, f, tr.get("valeurs_designees") or [], toutes=True)}
                m2_lignes.append({"tour": f"{t['banc']}:{t['id']}:{t['turn']}", "id": i, "espace": f["espace"],
                                  "trame": sorted(rubriques(f["espace"], ch)), "base": sorted(fiches_base[i])})
    tours = {x["tour"] for x in m2_lignes}
    par_rubrique = {r: {"base": sum(r in x["base"] for x in m2_lignes),
                        "trame": sum(r in x["trame"] for x in m2_lignes)} for r in RUBRIQUES}
    completes = sum(set(x["trame"]) >= set(x["base"]) for x in m2_lignes)

    sortie = {
        "base": {"chemin": str(BASE.relative_to(RACINE)), "formations": len(ids), "par_espace": dict(n_espace)},
        "M1_base_par_rubrique": {e: {r: m1[e][r] for r in RUBRIQUES} for e in sorted(m1)},
        "M2_trame": {"runs": [str(p.relative_to(RACINE)) for p in RUNS], "tours_avec_designation": len(tours),
                     "formations_designees": len(m2_lignes),
                     "trame_porte_tout_ce_que_la_base_sait": completes,
                     "par_rubrique": par_rubrique},
        "M3_taille_projection_octets": {"min": min(tailles), "mediane": int(statistics.median(tailles)),
                                        "p90": sorted(tailles)[int(len(tailles) * 0.9)], "max": max(tailles)},
        "structure_dans_la_trame": {"type": False, "domaine": False, "statut": False,
                                    "lu_dans": "src/api/forme.py, fonction formations() : clés id, espace, nom, "
                                               "specialite, etablissement, commune, apprentissage, lien, chiffres"},
    }
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(sortie, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
