"""Le dossier `tmp_path` d'un test réussi est effacé dès la fin du test (`tmp_path_retention_policy = "failed"` de
`pyproject.toml`, décision de Jarvis du 29/10 après le crash de 19h01 ; `docs/prod/mesures/INVENTAIRE-copies-base-tests.md`).
Mesuré dans `_pytest/tmpdir.py` (pytest 9.0.3) : « failed » efface au teardown de la fixture, « none » seulement en fin
de session. Le témoin rejoue la même session avec la politique `all`, celle de pytest par défaut : le dossier doit y
rester, sinon ce test ne prouverait rien."""
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
INTERIEUR = '''
from pathlib import Path

def test_a(tmp_path):
    (tmp_path / "gros.bin").write_bytes(b"x" * 1024)
    Path(__file__).with_name("vu_a.txt").write_text(str(tmp_path))

def test_b():
    # Au moment où ce test tourne, le dossier de test_a a-t-il déjà disparu ?
    vu = Path(Path(__file__).with_name("vu_a.txt").read_text())
    Path(__file__).with_name("existe_pendant.txt").write_text(str(vu.exists()))
'''


def _session(tmp_path: Path, *options: str) -> bool:
    d = tmp_path / "s"
    d.mkdir()
    (d / "test_interieur.py").write_text(INTERIEUR)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c",
                        str(RACINE / "pyproject.toml"), f"--basetemp={tmp_path / 'base'}", *options,
                        str(d / "test_interieur.py")], capture_output=True, text=True, cwd=d)
    assert r.returncode == 0, r.stdout + r.stderr
    return (d / "existe_pendant.txt").read_text() == "True"


def test_le_tmp_path_d_un_test_reussi_disparait_avant_le_test_suivant(tmp_path):
    assert _session(tmp_path) is False


def test_temoin_avec_la_politique_par_defaut_le_dossier_reste(tmp_path):
    assert _session(tmp_path, "-o", "tmp_path_retention_policy=all") is True
