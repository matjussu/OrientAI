"""Rapprochement des noms InserSup des mentions de master avec les libellés Onisep (`ideo_actions_es.csv`)."""
import csv
import sqlite3
import unicodedata
from collections import defaultdict


def cle(t: str) -> str:
    t = unicodedata.normalize("NFKD", t)
    return " ".join("".join(ch for ch in t if not unicodedata.combining(ch)).lower().replace("’", "'").split())


def correspondances(csv_onisep: str, con: sqlite3.Connection) -> tuple[dict, dict, list]:
    """(exacts : nom -> libellé, ambigus : nom -> libellés, absents) sur les noms des lignes InserSup de rang 1 des
    masters."""
    propres = defaultdict(set)
    for d in csv.DictReader(open(csv_onisep, encoding="utf-8-sig"), delimiter=";"):
        lib = d["Formation (FOR) libellé"].strip()
        if lib.lower().startswith("master mention "):
            propres[cle(lib[len("master mention "):].strip())].add(lib[len("master mention "):].strip())
    noms = [r[0] for r in con.execute(
        "SELECT DISTINCT i.diplome FROM insertion_lue i JOIN formation f ON f.id = i.id "
        "WHERE i.dispositif = 'InserSup' AND i.rang = 1 AND f.type = 'master'")]
    exacts, ambigus, absents = {}, {}, []
    for n in noms:
        p = propres.get(cle(n))
        if not p:
            absents.append(n)
        elif len(p) > 1:
            ambigus[n] = sorted(p)
        else:
            exacts[n] = next(iter(p))
    return exacts, ambigus, sorted(absents)
