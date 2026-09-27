"""Contrôle du gate G6 contre le corpus (CONTRAT-etape6 v1.1, section 6 bis). Lecture seule, aucun appel d'API.

    python3 docs/cerveau/etape6/gate_g6/verifie_g6.py                     # 0 erreur attendue, code 0
    python3 docs/cerveau/etape6/gate_g6/verifie_g6.py --sabotage extrait  # un extrait altéré : code 1 attendu

Vérifie, question par question :
- chaque section attendue existe dans `data/procedures/sections.jsonl` ;
- chaque fait attendu est un extrait mot pour mot de la section qu'il cite, avec au moins une forme acceptée ;
- chaque fait interdit a un motif qui compile et un `contredit_par` mot pour mot dans sa section ;
- famille « corpus », « statut », « multi_tour » : au moins un fait et une section ;
  « hors_corpus » : aucun fait, aucune section ; « non_publie » : aucun fait ;
- famille « statut » : le statut attendu est celui des sections qui portent les faits ;
- aucune question n'est identique à une question des bancs (le contrôle est dans `mesures/inventaire_etape6.py`).
Leviers de sabotage (règle 9) : `extrait` (un extrait altéré d'un caractère), `section` (une section attendue
inconnue), `statut` (statut attendu inversé). Chacun doit faire échouer le contrôle.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
GATE = ICI / "questions_g6.json"
SECTIONS = RACINE / "data/procedures/sections.jsonl"


def controler(gate: dict, sections: dict) -> list[str]:
    err = []
    qs = gate["questions"]
    if not qs:
        return ["gate vide"]
    for q in qs:
        a, fam, qid = q["attendu"], q["famille"], q["id"]
        for s in a["sections"]:
            if s not in sections:
                err.append(f"{qid} : section inconnue {s}")
        for f in a["faits"]:
            s = sections.get(f["section_id"])
            if s is None:
                err.append(f"{qid} {f['id']} : section inconnue {f['section_id']}")
            elif f["extrait"] not in s["texte"]:
                err.append(f"{qid} {f['id']} : extrait absent de {f['section_id']}")
            if not f["forme_acceptee"]:
                err.append(f"{qid} {f['id']} : aucune forme acceptée")
        for i in a["interdits"]:
            try:
                re.compile(i["motif"])
            except re.error as e:
                err.append(f"{qid} {i['id']} : motif invalide ({e})")
            s = sections.get(i["section_id"])
            if s is None or i["contredit_par"] not in s["texte"]:
                err.append(f"{qid} {i['id']} : contredit_par absent de {i['section_id']}")
        if fam in ("corpus", "statut", "multi_tour") and (not a["faits"] or not a["sections"]):
            err.append(f"{qid} : famille {fam} sans fait ou sans section")
        if fam == "hors_corpus" and (a["faits"] or a["sections"]):
            err.append(f"{qid} : hors corpus avec des faits ou des sections")
        if fam == "non_publie" and a["faits"]:
            err.append(f"{qid} : non publié avec des faits attendus")
        if fam == "statut":
            attendu = (a.get("statut") or {}).get("statut")
            portes = {sections[f["section_id"]]["statut"] for f in a["faits"] if f["section_id"] in sections}
            if attendu is None or portes != {attendu}:
                err.append(f"{qid} : statut attendu {attendu} contre sections {sorted(portes)}")
    return err


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sabotage", choices=("extrait", "section", "statut"))
    args = ap.parse_args()
    octets = GATE.read_bytes()
    gate = json.loads(octets)
    sections = {s["id"]: s for s in map(json.loads, SECTIONS.read_text(encoding="utf-8").splitlines()) if s}
    if args.sabotage:
        gate = copy.deepcopy(gate)
        q = next(q for q in gate["questions"] if q["attendu"]["faits"] and q["famille"] == "statut")
        if args.sabotage == "extrait":
            q["attendu"]["faits"][0]["extrait"] += "x"
        elif args.sabotage == "section":
            q["attendu"]["sections"].append("section-inexistante-01")
        else:
            q["attendu"]["statut"]["statut"] = "abroge"
    err = controler(gate, sections)
    faits = sum(len(q["attendu"]["faits"]) for q in gate["questions"])
    interdits = sum(len(q["attendu"]["interdits"]) for q in gate["questions"])
    print(f"{len(gate['questions'])} questions, {faits} faits attendus, {interdits} faits interdits, "
          f"{len(err)} erreur(s) ; sha256 du gate {hashlib.sha256(octets).hexdigest()}")
    for e in err:
        print("  -", e)
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
