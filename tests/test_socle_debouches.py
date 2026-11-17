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
    # Amendement P1 bis (v1.2) : au grain de la mention, l'axe domaine est gardé par T-COHERENCE (égalité de mention
    # au même établissement, exact_code et valide) ; hors de ce grain, par T-DOMAINE.
    "matrice": {"T-MATRICE"}, "domaine_cle": {"T-COHERENCE"}, "domaine_large": {"T-DOMAINE"},
    "mention_relue_a_tort": {"T-COHERENCE"}, "mention_autre_domaine": {"T-COHERENCE"},
    "portee": {"T-PORTEE"}, "origine": {"T-ORIGINE"}, "niveau": {"T-NIVEAU"}, "statut": {"T-STATUT"},
    "relecteur": {"T-RELECTEUR"}, "derive": {"T-DERIVE"}, "b1": {"T-MATRICE"}, "qualificatifs": {"T-QUALIFICATIFS"},
    "licence": {"T-LICENCE"}, "sous_type": {"T-MATRICE"}, "resume": {"T-RESUME"},
    "predecesseur_option_croisee": {"T-B17-OPTION"},       # B17 (ordre 2026-10-08-1350)
}
# Les sabotages des domaines (rangement_*) ont leurs cibles dans tests/test_domaines.py, ceux du fil des maths (fil_*)
# dans tests/test_fil_maths.py.
# Domaines, fil des maths et métiers ont leurs propres tests de sabotage (test_domaines, test_fil_maths, test_metiers).
SABOTAGES_SOCLE = {n for n in gd.SABOTAGES if not n.startswith(("rangement_", "fil_", "metier_", "etape_"))}


