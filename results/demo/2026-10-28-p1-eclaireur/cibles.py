"""Prérequis 2 de la règle de recette P1 : chaque question neuve qui nomme un lieu ou une spécialité vise des fiches
réelles de la base L3. Comptes SQL sur la base, lecture seule ; écrit `cibles.json`. Une cible à 0 bloque l'éclaireur.

    python results/demo/2026-10-28-p1-eclaireur/cibles.py <base.sqlite>
"""
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
LIEU = "f.id IN (SELECT id FROM lieu WHERE {c})"
CIBLES = {
    "T1": ("bts", "f.filiere LIKE 'Management Commercial Opérationnel%' AND f.apprentissage = 1", "commune = 'Lyon'"),
    "T5": (None, "f.domaine = 'tourisme_hotellerie'", "region = 'Bretagne'"),
    "T9": ("bts", "f.filiere LIKE 'Electrotechnique%'", "commune = 'Marseille'"),
    "T10": ("bts", "f.filiere LIKE 'Bâtiment%' AND f.apprentissage = 1", None),
    "T14": ("bts", "f.filiere LIKE 'Aménagements paysagers%'", "code_departement = '44'"),
    # T15 : l'université de Bordeaux est à Talence ; la question dit « Bordeaux », la cible se mesure sur la Gironde.
    "T15": ("licence", "f.filiere = 'Informatique'", "code_departement = '33'"),
    "M2": ("master", "f.filiere LIKE '%affaires%' AND f.filiere LIKE '%roit%'", "commune = 'Lyon'"),
    "M5": ("master", "(f.filiere LIKE '%cologie%' OR f.filiere LIKE '%iodiversit%')",
           "region IN ('Occitanie', 'Provence-Alpes-Côte d''Azur', 'Nouvelle-Aquitaine')"),
    "M8": ("master", "f.filiere LIKE '%cience politique%'", "commune = 'Paris'"),
    "M10": ("master", "f.filiere LIKE 'Chimie%'", "commune = 'Montpellier'"),
    # M11 : aucun master MIASHS en Gironde (28/10) ; commune figée par règle : le plus de fiches, puis l'ordre
    # alphabétique (Angers 4, Toulouse 4).
    "M11": ("master", "f.filiere LIKE '%SCIENCES HUMAINES ET SOCIALES%MIASHS%'", "commune = 'Angers'"),
    "M12": ("master", "(f.filiere LIKE '%onnaie%' OR f.filiere LIKE '%inance%')", "commune = 'Nanterre'"),
    "L1": ("licence", "f.filiere LIKE 'Langues, littératures et civilisations étrangères%'", "commune = 'Lyon'"),
    "L6": ("but", "f.filiere LIKE 'Génie électrique et informatique industrielle%'", "commune = 'Toulouse'"),
    "L8": ("licence", "f.domaine = 'sciences_humaines'", "commune = 'Bordeaux'"),
    "L12": ("licence", "f.filiere = 'Mathématiques'", "commune = 'Paris'"),
}


def main(base: str) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    out, zero = {}, []
    for q, (typ, cond, lieu) in CIBLES.items():
        sql = "SELECT count(*) FROM formation f WHERE " + cond
        if typ:
            sql += f" AND f.type = '{typ}'"
        if lieu:
            sql += " AND " + LIEU.format(c=lieu)
        n = con.execute(sql).fetchone()[0]
        out[q] = {"type": typ, "condition": cond, "lieu": lieu, "fiches": n}
        zero += [q] if n == 0 else []
        print(q, n)
    (ICI / "cibles.json").write_text(json.dumps({"base": base, "cibles": out, "a_zero": zero}, ensure_ascii=False,
                                                indent=1), encoding="utf-8")
    return 1 if zero else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
