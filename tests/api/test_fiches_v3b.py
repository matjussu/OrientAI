"""V3b couche 1, C4 : API du panneau (`GET /v2/fiches`, trame `formations`) pour les fiches d'école.

- plateforme « ecole » pour une fiche neuve `univ:e…` (nature « ecole »), jamais « universite » (levier
  `ecole_en_universite`) ;
- raison d'absence propre aux écoles (levier `raison_univ_pour_ecole`) ;
- bloc additif `selon_ecole` : les lignes mêmes que le modèle lit (`src/v2/ecoles.lignes_ecole`, R1 et R2 du prix),
  avec les sources (levier `selon_ecole_absent`).

Le premier test tourne sans base ; les autres sur une base construite avec la couche 1 (`V3B_BASE_CONSTRUITE`, lecture
seule), sautés sans elle.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from src.api import fiches as F
from src.api import forme

BASE = os.environ.get("V3B_BASE_CONSTRUITE")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_CONSTRUITE absente")


def test_plateforme_ecole_et_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    assert forme.plateforme({"espace": "univ", "nature": "ecole"}) == "ecole"
    assert forme.plateforme({"espace": "univ", "nature": "site_universite"}) == "universite"
    assert forme.plateforme({"espace": "psup"}) == "parcoursup"
    assert "ecole" in forme.ORDRE_PLATEFORMES
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "ecole_en_universite")
    assert forme.plateforme({"espace": "univ", "nature": "ecole"}) == "universite"


@pytest.fixture()
def con():
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    yield c
    c.close()


def _une(con, sql: str) -> str:
    return con.execute(sql).fetchone()[0]


@avec_base
def test_fiche_neuve_ecole(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    fid = _une(con, "SELECT id FROM formation WHERE id LIKE 'univ:e%' ORDER BY id")
    fi = F.lire(con, [fid])["fiches"][0]
    assert fi["plateforme"] == "ecole"
    assert fi["absences"] and {a["raison"] for a in fi["absences"]} == {F.RAISON_ECOLE}
    assert fi["selon_ecole"]["lignes"][0].startswith("On y entre") and fi["selon_ecole"]["sources"]
    assert not any(l.startswith("- ") for l in fi["selon_ecole"]["lignes"])
    for levier, verifier in (("ecole_en_universite", lambda x: x["plateforme"] == "universite"),
                             ("raison_univ_pour_ecole", lambda x: {a["raison"] for a in x["absences"]} == {F.RAISON_UNIV}),
                             ("selon_ecole_absent", lambda x: "selon_ecole" not in x)):
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
        assert verifier(F.lire(con, [fid])["fiches"][0]), levier


@avec_base
def test_fiche_enrichie_et_apprentissage(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    enrichie = F.lire(con, ["psup:26156"])["fiches"][0]          # bachelor de l'ESSEC (cas 1 de la conception)
    assert enrichie["plateforme"] == "parcoursup" and "même valeur qu'une licence" in " ".join(
        enrichie["selon_ecole"]["lignes"])
    app = _une(con, "SELECT v.id FROM valeur v JOIN valeur e ON e.id = v.id AND e.champ = 'ecole_cle' WHERE v.id LIKE "
                    "'psup_app:%' AND v.champ = 'cout.gratuit_pour_l_apprenti' AND v.valeur_num = 1 ORDER BY v.id")
    prix = [l for l in F.lire(con, [app])["fiches"][0]["selon_ecole"]["lignes"] if l.startswith("Prix")]
    assert len(prix) == 1 and prix[0].startswith("Prix : gratuit pour l'apprenti")


@avec_base
def test_fiche_sans_couche1_sans_bloc(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    fid = _une(con, "SELECT id FROM formation WHERE espace = 'psup' AND id NOT IN (SELECT id FROM valeur WHERE champ = "
                    "'ecole_cle') ORDER BY id")
    assert "selon_ecole" not in F.lire(con, [fid])["fiches"][0]


@avec_base
def test_trame_formations_bloc_ecole(con, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    neuve = _une(con, "SELECT id FROM formation WHERE id LIKE 'univ:e%' ORDER BY id")
    trame = forme.formations({"designees": [neuve, "psup:26156"]}, con)
    assert [b["plateforme"] for b in trame["blocs"]] == ["parcoursup", "ecole"]


@avec_base
def test_panneau_sans_consigne_du_modele_ni_jargon(con, monkeypatch):
    """D2 : la date du visa et « à ne donner que si l'élève le demande » ne vont pas au panneau ; aucun mot de notre
    collecte (T-JARGON : « jeu ») dans une raison ou une ligne du panneau. Levier `consigne_au_panneau`."""
    from src.collect import jargon
    from src.collect.controles_v3b import MARQUE_DEMANDE
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    ids = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'ecole_valeur_diplome' ORDER BY id LIMIT 20")]
    fs = F.lire(con, ids)["fiches"]
    lignes = [l for f in fs for l in f["selon_ecole"]["lignes"]]
    raisons = [a["raison"] for f in fs for a in f["absences"] if a["raison"]]
    assert len(fs) == 20 and not [l for l in lignes if MARQUE_DEMANDE in l or "Mot officiel" in l]
    assert [t for t in lignes + raisons if jargon.mots_internes(t)] == []
    assert any(l.startswith("Ce que vaut le diplôme") for l in lignes)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "consigne_au_panneau")
    assert any(MARQUE_DEMANDE in l for f in F.lire(con, ids)["fiches"] for l in f["selon_ecole"]["lignes"])


@avec_base
def test_ecole_sans_annee_pour_la_frise(con, monkeypatch):
    """B536 : l'année d'une école (sa porte, L1 à M2) n'est pas envoyée au front, qui la lirait comme une année d'études."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    fid = _une(con, "SELECT id FROM formation WHERE id LIKE 'univ:e%' ORDER BY id")
    assert "annee" not in F.lire(con, [fid])["fiches"][0]
    assert "annee" not in forme.formations({"designees": [fid]}, con)["blocs"][0]["formations"][0]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "annee_ecole_envoyee")
    assert F.lire(con, [fid])["fiches"][0].get("annee")
