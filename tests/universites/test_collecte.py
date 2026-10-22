"""Garde-fous du collecteur de sites d'université (ordre 2026-10-22-1435) : robots.txt et cadence.

Hors ligne : urlopen est remplacé par un faux qui compte les appels. Chaque garde est rejouée sous son levier
ORIENTIA_SABOTAGE_COLLECTE et doit alors rougir (règle 9) : sinon le test ne prouverait rien.
"""

from __future__ import annotations

import io
import json
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "universites"))
import collecte  # noqa: E402

BASE = "https://exemple.univ.test"
# Forme réelle des règles de Dauphine (avec joker). La première version de ce test écrivait la règle sans joker et
# restait verte pendant que le collecteur demandait 212 pages interdites (22/10) : un test qui invente sa donnée.
ROBOTS = "User-agent: *\nDisallow: /formations/detail-de-lue/*\n"


class FauxReseau:
    def __init__(self):
        self.appels: list[tuple[str, float]] = []

    def __call__(self, req, timeout=30):
        self.appels.append((req.full_url, time.monotonic()))

        class R(io.BytesIO):
            status = 200

            def geturl(self_inner):
                return req.full_url

            def __enter__(self_inner):
                return self_inner

            def __exit__(self_inner, *a):
                return False

        return R(b"<html><main><h1>ok</h1></main></html>")


@pytest.fixture
def collecteur(tmp_path, monkeypatch):
    # robots.txt déjà en cache : le constructeur ne fait aucune requête.
    (tmp_path / "pages").mkdir()
    robots = tmp_path / "pages" / "robots.html"
    robots.write_text(ROBOTS, encoding="utf-8")
    (tmp_path / "index.jsonl").write_text(json.dumps({
        "url": f"{BASE}/robots.txt", "url_finale": f"{BASE}/robots.txt", "statut": 200,
        "consulte_le": "2026-10-22T00:00:00+00:00", "sha256": "x", "chemin": str(robots)}) + "\n", encoding="utf-8")
    reseau = FauxReseau()
    monkeypatch.setattr(collecte.urllib.request, "urlopen", reseau)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_COLLECTE", raising=False)
    return collecte.Collecteur("test", BASE, cache=tmp_path), reseau


def test_url_interdite_jamais_demandee(collecteur):
    c, reseau = collecteur
    with pytest.raises(collecte.RobotsInterdit):
        c.lire(f"{BASE}/formations/detail-de-lue/ue/FRUAI0750736TCOEN3LBF1X15")
    assert reseau.appels == []
    c.lire(f"{BASE}/formations/masters")  # témoin positif : une URL permise part bien
    assert len(reseau.appels) == 1


def test_levier_robots_fait_rougir(collecteur, monkeypatch):
    c, reseau = collecteur
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COLLECTE", "robots")
    c.lire(f"{BASE}/formations/detail-de-lue/ue/X")
    assert len(reseau.appels) == 1  # la garde sautée, la requête interdite part : le test précédent rougirait


def test_cadence_une_requete_par_seconde(collecteur):
    c, reseau = collecteur
    for i in range(3):
        c.lire(f"{BASE}/formations/p{i}")
    ecarts = [b[1] - a[1] for a, b in zip(reseau.appels, reseau.appels[1:])]
    assert len(ecarts) == 2 and min(ecarts) >= collecte.INTERVALLE - 0.01


def test_levier_cadence_fait_rougir(collecteur, monkeypatch):
    c, reseau = collecteur
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COLLECTE", "cadence")
    for i in range(3):
        c.lire(f"{BASE}/formations/p{i}")
    ecarts = [b[1] - a[1] for a, b in zip(reseau.appels, reseau.appels[1:])]
    assert max(ecarts) < collecte.INTERVALLE / 2


def test_cache_relu_sans_requete(collecteur):
    c, reseau = collecteur
    c.lire(f"{BASE}/formations/masters")
    p = c.lire(f"{BASE}/formations/masters")
    assert p.depuis_cache and len(reseau.appels) == 1
    lignes = (c.cache / "index.jsonl").read_text(encoding="utf-8").splitlines()
    e = json.loads(lignes[-1])
    assert e["url"] == f"{BASE}/formations/masters" and e["consulte_le"] and e["sha256"]


def test_hors_site_refuse(collecteur):
    c, reseau = collecteur
    with pytest.raises(ValueError):
        c.lire("https://ailleurs.test/formations")
    assert reseau.appels == []


