"""L'image de prod embarque chaque prompt que `src/v2/prompt.py` lit à l'import (incident du 01/10/2026, lot B « forme »).

`prompt.py` lit TOUS les fichiers de `CHEMINS` à l'import, pas seulement celui de la version servie : un seul prompt
absent de l'image coupe tout le v2. Le 01/10 à 17:37Z, le déploiement de #215 (prompt v4 sous docs/cerveau/forme/) a
démarré sans ce fichier : v2 indisponible 9 min, rollback vers 669d3974. Les tests lisaient le dépôt, jamais l'image.

Deux conditions, toutes deux nécessaires : une ligne COPY dans le Dockerfile, et une réautorisation `!chemin` dans le
.dockerignore (qui exclut docs/ en entier). Levier (règle 9) : la même vérification sur une copie du fichier dont on a
retiré la ligne du v4 doit rougir.
"""
from __future__ import annotations

import re
from pathlib import Path

from src.v2 import prompt

RACINE = Path(__file__).resolve().parents[2]


def chemins_prompts() -> list[str]:
    return sorted(str(p.relative_to(RACINE)) for p in prompt.CHEMINS.values())


def manquants(dockerfile: str, dockerignore: str) -> list[str]:
    copies = {m.group(1) for m in re.finditer(r"^COPY\s+(\S+)\s", dockerfile, re.M)}
    autorises = {l.strip()[1:] for l in dockerignore.splitlines() if l.strip().startswith("!")}
    out = []
    for c in chemins_prompts():
        if c not in copies:
            out.append(f"COPY absent : {c}")
        if c not in autorises:
            out.append(f".dockerignore n'autorise pas : {c}")
    return out


def test_chaque_prompt_lu_est_dans_l_image():
    assert len(chemins_prompts()) >= 5            # v0 à v4 : une liste vide ne prouverait rien
    assert manquants((RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text()) == []


def test_levier_retirer_la_ligne_du_v4_fait_rougir():
    v4 = "docs/cerveau/forme/prompt_conseiller_v4.txt"
    docker = "\n".join(l for l in (RACINE / "Dockerfile").read_text().splitlines() if v4 not in l)
    ignore = "\n".join(l for l in (RACINE / ".dockerignore").read_text().splitlines() if v4 not in l)
    assert manquants(docker, (RACINE / ".dockerignore").read_text()) == [f"COPY absent : {v4}"]
    assert manquants((RACINE / "Dockerfile").read_text(), ignore) == [f".dockerignore n'autorise pas : {v4}"]


def test_constat_un_prompt_absent_coupe_tout_le_v2(monkeypatch):
    """Comportement ACTUEL, documenté et non corrigé par ce fix (backlog) : `prompt.py` lit tous les prompts à
    l'import, si bien qu'un seul fichier absent (ici le v0, qu'aucune version servie n'utilise) fait échouer
    l'import entier, donc le démarrage du v2. Si ce comportement change, ce test doit changer avec lui."""
    import importlib

    import pytest
    absent = prompt.CHEMINS["v0"]
    lire = Path.read_bytes

    def lire_sauf_v0(self):
        if self == absent:
            raise FileNotFoundError(str(self))
        return lire(self)

    monkeypatch.setattr(Path, "read_bytes", lire_sauf_v0)
    try:
        with pytest.raises(FileNotFoundError):
            importlib.reload(prompt)
    finally:
        monkeypatch.undo()
        importlib.reload(prompt)
    assert set(prompt.TEXTES) >= {"v3", "v4"}
