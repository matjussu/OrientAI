"""Prompt v6 (ajout à l'ordre 2026-10-07-1423, textes validés par Matteo, Telegram 11746) : le v5 dont seules les lignes
3, 17 et 51 changent, écrit par `docs/cerveau/metiers/v6_depuis_v5.py`, servi par la v2i."""
from __future__ import annotations

import importlib.util
from pathlib import Path

from src.v2 import prompt

RACINE = Path(__file__).resolve().parents[1]


def test_v6_ne_change_que_les_trois_lignes_validees():
    v5 = prompt.CHEMINS["v5"].read_text(encoding="utf-8").split("\n")
    v6 = prompt.CHEMINS["v6"].read_text(encoding="utf-8").split("\n")
    assert len(v5) == len(v6) and [i + 1 for i, (a, b) in enumerate(zip(v5, v6)) if a != b] == [3, 17, 51]
    assert "session 2025" not in v6[2] and "campagne en cours" in v6[16] and "« seuls »" in v6[50]


def test_le_script_reproduit_le_fichier_valide(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("v6", RACINE / "docs/cerveau/metiers/v6_depuis_v5.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    lignes = prompt.CHEMINS["v5"].read_text(encoding="utf-8").split("\n")
    for n, avant, apres in m.REMPLACEMENTS:
        assert lignes[n - 1] == avant
        lignes[n - 1] = apres
    assert "\n".join(lignes).encode("utf-8") == prompt.CHEMINS["v6"].read_bytes()


def test_la_v2i_sert_le_v6():
    from src.api import v2 as sv2
    assert sv2.PROMPTS["v2i"] == "v6" and sv2.ATTENDU_V2I["prompt_fichier_sha"] == prompt.SHAS_FICHIER["v6"][:12]
