"""V3b couche 1 : compare, cellule par cellule, les nombres de places recopiés par le relecteur indépendant depuis les
images du PDF (`REPONSES.md`, blocs P-01 à P-15) aux nombres de `data/reference/v3b_places_2026.csv`.

Le relecteur n'avait pas l'en-tête des colonnes : ses colonnes sont numérotées (col. 2 banque, col. 3 places de
l'admission principale, col. 4 à 7 admissions sur titres en 1re à 4e année ; annexe 2 : paires banque et places, la
1re = prépa, la 2e = titres 1re année, la 3e = titres 2e année). Comparaison sur les multiensembles (colonne, nombre).
Sortie : tableau des écarts sur la sortie standard. Lecture seule.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
DOSSIER = Path.home() / "projets/_orientai-ref/v3b-relecture-tables-2026-11-18"
VERDICTS = Path.home() / "projets/_orientai-ref/v3b-relecture-tables-2026-11-18-verdicts-claudette2/VERDICTS-claudette2.md"
COL = {"3": "principale", "4": "ast_1re_annee", "5": "ast_2e_annee", "6": "ast_3e_annee", "7": "ast_4e_annee"}
PAIRE = {"1": "prepa", "2": "ast_1re_annee", "3": "ast_2e_annee"}


def nombres(t: str) -> list[int]:
    return [int(x.replace(" ", "")) for x in re.findall(r"(?<![\w+])(\d+(?: \d{3})*)(?![\w+])", t)
            if not re.search(r"(AST|Bac)\s*$", t[: t.find(x)])]


def lire_relecteur() -> dict[str, Counter]:
    texte = (DOSSIER / "REPONSES.md").read_text(encoding="utf-8")
    out = {}
    for bloc in re.split(r"\n## (?=P-\d\d)", texte)[1:]:
        pid = bloc[:4]
        c = Counter()
        for l in bloc.splitlines():
            m = re.match(r"- Paire (\d) : (.*)", l)
            if m:
                # « libellé, nombre ; libellé, nombre » : le nombre est ce qui suit la dernière virgule de chaque
                # segment (« Concours Evolution 1 (AST 1), 80 » : 80, pas 1).
                for seg in m.group(2).split(";"):
                    v = re.search(r",\s*(\d+(?: \d{3})*)\s*$", seg.strip())
                    if v:
                        c[(PAIRE[m.group(1)], int(v.group(1).replace(" ", "")))] += 1
            m = re.match(r"- Col\. (\d) : (.*)", l)
            if m and m.group(1) in COL:
                for n in nombres(re.sub(r"AST ?\d", "AST", m.group(2))):
                    c[(COL[m.group(1)], n)] += 1
        out[pid] = c
    return out


def main() -> None:
    lien = dict(re.findall(r"- (P-\d\d) = ligne (\d+)", VERDICTS.read_text(encoding="utf-8")))
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as f:
        pl = list(csv.DictReader(f, delimiter=";"))
    rel = lire_relecteur()
    if len(rel) != 15 or len(lien) != 15:
        raise SystemExit(f"blocs lus : {len(rel)} relecteur, {len(lien)} verdicts")
    ecarts = 0
    print("| Fichier | Ligne | Nombres égaux | Seulement chez le relecteur | Seulement dans la table |")
    print("|---|---|---|---|---|")
    for pid in sorted(rel):
        n = lien[pid]
        moi = Counter((x["porte_colonne"], int(x["nombre"])) for x in pl if x["n"] == n and x["nombre"])
        lui = rel[pid]
        egal = sum((moi & lui).values())
        a, b = lui - moi, moi - lui
        ecarts += sum(a.values()) + sum(b.values())
        print(f"| {pid} | {n} | {egal} | {', '.join(f'{k[0]} {k[1]}' for k in sorted(a)) or '-'} | "
              f"{', '.join(f'{k[0]} {k[1]}' for k in sorted(b)) or '-'} |")
    print(f"\nCellules en écart : {ecarts}")


if __name__ == "__main__":
    sys.exit(main())
