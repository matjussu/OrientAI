"""Pourquoi les 217 faits `salaire_median_net` de la base sont non diffusés, et ce que donnerait la promo 2022.

Lecture seule. Entrées : la base servie (`data/processed/base_etape_c.sqlite`), le brut InserSup du dépôt
(`data/raw/insersup_diplomes_ensemble_2023_2024.csv`, filtre `_INSERSUP_FILTRE` de `src/collect/sources_officielles.py`),
et un export de l'API InserSup, même filtre mais promos « 2022 » et « 2021,2022 », téléchargé dans le scratchpad le
13/10/2026 (chemin en argument). Usage : python -I docs/v2/mesures/salaires_217.py <promo2022.csv>
"""
import collections
import csv
import sqlite3
import sys

BASE = "data/processed/base_etape_c.sqlite"
BRUT = "data/raw/insersup_diplomes_ensemble_2023_2024.csv"


def lignes(chemin):
    return list(csv.DictReader(open(chemin, encoding="utf-8-sig"), delimiter=";"))


def chiffre(v):
    return v not in (None, "", "nd")


brut = lignes(BRUT)
cols = [c for c in brut[0] if c.startswith("salaire")]
cellules = collections.Counter("chiffre" if chiffre(r[c]) else (r[c] or "vide") for r in brut for c in cols)
print(f"brut 2023-2024 : {len(brut)} lignes, {len(cols)} colonnes de salaire, cellules {dict(cellules)}")
print("promos du brut :", dict(collections.Counter(r["promo"] for r in brut)))

con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
faits = con.execute("SELECT portee, millesime, non_diffuse, valeur_num FROM fait "
                    "WHERE indicateur = 'salaire_median_net'").fetchall()
print(f"base : {len(faits)} faits ; (millesime, non_diffuse, valeur) :",
      dict(collections.Counter((m, n, v) for _, m, n, v in faits)))

p22 = {(r["id_paysage"], r["diplome"]): r for r in lignes(sys.argv[1])}
trouves = [p22.get(tuple(p.split(":", 3)[2:])) for p, *_ in faits]
avec = [r for r in trouves if r and chiffre(r.get("salaire_q2_12"))]
print(f"promo 2022 : ligne trouvée pour {sum(1 for r in trouves if r)} faits sur {len(faits)}, "
      f"médiane à 12 mois chiffrée pour {len(avec)}")
print("promos des lignes chiffrées :", dict(collections.Counter(r["promo"] for r in avec)))
for r in sorted(avec, key=lambda r: (r["libelle_diplome"], r["uo_lib"]))[:10]:
    print("  ", r["type_diplome"], "|", r["libelle_diplome"], "|", r["uo_lib"], "|", r["promo"], "|", r["salaire_q2_12"])
