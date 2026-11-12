#!/usr/bin/env python3
"""Génère src/relecture/prenoms.json : le lexique des prénoms du caviardage (ordre 2026-11-12-1319).

Source : fichier national des prénoms de l'INSEE, édition 2023 (`prenoms-2023-nat_csv.zip`,
https://www.insee.fr/fr/statistiques/fichier/8205621/prenoms-2023-nat_csv.zip). Rien n'est tapé à la main (règle 13, iii).

- `prenoms` : prénoms portés par au moins SEUIL naissances de 1960 à 2023 (élèves, frères et sœurs, parents).
- `ambigus` : ceux qui s'écrivent aussi comme un mot courant. Mesure, pas jugement : un prénom est ambigu s'il apparaît
  au moins MIN_MINUSCULES fois en minuscules dans le texte de référence (`--reference` : fiches RNCP et MonMaster
  du dépôt ; jamais `docs/`, qui contient des questions d'élèves en minuscules, ni `formations_unified.json`, dont des
  noms d'établissements sont en minuscules, « lpm paul bousquet »), hors adresses web et e-mail. Un prénom
  ambigu n'est retiré qu'en contexte (« je m'appelle », « ma sœur ») ; un prénom sûr l'est dès qu'il a sa majuscule.
- `communes` : les prénoms qui sont aussi des noms de communes (`--communes`, table `commune` de la base C) : « Paris »,
  « Florence », « Marie ». La ville de l'élève est gardée (décision 5 de Matteo) : le caviardage ne les retire pas après
  une préposition de lieu (« à Paris ») ; en faire des ambigus aurait fait de Marie ou Paul des prénoms à contexte seul.
- `communes.json` (fichier à part) : toutes les communes, pliées, pour couper un nom de rue ou d'établissement avant sa
  ville (« lycée Jean-Jaurès de Montreuil » : Montreuil reste).
- `eponymes` : suites de mots à majuscule qui commencent par un prénom, relevées dans les noms d'établissements du corpus
  (`--etablissements`, champ `etablissement`) : « Victor Hugo », « Jean Monnet ». Elles protègent un nom d'école ou de
  lycée cité comme cible ; l'établissement ACTUEL de l'élève reste retiré par sa propre règle.

Usage : python docs/relecture/gen_prenoms.py <prenoms-2023-nat.csv> --reference <fichier texte ou json> [...]
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

SEUIL = 300
MIN_MINUSCULES = 3
ANNEES = range(1960, 2024)
SORTIE = Path(__file__).resolve().parents[2] / "src/relecture/prenoms.json"
SORTIE_COMMUNES = SORTIE.with_name("communes.json")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def forme(nom: str) -> str:
    """INSEE écrit en majuscules sans accent fiable : on garde la forme sans accent, en minuscules."""
    return unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode().lower()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path)
    ap.add_argument("--reference", type=Path, nargs="+", required=True)
    ap.add_argument("--etablissements", type=Path, required=True)
    ap.add_argument("--communes", type=Path, required=True)
    a = ap.parse_args()
    total: collections.Counter = collections.Counter()
    with a.csv.open(encoding="utf-8") as f:
        for ligne in csv.DictReader(f, delimiter=";"):
            if ligne["annais"].isdigit() and int(ligne["annais"]) in ANNEES and not ligne["preusuel"].startswith("_"):
                total[forme(ligne["preusuel"])] += int(ligne["nombre"])
    prenoms = sorted(p for p, n in total.items() if n >= SEUIL and len(p) >= 2)
    voulus = set(prenoms)
    minuscules: collections.Counter = collections.Counter()
    for ref in a.reference:
        # Les adresses web et e-mail sont retirées : « univ-paul-valery.fr » ne fait pas de « paul » un mot courant.
        texte = re.sub(r"\S*[/@\\]\S*", " ", ref.read_text(encoding="utf-8", errors="ignore"))
        for mot in re.findall(r"(?<![\w.@-])[a-zà-öø-ÿ][a-zà-öø-ÿ-]+(?![\w.@-])", texte):
            f = forme(mot)
            if f in voulus:
                minuscules[f] += 1
    import sqlite3
    con = sqlite3.connect(f"file:{a.communes}?mode=ro", uri=True)
    communes = {forme(n) for (n,) in con.execute("SELECT nom FROM commune")}
    ambigus = sorted(p for p in prenoms if minuscules[p] >= MIN_MINUSCULES)
    prenoms_communes = sorted(p for p in prenoms if p in communes and p not in ambigus)
    eponymes: set[str] = set()
    sures = voulus - set(ambigus)
    for f in json.loads(a.etablissements.read_text(encoding="utf-8")):
        mots = re.findall(r"[A-ZÀ-Ý][\w'’-]*|\b(?:de|du|des|d['’]|la|le|et)\b|[,()/-]", f.get("etablissement") or "")
        i = 0
        while i < len(mots):
            if forme(mots[i]) in sures:
                j = i + 1
                while j < len(mots) and (mots[j][:1].isupper() or (mots[j] in ("de", "du", "des", "d'", "d’", "la", "le", "et")
                                                                  and j + 1 < len(mots) and mots[j + 1][:1].isupper())):
                    j += 1
                if j - i >= 2:
                    eponymes.add(" ".join(forme(m) for m in mots[i:j]))
                i = j
            else:
                i += 1
    sortie = {"_": "Généré par docs/relecture/gen_prenoms.py. Ne pas éditer à la main.",
              "source": {"fichier": a.csv.name, "sha256": sha(a.csv), "annees": [ANNEES.start, ANNEES.stop - 1], "seuil": SEUIL},
              "reference": [{"fichier": r.name, "sha256": sha(r)} for r in a.reference], "min_minuscules": MIN_MINUSCULES,
              "communes": {"fichier": a.communes.name, "sha256_non_calcule": "base de 364 Mo, voir son manifeste", "nombre": len(communes)},
              "etablissements": {"fichier": a.etablissements.name, "sha256": sha(a.etablissements)},
              "prenoms": prenoms, "ambigus": ambigus, "communes": prenoms_communes, "eponymes": sorted(eponymes)}
    # Toutes les communes, pliées : le caviardage coupe un nom de rue ou d'établissement avant « de Montreuil ».
    # Lieux plus larges, gardés comme les villes (décision 5) : régions (table commune de la base C) et départements
    # (champ `departement` du corpus des formations, `--etablissements`).
    regions = {forme(r).replace("-", " ") for (r,) in con.execute("SELECT DISTINCT region FROM commune") if r}
    departements = {forme(f["departement"]).replace("-", " ") for f in json.loads(a.etablissements.read_text(encoding="utf-8"))
                    if f.get("departement")}
    SORTIE_COMMUNES.write_text(json.dumps({"_": "Généré par docs/relecture/gen_prenoms.py (base C ; départements : corpus des formations).",
                                           "communes": sorted({c.replace("-", " ") for c in communes}),
                                           "lieux": sorted(regions | departements)}, ensure_ascii=False) + "\n", encoding="utf-8")
    SORTIE.write_text(json.dumps(sortie, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(SORTIE, sha(SORTIE), len(prenoms), "prénoms,", len(ambigus), "ambigus,", len(prenoms_communes), "communes,", len(eponymes), "éponymes")


if __name__ == "__main__":
    main()
