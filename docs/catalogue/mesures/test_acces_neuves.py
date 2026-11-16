"""Vague 1, répétition sur le catalogue 2026 : test d'accès gratuit des formations neuves (METHODE, règle 1).

Pour un échantillon de formations neuves de chaque type, chaque outil d'accès et des formulations d'élève : la fiche
neuve sort-elle, à quel rang ; `lire_fiche` dit-il pourquoi ses chiffres de 2025 manquent ? Outils construits comme le
serveur v2w (`src/api/v2.py`, `Outils(...)` puis métiers v0.6, lot v2, périmètre). Aucun modèle, aucun réseau.

Échantillon : pour chaque type, les 3 premières neuves par identifiant (déterministe, aucun tirage à la main), et, en
témoin, les 3 premières anciennes (présentes en 2025) du même type : une case rouge sur les deux est une limite de
l'outil ou de la formulation, pas un défaut des neuves.
Formulations : l'intitulé complet ; le nom court (intitulé sans le préfixe de type) ; « c'est quoi X » ; « X ça mène où ».
Chaque recherche porte la commune de la formation, comme un élève la dirait (premier essai du 16/11 sans commune : une
formation présente en dizaines d'exemplaires presque identiques, un BTS par exemple, ne sortait pas de la liste).
Une case est verte si la fiche sort (rang renvoyé), rouge sinon.

Usage : PYTHONPATH=. ORIENTIA_V2_VERSION=v2w ORIENTIA_CATALOGUE=2026 ORIENTIA_CATALOGUE_DIR=<dir> \
        python docs/catalogue/mesures/test_acces_neuves.py <base.sqlite> <ids.json>
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent


def rang(texte: str, id_: str) -> int | None:
    ids = re.findall(r"((?:psup|psup_app|mm|univ):[A-Za-z0-9]+)", texte)
    vus = list(dict.fromkeys(ids))
    return vus.index(id_) + 1 if id_ in vus else None


def nom_court(intitule: str) -> str:
    parties = [p.strip() for p in intitule.split(" - ") if p.strip()]
    return " - ".join(parties[1:]) if len(parties) > 1 else intitule


def main(base: Path, ids_json: Path) -> dict:
    from src.v2.outils import Outils
    ids = json.loads(ids_json.read_text(encoding="utf-8"))
    neuves = {f"psup:{g}" for g in ids["ids_neuves"]["psup"]} | {f"psup_app:{g}" for g in ids["ids_neuves"]["app"]}
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    par_type, temoins = defaultdict(list), defaultdict(list)
    commune = dict(con.execute("SELECT id, commune FROM lieu WHERE rang = 1"))
    for fid, typ, intitule in con.execute("SELECT id, type, intitule FROM formation WHERE espace IN ('psup', 'psup_app') "
                                          "ORDER BY id"):
        cible = par_type if fid in neuves else temoins
        if len(cible[typ]) < 3:
            cible[typ].append((fid, intitule))
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    lignes = []
    for groupe, typ, fid, intitule in sorted([("neuve", t, f, i) for t, v in par_type.items() for f, i in v]
                                             + [("temoin", t, f, i) for t, v in temoins.items() if t in par_type
                                                for f, i in v]):
        court = nom_court(intitule)
        formulations = {"intitulé complet": intitule, "nom court": court,
                        "c'est quoi X": f"c'est quoi {court}", "X ça mène où": f"{court} ça mène où"}
        for nom_f, texte in formulations.items():
            try:
                r = o.executer("trouver_formation", {"texte": texte[:200], "commune": commune.get(fid)})
                lignes.append({"groupe": groupe, "id": fid, "type": typ, "outil": "trouver_formation",
                               "formulation": nom_f, "rang": rang(r.texte, fid)})
            except Exception as e:  # noqa: BLE001 - un refus d'outil est une case rouge, pas un plantage
                lignes.append({"groupe": groupe, "id": fid, "type": typ, "outil": "trouver_formation",
                               "formulation": nom_f, "rang": None, "erreur": f"{type(e).__name__}: {e}"[:160]})
        mot = max(re.findall(r"[A-Za-zÀ-ÿ]{5,}", court) or [court], key=len)
        try:
            r = o.executer("chercher_formations", {"intitule_contient": mot, "communes": [commune.get(fid)]})
            lignes.append({"groupe": groupe, "id": fid, "type": typ, "outil": "chercher_formations",
                           "formulation": f"mot « {mot} »", "rang": rang(r.texte, fid)})
        except Exception as e:  # noqa: BLE001
            lignes.append({"groupe": groupe, "id": fid, "type": typ, "outil": "chercher_formations",
                           "formulation": f"mot « {mot} »", "rang": None, "erreur": f"{type(e).__name__}: {e}"[:160]})
        r = o.executer("lire_fiche", {"id": fid, "detail": True})
        lignes.append({"groupe": groupe, "id": fid, "type": typ, "outil": "lire_fiche", "formulation": "id",
                       "rang": 1 if fid in r.texte else None,
                       "raison_nouvelle": "nouvelle au catalogue" in r.texte, "extrait": r.texte[:300]})
    c = Counter((li["groupe"], li["outil"], li["rang"] is not None) for li in lignes)
    return {"base": str(base), "echantillon": {t: [f for f, _ in v] for t, v in par_type.items()}, "lignes": lignes,
            "comptes": {f"{g}:{o_}:{'vert' if ok else 'rouge'}": n for (g, o_, ok), n in sorted(c.items())}}


if __name__ == "__main__":
    r = main(Path(sys.argv[1]), Path(sys.argv[2]))
    (ICI / "test_acces_neuves.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(r["comptes"], ensure_ascii=False))
    for li in r["lignes"]:
        if li["groupe"] == "neuve" and (li["rang"] is None or (li["outil"] == "lire_fiche"
                                                                and not li.get("raison_nouvelle"))):
            print("ROUGE", li["type"], li["id"], li["outil"], li["formulation"], li.get("erreur", "")[:100],
                  "" if li["outil"] != "lire_fiche" else f"raison={li.get('raison_nouvelle')}")
