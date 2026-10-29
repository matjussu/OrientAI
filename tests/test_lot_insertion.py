"""Lot insertion (ordre 2026-10-12-1120, conception `docs/couverture/insertion/CONCEPTION-lot-insertion.md`, critères
K0 et K1 à K3).

Sur la base construite : chaque contrôle bloquant ajouté ou étendu par le lot (T-APPRENTISSAGE, T-B17-OPTION pour les
BTS de santé, T-NATIONAL) est vert sur la base du lot et rougit sous son sabotage (règle 9). Les leviers de construction
(`ORIENTIA_SABOTAGE_NATIONAL`, `ORIENTIA_SABOTAGE_INSERTION=predecesseurs_coupes`) sont joués hors de la suite, une
construction chacun ; résultats dans le rendu du lot.

Sur le vérificateur : un taux de l'ancien BTS de santé se dit de l'ancien BTS (K1), comme le SN pour un CIEL (B17).
"""
from __future__ import annotations

import os
import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd
from src.collect import graphe_fil_maths as fil
from src.collect import graphe_insertion_nationale as gn
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def _base_du_lot() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE regle_id = ? LIMIT 1", (gn.REGLE,)).fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_du_lot(), reason="base du lot insertion non construite")


@pytest.fixture
def copie(tmp_path):
    c = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, c)
    return c


@SANS_BASE
@pytest.mark.parametrize("nom, controle", [
    ("apprentissage_vers_voie_scolaire", "T-APPRENTISSAGE"),
    ("predecesseur_sante_croise", "T-B17-OPTION"),
    ("national_mention_etrangere", "T-NATIONAL"),
    ("fil_raison_master_perimee", "T-FIL-RAISON-MASTER"),     # D-1 de l'éclaireur
])
def test_sabotage_rougit_son_controle(copie, nom, controle):
    refs = gd.References.charger()
    with sqlite3.connect(copie) as con:
        assert controle not in gd.controler(con, refs)[0]
        gd.saboter(con, nom)
        assert controle in gd.controler(con, refs)[0], f"{nom} n'a pas fait rougir {controle}"


@SANS_BASE
def test_k0_3_aucune_fiche_en_apprentissage_sur_la_voie_scolaire():
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        n = con.execute("SELECT count(*) FROM lien l JOIN formation f ON f.id = l.de WHERE l.nature = 'releve_de' "
                        "AND f.espace = 'psup_app' AND l.vers LIKE 'de:inserjeunes:%'").fetchone()[0]
        cfa = con.execute("SELECT count(DISTINCT de) FROM lien WHERE regle_id LIKE 'uai_specialite_apprentissage%'"
                          ).fetchone()[0]
    assert n == 0 and cfa > 0   # témoin : le jeu CFA est bien relié, sinon 0 ne prouverait rien


@SANS_BASE
def test_national_dit_national_et_jamais_pour_une_double_licence():
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        portees = {r[0] for r in con.execute("SELECT DISTINCT portee FROM valeur_lue WHERE champ LIKE "
                                             "'insertion_nationale_%'")}
        doubles = con.execute("SELECT count(*) FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = ? "
                              "AND f.type = 'licence' AND upper(f.intitule) LIKE '%DOUBLE%'", (gn.REGLE,)).fetchone()[0]
    assert portees == {"nationale"} and doubles == 0


@SANS_BASE
def test_d1_masters_sans_ligne_portent_leur_cause_mesuree():
    """D-1 (éclaireur, go de Matteo 12124) : plus aucune raison d'avant le graphe ; les masters sans ligne portent la
    cause mesurée (masters_sans_ligne_68ab218c61f8.json : 23 mention absente, 4 établissement absent)."""
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        assert con.execute("SELECT count(*) FROM valeur WHERE raison = ?", (fil.RAISON_MASTER_B1,)).fetchone()[0] == 0
        raisons = dict(con.execute("SELECT v.raison, count(*) FROM valeur v JOIN formation f ON f.id = v.id WHERE "
                                   "f.type = 'master' AND v.champ = 'insertion' AND v.statut = 'non_disponible' "
                                   "GROUP BY 1").fetchall())
    # Lot 1 éco-gestion : les 1 237 masters éco = 1 111 rattachements InserSup + 119 mentions absentes + 7 établissements
    # absents. Les 1 111 étaient « en relecture » (cachés) jusqu'à la décision de Matteo 13521 (26/10, section 6 de
    # RELECTURE-lot1.md validée) ; mesuré le 26/10 sur la base 2389eda134b9 : 0 en relecture, leur insertion est rendue.
    # Base L3 (27/10, SUITE.md du 28/10) et Base P2 (7bcdbbe0b031, 29/10, B246) : 1 590 et 71, P2 n'ajoute aucun master.
    assert raisons == {fil.RAISONS_MASTER["mention_absente"]: 1590, fil.RAISONS_MASTER["etablissement_absent"]: 71}


@SANS_BASE
def test_d4_libelle_national_lisible_et_dit_national():
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        libs = [r[0] for r in con.execute("SELECT libelle FROM champ WHERE champ LIKE 'insertion_nationale_%' "
                                          "AND type_valeur <> 'groupe'")]
    assert len(libs) == 3 and all("chiffre national" in l and not l.startswith("Insertion,") for l in libs)


# ── K1 : vérificateur ──────────────────────────────────────────────────────────────────────
BM = [{"valeur": 72.0, "unite": "pct", "id": "psup:x", "cle": "insertion.taux_emploi_6m", "source_id": "inserjeunes_bts",
       "portee": "predecesseur", "predecesseur_nom": "BTS analyses de biologie medicale",
       "libelle": "Insertion, taux d'emploi à 6 mois (InserJeunes, BTS analyses de biologie medicale)"}]
DN = [{**BM[0], "predecesseur_nom": "BTS dietetique",
       "libelle": "Insertion, taux d'emploi à 6 mois (InserJeunes, BTS dietetique)"}]


def _mal(texte: str, val: list[dict]) -> list[dict]:
    v = vf.verifier(texte, val)
    return vf.mal_nommes(texte, v["adosses"], val)


def test_taux_de_l_ancien_bts_dit_du_nouveau_est_mal_nomme():
    assert _mal("Au lycée Test, le BTS biologie médicale affiche 72 % d'emploi à 6 mois.", BM)
    assert _mal("Au lycée Test, le BTS diététique et nutrition affiche 72 % d'emploi à 6 mois.", DN)


def test_ancien_bts_nomme_passe():
    assert not _mal("Le BTS analyses de biologie médicale, qu'il remplace, affichait 72 % d'emploi à 6 mois.", BM)
    assert not _mal("L'ancien BTS diététique affichait 72 % d'emploi à 6 mois.", DN)
    assert not _mal("Le BTS diététique, son prédécesseur, affichait 72 % d'emploi à 6 mois.", DN)