def test_chaque_sabotage_a_sa_cible():
    assert set(CIBLES) == SABOTAGES_SOCLE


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
@pytest.mark.parametrize("nom", sorted(SABOTAGES_SOCLE))
def test_sabotage_rougit_sa_cible(nom, refs, tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    gd.saboter(con, nom)
    fautes, _ = gd.controler(con, refs)
    con.close()
    assert CIBLES[nom] <= set(fautes), f"{nom} : rouges {sorted(fautes)}, attendus {sorted(CIBLES[nom])}"


@SANS_BASE
def test_sabotage_derive_rougit_sur_la_valeur_pas_sur_la_couverture(refs, tmp_path):
    """B137 (13521) : T-DERIVE rougit aussi tant que la référence ne couvre pas toute la base ; le levier `derive` doit
    donc rougir par une valeur changée, pas par la couverture, sinon il ne prouve rien (base propre : 0 faute de valeur)."""
    def valeurs(saboter: bool) -> list:
        copie = tmp_path / f"base_{saboter}.sqlite"
        shutil.copyfile(VRAIE_BASE, copie)
        con = sqlite3.connect(copie)
        if saboter:
            gd.saboter(con, "derive")
        fautes, _ = gd.controler(con, refs)
        con.close()
        return [f for f in fautes.get("T-DERIVE", []) if f[0] != "couverture"]
    assert valeurs(False) == []
    assert valeurs(True), "le levier derive n'a fait rougir aucune valeur"


def _fautes(nom, refs, tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(VRAIE_BASE, copie)
    con = sqlite3.connect(copie)
    gd.saboter(con, nom)
    fautes, _ = gd.controler(con, refs)
    con.close()
    return set(fautes)


@SANS_BASE
def test_hors_grain_de_la_mention_le_domaine_de_la_fiche_reste_compare(refs, tmp_path):
    # S1 ter (fait de filière) : un lien relu à tort n'échappe pas à l'étage large comparé au domaine de la fiche.
    assert "T-DOMAINE" in _fautes("domaine_large", refs, tmp_path)


@SANS_BASE
def test_au_grain_de_la_mention_c_est_l_egalite_de_mention_qui_garde(refs, tmp_path):
    # Amendement P1 bis : DEG sur une mention ALL, et un lien valide relu à tort, rougissent par T-COHERENCE ;
    # T-DOMAINE ne compare plus ces faits au domaine de la fiche.
    for nom in ("mention_autre_domaine", "mention_relue_a_tort"):
        f = _fautes(nom, refs, tmp_path)
        assert "T-COHERENCE" in f and "T-DOMAINE" not in f, (nom, f)


@SANS_BASE
def test_vue_ne_rend_aucun_lien_a_relire():
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    # Liens vers des faits seulement : les rangements de domaine (v1.3) ont aussi des statuts, sans aucun fait.
    # Les liens du fil des maths (v1.5) sont comptés à part : leurs règles sont dans graphe_fil_maths.
    # Couverture, lot 2 (07/10) : les fiches de santé vers leur diplôme (correspondance_for_sante_2026), sans fait, aussi.
    # Couverture, lot 4 (08/10) : les fiches de BTS et de BUT vers leurs options et parcours, sans fait, aussi.
    # Lot L4 : l'alias de suite d'une licence (13655) est du fil, comme la mention qu'il remplace.
    fil = "('mention_licence_annexe_2026', 'mention_licence_annexe_2026_alias', 'seconde_mention_double_licence', " \
          "'mention_master_annexe_2026', 'paysage_mention_master', 'correspondance_for_sante_2026', " \
          "'correspondance_for_lot4_2026')"
    caches = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut IN ('propose', 'rejete') "
                                        f"AND nature = 'releve_de' AND regle_id NOT IN {fil}")}
    valides = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut = 'valide' AND nature = 'releve_de' "
                                         f"AND regle_id NOT IN {fil}")}
    # Fil des maths : seuls les rattachements d'insertion portent des faits ; les secondes mentions vont vers une
    # mention nationale, sans chiffre.
    caches_fil = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut IN ('propose', 'rejete') "
                                            "AND regle_id = 'paysage_mention_master'")}
    valides_fil = {r[0] for r in con.execute("SELECT de FROM lien WHERE statut = 'valide' "
                                             "AND regle_id = 'paysage_mention_master'")}
    # Témoins : 34 rejets (19 bachelors, 15 doubles diplômes) et 5 liens relus valides (décisions de Matteo 11277) ;
    # fil : 172 masters des maths (11360) et 281 masters info (11784, ligne de son périmètre) rattachés, aucun à relire.
    # Lot 1 éco-gestion (mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27) : + 47 rattachements d'établissement en propose
    # (paysage_etablissement), cachés, jamais rendus. Les 1 111 rattachements de masters éco, en relecture jusque-là, sont
    # validés par Matteo (13521, 26/10) : mesuré sur la base 2389eda134b9, 0 caché, 172 + 281 + 1 111 rattachés et rendus.
    # Lot L3 (mesuré le 27/10 sur la base L3 4993962823f9) : + 164 rattachements d'établissement proposés pour les licences
    # et BUT entrés par leur mention, cachés jusqu'à la relecture ; fil : + 33 masters « Pluridisciplinaire sciences »
    # sous 11360 et 4 816 masters des domaines neufs validés en 13645, 0 caché.
    # Lot L4 (mesuré le 27/10 sur la base L4 a664df8297eb) : + 140 écoles d'ingénieurs reliées au diplôme unique de leur
    # établissement (diplome_unique_ecole_ingenieur), proposées jusqu'à la relecture L4 ; les 164 doubles de L3 restent
    # proposés (motif « intitulé de double diplôme », levé lien par lien seulement).
    # Relectures L4 et P2 (base P2 7bcdbbe0b031, 29/10, B246) : les 140 écoles d'ingénieurs validées (13693 c), et 26 des
    # rattachements d'établissement proposés validés (B217, 13739) : 185 proposés + 34 rejets cachés, 5 + 140 + 26 valides.
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : cachés 219 -> 225 (11 fiches sorties ; 17 neuves en
    # rattachement d'établissement proposé, paysage_etablissement, cachés jusqu'à leur relecture) ; valides 171 -> 168
    # (24 sorties, 21 neuves) ; fil inchangé (6 506).
    assert len(caches) == 34 + 47 + 164 - 26 - 11 + 17 and len(valides) == 5 + 140 + 26 - 24 + 21 and len(caches_fil) == 0
    assert len(valides_fil) == 298 + 281 + 1111 + 4816
    rendus = {r[0] for r in con.execute("SELECT DISTINCT id FROM insertion_lue")}
    assert not caches & rendus and valides <= rendus and valides_fil <= rendus and not caches_fil & rendus


@SANS_BASE
def test_double_diplome_rejete_dit_seulement_qu_il_n_y_a_pas_de_chiffre():
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    r = con.execute("SELECT statut, raison, source_id, millesime FROM valeur WHERE id = 'psup:28456' "
                    "AND champ = 'insertion'").fetchone()
    assert r == ("non_disponible", "pas de chiffre officiel publié pour ce double diplôme", None, None)


@SANS_BASE
def test_temoin_psup_7596_lu_par_la_vue():
    # Jeu officiel InserSup relu par Jarvis le 23/09 (34 sortants ; 64,71 / 70,59 / 61,76) : il traverse le graphe.
    con = sqlite3.connect(f"file:{VRAIE_BASE}?mode=ro", uri=True)
    r = con.execute("SELECT effectif_sortants, taux_emploi_salarie_fr_6m, taux_emploi_salarie_fr_12m, "
                    "taux_emploi_salarie_fr_18m FROM insertion_lue WHERE id = 'psup:7596' AND rang = 1").fetchone()
    assert r == (34, 64.71, 70.59, 61.76)
