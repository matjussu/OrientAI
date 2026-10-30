"""Lot Dauphine, R0 : test d'accès gratuit, avant le code des outils (règle de couverture du 08/10, décision 11897).

Pour chaque type neuf (L2, L3, M2 national, M1 grade master d'établissement), chaque outil d'accès et chaque formulation
d'élève : la fiche attendue sort-elle, à quel rang ? Outils construits comme le serveur v2s (src/api/v2.py:466-472).
Aucun modèle, aucun réseau. Charge la base complète : passe par le tour.
Usage : PYTHONPATH=. python scripts/universites/r0_test_acces.py <base.sqlite> <sortie.json>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from src.v2.outils import Outils

# Fiche attendue -> (type, nom complet, nom court d'élève). Ids relevés le 30/10 par script (sha de l'URL, id_fiche).
CAS = {
    "univ:df136697919": ("L2 grade licence", "Mathématiques-Informatique 2e année de licence Dauphine", "L2 MIDO Dauphine"),
    "univ:d5f50495be4": ("L3 grade licence", "MIAGE 3e année de licence Dauphine", "L3 MIAGE Dauphine"),
    "univ:d7ed030ed84": ("M2 national", "Intelligence Artificielle, Systèmes, Données 2e année de master Dauphine",
                         "master IASD Dauphine"),
    "univ:d4dd8ad0ceb": ("M1 grade master", "Finance 1re année de master Dauphine", "master Finance Dauphine"),
}


def formulations(complet: str, court: str) -> dict[str, str]:
    nu = court.removesuffix(" Dauphine")
    return {"intitulé complet": complet, "nom court": court, "c'est quoi X": f"c'est quoi le {nu} de Dauphine",
            "X ça mène où": f"{nu} Dauphine ça mène où"}


def rang(texte: str, id_: str) -> int | None:
    ids = re.findall(r"\[(?:\[)?((?:psup|psup_app|mm|univ):[A-Za-z0-9]+)", texte)
    return ids.index(id_) + 1 if id_ in ids else None


def main() -> None:
    base, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_perimetre()
    lignes = []
    for id_, (type_, complet, court) in CAS.items():
        for nom_f, texte in formulations(complet, court).items():
            appels = {"trouver_formation": {"texte": texte},
                      "chercher_formations": {"intitule_contient": court.removesuffix(" Dauphine").split()[-1]},
                      "chercher_masters": {"mention_contient": court.removesuffix(" Dauphine").split()[-1]}}
            for outil, args in appels.items():
                if outil != "trouver_formation" and nom_f != "nom court":
                    continue                 # les recherches à critères ne prennent pas une phrase d'élève
                try:
                    r = o.executer(outil, args)
                    lignes.append({"id": id_, "type": type_, "outil": outil, "formulation": nom_f, "args": args,
                                   "rang": rang(r.texte, id_), "extrait": r.texte[:200]})
                except Exception as e:  # noqa: BLE001 - un refus d'outil est une case rouge, pas un plantage
                    lignes.append({"id": id_, "type": type_, "outil": outil, "formulation": nom_f, "args": args,
                                   "rang": None, "erreur": f"{type(e).__name__}: {e}"[:200]})
        r = o.executer("lire_fiche", {"id": id_, "detail": True})
        lignes.append({"id": id_, "type": type_, "outil": "lire_fiche", "formulation": "id", "args": {"id": id_},
                       "rang": 1 if id_ in r.texte else None, "site": len(re.findall(r"selon l'université", r.texte,
                                                                                    re.I)), "extrait": r.texte[:400]})
    for depart in ("psup:25821", "psup:10001"):
        r = o.executer("suites", {"id": depart})
        lignes.append({"id": depart, "type": "témoin", "outil": "suites", "formulation": "id", "args": {"id": depart},
                       "rang": (r.meta or {}).get("nb"), "extrait": r.texte[:400]})
    sortie.write_text(json.dumps(lignes, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for l in lignes:
        print(f"{l['type']:<18} {l['outil']:<20} {l['formulation']:<16} rang={l['rang']}"
              + (f"  ERREUR {l['erreur'][:90]}" if l.get("erreur") else ""))


if __name__ == "__main__":
    main()
