"""Garde disque des tests (B392, accepté par Jarvis le 13/11).

Mesure qui l'a imposée (13/11, `_orientai-ref/recuperation-conversations-2026-11-12/temoin-2026-11-13/mesure.tsv` et
`_orientai-ref/diagnostic-wsl-2026-11-13.md`) : sur une base locale périmée, les tests qui copient la base C (348 Mo)
échouent tous, et `tmp_path_retention_policy = "failed"` garde le `tmp_path` de chaque échec. 7 fichiers ont retenu
22 Go, la suite entière ~35 Go, plus que les 26 Go libres de C:, où vit `ext4.vhdx`. Windows a retiré le disque à la
VM : deux plantages de WSL, à 09h58 et 11h57.

Deux gardes :
1. **Refus de copier** : `shutil.copyfile` (que `copy2` et `copytree` appellent aussi) est enveloppé. Avant de copier un
   fichier d'au moins `GROS_MO`, si le disque a moins de `MIN_DISQUE_MO` disponibles, la session s'arrête
   (`pytest.exit`, code 3) au lieu de copier. Le disque surveillé est C: sous WSL (`/mnt/c`), celui de la cible
   ailleurs (CI). Le seuil de 10 Go est celui du chien de garde (`garde.sh`).
2. **Effacement même en échec** : à la fin de chaque test, les fichiers d'au moins `GROS_MO` de son `tmp_path` sont
   effacés, réussite ou échec. Le reste du dossier (journaux, petits fichiers) est gardé pour lire l'échec.

Non couvert, et assumé : les copies de portée module (`tmp_path_factory.mktemp`, 3 copies, environ 1 Go selon
`docs/prod/mesures/INVENTAIRE-copies-base-tests.md`, section 3). Elles restent jusqu'à la fin de la session, mais la
garde 1 refuse toujours de les créer sous le seuil.

Réglages, pour les tests de ce module seulement : `ORIENTIA_TESTS_GROS_MO`, `ORIENTIA_TESTS_MIN_DISQUE_MO`.
Levier de falsification (règle 9), jamais posé ailleurs : `ORIENTIA_SABOTAGE_TESTS_DISQUE=copies_gardees` (la garde 2
n'efface plus rien).
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

GROS_MO = 50
MIN_DISQUE_MO = 10_240
_ORIGINAL = shutil.copyfile


def _gros_mo() -> float:
    return float(os.environ.get("ORIENTIA_TESTS_GROS_MO") or GROS_MO)


def disque_surveille(cible: str | os.PathLike) -> Path:
    """C: sous WSL (le disque qui porte `ext4.vhdx`), sinon le disque de la cible."""
    c = Path("/mnt/c")
    if c.is_dir():
        return c
    p = Path(cible).resolve().parent
    while not p.exists():
        p = p.parent
    return p


def disponible_mo(chemin: Path) -> float:
    s = os.statvfs(chemin)
    return s.f_bavail * s.f_frsize / 1_048_576


def _copyfile_garde(src, dst, *args, **kwargs):
    try:
        taille_mo = os.path.getsize(src) / 1_048_576
    except OSError:
        taille_mo = 0.0
    if taille_mo >= _gros_mo():
        seuil = float(os.environ.get("ORIENTIA_TESTS_MIN_DISQUE_MO") or MIN_DISQUE_MO)
        disque = disque_surveille(dst)
        dispo = disponible_mo(disque)
        if dispo < seuil:
            pytest.exit(f"garde disque (B392) : copie de {taille_mo:.0f} Mo refusée, {disque} n'a que {dispo:.0f} Mo "
                        f"disponibles (seuil {seuil:.0f} Mo). Session arrêtée avant de remplir le disque.", returncode=3)
    return _ORIGINAL(src, dst, *args, **kwargs)


def installer() -> None:
    """Enveloppe `shutil.copyfile` une fois pour toute la session (appelé par `tests/conftest.py`)."""
    if shutil.copyfile is not _copyfile_garde:
        shutil.copyfile = _copyfile_garde


@pytest.fixture(autouse=True)
def _garde_disque_tmp_path(request):
    """Après le test, réussi ou non : efface les gros fichiers de son `tmp_path`. Ne crée jamais de `tmp_path` pour un
    test qui n'en demande pas."""
    yield
    if os.environ.get("ORIENTIA_SABOTAGE_TESTS_DISQUE") == "copies_gardees":
        return
    chemin = (getattr(request.node, "funcargs", None) or {}).get("tmp_path")
    if not chemin or not Path(chemin).is_dir():
        return
    seuil = _gros_mo() * 1_048_576
    for f in Path(chemin).rglob("*"):
        try:
            if f.is_file() and not f.is_symlink() and f.stat().st_size >= seuil:
                f.unlink()
        except OSError:
            pass
