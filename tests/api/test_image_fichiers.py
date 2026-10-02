"""G-P6 (lot du panneau, docs/panneau/CONTRAT-panneau.md v1.0, section 3.3) : la route des fiches ne lit aucun
fichier du dépôt absent de l'image de prod.

Leçon de l'incident du 01/10 (`test_image_prompts.py`) : les tests lisent le dépôt, jamais l'image. Ici, on relève
chaque fichier du dépôt ouvert pendant l'import du module de la route et pendant une requête, et on exige qu'il soit
dans l'image : sous un dossier copié (`COPY src/`) ou copié nommément ET réautorisé par le `.dockerignore`.

Un inventaire vide est légitime (la route lit la base déjà ouverte), donc le témoin positif est dans le même test :
sous le levier `fiches_fichier_hors_image`, le module lit un fichier de `docs/` à l'import, et l'instrument doit le
voir et le déclarer hors image. Sans ce témoin, un relevé aveugle passerait pour un relevé vide.
"""
from __future__ import annotations

import builtins
import importlib
import io
import re
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import fiches, server
from src.api import v2 as sv2
from src.v2.conversations import Memoire
from tests.api.test_fiches_route import OutilsMiniature, base_miniature

RACINE = Path(__file__).resolve().parents[2]


def image(dockerfile: str, dockerignore: str):
    copies = [m.group(1) for m in re.finditer(r"^COPY\s+(\S+)\s", dockerfile, re.M)]
    dossiers = [c for c in copies if c.endswith("/")]
    autorises = {l.strip()[1:] for l in dockerignore.splitlines() if l.strip().startswith("!")}
    return dossiers, set(copies) - set(dossiers), autorises


def hors_image(chemins: set[str], dockerfile: str, dockerignore: str) -> list[str]:
    dossiers, fichiers, autorises = image(dockerfile, dockerignore)
    return sorted(c for c in chemins
                  if not any(c.startswith(d) for d in dossiers) and not (c in fichiers and c in autorises))


class Releve:
    """Fichiers du dépôt ouverts, par `open` (donc aussi `Path.read_*`) et par `sqlite3.connect`."""

    def __init__(self, monkeypatch):
        self.chemins: set[str] = set()
        ouvrir, connecter = builtins.open, sqlite3.connect

        def note(f):
            try:
                p = Path(f).resolve()
            except TypeError:
                return
            if p.is_relative_to(RACINE) and "/.venv/" not in str(p) and "__pycache__" not in p.parts:
                self.chemins.add(str(p.relative_to(RACINE)))

        def open_note(f, *a, **k):
            note(f)
            return ouvrir(f, *a, **k)

        def connect_note(f, *a, **k):
            if isinstance(f, str) and not f.startswith(("file:", ":memory:")):
                note(f)
            return connecter(f, *a, **k)

        monkeypatch.setattr(builtins, "open", open_note)
        monkeypatch.setattr(io, "open", open_note)
        monkeypatch.setattr(sqlite3, "connect", connect_note)


def jouer(monkeypatch) -> set[str]:
    con = base_miniature()                       # base en mémoire, construite avant le relevé
    releve = Releve(monkeypatch)
    importlib.reload(fiches)
    monkeypatch.setattr(server, "fiches_base", fiches)
    server._rate_buckets.clear()
    monkeypatch.setattr(server, "_v2", sv2.ServiceV2(outils=OutilsMiniature(con), fabriquer=lambda: None,
                                                     memoire=Memoire(), empreinte={}))
    assert TestClient(server.app).get("/v2/fiches", params={"ids": "psup:101"}).status_code == 200
    return releve.chemins


@pytest.fixture(autouse=True)
def _module_propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    yield
    monkeypatch.undo()
    importlib.reload(fiches)


def test_gp6_la_route_ne_lit_rien_hors_de_l_image_et_l_instrument_voit(monkeypatch):
    docker, ignore = (RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text()
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    assert hors_image(jouer(monkeypatch), docker, ignore) == []
    # Témoin positif, même test : sous le levier, le fichier lu à l'import est vu et déclaré hors image.
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_fichier_hors_image")
    assert hors_image(jouer(monkeypatch), docker, ignore) == ["docs/panneau/CONTRAT-panneau.md"]


def test_gp6_regle_de_l_image_sur_des_cas_connus():
    docker, ignore = (RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text()
    assert hors_image({"src/api/fiches.py", "docs/cerveau/forme/prompt_conseiller_v4.txt",
                       "data/procedures/sections.jsonl"}, docker, ignore) == []
    assert hors_image({"docs/panneau/CONTRAT-panneau.md", "data/processed/base_etape_c.sqlite"}, docker, ignore) == \
        ["data/processed/base_etape_c.sqlite", "docs/panneau/CONTRAT-panneau.md"]
