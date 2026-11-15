#!/usr/bin/env python3
"""B415, mesure à blanc d'un contrôle en relevé seulement (15/11, sans modèle, ordre de Jarvis) : « le taux d'emploi d'une
ligne d'insertion à paire, cité sans sa population ».

Ligne à paire : la ligne d'insertion d'une formation que rend un outil (`src/v2/outils.py`, `_chiffres_insertion`) quand
elle porte à la fois les sortants et les poursuivants : « ... taux d'emploi salarié en France à 12 mois 58,54 % ; 41
diplômés sortis des études, sur lesquels porte le taux d'emploi ; 96 autres diplômés ont poursuivi leurs études et ne
comptent pas dans ce taux ». Les lignes nationales (« chiffre national ») ne sont pas des lignes à paire.

Le contrôle mesuré : une phrase de la réponse qui parle d'emploi et cite un des taux de ces lignes (le pourcentage, arrondi
compris, à 1 point près ; ou une fraction « N sur M », « la moitié », « deux tiers », à 5 points près) est relevée si elle
ne nomme pas la population du taux (sortis, sortants, « parmi ceux qui », « hors poursuite », « ne poursuivent pas »,
« entrés dans la vie active », ou le nombre de sortants de la ligne). Rien ne réécrit une réponse.

Écrit `docs/memoire/mesures/mesure_b415.json` (chaque relevé, avec sa phrase, sa ligne d'outil et le tour), à relire à
la main ; la relecture est dans `docs/memoire/mesures/MESURE-B415.md`.

Usage : python docs/memoire/mesures/mesure_b415.py
"""
from __future__ import annotations

import glob
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
LIGNE = re.compile(r"Insertion \(InserSup[^\n]*?sur lesquels porte le taux d'emploi[^\n]*")
TAUX = re.compile(r"taux d'emploi[^;%]*?(\d+(?:,\d+)?) %")
SORTANTS = re.compile(r"(\d+) diplômés sortis des études, sur lesquels porte le taux")
POPULATION = re.compile(r"sorti|sortant|parmi (les|ces|ceux)|hors poursuite|ne poursuiv|qui ne continuent|vie active|"
                        r"qui (sont )?entr[ée]s|insertion des diplômés qui|ceux qui (ont )?quitt|qui arr[eê]tent", re.I)
FRACTIONS = {"la moitié": 50.0, "deux tiers": 66.7, "trois quarts": 75.0, "un tiers": 33.3, "un quart": 25.0}
PHRASES = re.compile(r"(?<=[.!?])\s+|\n")


def _f(x: str) -> float:
    return float(x.replace(",", "."))


def cites(phrase: str, taux: list[float]) -> list[str]:
    out = []
    for m in re.finditer(r"(\d+(?:,\d+)?) ?%", phrase):
        if any(abs(_f(m.group(1)) - t) <= 1.0 for t in taux):
            out.append(m.group(0))
    for m in re.finditer(r"\b(\d+) (?:diplômés |étudiants |personnes )?sur (\d+)\b", phrase):
        n, d = int(m.group(1)), int(m.group(2))
        if 0 < n <= d <= 20 and any(abs(100 * n / d - t) <= 5.0 for t in taux):
            out.append(m.group(0))
    for mot, v in FRACTIONS.items():
        if mot in phrase.lower() and any(abs(v - t) <= 5.0 for t in taux):
            out.append(mot)
    return out


def mesurer() -> dict:
    tours = phrases_emploi = 0
    releves, vus = [], set()
    for f in sorted(glob.glob(str(RACINE / "results/multiversion/*/v2*__*.jsonl"))):
        tag = f.split("/")[-2]
        for ligne in open(f, encoding="utf-8"):
            try:
                r = json.loads(ligne)
            except json.JSONDecodeError:
                continue
            outils = "\n".join((o.get("texte") or "") for o in (r.get("trace") or {}).get("outils") or [])
            lignes = LIGNE.findall(outils)
            if not lignes:
                continue
            tours += 1
            taux = sorted({_f(x) for lg in lignes for x in TAUX.findall(lg)})
            sortants = {x for lg in lignes for x in SORTANTS.findall(lg)}
            for p in PHRASES.split(r.get("answer") or ""):
                if not re.search(r"emploi|travaill|en poste", p, re.I):
                    continue
                c = cites(p, taux)
                if not c:
                    continue
                phrases_emploi += 1
                if POPULATION.search(p) or any(re.search(rf"\b{s}\b", p) for s in sortants):
                    continue
                cle = (r["id"], p.strip())
                doublon = cle in vus          # même phrase rejouée par un autre banc : comptée, marquée
                vus.add(cle)
                releves.append({"banc": tag, "id": r["id"], "tour": r["turn"], "cite": c, "phrase": p.strip(),
                                "doublon": doublon,
                                "lignes": [lg[:400] for lg in lignes][:3]})
    return {"tours_avec_ligne_a_paire": tours, "phrases_qui_citent_un_taux": phrases_emploi, "releves": releves}


if __name__ == "__main__":
    m = mesurer()
    sortie = RACINE / "docs/memoire/mesures/mesure_b415.json"
    sortie.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    uniques = [x for x in m["releves"] if not x["doublon"]]
    print(f"tours avec une ligne à paire : {m['tours_avec_ligne_a_paire']} ; phrases qui citent un de ses taux : "
          f"{m['phrases_qui_citent_un_taux']} ; relevés : {len(m['releves'])} (dont {len(uniques)} phrases distinctes)")
    for x in uniques:
        print(f"- {x['banc']} {x['id']}.{x['tour']} {x['cite']} : {x['phrase'][:300]}")
