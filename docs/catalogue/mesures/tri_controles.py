"""Vague 1 : tri des contrôles bloquants qui refusent la base construite sur un catalogue neuf (lecture seule).

Usage : tri_controles.py <base.refusee> <session_catalogue_N.ids.json>
Rejoue, sans la coupure à 5 exemples de la construction, les contrôles par lot de `controles_domaine` et range chaque
faute : expliquée par le catalogue (fiche sortie du catalogue N, fiche neuve du catalogue N) ou non expliquée. Lit le
bloc `controles_socle` de la table meta pour les autres contrôles (comptes tels que la construction les a écrits).
Aucune écriture dans la base (ouverte en mode=ro).
"""
from __future__ import annotations

import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.collect import controles_domaine as cd  # noqa: E402


def main(base: Path, ids_json: Path) -> dict:
    ids = json.loads(ids_json.read_text(encoding="utf-8"))
    sortis = {f"psup:{g}" for g in ids["ids_sortis"]["psup"]} | {f"psup_app:{g}" for g in ids["ids_sortis"]["app"]}
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    en_base = {r[0] for r in q("SELECT id FROM formation")}
    domaine = dict(q("SELECT id, domaine FROM formation"))
    session = dict(q("SELECT id, derniere_session FROM formation"))
    res = {"base": str(base), "fiches": len(en_base), "lots": {}}
    for lot in cd.lots():
        lignes = lot.lignes_attendues()
        attendus = set(lignes)
        c = Counter()
        exemples: dict[str, list] = {}

        def noter(cle, x):
            c[cle] += 1
            exemples.setdefault(cle, [])
            if len(exemples[cle]) < 4:
                exemples[cle].append(x)

        for i in sorted(attendus - en_base):
            noter("absente:sortie_du_catalogue" if i in sortis else "absente:NON_EXPLIQUEE", i)
        if lot.domaine == "*":
            par_sel = {r[0] for r in q(f"SELECT f.id FROM formation f WHERE {lot.selection}")}
            for i in sorted(attendus & en_base):
                if domaine[i] != lignes[i]["domaine"]:
                    noter("domaine_change:NON_EXPLIQUEE", (i, lignes[i]["domaine"], domaine[i]))
            hors = par_sel - attendus
        else:
            hors = {r[0] for r in q("SELECT id FROM formation WHERE domaine = ?", lot.domaine)} - attendus
        for i in sorted(hors):
            noter("hors_liste:neuve" if i not in sortis and i.split(":")[0] in ("psup", "psup_app")
                  and i not in attendus and _neuve(i, ids) else "hors_liste:NON_EXPLIQUEE", i)
        avant = {x["id"]: x["domaine"] for x in cd._lire(lot.references / lot.avant)}
        changes = {x["id"]: x for x in cd._lire(lot.references / lot.changements)}
        for fid, dom in avant.items():
            ch = changes.get(fid)
            attendu = ch["apres"] if ch and ch["avant"] == dom else dom
            if domaine.get(fid) != attendu:
                if fid not in en_base:
                    noter("recouvrement:sortie_du_catalogue" if fid in sortis else "recouvrement:absente_NON_EXPLIQUEE", fid)
                else:
                    noter("recouvrement:domaine_NON_EXPLIQUE", (fid, attendu, domaine.get(fid)))
        res["lots"][lot.code] = {"comptes": dict(c), "exemples": exemples}
    meta = dict(q("SELECT cle, valeur FROM meta"))
    socle = json.loads(meta.get("controles_socle", "{}"))
    res["autres_controles"] = {k: {"nombre": len(v), "exemples": v[:4]} for k, v in socle.get("fautes", {}).items()
                               if not any(k.startswith(f"T-{l.code}-") for l in cd.lots())}
    res["sessions"] = dict(Counter(session.values()))
    return res


_NEUVES: set[str] | None = None


def _neuve(fid: str, ids: dict) -> bool:
    """Une fiche Parcoursup est neuve si son code n'est dans aucun des deux jeux de session 2025 (lu une fois)."""
    global _NEUVES
    if _NEUVES is None:
        import csv
        vus = set()
        for nom in ("parcoursup_2025", "parcoursup_apprentissage_2025"):
            with open(RACINE / f"data/raw/{nom}.csv", encoding="utf-8-sig") as f:
                vus |= {r["cod_aff_form"] for r in csv.DictReader(f, delimiter=";")}
        _NEUVES = vus
    return fid.split(":", 1)[1] not in _NEUVES


if __name__ == "__main__":
    r = main(Path(sys.argv[1]), Path(sys.argv[2]))
    (ICI / "tri_controles.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str))
    for code, v in r["lots"].items():
        print(code, v["comptes"])
    for k, v in r["autres_controles"].items():
        print(k, v["nombre"], v["exemples"][:2])
    print("sessions", r["sessions"])
