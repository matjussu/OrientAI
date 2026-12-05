"""Mesure du choix 10 de M1 (Matteo 16456, ordre 2026-12-03-1124) : Claire reçoit la phrase d'insertion et rédige
elle-même ; on lit dans la trace et dans son texte si elle reprend la phrase. Hors ligne, aucun appel payant.

Entrées :
- `--reponses` : les réponses de Claire, au format de `docs/verite/lot3-seances-01-12/reponses.py` (liste de
  {eleve, t, question, reponse}) ;
- `--journal` (facultatif) : le journal du serveur (lignes JSON, ou lignes Railway dont `message` est ce JSON). Les lignes
  `"trace": "outils"` (B844, `src/api/trace_outils.py`) donnent les identifiants rendus par `lire_fiche`, `suites` et
  `comparer` : ce sont les phrases que Claire a pu lire. Sans journal, la reprise mot pour mot se cherche parmi les
  9 370 lignes de la base, et la reprise partielle n'est pas mesurée (trop de faux positifs sur des nombres seuls) ;
- `--base` : la base servie (défaut : celle du dépôt).

Ce qui est compté, par réponse qui parle d'insertion (un même texte peut tomber dans plusieurs catégories) :
- `m1_mot_pour_mot` : une phrase M1 entière d'un identifiant lu (espaces, apostrophes et gras normalisés) ;
- `m1_reprise` : les deux chiffres de la phrase d'un identifiant lu, avec ses mots (« {T} % de ceux qui arrêtent » ou
  « {T} % des diplômés sont en emploi », et « {k} sur 10 » ou « {p} sur {N} » suivi de « poursui »), sans la phrase
  entière ;
- `consigne_l7` : la forme de l'exemple de la consigne v12, l. 7 (« 7 diplômés sur 10 ont un emploi salarié un an
  après ») : « {k} (diplômés) sur 10 » suivi d'emploi ;
- `consigne_l8` : le libellé de l'exemple de la l. 8 (« Part des diplômés en emploi salarié en France 12 mois après ») ;
- `ancienne` : les trois parts d'avant M1 (« Que deviennent », « continuent leurs études », « autre situation ») ;
- `taux_seul` : un « X % ... en emploi » qui n'est ni dans une phrase M1, ni suivi de sa population.

Usage : python docs/verite/m1-phrases/mesure_choix10.py --reponses reponses.json [--journal railway.jsonl]
Sortie : JSON (comptes par catégorie, et le détail par réponse).
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.v2 import insertion_m1 as m1  # noqa: E402

OUTILS_LUS = ("lire_fiche", "suites", "comparer")


def norme(t: str) -> str:
    t = t.replace(" ", " ").replace(" ", " ").replace("’", "'").replace("**", "").replace("__", "")
    return re.sub(r"\s+", " ", t).strip()


def ids_du_journal(chemin: Path) -> set[str]:
    ids: set[str] = set()
    for l in chemin.open(encoding="utf-8"):
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("message"), str) and '"trace"' in d["message"]:
            try:
                d = json.loads(d["message"])
            except ValueError:
                continue
        if not isinstance(d, dict) or d.get("trace") != "outils":
            continue
        for a in d.get("outils_detail") or []:
            if a.get("nom") in OUTILS_LUS:
                ids.update(a.get("ids") or [])
    return ids


def phrases_attendues(con: sqlite3.Connection, ids: set[str] | None) -> dict[str, dict]:
    con.row_factory = sqlite3.Row
    out = {}
    for r in con.execute("SELECT i.*, f.type AS type_f FROM insertion_lue i JOIN formation f ON f.id = i.id "
                         "WHERE i.rang = 1 AND i.dispositif = 'InserSup'"):
        if ids is not None and r["id"] not in ids:
            continue
        ph = m1.pour_ligne(con, dict(r), r["type_f"])
        if ph:
            out[r["id"]] = ph
    # Bloc national (même fabrique, Jarvis 03/12) : la phrase nationale de chaque fiche lue est aussi une phrase M1.
    nat: dict[str, dict] = {}
    for i, champ, v, mil in con.execute("SELECT id, champ, valeur_num, millesime FROM valeur_lue WHERE statut = "
                                        "'disponible' AND champ IN (?, ?, ?)", m1.NATIONAL):
        if ids is None or i in ids:
            nat.setdefault(i, {})[champ] = (v, mil)
    for i, v in nat.items():
        ph = m1.national(con, i, v)
        if ph:
            out[f"{i}#national"] = ph
    return out


_L7 = re.compile(r"\b(\d{1,2}) (?:diplômés |étudiants |personnes )?sur 10\b[^.;]{0,60}\bemploi", re.IGNORECASE)
_L8 = re.compile(r"part des diplômés en emploi salarié", re.IGNORECASE)
_ANCIENNE = re.compile(r"que deviennent les|continuent leurs études|dans une autre situation", re.IGNORECASE)
_TAUX = re.compile(r"\b(\d{1,3}(?:,\d+)?) ?% (?:des diplômés |de ceux qui [^.;]{0,40})?(?:sont |ont |trouvent )?"
                   r"(?:en emploi|un emploi)", re.IGNORECASE)
_INSERTION = re.compile(r"emploi|poursui|insertion|diplômés", re.IGNORECASE)


def _morceaux(ph: dict) -> tuple[str, str] | None:
    """(morceau du taux, morceau de la poursuite) de la phrase M1 d'un identifiant, pour la reprise partielle."""
    p = ph["phrase"]
    t = re.match(r"(\d+ % (?:de ceux qui arrêtent|des diplômés sont en emploi))", p)
    k = re.search(r"; (\d{1,3}(?: \d{3})* sur \d{1,3}(?: \d{3})*) poursui", p)
    return (t.group(1), k.group(1)) if t and k else None