# ── robots.txt réel de Dauphine ───────────────────────────────────────────────────────────────────────────────────
# Copie octet pour octet de https://dauphine.psl.eu/robots.txt lu le 22/10 (empreinte vérifiée ci-dessous contre celle
# de la page du cache). Le test reste hors ligne (tests/test_hors_ligne.py) ; la lecture en direct se fait dans
# scripts/universites/audit_robots.py.
ROBOTS_REEL = Path(__file__).parent / "robots_dauphine_2026-10-22.txt"
SHA_ROBOTS_REEL = "89a0c8de30b15446"
D = "https://dauphine.psl.eu"
INTERDITES = [  # trois familles de règles différentes, plus la famille de l'incident
    f"{D}/formations/detail-de-lue/ue/FRUAI0750736TCOEN3LBF1X15",  # Disallow: /formations/detail-de-lue/*
    f"{D}/recherche-interne/annuaire",  # Disallow: /recherche-interne/*
    f"{D}/eclairages/recherche-avancee",  # Disallow: /eclairages/recherche*
    f"{D}/fileadmin_exed/doc.pdf",  # Disallow: /fileadmin_exed/*
    f"{D}/recherche/cvtheque?tx_solr%5Bq%5D=x",  # Disallow: /recherche/cvtheque?tx_solr*
    f"{D}/typo3/index.php",  # Disallow: /typo3/ (sans joker)
]
PERMISES = [
    f"{D}/formations/masters",
    f"{D}/eclairages/dossier/un-dossier",  # Allow: /eclairages/dossier/* plus long que Disallow: /eclairages/dossier
    f"{D}/recherche/cvtheque/une-fiche",  # Allow: /recherche/cvtheque/*
    f"{D}/typo3/sysext/frontend/Resources/Public/x.css",  # Allow plus long que Disallow: /typo3/
]


def test_copie_du_robots_reel_inchangee():
    import hashlib
    assert hashlib.sha256(ROBOTS_REEL.read_bytes()).hexdigest().startswith(SHA_ROBOTS_REEL)


@pytest.mark.parametrize("url", INTERDITES)
def test_robots_reel_interdites(url):
    assert not collecte.Robots(ROBOTS_REEL.read_text(encoding="utf-8"), collecte.UA).autorise(url)


@pytest.mark.parametrize("url", PERMISES)
def test_robots_reel_permises(url):
    assert collecte.Robots(ROBOTS_REEL.read_text(encoding="utf-8"), collecte.UA).autorise(url)


def test_ancien_analyseur_aveugle_sur_les_memes_urls():
    """Témoin : sur les mêmes URL et le même fichier, l'analyseur fautif (urllib.robotparser) en laisse passer au moins
    3. C'est ce qui rend test_robots_reel_interdites discriminant : il aurait rougi sur la version de l'incident."""
    import urllib.robotparser
    r = urllib.robotparser.RobotFileParser()
    r.parse(ROBOTS_REEL.read_text(encoding="utf-8").splitlines())
    passent = [u for u in INTERDITES if r.can_fetch(collecte.UA, u)]
    assert len(passent) >= 3, passent


def test_ua_sans_identite_personnelle():
    assert "@" not in collecte.UA and collecte.UA.startswith("OrientAI-cartographie/")


# ── Gardes au moment de la requête (Jarvis, 22/10, après les deux écarts du jour) ────────────────────────────────
def test_doublon_http_jamais_redemande(collecteur):
    """Cas réel du 22/10 : 589 pages redemandées sous http:// alors que leur adresse https était en cache."""
    c, reseau = collecteur
    c.lire(f"{BASE}/formations/masters/finance/m1")
    c.lire(f"{BASE.replace('https://', 'http://')}/formations/masters/finance/m1")
    c.lire(f"{BASE}/formations/masters/finance/m1/")
    c.lire(f"{BASE.replace('exemple', 'EXEMPLE')}/formations/masters/finance/m1#programme")
    assert len(reseau.appels) == 1


def test_levier_normalisation_fait_rougir(collecteur, monkeypatch):
    c, reseau = collecteur
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COLLECTE", "normalisation")
    c.lire(f"{BASE}/formations/masters/finance/m1")
    c.lire(f"{BASE.replace('https://', 'http://')}/formations/masters/finance/m1")
    assert len(reseau.appels) == 2


def test_interdite_sous_une_autre_ecriture(collecteur):
    """Le cas de l'incident sous les écritures que la découverte de liens rencontre (http, « / » final)."""
    c, reseau = collecteur
    for u in (f"{BASE.replace('https://', 'http://')}/formations/detail-de-lue/ue/FRUAI0750736TCOEN3LBF1X15",
              f"{BASE}/formations/detail-de-lue/ue/FRUAI0750736TCOEN3LBF1X15/"):
        with pytest.raises(collecte.RobotsInterdit):
            c.lire(u)
    assert reseau.appels == []


def test_budget_arrete_la_passe(collecteur):
    c, reseau = collecteur
    c.budget = 2
    c.lire(f"{BASE}/formations/p0")
    c.lire(f"{BASE}/formations/p1")
    with pytest.raises(collecte.BudgetDepasse):
        c.lire(f"{BASE}/formations/p2")
    assert len(reseau.appels) == 2
    c.lire(f"{BASE}/formations/p0")  # une page en cache ne coûte rien et reste lisible


def test_levier_budget_fait_rougir(collecteur, monkeypatch):
    c, reseau = collecteur
    monkeypatch.setenv("ORIENTIA_SABOTAGE_COLLECTE", "budget")
    c.budget = 2
    for i in range(3):
        c.lire(f"{BASE}/formations/p{i}")
    assert len(reseau.appels) == 3
