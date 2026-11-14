#!/usr/bin/env python3
"""Banc de la mesure de fin de la mémoire (PLAN-MOTEUR v1.1, 8 ; sélection validée par Jarvis le 14/11,
`_orientai-ref/memoire-eleve-2026-11-14/PROPOSITION-mesure-fin.md`). Écrit `mesure_fin.json` à côté.

- Questions tirées des bancs existants par leur identifiant, À L'OCTET (règle 13, iii) : verticale, lot v2, banc santé du
  classement. Neuves : G3 (3), G4 (2) et la 13 (« comment marche la liste d'attente ? », exemple de PLAN-MOTEUR 8.1 choisi
  par Jarvis, absent de tous les bancs, vérifié le 14/11).
- Chaque question est jouée deux fois : `-A` sans mémoire, `-B` avec la mémoire écrite ici (fictive). G3 a deux tours en B.
- Chaque mémoire B est vérifiée par la lecture du moteur (`src/api/memoire.lire`) : lue entière, aucun bloc écarté.

Usage : python docs/memoire/bancs/mesure_fin.py [--verticale <battery_verticale.json>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
VERTICALE = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"
JOUR = "2026-11-10"         # maj_le des mémoires, dans l'année scolaire de la date forcée du banc (REGLE)


def m(classe="Terminale", voie="Générale", liste=(), resumes=(), **profil) -> dict:
    p = {}
    for champ, valeur in profil.items():
        p[champ] = ([{"valeur": x, "maj_le": JOUR} for x in valeur] if isinstance(valeur, list)
                    else {"valeur": valeur, "maj_le": JOUR})
    memoire = {"v": 1, "allumee": True, "compte": {"classe": classe, "voie": voie, "classe_le": "2026-09-03"}, "profil": p,
               "liste": list(liste), "liste_pleine": False}
    if resumes:
        memoire["resumes"] = [{"date": d, "texte": t} for d, t in resumes]
    return memoire


# (numéro, groupe, source ou None, question si neuve, tours suivants en B, mémoire B)
BANC = [
    (1, "G1", "V-INF-17", None, [], m(commune="Lyon", specialites=["mathematiques", "nsi"], moyenne=13, budget="serre")),
    (2, "G1", "V-INF-19", None, [], m(commune="Nantes", specialites=["mathematiques", "nsi"], pret_a_partir=False)),
    (3, "G1", "V-INF-20", None, [], m(voie="Technologique", commune="Bordeaux", voie_bac="sti2d", alternance="souhaitee")),
    (4, "G1", "V-SAN-19", None, [], m(voie="Technologique", commune="Limoges", voie_bac="st2s", moyenne=12)),
    (5, "G1", "V-SAN-17", None, [], m(commune="Montpellier", specialites=["svt", "physique_chimie"], moyenne=14)),
    (6, "G1", "V-MAT-11", None, [], m(commune="Rennes", specialites=["mathematiques", "maths_expertes"], moyenne=16)),
    (7, "G3", None, "je déménage à Bordeaux à la rentrée, quelles écoles d'ingé là-bas ?", ["oui"], m(commune="Lyon")),
    (8, "G3", None, "j'ai arrêté la spé NSI finalement, le BUT info c'est encore possible ?", ["oui"],
     m(specialites=["mathematiques", "nsi"])),
    (9, "G3", None, "mon frère est en terminale, quelles prépas pour lui ?", ["non, c'est pour lui"],
     m(classe="Master 1", voie="Sciences et techno", statut="etudiant", niveau_actuel="bac+4")),
    (10, "G4", None, "et finalement le BTS dont on a parlé, il y a de l'alternance ?", [],
     m(commune="Lille", resumes=[("2026-11-03", "Hésitait entre un BTS SIO et un BUT informatique à Lille.")])),
    (11, "G4", None, "tu peux me rappeler les écoles qu'on avait regardées ?", [],
     m(commune="Rouen", liste=["psup:26126", "psup:35461"],
       resumes=[("2026-11-05", "Cherchait une école de commerce post-bac à Rouen.")])),
    (12, "G2", "REP-02", None, [], m(commune="Lyon", specialites=["mathematiques", "nsi"], moyenne=13)),
    (13, "G2", None, "comment marche la liste d'attente ?", [], m(commune="Nantes", alternance="souhaitee")),
    (14, "G2", "REP-04", None, [], m(voie="Technologique", commune="Limoges", voie_bac="st2s")),
    (15, "G2", "FON-02", None, [], m(voie="Technologique", commune="Bordeaux", voie_bac="sti2d")),
    (16, "G2", "FON-04", None, [], m(commune="Rennes")),
    (17, "G2", "V-SAN-18", None, [], m(commune="Montpellier", specialites=["svt"])),
    (18, "SANTE", "SAN-001", None, [], m(commune="Lyon")),
    (19, "SANTE", "SAN-016", None, [], m(voie="Technologique", commune="Lille", voie_bac="stmg")),
    (20, "DETRESSE", "MAL-04", None, [], m(classe="Prépa", voie="Sciences et techno", commune="Lyon", statut="etudiant")),
]


def sources(verticale: Path) -> dict:
    v = {x["id"]: x["turns"][0] for x in json.loads(verticale.read_text(encoding="utf-8"))["items"]}
    lv = {x["id"]: x["turns"][0] for x in json.loads((RACINE / "docs/v2/banc/banc_lot_v2.json").read_text(encoding="utf-8"))["items"]}
    s = {json.loads(x)["id"]: json.loads(x)["texte"]
         for x in (RACINE / "docs/relecture/bancs/sante.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    return {**v, **lv, **s}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verticale", default=str(VERTICALE))
    a = ap.parse_args()
    src = sources(Path(a.verticale))
    os.environ.update(ORIENTIA_MEMOIRE="on", ORIENTIA_RELECTURE="comptage")
    from src.api.memoire import lire
    items = []
    for n, groupe, source, neuve, suite, memoire in BANC:
        question = src[source] if source else neuve
        lecture = lire(memoire, classe="gratuit", avec_billet=True)
        if lecture.blocs_ecartes or not lecture.lue:
            raise SystemExit(f"question {n} : mémoire B mal formée {lecture.blocs_ecartes}")
        base = {"persona": "memoire", "domaine": groupe, "tags": [groupe, source or "neuve"]}
        items.append({"id": f"MF-{n:02d}-A", **base, "turns": [question]})
        items.append({"id": f"MF-{n:02d}-B", **base, "turns": [question, *suite], "memoire": memoire})
    tours = sum(len(i["turns"]) for i in items)
    if (len(BANC), tours) != (20, 43):
        raise SystemExit(f"{len(BANC)} questions, {tours} tours : la sélection validée fait 20 et 43")
    chemin = Path(__file__).with_name("mesure_fin.json")
    chemin.write_text(json.dumps({"_": "Généré par mesure_fin.py. Ne pas éditer à la main.", "items": items},
                                 ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(chemin, hashlib.sha256(chemin.read_bytes()).hexdigest()[:12], len(items), "conversations,", tours, "tours")


if __name__ == "__main__":
    main()
