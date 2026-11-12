"""Empreintes du classement dans /health (demande de Jarvis, 12/11) : elles changent quand la consigne ou le code change."""
from __future__ import annotations

import hashlib
import shutil

from src.api import v2 as sv2
from src.relecture import classement


def test_l_empreinte_suit_la_consigne():
    assert hashlib.sha256(classement.CONSIGNE.encode("utf-8")).hexdigest()[:12] != \
        hashlib.sha256((classement.CONSIGNE + " ").encode("utf-8")).hexdigest()[:12]


def test_l_empreinte_du_code_bouge_d_un_octet(tmp_path):
    """Témoin positif sur une copie jetable : un octet changé dans classement.py change `src_relecture_sha`."""
    copie = tmp_path / "relecture"
    shutil.copytree(sv2.RACINE / "src/relecture", copie, ignore=shutil.ignore_patterns("__pycache__"))
    avant = sv2.sha_src_v2(copie)
    f = copie / "classement.py"
    f.write_bytes(f.read_bytes() + b" ")
    assert sv2.sha_src_v2(copie) != avant
    assert avant == sv2.sha_src_v2(sv2.RACINE / "src/relecture")
