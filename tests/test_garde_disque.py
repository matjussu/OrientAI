"""B392 : la garde disque des tests (`tests/garde_disque.py`), prouvée sur de vraies sessions pytest en sous-processus,
chacune avec son témoin (règle 9). Fichiers de 2 Mo et seuil abaissé à 1 Mo : aucune copie de la base."""
import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
CONFTEST = "from tests.garde_disque import _garde_disque_tmp_path, installer\ninstaller()\n"
EFFACEMENT = '''
from pathlib import Path

def test_a_echoue(tmp_path):
    (tmp_path / "copie_de_base.sqlite").write_bytes(b"x" * 2_100_000)
    (tmp_path / "journal.txt").write_text("à lire après l'échec")
    Path(__file__).with_name("vu_a.txt").write_text(str(tmp_path))
    assert False, "échec voulu"

def test_b_constate():
    vu = Path(Path(__file__).with_name("vu_a.txt").read_text())
    Path(__file__).with_name("etat.txt").write_text(
        f"{(vu / 'copie_de_base.sqlite').exists()} {(vu / 'journal.txt').exists()}")
'''
COPIE = '''
import shutil
from pathlib import Path

def test_copie(tmp_path):
    src = tmp_path / "base.sqlite"
    src.write_bytes(b"x" * 2_100_000)
    shutil.copy2(src, tmp_path / "copie.sqlite")      # copy2 passe par copyfile : la garde la voit aussi
    Path(__file__).with_name("copie_faite.txt").write_text("oui")
'''


def _session(tmp_path: Path, corps: str, **env) -> tuple[subprocess.CompletedProcess, Path]:
    d = tmp_path / "s"
    d.mkdir()
    (d / "conftest.py").write_text(CONFTEST)
    (d / "test_interieur.py").write_text(corps)
    e = {k: v for k, v in os.environ.items() if not k.startswith(("ORIENTIA_TESTS_", "ORIENTIA_SABOTAGE_TESTS"))}
    e.update({"ORIENTIA_TESTS_GROS_MO": "1", **env})
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c",
                        str(RACINE / "pyproject.toml"), f"--basetemp={tmp_path / 'base'}", str(d / "test_interieur.py")],
                       capture_output=True, text=True, cwd=d, env=e)
    return r, d


def test_gros_fichier_efface_meme_en_echec_petit_garde(tmp_path):
    r, d = _session(tmp_path, EFFACEMENT)
    assert r.returncode == 1, r.stdout + r.stderr          # test_a échoue, test_b passe
    assert (d / "etat.txt").read_text() == "False True"


def test_temoin_sabotage_la_copie_reste(tmp_path):
    r, d = _session(tmp_path, EFFACEMENT, ORIENTIA_SABOTAGE_TESTS_DISQUE="copies_gardees")
    assert (d / "etat.txt").read_text() == "True True"


def test_copie_refusee_sous_le_seuil(tmp_path):
    r, d = _session(tmp_path, COPIE, ORIENTIA_TESTS_MIN_DISQUE_MO=str(10 ** 12))
    assert r.returncode == 3, r.stdout + r.stderr
    assert "garde disque (B392)" in r.stdout + r.stderr
    assert not (d / "copie_faite.txt").exists()


def test_temoin_copie_faite_au_dessus_du_seuil(tmp_path):
    r, d = _session(tmp_path, COPIE, ORIENTIA_TESTS_MIN_DISQUE_MO="0")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (d / "copie_faite.txt").read_text() == "oui"
