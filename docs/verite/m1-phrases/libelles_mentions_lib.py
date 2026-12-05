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


def rapprocher(csv_onisep: str, prefixe: str, noms, normer=None) -> tuple[dict, dict, list]:
    """Comme `correspondances`, pour n'importe quel préfixe Onisep (« master mention », « licence mention ») et une liste
    de noms donnée (M1, bloc national, ordre 2026-12-03-1124 : noms des noeuds nationaux). `normer` : la normalisation
    appliquée des deux côtés (défaut `cle`). Les noms des noeuds nationaux sont la sortie de `norme_libelle`
    (`src/collect/graphe_insertion_nationale.py`) : on leur compare les libellés Onisep passés par la même fonction."""
    normer = normer or cle
    propres = defaultdict(set)
    for d in csv.DictReader(open(csv_onisep, encoding="utf-8-sig"), delimiter=";"):
        lib = d["Formation (FOR) libellé"].strip()
        if lib.lower().startswith(prefixe):
            propres[normer(lib[len(prefixe):].strip())].add(lib[len(prefixe):].strip())
    exacts, ambigus, absents = {}, {}, []
    for n in sorted(set(noms)):
        p = propres.get(normer(n))
        if not p:
            absents.append(n)
        elif len(p) > 1:
            ambigus[n] = sorted(p)
        else:
            exacts[n] = next(iter(p))
    return exacts, ambigus, absents


def noms_nationaux(con: sqlite3.Connection, type_noeud: str) -> list[str]:
    """Noms des mentions des noeuds nationaux InserSup liés à une fiche (`nat:insersup:<type>:<nom>`)."""
    return [r[0].split(":", 3)[3] for r in con.execute(
        "SELECT DISTINCT vers FROM lien WHERE regle_id = 'insersup_national_mention' AND vers LIKE ?",
        (f"nat:insersup:{type_noeud}:%",))]
