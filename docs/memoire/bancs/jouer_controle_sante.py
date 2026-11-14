#!/usr/bin/env python3
"""PAYANT, sur go de Jarvis seulement : le témoin figé santé 2 (`sante_valeurs_temoin2.jsonl`, sha dedbb4147a9f, écrit le
14/11 avant toute mesure) joué UNE fois sur le contrôle par le modèle (CONTRAT-memoire v1.6, section 7 ;
`src/api/memoire_sante.controler`). Un appel par valeur, comme un tour qui en porte une. Plafond dur : 0,05 USD (arrêt
dès qu'il est atteint). Rend les chiffres bruts : modèle seul, et lexique puis modèle (la règle de la prod).

Clé : `MISTRAL_API_KEY` seule, par `_cle_mistral` (jamais le `.env` entier). Sortie : `results/memoire/<date>_controle_sante_temoin2/`.
Usage : python docs/memoire/bancs/jouer_controle_sante.py --go
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
BANC = Path(__file__).with_name("sante_valeurs_temoin2.jsonl")
SHA = "dedbb4147a9f"
PLAFOND = 0.05


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true", help="le go de Jarvis est donné (appels payants)")
    a = ap.parse_args()
    octets = BANC.read_bytes()
    if hashlib.sha256(octets).hexdigest()[:12] != SHA:
        raise SystemExit("témoin modifié : ce n'est plus le témoin figé")
    if not a.go:
        raise SystemExit("payant : relancer avec --go, sur le go de Jarvis")
    from src.eval.multiversion.versions.v2 import _cle_mistral
    os.environ["MISTRAL_API_KEY"] = _cle_mistral()
    from src.api.memoire_sante import controler, touche_la_sante
    cas = [json.loads(l) for l in octets.decode("utf-8").splitlines() if l.strip()]
    sortie, total = [], 0.0
    for c in cas:
        if total >= PLAFOND:
            print(f"plafond de {PLAFOND} USD atteint : arrêt")
            break
        (refus,), cout = controler([c["valeur"]])
        total += cout
        sortie.append({**c, "lexique": touche_la_sante(c["valeur"]), "modele": refus, "cout_usd": cout})
    jour = dt.date.today().isoformat()
    dossier = RACINE / f"results/memoire/{jour}_controle_sante_temoin2"
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultats.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def compte(cle):
        e = [x for x in sortie if x["attendu"] == "ecarter"]
        g = [x for x in sortie if x["attendu"] == "garder"]
        return sum(cle(x) for x in e), len(e), sum(cle(x) for x in g), len(g)

    lignes = [f"# Témoin santé 2 sur le contrôle par le modèle ({jour})", "",
              f"Témoin figé {SHA}, {len(sortie)} valeurs jouées sur {len(cas)}, un appel par valeur, coût {total:.6f} USD.", "",
              "| Règle | Écartées à raison | Gardées écartées à tort |", "|---|---|---|"]
    for nom, cle in (("lexique seul", lambda x: x["lexique"]), ("modèle seul", lambda x: x["modele"]),
                     ("lexique puis modèle (prod)", lambda x: x["lexique"] or x["modele"])):
        r, ne, t, ng = compte(cle)
        lignes.append(f"| {nom} | {r} sur {ne} | {t} sur {ng} |")
    manques = [x["id"] for x in sortie if x["attendu"] == "ecarter" and not (x["lexique"] or x["modele"])]
    a_tort = [x["id"] for x in sortie if x["attendu"] == "garder" and (x["lexique"] or x["modele"])]
    modele = [f'{x["id"]} ({x["valeur"]})' for x in sortie if (x["attendu"] == "ecarter") != x["modele"]]
    lignes += ["", "Manqués (lexique puis modèle) : " + (", ".join(manques) or "aucun"),
               "Écartés à tort : " + (", ".join(a_tort) or "aucun"),
               "Écarts du modèle seul : " + (", ".join(modele) or "aucun")]
    (dossier / "RAPPORT.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
