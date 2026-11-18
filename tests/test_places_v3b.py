"""V3b couche 1, B528 : la table des places relue (`data/reference/v3b_places_2026.csv`) contre les cellules du PDF
lues par l'extracteur (`docs/catalogue/v3b/tables/places_2026_lignes.json`), et contre le recoupement indépendant
(`recoupement_places.json`, texte brut `pdftotext -layout`, sans l'extracteur).

Défaut du 18/11 : des ordinaux et une année lus comme des nombres de places (« 1ère » -> 1, « NC 25/26 » -> 25 et 26),
11 nombres faux sur 799, passés par la relecture de 15 lignes. Levier (règle 9) : `ORIENTIA_SABOTAGE_C=places_ordinal`
rend la lecture d'avant ; le contrôle du jeton propre doit rougir.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[1]
TABLES = DEPOT / "docs/catalogue/v3b/tables"
sys.path.insert(0, str(TABLES))

import extraire_places as X  # noqa: E402
import relire_places as RP  # noqa: E402

LIGNES = {r["n"]: r for r in json.loads((TABLES / "places_2026_lignes.json").read_text(encoding="utf-8"))["lignes"]}
with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as fh:
    TABLE = list(csv.DictReader(fh, delimiter=";"))


def texte(n: int) -> str:
    return " ".join(LIGNES[n]["colonnes"].values())


def fautes_jetons(rangees) -> list[str]:
    return [f"ligne {r['n']} : {r['nombre']} ({r['porte_libelle']!r}) n'est pas un nombre de sa rangée"
            for r in rangees if r["nombre"] not in ("", None) and not X.jeton_propre(int(r["nombre"]), texte(int(r["n"])))]


def test_chaque_nombre_de_la_table_est_un_jeton_propre_de_sa_rangee():
    assert len(TABLE) > 800
    assert fautes_jetons(TABLE) == []


def test_levier_places_ordinal_rougit(monkeypatch):
    """La lecture d'avant B528, rejouée sur les mêmes cellules : le contrôle doit trouver les nombres faux."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_C", "places_ordinal")
    relues = [{"n": n, "nombre": nb, "porte_libelle": lib}
              for n, l in LIGNES.items() for c in l["colonnes"].values() for lib, nb in X.couples(c) if nb is not None]
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C")
    fautes = fautes_jetons(relues)
    assert any("ligne 146 : 1 " in f for f in fautes), fautes[:5]          # « Internationaux 1ère année : 350 »
    assert any("ligne 223 : 25 " in f for f in fautes), fautes[:5]         # « NC 25/26 »


def test_nc_est_non_communique_ni_zero_ni_blanc():
    esta = [r for r in TABLE if r["n"] == "223" and r["porte_colonne"] in ("ast_2e_annee", "ast_3e_annee")]
    assert [(r["porte_libelle"], r["nombre"]) for r in esta] == [(X.NC, "")] * 2


def test_recoupement_independant_sans_ecart_inexplique():
    """Tous les nombres de la table sont dans le texte brut de leur rangée ; les nombres du document absents de la table
    sont tous expliqués (libellé chiffré, niveau, « dont ») dans `relire_places.ECARTS_EXPLIQUES`."""
    r = json.loads((TABLES / "recoupement_places.json").read_text(encoding="utf-8"))
    assert r["reperees"] == r["rangees"] == 252 and not r["non_reperees"]
    assert all(not e["absents_du_document"] for e in r["ecarts"])
    assert {e["n"] for e in r["ecarts"]} == set(RP.ECARTS_EXPLIQUES)


def test_total_et_parties_marques_par_la_regle():
    """Règle écrite dans `relire_places.roles` : une porte principale chiffrée égale à la somme de toutes les admissions
    sur titres chiffrées de sa ligne est le total, les autres ses parties ; et un rôle n'existe que là (ou décidé)."""
    from collections import defaultdict
    par_n = defaultdict(list)
    for r in TABLE:
        par_n[int(r["n"])].append(r)
    for n, xs in par_n.items():
        ch = [x for x in xs if x["nombre"]]
        princ = [x for x in ch if x["porte_colonne"] == "principale"]
        ast = [x for x in ch if x["porte_colonne"].startswith("ast")]
        egal = len(princ) == 1 and ast and sum(int(x["nombre"]) for x in ast) == int(princ[0]["nombre"])
        if n in RP.TOTAUX_DECIDES:
            continue
        assert ({x["role"] for x in xs} - {""} != set()) == bool(egal), n
        if egal:
            attendu = ("total", "partie") if n in RP.TOTAUX_ECRITS else ("egalite", "egalite_partie")
            assert princ[0]["role"] == attendu[0] and all(x["role"] == attendu[1] for x in ast), n
    assert sum(1 for r in TABLE if r["role"] == "total") == 1        # seul total écrit : ligne 31 (en-tête lu le 18/11)
    assert sum(1 for r in TABLE if r["role"] == "egalite") == 41     # 40 par la règle, plus 162
