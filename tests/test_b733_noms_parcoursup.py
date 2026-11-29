"""B733 (ordre 2026-11-29-1626) : deux programmes d'une même école ne sortent plus sous le même nom.

Mesure qui l'a imposé (ref/b733-mesure-2026-11-29/PROPOSITION.md, base servie 6c6761484548, 29/11) : 217 groupes de
fiches Parcoursup ou d'université « rien ici ne les distingue » hors masters ; le nom du programme est dans la
cartographie du catalogue (`etab_nom`, `nm`), qui est le texte même de la page publique (3 190 pages en cache sur 3 190,
`titre_contre_carto.py`). Décisions de Jarvis du 29/11 (order-unblock) : deux champs distincts écrits à l'étape C, mot
pour mot, espaces normés, vides hors catalogue ; la marque « (sur Parcoursup : ...) » limitée aux champs qui diffèrent
dans le groupe ; `lire_fiche` dit toujours le nom Parcoursup ; un groupe que ces champs ne séparent pas garde sa phrase.

Levier de falsification (règle 9) : `ORIENTIA_SABOTAGE_V2=homonyme_sans_parcoursup` rend le comportement d'avant
(regroupement et ligne sans les noms Parcoursup) ; les tests des trois paires doivent alors rougir.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from src.chemins import ref
from tests.references import exiger, reference

BASE_B733 = Path(os.environ.get("B733_BASE") or ref("b733-construction-2026-11-29", "base_etape_c.sqlite"))
PAIRES = (("psup:31236", "psup:31239"), ("psup:26203", "psup:31992"), ("psup:26106", "psup:31981"))


# ── Étape C : les deux champs, mot pour mot ───────────────────────────────────────────────────────────────────────────
def test_noms_du_catalogue_mot_pour_mot_espaces_normes(tmp_path, monkeypatch):
    from src.collect import session_catalogue as sc
    carto = tmp_path / "carto.csv"
    carto.write_text(
        "annee;etab_nom;nm;gta\n"
        "2026;EDC Paris Business School - Programme Grande Ecole - Luxury Management Track- Campus de Paris-Puteaux (92);"
        "Formation des écoles de commerce et de management Bac + 5;31982\n"
        "2026;emlyon business school - Global BBA - Campus de Lyon (Lyon 7e  Arrondissement - 69);"
        "Formation des écoles de commerce\tet de management Bac + 4 ;26203\n", encoding="utf-8")
    monkeypatch.setattr(sc, "chemin_cartographie", lambda: carto)
    noms = sc.noms_parcoursup_par_gta()
    # La casse, la ponctuation et l'oubli d'espace de la source (« Track- Campus ») restent ; seuls les blancs sont normés.
    assert noms["31982"] == ("EDC Paris Business School - Programme Grande Ecole - Luxury Management Track- Campus de "
                             "Paris-Puteaux (92)", "Formation des écoles de commerce et de management Bac + 5")
    assert noms["26203"] == ("emlyon business school - Global BBA - Campus de Lyon (Lyon 7e Arrondissement - 69)",
                             "Formation des écoles de commerce et de management Bac + 4")


def test_poser_noms_seulement_aux_fiches_du_catalogue():
    from src.collect.base_etape_c import poser_noms_parcoursup
    formations = [{"id": "psup:1", "espace": "psup", "identifiant_source": "1"},
                  {"id": "psup_app:2", "espace": "psup_app", "identifiant_source": "2"},
                  {"id": "psup:3", "espace": "psup", "identifiant_source": "3"},            # absente du catalogue
                  {"id": "mm:4", "espace": "mm", "identifiant_source": "1"},                # même code, autre espace
                  {"id": "univ:s5", "espace": "univ", "identifiant_source": "1"}]
    n = poser_noms_parcoursup(formations, {"1": ("École A (75)", "Bachelor X"), "2": ("École B (69)", "BTS Y")})
    assert [(f["etablissement_parcoursup"], f["intitule_parcoursup"]) for f in formations] == [
        ("École A (75)", "Bachelor X"), ("École B (69)", "BTS Y"), (None, None), (None, None), (None, None)]
    assert n == 2


def test_schema_porte_les_deux_colonnes():
    import sqlite3
    from src.base_c import SCHEMA
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMA)
    cols = [r[1] for r in con.execute("PRAGMA table_info(formation)")]
    assert cols[-2:] == ["etablissement_parcoursup", "intitule_parcoursup"]


# ── Rendu : une fonction isolée ───────────────────────────────────────────────────────────────────────────────────────
def test_marque_parcoursup_limitee_aux_champs_qui_different():
    from src.v2.outils import marque_parcoursup
    groupe = [("CY Tech - Cergy (95)", "Ingénieur option Physiques"), ("CY Tech - Cergy (95)", "Ingénieur option Économie")]
    assert marque_parcoursup(groupe[0], groupe) == " (sur Parcoursup : Ingénieur option Physiques)"
    groupe2 = [("EDC - French track (92)", "Bac + 5"), ("EDC - International track (92)", "Bac + 5")]
    assert marque_parcoursup(groupe2[1], groupe2) == " (sur Parcoursup : EDC - International track (92))"
    deux = [("A - Global BBA (69)", "Bac + 4"), ("A - Global BBA - Distanciel (69)", "Bac + 4 - distanciel")]
    assert marque_parcoursup(deux[1], deux) == " (sur Parcoursup : A - Global BBA - Distanciel (69) ; Bac + 4 - distanciel)"
    # Rien ne diffère, ou la fiche n'a pas de nom au catalogue : aucune marque, la phrase d'homonymie reste seule.
    assert marque_parcoursup(groupe[0], [groupe[0], groupe[0]]) == ""
    assert marque_parcoursup((None, None), [(None, None), groupe[0]]) == ""


# ── Sur la base neuve ─────────────────────────────────────────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def o():
    from src.v2.outils import Outils
    exiger(BASE_B733)
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    return Outils(chemin_base=BASE_B733)


def _ligne(o, fid: str) -> str:
    return o._nom_liste(fid, o.par_id[fid]["intitule"])


def _paires_separees(o) -> bool:
    return all(_ligne(o, a) != _ligne(o, b) and "sur Parcoursup : " in _ligne(o, a)
               and "rien ici ne les distingue" not in _ligne(o, a) + _ligne(o, b) for a, b in PAIRES)


@reference(BASE_B733)
def test_trois_paires_ne_sortent_plus_sous_le_meme_nom(o):
    assert _paires_separees(o)
    assert "option Physiques" in _ligne(o, "psup:31236") and "option Économie Finance" in _ligne(o, "psup:31239")
    assert "Global BBA - Campus de Lyon" in _ligne(o, "psup:26203") and "Parcours Talents" in _ligne(o, "psup:31992")
    assert "French track" in _ligne(o, "psup:26106") and "International track" in _ligne(o, "psup:31981")


@reference(BASE_B733)
def test_levier_rend_le_rendu_d_avant_et_rougit(monkeypatch):
    from src.v2.outils import Outils
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "homonyme_sans_parcoursup")
    x = Outils(chemin_base=BASE_B733)
    assert not _paires_separees(x)
    assert "rien ici ne les distingue" in _ligne(x, "psup:26106") and "sur Parcoursup" not in _ligne(x, "psup:26106")


@reference(BASE_B733)
def test_groupe_que_le_catalogue_ne_separe_pas_garde_sa_phrase(o):
    """Sciences Po, double licence Histoire : le catalogue donne le même nom aux deux fiches (exemples.txt, 29/11)."""
    for fid in ("psup:32552", "psup:32553"):
        t = _ligne(o, fid)
        assert "(homonyme : même nom, établissement et commune que 1 autre fiche ; rien ici ne les distingue" in t
        assert "sur Parcoursup" not in t


@reference(BASE_B733)
def test_lire_fiche_dit_toujours_le_nom_parcoursup(o):
    t = o.executer("lire_fiche", {"id": "psup:26106"}).texte
    assert ("Nom sur Parcoursup : EDC Paris Business School - Programme Grande Ecole - French track - Campus de "
            "Paris-Puteaux (92) ; Formation des écoles de commerce et de management Bac + 5") in t
    assert "Nom sur Parcoursup" in o.executer("lire_fiche", {"id": "psup:7596"}).texte     # fiche sans homonyme aussi
    assert "Nom sur Parcoursup" not in o.executer("lire_fiche", {"id": "mm:0900820SV72L"}).texte   # hors catalogue
