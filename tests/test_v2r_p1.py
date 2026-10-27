"""Train P1, version v2r (ordre 2026-10-27-1915) : ce que la version change dans src/v2 pour servir la base L3.

Lisent la base locale (`data/processed/base_etape_c.sqlite`) : ignorés si elle n'est pas une base de P1 (une clé
d'affichage des domaines ouverts par L0 à L3 absente), donc ignorés en CI comme les autres tests de base. Hors ligne.
"""
from __future__ import annotations

import sqlite3
import time
from pathlib import Path

import pytest

from src.v2 import outils as o
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_p1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM formation WHERE domaine = 'enseignement'").fetchone()[0] > 0


SANS_BASE_P1 = pytest.mark.skipif(not _base_p1(), reason="base de P1 (domaines de L0 à L3) absente")


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(str(BASE), True)


def _ids_cpge(regle: str) -> list[str]:
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return [r[0] for r in con.execute(
            "SELECT id FROM formation WHERE type = 'cpge' AND domaine_regle = ? ORDER BY id LIMIT 2", (regle,))]


# ── B212 : la chaîne scientifique réservée aux voies scientifiques ─────────────────────────────
@SANS_BASE_P1
@pytest.mark.parametrize("regle", ["L01", "L02", "L03"])
def test_cpge_litteraire_sans_chaine_scientifique(outils, regle):
    """Témoins tirés de la base (règle 13 iii) : une fiche par règle littéraire de la table A."""
    for fid in _ids_cpge(regle):
        r = outils.executer("metiers", {"id": fid}, EtatConversation())
        assert r.erreur is None and "pas encore relue" in r.texte
        assert not any(x in r.texte for x in ("étoilées", "MP*", "X-ENS", "Mines-Ponts", "banques"))


@SANS_BASE_P1
def test_cpge_scientifique_garde_sa_chaine(outils):
    for regle in ("M01", "I10"):
        for fid in _ids_cpge(regle):
            assert "étoilées" in outils.executer("metiers", {"id": fid}, EtatConversation()).texte


@SANS_BASE_P1
def test_b212_falsification(outils, monkeypatch):
    """Le levier rend la chaîne d'avant (classes étoilées) à une CPGE littéraire : le test d'au-dessus rougirait."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prepa_voie_non_scientifique_ignoree")
    fid = _ids_cpge("L01")[0]
    assert "étoilées" in outils.executer("metiers", {"id": fid}, EtatConversation()).texte


@pytest.mark.parametrize("texte, attendu", [
    ("hypokhâgne", "LITT"), ("khâgne", "LITT"), ("prépa B/L", "LITT"), ("prépa A/L", "LITT"),
    ("prépa littéraire", "LITT"), ("prépa Chartes", "LITT"),
    ("école des chartes", None), ("licence lettres", None), ("à l'université", None),
    ("MPSI", "MPSI"), ("prépa ECG", "ECG"), ("prépa", "CPGE"), ("prépa MP", "2e:MP")])
def test_voie_litteraire_demandee(texte, attendu):
    from src.v2 import prepas as pp
    assert pp.voie_demandee(texte) == attendu


def test_voie_litteraire_falsification(monkeypatch):
    from src.v2 import prepas as pp
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "prepa_litteraire_ignoree")
    assert pp.voie_demandee("prépa B/L") == "CPGE"          # la lecture d'avant : une prépa sans voie
    texte, meta, _ = pp.chaine("CPGE")
    assert "étoilées" in texte                               # et donc la chaîne scientifique


def test_chaine_litteraire_sans_contenu_scientifique():
    from src.v2 import prepas as pp
    texte, meta, valeurs = pp.chaine("LITT")
    assert meta["prepa"] == "LITT" and valeurs == [] and "pas encore relue" in texte
    assert not any(x in texte for x in ("étoilées", "MP*", "X-ENS", "Mines-Ponts", "banques"))


# ── B194 : sigles de BTS et de BUT ────────────────────────────────────────────────────────────
@pytest.mark.parametrize("mention, deplie", [
    ("BTS MCO", "BTS management commercial operationnel"), ("BTS cg", "BTS comptabilite et gestion"),
    ("BUT GEII", "BUT genie electrique et informatique industrielle"),
    ("BTSA ACSE", "BTS analyse conduite et strategie de l entreprise agricole"),
    ("BTS HSE", None),                     # deux lectures (BUT et master) : pas de choix
    ("BTS management commercial", None), ("licence MIASHS", None), ("BTS XYZ", None)])
def test_sigle_deplie(mention, deplie):
    from src.v2 import metiers as mt
    assert mt.sigle_deplie(mention) == deplie


@SANS_BASE_P1
def test_metiers_par_sigle_de_bts(outils, monkeypatch):
    r = outils.executer("metiers", {"mention": "BTS MCO"}, EtatConversation())
    assert r.erreur is None and r.texte.startswith("Métiers de BTS management commercial opérationnel")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sigle_metiers_ignore")
    assert outils.executer("metiers", {"mention": "BTS MCO"}, EtatConversation()).erreur == "filtre_invalide"


def test_sigles_bts_but_tous_lus_par_la_recherche():
    """Chaque sigle écrit par le script de P1 garde sa lecture dans la table relue (le sigle lui-même compris)."""
    from docs.couverture.p1.sigles_bts_but import STAPS, TABLE
    for sigle, (_, lecture, _) in {**TABLE, "staps": STAPS}.items():
        assert o.SIGLES[sigle][:2] == [sigle, lecture], sigle
        assert lecture.split() in o.termes(sigle)[0] and [sigle] in o.termes(sigle)[0]


# ── B195 : rangements lus une fois, sorties identiques ─────────────────────────────────────────
@SANS_BASE_P1
@pytest.mark.parametrize("args", [
    {"domaines": ["sciences_humaines"], "types": ["licence", "las"]},
    {"domaines": ["info"], "types": ["cpge"]},
    {"domaines": ["maths"], "communes": ["Poitiers"]},
    {"domaines": ["sante"], "regions": ["Bretagne"]}])
def test_rangements_lus_une_fois_sorties_identiques(outils, monkeypatch, args):
    """Mesure complète (21 appels, avant/après) : docs/couverture/p1/mesures/b195_avant_apres_base_l3.json. Le levier
    rejoue la requête par fiche de la v2p ; une sortie différente rougit."""
    apres = outils.executer("chercher_formations", args, EtatConversation()).texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rangements_par_requete")
    assert outils.executer("chercher_formations", args, EtatConversation()).texte == apres


@SANS_BASE_P1
def test_perimetre_s_ouvre_vite():
    """Mesure du 27/10 sur la base L3 : 175 s avec une requête par formation, 0,9 s après (vue lue une fois). Plafond de
    20 s : un choix (le démarrage de Railway attend /health), pas une mesure."""
    from src.v2.perimetre import Perimetre
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        t0 = time.perf_counter()
        Perimetre.depuis_base(con)
        assert time.perf_counter() - t0 < 20
