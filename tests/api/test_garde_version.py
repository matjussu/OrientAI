"""Garde de version au démarrage local (`src/api/garde_version.py`, ordre 2026-11-28-2047).

Vecteur : le bloc `v2` RÉEL du `/health` de prod, relevé le 05/12 à 13:52Z (après la fusion de #390), relance du cerveau rallumée depuis 12h02
Paris (`tests/fixtures/health_prod_v2_2026-12-05.json`, ordre 2026-12-05-1203). Celui du 03/12 à 09:53Z, relance
éteinte (`health_prod_v2_2026-12-03-eteinte.json`), sert au témoin de l'état d'avant ; celui de 08:57Z le 03/12 (B846)
et celui du 28/11 restent pour `tests/api/test_relance_cerveau.py` et l'historique. Pas une forme écrite à la main. Le bloc local est construit par les vraies fonctions `sante()` des trois réglages, sous
l'environnement de `scripts/reglages_prod.env` ou sans lui : ce que lirait le serveur.
Aucun réseau : la lecture de la prod est injectée.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from src.api import cerveau, garde_version as gv, limite_tour, mode_verificateur

RACINE = Path(__file__).resolve().parents[2]
PROD = json.loads((RACINE / "tests/fixtures/health_prod_v2_2026-12-05.json").read_text(encoding="utf-8"))["v2"]
PROD_ETEINTE = json.loads((RACINE / "tests/fixtures/health_prod_v2_2026-12-03-eteinte.json").read_text(
    encoding="utf-8"))["v2"]
# Ces tests jugent les réglages, pas les empreintes : le relevé éteint du 03/12 porte le src_v2_sha d'avant la fusion de
# #390 (b7c935009469), on lui donne celles de la prod du jour, sinon l'écart d'empreinte s'ajoute au réglage compté.
PROD_ETEINTE = PROD_ETEINTE | {k: PROD[k] for k in gv.EMPREINTES}
MAIN = {"commit": "a761a959", "branche": "main"}
BASE = Path("/x/base_etape_c.sqlite")
VARIABLES = ("ORIENTIA_CERVEAU", "ORIENTIA_CERVEAU_SECOURS", "ORIENTIA_VERIFICATEUR", "ORIENTIA_ECHEANCE_S",
             "SCALEWAY_API_KEY", "RAILWAY_PROJECT_ID", "ORIENTIA_GARDE_VERSION", "ORIENTIA_CERVEAU_RELANCE")


@pytest.fixture
def env_vierge(monkeypatch):
    for v in VARIABLES:
        monkeypatch.delenv(v, raising=False)
    return monkeypatch


def reglages_prod() -> dict:
    lignes = (RACINE / "scripts/reglages_prod.env").read_text(encoding="utf-8").splitlines()
    return dict(l.split("=", 1) for l in lignes if l.strip() and not l.startswith("#"))


def local(**empreintes) -> dict:
    """Bloc local tel que le serveur le construit (`ServiceV2.sante`), empreintes de la prod sauf surcharge."""
    s = {k: PROD[k] for k in gv.EMPREINTES} | empreintes
    return s | {"cerveau": cerveau.sante(cerveau.choix()), "verificateur": mode_verificateur.sante(mode_verificateur.choix()),
                "limite_tour": limite_tour.sante(limite_tour.choix())}


def alertes(lignes) -> list[str]:
    return [t for n, t in lignes if n == "alerte"]


def test_reglages_prod_rendent_les_valeurs_de_la_prod(env_vierge):
    for k, v in reglages_prod().items():
        env_vierge.setenv(k, v)
    env_vierge.setenv("SCALEWAY_API_KEY", "factice")
    assert alertes(gv.bilan(local(), MAIN, BASE, PROD, None)) == []


def test_defaut_local_montre_les_quatre_ecarts(env_vierge):
    """Relance rallumée en prod le 05/12 à 12h02 : le défaut local (éteinte) redevient un écart, le quatrième."""
    a = alertes(gv.bilan(local(), MAIN, BASE, PROD, None))
    assert len(a) == 4, a
    for variable in ("ORIENTIA_CERVEAU_SECOURS", "ORIENTIA_VERIFICATEUR", "ORIENTIA_ECHEANCE_S",
                     "ORIENTIA_CERVEAU_RELANCE"):
        assert any(variable in x for x in a), (variable, a)
    assert any("local None / prod scaleway" in x for x in a) and any("local actif / prod observation" in x for x in a)


def test_empreinte_differente_avertit_et_la_nomme(env_vierge):
    a = alertes(gv.bilan(local(version="v2g", src_v2_sha="5433d6b5a824"), MAIN, BASE, PROD, None))
    pas_prod = [x for x in a if "n'est pas la prod" in x]
    assert len(pas_prod) == 1 and "version local v2g / prod v2x" in pas_prod[0] and "src_v2_sha" in pas_prod[0]
    assert "prompt_fichier_sha" not in pas_prod[0]


def test_empreintes_identiques_le_disent(env_vierge):
    lignes = gv.bilan(local(), MAIN, BASE, PROD, None)
    assert ("info", "empreintes identiques à la prod (" + ", ".join(gv.EMPREINTES) + ") ; " + gv.PORTEE) in lignes
    assert "même code non prouvé" in gv.PORTEE
    assert "commit a761a959, branche main" in lignes[0][1] and str(BASE) in lignes[0][1]


@pytest.mark.parametrize("branche", ["docs/f4-fil-maths-prod", "détachée"])
def test_branche_autre_que_main_avertit(env_vierge, branche):
    a = alertes(gv.bilan(local(), {"commit": "x", "branche": branche}, BASE, PROD, None))
    assert any(f"branche {branche}, pas main" in x for x in a)


def test_prod_injoignable_le_dit_sans_lever(env_vierge):
    lignes = gv.bilan(local(), MAIN, BASE, None, "URLError: <urlopen error timed out>")
    assert any(n == "alerte" and "prod injoignable (URLError" in t for n, t in lignes)
    # Quatre réglages depuis le lot 2 (ordre 2026-12-03-0027) : la relance du cerveau s'ajoute aux trois du 28/11.
    assert sum("réglage" in t for _, t in lignes) == 4


def test_reglages_du_jour_contre_la_prod_eteinte_du_03_12_font_un_ecart(env_vierge):
    """Les réglages du 05/12 (relance à 1) contre la prod relevée le 03/12 après 10h43 (relance éteinte) : un écart, la
    relance seule, `local 1 / prod None`."""
    for k, v in reglages_prod().items():
        env_vierge.setenv(k, v)
    env_vierge.setenv("SCALEWAY_API_KEY", "factice")
    assert reglages_prod()["ORIENTIA_CERVEAU_RELANCE"] == "1"
    a = alertes(gv.bilan(local(), MAIN, BASE, PROD_ETEINTE, None))
    assert len(a) == 1 and "ORIENTIA_CERVEAU_RELANCE" in a[0] and "local 1 / prod None" in a[0], a


def test_temoin_reglages_d_avant_rougissent_contre_la_prod_du_jour(env_vierge):
    """Témoin : les réglages de prod d'avant cette PR (sans ligne `ORIENTIA_CERVEAU_RELANCE`, #388) contre la prod
    relevée le 05/12 (allumée) donnent un écart ; contre la prod éteinte du 03/12, aucun. La garde distingue donc bien
    les deux états, et le fichier d'avant aurait rougi."""
    for k, v in reglages_prod().items():
        if k != "ORIENTIA_CERVEAU_RELANCE":
            env_vierge.setenv(k, v)
    env_vierge.setenv("SCALEWAY_API_KEY", "factice")
    assert alertes(gv.bilan(local(), MAIN, BASE, PROD_ETEINTE, None)) == []
    a = alertes(gv.bilan(local(), MAIN, BASE, PROD, None))
    assert len(a) == 1 and "local None / prod 1" in a[0], a


