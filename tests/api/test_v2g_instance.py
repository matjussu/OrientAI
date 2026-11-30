"""Version servie : la v2h par défaut depuis la mise en prod des métiers (ordre 2026-10-05-1805, Matteo 11567), avec ses
empreintes `ATTENDU`. `ORIENTIA_V2_VERSION=v2g` et `v2f` exigent les empreintes mesurées de ces versions (`ATTENDU_V2G`,
`ATTENDU_V2F`), que ce code ne porte plus. Toute autre valeur refuse de démarrer.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.api import v2 as sv2

RACINE = Path(__file__).resolve().parents[2]


def test_ce_code_sert_la_v2x_par_defaut():
    """v2x (consigne v12, ordre 2026-11-30-1950 ; avant : v2w, mémoire de l'élève) : merger = mettre la v2x en prod (en
    mode actif tant que ORIENTIA_VERIFICATEUR n'est pas posée)."""
    env = {k: v for k, v in os.environ.items() if k != "ORIENTIA_V2_VERSION"}
    r = subprocess.run([sys.executable, "-c", "from src.api import v2; print(v2.VERSION, v2.attendu() is v2.ATTENDU, "
                        "v2.ATTENDU is v2.ATTENDU_V2X)"], capture_output=True, text=True, cwd=RACINE, env=env)
    assert r.stdout.split() == ["v2x", "True", "True"], r.stderr


def test_version_inconnue_refusee(monkeypatch):
    monkeypatch.setattr(sv2, "VERSION", "v2y")
    with pytest.raises(sv2.V2Indisponible, match="inconnue"):
        sv2.attendu()


@pytest.mark.skipif(not (RACINE / "data/processed/base_etape_c.sqlite").exists(), reason="base C absente (hors git)")
def test_seule_la_v2x_demarre_sur_ce_code(monkeypatch):
    """B1 (ordre 2026-10-07-1423, décision de Jarvis du 07/10) : sur ce code, la v2i démarre ; la v2h refuse au lieu
    de servir sous son nom un code qui n'est pas celui de la prod (1bcaad534375) ; la v2g refuse de même."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    base = RACINE / "data/processed/base_etape_c.sqlite"
    monkeypatch.setattr(sv2, "VERSION", "v2x")
    if sv2._sha256_fichier(base) != sv2.ATTENDU["base_sha256"]:
        pytest.skip("la base locale n'est pas la base métiers mesurée")
    assert sv2.verifier_empreintes(base)["src_v2_sha"] == sv2.ATTENDU["src_v2_sha"]
    for version, motif in (("v2w", "cc1b698171e1"), ("v2v", "9cf685c8525a"), ("v2t", "f9853139b994"), ("v2s", "6bc4f7b1fc4a"), ("v2r", "bcfb243c8b67"), ("v2p", "1fdc4860dbb1"), ("v2l", "d10e3f72768e"), ("v2k", "d590950cd67d"), ("v2j", "20043fb9764f"), ("v2i", "43f463190956"), ("v2h", "1bcaad534375"),
                           ("v2g", "ce n'est pas le cerveau mesuré")):
        monkeypatch.setattr(sv2, "VERSION", version)
        with pytest.raises(sv2.V2Indisponible, match=motif):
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


def test_canary_exige_les_empreintes_de_la_version_par_defaut():
    """B1 (ordre 2026-10-07-1423) : le fichier que le canary lit sur main exige la version servie par défaut de ce code
    et ses empreintes ; un merge qui servirait une version sous un autre nom ou un autre code rougit le canary."""
    import json
    e = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
    a = sv2.ATTENDU
    assert e["version"] == "v2x" and e["src_v2_sha"] == a["src_v2_sha"] == sv2.sha_src_v2()
    assert e["prompt_fichier_sha"] == a["prompt_fichier_sha"] and e["base_sha_fichier"] == a["base_sha256"][:12]
    assert e["corpus_sha"] == a["corpus_sha"]
