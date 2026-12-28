"""B862 et B863 : la garde disque des lanceurs shell et l'adresse d'écoute de l'API locale.

Les deux lanceurs mesuraient `/mnt/c`. Sur un Linux sans ce chemin, `df` ne rend rien et la garde était sautée sans un mot
(relevé du 28/12/2026). Levier de falsification (règle 9) : un faux `df`, placé en tête du PATH, qui ne rend rien, rend
autre chose qu'un nombre, ou cesse de répondre en route. Aucun disque rempli, aucune copie de base, aucun serveur lancé.
"""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
GARDE = RACINE / "docs/catalogue/v3b/construction/garde.sh"
SUITE = RACINE / "docs/couverture/p2/suite_par_fichier.sh"
RUN_API = RACINE / "scripts/run_api.sh"
INATTEIGNABLE = str(10 ** 12)
FAUX_DF = """#!/bin/bash
echo "$*" >> "$FAUX_DF_APPELS"
if [ "$(wc -l < "$FAUX_DF_APPELS")" -le "$FAUX_DF_JUSTES" ]; then exec {df} "$@"; fi
printf '%s' "$FAUX_DF_SORTIE"
"""


def _executable(chemin: Path, texte: str) -> Path:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(texte)
    chemin.chmod(0o755)
    return chemin


def _env_faux_df(tmp_path: Path, sortie: str, justes: int = 0) -> dict:
    """Le vrai `df` pour les `justes` premiers appels, puis `sortie`."""
    faux = _executable(tmp_path / "bin/df", FAUX_DF.replace("{df}", shutil.which("df")))
    return {**os.environ, "PATH": f"{faux.parent}:{os.environ['PATH']}", "FAUX_DF_SORTIE": sortie,
            "FAUX_DF_JUSTES": str(justes), "FAUX_DF_APPELS": str(tmp_path / "appels_df.txt")}


def _garde(tmp_path: Path, *commande: str, seuil: str = "1", env: dict | None = None):
    journal = tmp_path / "sortie/garde.log"
    journal.parent.mkdir()
    r = subprocess.run(["bash", str(GARDE), seuil, "1", str(journal), "--", *commande],
                       capture_output=True, text=True, env=env, timeout=40)
    return r, journal.read_text()


SANS_MESURE = pytest.mark.parametrize("sortie", ["", "Avail\n", "Avail\n    -\n"], ids=["vide", "entete_seul", "tiret"])


@SANS_MESURE
def test_garde_sans_mesure_ne_lance_rien(tmp_path, sortie):
    r, journal = _garde(tmp_path, "touch", str(tmp_path / "lance"), env=_env_faux_df(tmp_path, sortie))
    assert r.returncode == 99, journal
    assert "disque non mesurable" in journal
    assert not (tmp_path / "lance").exists()


def test_garde_mesure_perdue_en_route_arrete_la_commande(tmp_path):
    r, journal = _garde(tmp_path, "sh", "-c", f"touch {tmp_path / 'lance'}; exec sleep 30",
                        env=_env_faux_df(tmp_path, "", justes=3))
    assert (tmp_path / "lance").exists(), "la commande devait partir : la première mesure est juste"
    assert r.returncode == 99, journal
    assert "disque non mesurable" in journal


def test_garde_sous_le_seuil_arrete_la_commande(tmp_path):
    r, journal = _garde(tmp_path, "sleep", "30", seuil=INATTEIGNABLE)
    assert r.returncode == 99, journal
    assert f"< {INATTEIGNABLE} : SIGTERM" in journal


def test_temoin_garde_au_dessus_du_seuil_mesure_le_dossier_du_journal(tmp_path):
    r, journal = _garde(tmp_path, "sh", "-c", "exit 7", env=_env_faux_df(tmp_path, "", justes=10 ** 6))
    assert r.returncode == 7, journal                      # le code de la commande, pas celui de la garde
    appels = (tmp_path / "appels_df.txt").read_text().splitlines()
    assert appels and all(a.endswith(f" {tmp_path / 'sortie'}") for a in appels), appels


def _suite(tmp_path: Path, env: dict | None = None, **variables):
    joue = tmp_path / "joue"
    python = _executable(tmp_path / "python", f"#!/bin/sh\ntouch {joue}\necho '1 passed'\n")
    trace, basetemp = tmp_path / "trace.txt", tmp_path / "neuf/basetemp"
    r = subprocess.run(["bash", str(SUITE), str(trace), str(basetemp), "tests/test_factice.py"], capture_output=True,
                       text=True, timeout=40,
                       env={**(env or os.environ), "ORIENTIA_PY": str(python), "SUITE_MIN_MEM_MO": "1", **variables})
    return r, trace.read_text(), joue.exists()


@SANS_MESURE
def test_suite_sans_mesure_ne_joue_rien(tmp_path, sortie):
    r, trace, joue = _suite(tmp_path, _env_faux_df(tmp_path, sortie), SUITE_MIN_C_GO="0")
    assert r.returncode == 3, trace + r.stderr
    assert "disque non mesurable" in trace
    assert not joue


def test_suite_sous_le_seuil_ne_joue_rien(tmp_path):
    r, trace, joue = _suite(tmp_path, SUITE_MIN_C_GO=INATTEIGNABLE)
    assert r.returncode == 3, trace + r.stderr
    assert "# ARRÊT avant tests/test_factice.py" in trace
    assert not joue


def test_temoin_suite_au_dessus_du_seuil_mesure_le_basetemp(tmp_path):
    r, trace, joue = _suite(tmp_path, _env_faux_df(tmp_path, "", justes=10 ** 6), SUITE_MIN_C_GO="0")
    assert r.returncode == 0, trace + r.stderr
    assert joue and "# fin" in trace
    appels = (tmp_path / "appels_df.txt").read_text().splitlines()
    assert appels and all(a.endswith(f" {tmp_path / 'neuf/basetemp'}") for a in appels), appels


def test_api_locale_ecoute_sur_la_machine_seulement(tmp_path):
    """Le script joué dans un dépôt factice, avec un faux `uvicorn` qui écrit ses arguments."""
    script = _executable(tmp_path / "scripts/run_api.sh", RUN_API.read_text())
    _executable(tmp_path / "bin/uvicorn", '#!/bin/sh\necho "ARGS $*"\n')
    (tmp_path / ".venv/bin").mkdir(parents=True)
    (tmp_path / ".venv/bin/activate").write_text(f'PATH="{tmp_path / "bin"}:$PATH"\n')
    r = subprocess.run(["bash", str(script), "8123"], capture_output=True, text=True, timeout=40)
    assert r.returncode == 0, r.stderr
    args = r.stdout.split("ARGS ")[1].split()
    assert args.count("--host") == 1 and args[args.index("--host") + 1] == "127.0.0.1", args
    assert args[args.index("--port") + 1] == "8123"
