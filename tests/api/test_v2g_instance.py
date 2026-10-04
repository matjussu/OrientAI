"""Instance locale de la v2g pour le re-banc F3 (ordre 2026-10-04-1729) : `ORIENTIA_V2_VERSION=v2g`.

Sans la variable, rien ne change (la prod sert la v2f, avec ses empreintes). Avec, le service exige les empreintes de
la v2g et construit outils et pipeline avec le fil des maths. Toute autre valeur refuse de démarrer.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.api import v2 as sv2

RACINE = Path(__file__).resolve().parents[2]


def test_la_prod_sert_la_v2f_par_defaut():
    env = {k: v for k, v in os.environ.items() if k != "ORIENTIA_V2_VERSION"}
    r = subprocess.run([sys.executable, "-c", "from src.api import v2; print(v2.VERSION, v2.attendu() is v2.ATTENDU)"],
                       capture_output=True, text=True, cwd=RACINE, env=env)
    assert r.stdout.split() == ["v2f", "True"], r.stderr


def test_version_inconnue_refusee(monkeypatch):
    monkeypatch.setattr(sv2, "VERSION", "v2x")
    with pytest.raises(sv2.V2Indisponible, match="inconnue"):
        sv2.attendu()


@pytest.mark.skipif(not (RACINE / "data/processed/base_etape_c.sqlite").exists(), reason="base C absente (hors git)")
def test_v2g_exige_ses_empreintes(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    base = RACINE / "data/processed/base_etape_c.sqlite"
    monkeypatch.setattr(sv2, "VERSION", "v2g")
    if sv2._sha256_fichier(base) != sv2.ATTENDU_V2G["base_sha256"]:
        pytest.skip("la base locale n'est pas la base F1 décidée")
    assert sv2.verifier_empreintes(base)["src_v2_sha"] == sv2.ATTENDU_V2G["src_v2_sha"]
    # Témoin : la même base et le même code, servis comme v2f, sont refusés (ce n'est pas le cerveau de la prod).
    monkeypatch.setattr(sv2, "VERSION", "v2f")
    with pytest.raises(sv2.V2Indisponible, match="ce n'est pas le cerveau mesuré"):
        sv2.verifier_empreintes(base)


def test_v2g_fabrique_un_pipeline_avec_le_fil(monkeypatch):
    class OutilsFil:
        conversation = True
        fil = True

    monkeypatch.setenv("MISTRAL_API_KEY", "test")
    monkeypatch.setattr(sv2, "VERSION", "v2g")
    _, pipeline = sv2.fabrique_mistral(OutilsFil())()
    assert pipeline.fil is True and any(t["function"]["name"] == "suites" for t in pipeline.catalogue)
    monkeypatch.setattr(sv2, "VERSION", "v2f")
    _, pipeline = sv2.fabrique_mistral(OutilsFil())()
    assert pipeline.fil is False and not any(t["function"]["name"] == "suites" for t in pipeline.catalogue)
