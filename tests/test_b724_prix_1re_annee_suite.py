"""B724 (ordre 2026-11-30-0820, formule validée par Jarvis le 30/11) : un prix « de la 1re année » garde la suite que la
fiche publie, recopiée mot pour mot sans la parenthèse de source. Mesure du 30/11 sur la base 9956b97769a3 : 3 fiches ont
un prix « 1re année », les 3 publient la suite (gratuité en apprentissage, tarif selon le MSc). Une fiche sans suite garde
sa ligne. Levier `prix_1re_annee_seule` : la ligne d'avant."""
from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from src.v2 import ecoles as ec

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")

# Textes exacts de la base (champ ecole_prix), relus le 30/11 ; et la ligne attendue, avant et après.
FICHES = {
    "psup:12047": (5500, "5 500 euros la 1re année ; 2e et 3e années gratuits en apprentissage (selon l'Onisep, tarif 2026)",
                   "prix de la 1re année : 5 500 euros ; 2e et 3e années gratuits en apprentissage"),
    "psup:48261": (4500, "4 500 euros la 1re année ; gratuit en apprentissage la 2e et 3e années (selon l'Onisep, tarif 2026)",
                   "prix de la 1re année : 4 500 euros ; gratuit en apprentissage la 2e et 3e années"),
    "univ:ee9fea88dcd": (10500, "10 500 euros la 1re année ; tarif année 2 en fonction du MSc choisi (selon l'Onisep, tarif 2026)",
                         "prix de la 1re année : 10 500 euros ; tarif année 2 en fonction du MSc choisi"),
}


@pytest.mark.parametrize("fid", sorted(FICHES))
def test_la_suite_publiee_est_recopiee(monkeypatch, fid):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    num, txt, attendu = FICHES[fid]
    assert ec._prix_court({"ecole_prix": (num, txt)}) == attendu
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prix_1re_annee_seule")
    assert ec._prix_court({"ecole_prix": (num, txt)}) == attendu.split(" ; ")[0]


def test_sans_suite_la_ligne_ne_change_pas(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert ec._prix_court({"ecole_prix": (5500, "5 500 euros la 1re année (selon l'Onisep, tarif 2026)")}) == \
        "prix de la 1re année : 5 500 euros"


@avec_base
def test_les_fiches_de_la_base_sont_celles_du_test():
    """Le test porte sur toutes les fiches « 1re année » de la base, avec leur texte exact ; et aucune suite n'écrit un
    montant, qui serait affiché sans être déclaré au vérificateur (B725 ne déclare que le prix structuré)."""
    import sqlite3
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    lus = {i: (n, t) for i, n, t in con.execute(
        "SELECT id, valeur_num, valeur_texte FROM valeur WHERE champ = 'ecole_prix' AND valeur_texte LIKE '%1re année%'")}
    assert lus == {i: (n, t) for i, (n, t, _) in FICHES.items()}
    assert not any(re.search(r"\d\s*euros", x.split(";", 1)[1]) for _, (_, x) in lus.items())