def test_annoncer_journalise_et_ne_leve_jamais(env_vierge, caplog):
    def lire():
        raise RuntimeError("panne de lecture")
    with caplog.at_level(logging.INFO):
        assert gv.annoncer(lambda: (local(), BASE), logging.getLogger("t"), lire=lambda: (PROD, None))
        assert alertes(gv.annoncer(lambda: (local(), BASE), logging.getLogger("t"), lire=lire)) == [
            "garde de version en échec : panne de lecture"]
    assert "garde de version : moteur local : version v2x" in caplog.text


@pytest.mark.parametrize("variable, valeur", [("RAILWAY_PROJECT_ID", "a6e661aa"), ("ORIENTIA_GARDE_VERSION", "off")])
def test_inactive_sur_railway_et_sur_demande(env_vierge, variable, valeur):
    env_vierge.setenv(variable, valeur)

    def lire():
        raise AssertionError("la prod ne doit pas être lue")
    def lire_local():
        raise AssertionError("inactive, la garde ne doit rien évaluer")
    assert gv.annoncer(lire_local, logging.getLogger("t"), lire=lire) == []


def test_le_serveur_annonce_au_demarrage(env_vierge, caplog):
    """Le branchement dans le `lifespan` : sans lui, les tests ci-dessus passeraient et rien ne s'afficherait."""
    from fastapi.testclient import TestClient

    from src.api import server
    env_vierge.setattr(gv, "lire_prod", lambda: (None, "hors ligne (test)"))
    with caplog.at_level(logging.INFO), TestClient(server.app):
        pass
    assert "garde de version : moteur local : version" in caplog.text
    assert "prod injoignable (hors ligne (test))" in caplog.text


def test_inactive_le_demarrage_n_appelle_jamais_sante(env_vierge, caplog):
    """Chemin de prod strictement inchangé (relecture de Jarvis, PR #361) : sous Railway, `ServiceV2.sante()` et
    `chemin_base()` ne sont pas appelés par la garde au démarrage."""
    from fastapi.testclient import TestClient

    from src.api import server
    env_vierge.setenv("RAILWAY_PROJECT_ID", "a6e661aa")
    appels = []
    env_vierge.setattr(server, "_lire_local_garde", lambda: appels.append(1) or ({}, BASE))
    with caplog.at_level(logging.INFO), TestClient(server.app):
        pass
    assert appels == [] and "garde de version" not in caplog.text


def test_sante_qui_leve_en_local_n_empeche_pas_le_demarrage(env_vierge, caplog):
    from fastapi.testclient import TestClient

    from src.api import server

    def leve():
        raise RuntimeError("sante en panne")
    env_vierge.setattr(server, "_lire_local_garde", leve)
    env_vierge.setattr(gv, "lire_prod", lambda: (None, "hors ligne (test)"))
    with caplog.at_level(logging.INFO), TestClient(server.app) as client:
        assert client.get("/health").status_code == 200
    assert "garde de version : garde de version en échec : sante en panne" in caplog.text
