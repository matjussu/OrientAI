"""Liste des rattachements exploratoires masters x InserSup, et l'échantillon de contrôle de l'étape 2.

    .venv/bin/python docs/debouches/mesures/masters_exploratoire.py

Lecture seule, 0 appel. Même règle que `contrat.py` (C4, master) : (Paysage de l'établissement MonMaster, mention
normée) égal à (Paysage, libellé normé) d'une ligne InserSup « Master LMD », agrégats « Tout... » exclus ; une seule
ligne gardée par master, celle de la promotion la plus récente (ordre de `src/collect/insertion.py`, `ORDRE_PROMOS`).

Écrit, à côté de ce fichier :
- `masters_exploratoire.csv` : les 480 masters de la base, rattachés ou non (colonne `statut`) ;
- `masters_echantillon_50.csv` : 50 masters rattachés tirés au hasard, graine écrite ci-dessous (règle 7.1 du
  contrat : personne ne choisit les cas relus).

Ce n'est PAS une règle validée : c'est la matière du contrôle des 50 rattachements.
"""
from __future__ import annotations

import csv
import json
import random
import re
import sqlite3
import unicodedata
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
ICI = Path(__file__).parent
ORDRE_PROMOS = ("2024", "2023,2024", "2023", "2022,2023")   # copie de src/collect/insertion.py, l.32
GRAINE = 20261002
TAILLE = 50


def norme(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def main() -> None:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    rang = {p: i for i, p in enumerate(ORDRE_PROMOS)}
    idx: dict[tuple, dict] = {}
    with (RACINE / "data/raw/insersup_diplomes_ensemble_2023_2024.csv").open(encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["type_diplome_long"] != "Master LMD" or r["libelle_diplome"].startswith("Tout"):
                continue
            if r["promo"] not in rang:
                continue
            for p in {r["id_paysage"], r["id_paysage_actuel"]} - {""}:
                cle = (p, norme(r["libelle_diplome"]))
                if cle not in idx or rang[r["promo"]] < rang[idx[cle]["promo"]]:
                    idx[cle] = r
    brut = {str(r["ifc"]): r for r in json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))}
    lignes = []
    for fid, ifc, intitule, etab, uai in con.execute(
            "SELECT id, identifiant_source, intitule, etablissement, uai FROM formation WHERE espace = 'mm' ORDER BY id"):
        m = brut.get(ifc) or {}
        trouve = None
        for p in (m.get("id_paysage"), m.get("id_paysage_actuel")):
            if p and (p, norme(m.get("mention"))) in idx:
                trouve = idx[(p, norme(m.get("mention")))]
                break
        lignes.append({
            "formation_id": fid, "ifc": ifc, "intitule": intitule, "etablissement": etab, "uai": uai,
            "mm_id_paysage": m.get("id_paysage"), "mm_mention": m.get("mention"), "mm_parcours": m.get("parcours"),
            "statut": "rattache_exploratoire" if trouve else "non_rattache",
            "insersup_diplome": trouve and trouve["diplome"], "insersup_libelle": trouve and trouve["libelle_diplome"],
            "insersup_etablissement": trouve and trouve["uo_lib"], "insersup_uai": trouve and trouve["etablissement"],
            "insersup_id_paysage": trouve and trouve["id_paysage"], "insersup_promo": trouve and trouve["promo"],
            "insersup_discipline": trouve and trouve["discipli_lib"],
            "insersup_nb_sortants_12": trouve and trouve["nb_sortants_12"],
            "insersup_tx_emploi_sal_fr_12": trouve and trouve["tx_sortants_en_emploi_sal_fr_12"],
        })
    champs = list(lignes[0])
    with (ICI / "masters_exploratoire.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs)
        w.writeheader()
        w.writerows(lignes)
    rattaches = [x for x in lignes if x["statut"] == "rattache_exploratoire"]
    echantillon = sorted(random.Random(GRAINE).sample(rattaches, TAILLE), key=lambda x: x["formation_id"])
    with (ICI / "masters_echantillon_50.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=champs)
        w.writeheader()
        w.writerows(echantillon)
    print(f"{len(lignes)} masters, {len(rattaches)} rattachés (exploratoire), échantillon {TAILLE}, graine {GRAINE}")


if __name__ == "__main__":
    main()
