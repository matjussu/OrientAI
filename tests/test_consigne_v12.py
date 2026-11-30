"""Consigne v12 (ordre 2026-11-30-1950) : le fichier servi est celui que le script écrit depuis la v11, et la consigne du
résumé porte B418. Un octet changé dans la v12, ou une phrase de B418 retapée, rougit ici avant de rougir au démarrage."""
from pathlib import Path

import importlib.util

from src.v2 import memoire, prompt

RACINE = Path(__file__).resolve().parents[1]


def _module(chemin: Path):
    spec = importlib.util.spec_from_file_location(chemin.stem, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_v12_est_la_v11_par_le_script():
    gen = _module(RACINE / "docs/cerveau/v2/v12_depuis_v11.py")
    v11 = (RACINE / "docs/cerveau/v2/prompt_conseiller_v11.txt").read_text(encoding="utf-8")
    assert gen.v12_depuis(v11) == (RACINE / "docs/cerveau/v2/prompt_conseiller_v12.txt").read_text(encoding="utf-8")
    # Ligne 24 servie (demande de Jarvis du 30/11) : la phrase que la fiche donne, remplie ; jamais la phrase à trou,
    # recopiée avec « N % » 2 fois sur 3 à l'éclaireur v12b. La version à trou reste une variante nommée du script.
    assert gen.L24_V12 in prompt.TEXTES["v12"] and "la phrase que sa fiche te donne" in prompt.TEXTES["v12"]
    assert "N %" not in prompt.TEXTES["v12"] and gen.PHRASE_TAUX not in prompt.TEXTES["v12"]
    assert f"« {gen.PHRASE_TAUX} »" in gen.v12_depuis(v11, l24="a_trou")
    assert "la part des candidats qui ont reçu une proposition" not in prompt.TEXTES["v12"]
    lignes11, lignes12 = v11.splitlines(), prompt.TEXTES["v12"].splitlines()
    assert [i + 1 for i, (a, b) in enumerate(zip(lignes11, lignes12)) if a != b] == [7, 24, 47]


def test_resume_porte_b418():
    gen = _module(RACINE / "docs/memoire/textes_valides.py")
    assert gen.B418_APRES in memoire.TEXTES["resume"] and gen.B418_AVANT not in memoire.TEXTES["resume"]
