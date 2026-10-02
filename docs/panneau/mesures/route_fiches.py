"""La route des fiches sur la vraie base (lot du panneau, palier 1) : contrôle des chiffres, taille, durée.

    .venv/bin/python docs/panneau/mesures/route_fiches.py

Lecture seule, 0 appel API. Rejoue `src/api/fiches.lire` (le code de la route) sur les 3 945 formations de la base C,
par paquets de 50 (le plafond de la route), et écrit `docs/panneau/mesures/route_fiches.json` :
- G-P2 sur la vraie base : chaque chiffre rendu est confronté à la table `valeur` (id, champ, session, valeur,
  source), sans passer par le code de la route ; zéro chiffre contrôlé serait un écart ;
- G-P5 : aucune clé d'insertion ni mot de débouché dans les réponses, sur les formations qui ont une insertion ;
- concordance : aucun chiffre rendu qu'une règle de la table `champ` interdit de montrer ;
- taille JSON d'un paquet de 50 et durée de lecture en processus (le réseau Vercel puis Railway n'est pas mesuré ici).
"""
from __future__ import annotations

import json
import os
import sqlite3
import statistics
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
os.environ.pop("ORIENTIA_SABOTAGE_PROD", None)

from src.api import fiches  # noqa: E402
from src.base_c import montre_au_modele  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
SORTIE = Path(__file__).with_suffix(".json")
INTERDITS = ("insertion", "emploi", "poursuite", "salaire", "insersup")


def main() -> None:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True, check_same_thread=False)
    regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ"))
    ids = [r[0] for r in con.execute("SELECT id FROM formation ORDER BY id")]
    avec_insertion = {r[0] for r in con.execute("SELECT DISTINCT id FROM insertion_ligne")}
    ecarts, interdits, hors_regle, n_chiffres, n_fiches = [], [], [], 0, 0
    tailles, durees = [], []
    par_rubrique: dict[str, int] = {}
    for k in range(0, len(ids), fiches.MAX_IDS):
        paquet = ids[k:k + fiches.MAX_IDS]
        t0 = time.perf_counter()
        corps = fiches.lire(con, paquet)
        durees.append((time.perf_counter() - t0) * 1000)
        texte = json.dumps(corps, ensure_ascii=False, separators=(",", ":"))
        tailles.append(len(texte.encode()))
        assert not corps["inconnus"]
        for f in corps["fiches"]:
            n_fiches += 1
            if f["id"] in avec_insertion and any(m in json.dumps(f, ensure_ascii=False).lower() for m in INTERDITS):
                interdits.append(f["id"])
            for rub, r in f["rubriques"].items():
                par_rubrique[rub] = par_rubrique.get(rub, 0) + 1
                for c in (r if isinstance(r, list) else [r]):
                    n_chiffres += 1
                    session = c["session"] or "-"
                    if not montre_au_modele(regles.get(c["champ"], "0"), f["espace"], session):
                        hors_regle.append(f"{f['id']} {c['champ']}@{session}")
                    lignes = con.execute("SELECT valeur_num, valeur_texte, source_id FROM valeur WHERE id = ? AND "
                                         "champ = ? AND session = ? AND statut = 'disponible'",
                                         (f["id"], c["champ"], session)).fetchall()
                    if not any((num if num is not None else txt) == c["valeur"] and sid == c["source"]["id"]
                               for num, txt, sid in lignes):
                        ecarts.append(f"{f['id']} {c['champ']}@{session}")
    sortie = {
        "base": {"chemin": str(BASE.relative_to(RACINE)), "formations": len(ids)},
        "fiches_rendues": n_fiches, "chiffres_controles": n_chiffres,
        "G_P2_ecarts": len(ecarts), "G_P2_exemples": ecarts[:10],
        "concordance_hors_regle": len(hors_regle), "concordance_exemples": hors_regle[:10],
        "G_P5_formations_avec_insertion": len(avec_insertion), "G_P5_reponses_avec_debouches": len(interdits),
        "fiches_par_rubrique": dict(sorted(par_rubrique.items())),
        "paquet_de_50": {"octets_mediane": int(statistics.median(tailles)), "octets_max": max(tailles),
                         "ms_mediane": round(statistics.median(durees), 1), "ms_max": round(max(durees), 1),
                         "paquets": len(tailles)},
    }
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(sortie, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