def classer(texte: str, attendues: dict[str, dict], partielle: bool = True) -> dict:
    t = norme(texte)
    cats: dict[str, list] = {}
    m1_dites = []
    for id_, ph in attendues.items():
        if norme(ph["phrase"]) in t:
            cats.setdefault("m1_mot_pour_mot", []).append(id_)
            m1_dites.append(norme(ph["phrase"]))
        elif partielle:
            mo = _morceaux(ph)
            if mo and mo[0] in t and re.search(re.escape(mo[1]) + r" (?:diplômés |étudiants )?poursui", t):
                cats.setdefault("m1_reprise", []).append(id_)
                m1_dites.append(mo[0])
    reste = t
    for x in m1_dites:
        reste = reste.replace(x, " ")
    if (l7 := [x.group(0) for x in _L7.finditer(reste)]):
        cats["consigne_l7"] = l7
    if _L8.search(t):
        cats["consigne_l8"] = [_L8.search(t).group(0)]
    if (anc := [x.group(0) for x in _ANCIENNE.finditer(t)]):
        cats["ancienne"] = anc
    seuls = [x.group(0) for x in _TAUX.finditer(reste)
             if not re.match(r"[^.;]{0,30}(?:de ceux qui|des diplômés sortis|qui ont arrêté)", reste[x.end():])
             and "de ceux qui" not in x.group(0)]
    if seuls and "consigne_l7" not in cats:
        cats["taux_seul"] = seuls
    return cats


def mesurer(reponses: list[dict], attendues: dict[str, dict], partielle: bool) -> dict:
    detail, comptes = [], {}
    for r in reponses:
        if not _INSERTION.search(r.get("reponse") or ""):
            continue
        c = classer(r["reponse"], attendues, partielle)
        if not c:
            continue
        detail.append({"eleve": r.get("eleve"), "t": r.get("t"), "question": (r.get("question") or "")[:120],
                       "categories": c})
        for k in c:
            comptes[k] = comptes.get(k, 0) + 1
    return {"reponses_lues": len(reponses), "reponses_classees": len(detail), "comptes": comptes, "detail": detail}


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--reponses", required=True, type=Path)
    a.add_argument("--journal", type=Path)
    a.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    x = a.parse_args()
    ids = ids_du_journal(x.journal) if x.journal else None
    with sqlite3.connect(f"file:{x.base}?mode=ro", uri=True) as con:
        attendues = phrases_attendues(con, ids)
    out = mesurer(json.loads(x.reponses.read_text(encoding="utf-8")), attendues, partielle=ids is not None)
    out = {"journal": str(x.journal) if x.journal else None, "ids_lus": None if ids is None else len(ids),
           "phrases_candidates": len(attendues)} | out
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
