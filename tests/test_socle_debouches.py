"""Socle du graphe des débouchés (src/collect/graphe_debouches.py) : contrôles bloquants et leurs sabotages.

Contrat débouchés v1.1, sections 7.3 et 7.4 ; ordre 2026-10-02-2125. Chaque sabotage casse une garantie dans une
copie de la base construite ; le contrôle qui la garde doit rougir. La base propre doit être verte (témoin : sans
lui, un contrôle toujours rouge passerait ces tests).
"""
from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches as gd

RACINE = Path(__file__).resolve().parents[1]
VRAIE_BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_socle() -> bool:
    if not VRAIE_BASE.exists():
        return False
    with sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM sqlite_master WHERE name = 'fait'").fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_socle(), reason="base de l'étape C avec socle non construite")

# Sabotage -> contrôle(s) qui doivent rougir (contrat 7.3).
CIBLES = {
    "matrice": {"T-MATRICE"}, "domaine_cle": {"T-DOMAINE", "T-COHERENCE"}, "domaine_large": {"T-DOMAINE"},
    "portee": {"T-PORTEE"}, "origine": {"T-ORIGINE"}, "niveau": {"T-NIVEAU"}, "statut": {"T-STATUT"},
    "relecteur": {"T-RELECTEUR"}, "derive": {"T-DERIVE"}, "b1": {"T-MATRICE"}, "qualificatifs": {"T-QUALIFICATIFS"},
    "licence": {"T-LICENCE"}, "sous_type": {"T-MATRICE"}, "resume": {"T-RESUME"},
}


def test_chaque_sabotage_a_sa_cible():
    assert set(CIBLES) == set(gd.SABOTAGES)


def test_type_matrice_coupe_les_ecoles_d_ingenieurs():
    assert gd.type_matrice({"type": "ecole_ingenieur", "type_libelle": "Formation d'ingénieur en école d'ingénieurs, "
                            "recrutement post-bac (bac + 5)"}) == "ingenieur_cycle"
    assert gd.type_matrice({"type": "ecole_ingenieur", "type_libelle": "Bachelor d'une école d'ingénieurs, "
                            "recrutement post-bac (bac + 3)"}) == "bachelor_ecole"
    # Liste blanche : un libellé inconnu n'est jamais un cycle d'ingénieur.
    assert gd.type_matrice({"type": "ecole_ingenieur", "type_libelle": "autre"}) == "ecole_autre"
    assert gd.type_matrice({"type": "bts", "type_libelle": None}) == "bts"


def test_fin_observation():
    assert gd.fin_observation("2024", 18) == 2026
    assert gd.fin_observation("cumul 2023-2024", 12) == 2025
    assert gd.fin_observation("rentrée 2026/27", None) == 2026
    assert gd.fin_observation("session 2024 (néo-bacheliers inscrits en 2022)", None) == 2024
    assert gd.fin_observation(None, 12) is None


def test_vues_couvrent_les_colonnes_lues():
    con = sqlite3.connect(":memory:")
    gd.base_vide(con)
    assert [r[1] for r in con.execute("PRAGMA table_info(insertion_lue)")] == list(gd.COLONNES_INSERTION)
    assert [r[1] for r in con.execute("PRAGMA table_info(valeur_lue)")] == list(gd.COLONNES_VALEUR)


def test_source_sans_statut_de_licence_arrete_la_construction():
    refs = gd.References.charger()
    with pytest.raises(ValueError, match="sans niveau ni statut de licence"):
        gd.colonnes_source([{"source_id": "source_inconnue"}], refs)


@pytest.fixture(scope="module")
def refs():
    return gd.References.charger()


@SANS_BASE
def test_base_propre_verte(refs):
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    fautes, alarmes = gd.controler(con, refs)
    assert fautes == {}
    # Les sources au statut de licence SUPPOSÉ sont listées à chaque construction (décision Jarvis D3).
    assert any("SUPPOSÉ" in a for a in alarmes)


@SANS_BASE
@pytest.mark.parametrize("nom", sorted(gd.SABOTAGES))
def test_sabotage_rougit_sa_cible(nom, refs, tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    gd.saboter(con, nom)
    fautes, _ = gd.controler(con, refs)
    con.close()
    assert CIBLES[nom] <= set(fautes), f"{nom} : rouges {sorted(fautes)}, attendus {sorted(CIBLES[nom])}"


@SANS_BASE
def test_lien_valide_relu_a_tort_n_echappe_pas_au_domaine(refs, tmp_path):
    # S1 ter : T-COHERENCE ne juge que les exact_code ; seul l'axe domaine arrête un lien relu à tort.
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    gd.saboter(con, "domaine_large")
    fautes, _ = gd.controler(con, refs)
    assert "T-DOMAINE" in fautes and "T-COHERENCE" not in fautes


@SANS_BASE
def test_vue_ne_rend_aucun_lien_a_relire():
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    propose = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut = 'propose'")}
    rejete = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut = 'rejete'")}
    # Témoins : il y a bien des liens à relire et des liens rejetés, sinon le test ne dit rien.
    assert len(propose) == 20 and len(rejete) == 19
    rendus = {r[0] for r in con.execute("SELECT DISTINCT id FROM insertion_lue")}
    assert not (propose | rejete) & rendus


@SANS_BASE
def test_temoin_psup_7596_lu_par_la_vue():
    # Jeu officiel InserSup relu par Jarvis le 23/09 (34 sortants ; 64,71 / 70,59 / 61,76) : il traverse le graphe.
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    r = con.execute("SELECT effectif_sortants, taux_emploi_salarie_fr_6m, taux_emploi_salarie_fr_12m, "
                    "taux_emploi_salarie_fr_18m FROM insertion_lue WHERE id = 'psup:7596' AND rang = 1").fetchone()
    assert r == (34, 64.71, 70.59, 61.76)
