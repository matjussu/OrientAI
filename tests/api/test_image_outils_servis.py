"""Le code servi ne lit aucun fichier du dépôt absent de l'image de prod (ordre 2026-11-30-1855, correctif métiers).

Incident : du 28/10 (supposé, non mesuré) au 30/11, l'outil `metiers` appelé sur une fiche plantait en prod
(`FileNotFoundError` sur `data/reference/domaines/inclusion.csv`) parce que `src/v2/metiers.py` importait à l'appel un
module de construction qui lit cette table à son import, et que le Dockerfile ne la copie pas. Les bancs tournaient
dans le dépôt, où le fichier existe ; `test_image_fichiers.py` ne relevait que la route des fiches, sur des outils
miniatures, dans le processus de pytest (un module déjà importé par un autre test ne relit pas ses fichiers).

Ce contrôle joue `sonde_image_servie.py` dans un processus neuf, deux fois : dans le dépôt, puis dans une copie qui n'a
que ce que le Dockerfile copie. La sonde fait le démarrage de prod (`service_v2.demarrer()`), appelle chaque outil du
catalogue servi (dont `metiers` sur une fiche de chacun des quatre types BTS, licence, BUT, master), les routes
`/v2/recherche` et `/v2/fiches`, puis importe chaque module `src.*` nommé par un import d'un module chargé.

Ce qu'il exige :
1. aucun fichier du dépôt ouvert par le code servi (relevé dans le dépôt) n'est hors de l'image, selon la règle de
   `test_image_fichiers.hors_image` (dossier copié, ou fichier copié nommément et réautorisé par le .dockerignore) ;
2. dans la copie, aucun fichier ouvert n'est absent, et aucun appel ni import n'échoue autrement que dans le dépôt ;
3. chaque outil du catalogue servi est appelé au moins une fois (le compte est à côté du témoin).

Ce qu'il ne couvre pas : une lecture faite dans une fonction qu'aucun appel n'atteint (branche non prise) ; `ma_liste`
au-delà de son refus hors d'un tour de mémoire ; les routes qui appellent un modèle (`/v2/answer/*`, `/v2/court`) et
`/health` (la sonde ne joue pas le lifespan, qui interroge la prod) ; les fichiers hors dépôt (volume : base C, index).

Témoin positif, même test : sous le levier `fiches_fichier_hors_image` (existant, `src/api/fiches.py`), un fichier de
`docs/` est lu à l'import ; l'instrument doit le voir hors image dans le dépôt et absent dans la copie.
Falsification par rejeu : le test rougit sur `main` du 30/11 (f66bcd1d) pour `inclusion.csv` et `affiche_comme.csv`
(trace dans `docs/prod/2026-11-30-metiers-image/`).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tests.api.test_image_fichiers import hors_image, image

RACINE = Path(__file__).resolve().parents[2]
SONDE = Path(__file__).with_name("sonde_image_servie.py")
BASE = Path(os.environ.get("ORIENTIA_BASE_C_PATH") or RACINE / "data/processed/base_etape_c.sqlite")
# Fichiers d'état écrits par le service lui-même, lus s'ils existent : en prod, sous le volume (`src/api/budget.py:51`).
ETAT_DU_SERVICE = {"data/etat/budget.json"}

pytestmark = pytest.mark.skipif(not BASE.exists(), reason=f"base C servie absente : {BASE} (ORIENTIA_BASE_C_PATH)")


def copie_image(dest: Path) -> Path:
    """Ce que le Dockerfile copie, et seulement ça : dossiers `COPY x/` entiers (sans __pycache__), fichiers copiés
    nommément et réautorisés par le .dockerignore."""
    dossiers, fichiers, autorises = image((RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text())
    assert dossiers and fichiers, "aucune ligne COPY lue : l'image serait vide et le contrôle ne prouverait rien"
    for d in dossiers:
        shutil.copytree(RACINE / d, dest / d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    for f in fichiers:
        if f in autorises and (RACINE / f).is_file():
            (dest / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(RACINE / f, dest / f)
    return dest


def sonder(racine: Path, sortie: Path, *, levier: str = "empreinte_ignoree", import_seulement: bool = False) -> dict:
    """Par défaut sous `empreinte_ignoree` (levier de `src/api/v2.py`, n'agit que sur la comparaison des empreintes au
    démarrage) : ce contrôle porte sur les fichiers lus, pas sur l'empreinte du code ou de la base, que le canary et
    leurs tests gardent. Sans lui, une branche qui change `src/v2` avant de relever son `src_v2_sha`, ou une base locale
    autre que la base servie, rougirait ici pour une autre raison."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("ORIENTIA_SABOTAGE") and k != "ORIENTIA_API_KEY"}
    env.update(ORIENTIA_BASE_C_PATH=str(BASE), MISTRAL_API_KEY="hors-ligne", PYTHONPATH=str(racine),
               PYTHONDONTWRITEBYTECODE="1")
    env["ORIENTIA_SABOTAGE_PROD"] = levier
    args = [sys.executable, "-", str(racine), str(sortie)] + (["import"] if import_seulement else [])
    r = subprocess.run(args, input=SONDE.read_text(encoding="utf-8"), cwd=racine, env=env, capture_output=True,
                       text=True, timeout=600)
    assert r.returncode == 0, f"sonde en échec dans {racine} :\n{r.stderr[-3000:]}"
    d = json.loads(sortie.read_text(encoding="utf-8"))
    assert d.get("panne") or Path(d["module"]).resolve().is_relative_to(racine.resolve()), f"code chargé ailleurs : {d}"
    return d


def absents(d: dict) -> list[str]:
    return sorted(c for c, existe in d["ouverts"].items() if not existe and c not in ETAT_DU_SERVICE)


def test_le_code_servi_ne_lit_rien_hors_de_l_image(tmp_path):
    docker, ignore = (RACINE / "Dockerfile").read_text(), (RACINE / ".dockerignore").read_text()
    img = copie_image(tmp_path / "image")
    depot = sonder(RACINE, tmp_path / "depot.json")
    copie = sonder(img, tmp_path / "image.json")
    assert depot.get("panne") is None and copie.get("panne") is None, (depot.get("panne"), copie.get("panne"))

    # 3. Couverture : chaque outil du catalogue servi, et metiers sur une fiche de chaque type.
    appeles = {a["outil"] for a in depot["appels"]}
    assert depot["catalogue"] and set(depot["catalogue"]) <= appeles, set(depot["catalogue"]) - appeles
    assert all(depot["ids"][t] for t in ("bts", "licence", "but", "master")), depot["ids"]
    assert sum(a["outil"] == "metiers" and "id" in a["arguments"] for a in depot["appels"]) == 4

    # 1. Relevé dans le dépôt, jugé par la règle de l'image.
    lus = set(depot["ouverts"]) - ETAT_DU_SERVICE
    assert hors_image(lus, docker, ignore) == []

    # 2. Dans la copie : rien d'absent, et les mêmes issues que dans le dépôt.
    assert absents(copie) == []
    issues = lambda d: [(a["outil"], a["arguments"], a["erreur"]) for a in d["appels"]]  # noqa: E731
    assert issues(copie) == issues(depot)
    assert [a["texte"] for a in copie["appels"]] == [a["texte"] for a in depot["appels"]]
    assert [(r["route"], r["statut"]) for r in copie["routes"]] == [(r["route"], 200) for r in depot["routes"]]
    assert copie["imports_statiques"]["echecs"] == depot["imports_statiques"]["echecs"]
    assert copie["imports_statiques"]["modules"] == depot["imports_statiques"]["modules"]

    # Témoin positif, même test : le levier fait lire un fichier de docs/ à l'import de src/api/fiches.py.
    t_depot = sonder(RACINE, tmp_path / "t_depot.json", levier="fiches_fichier_hors_image", import_seulement=True)
    t_copie = sonder(img, tmp_path / "t_image.json", levier="fiches_fichier_hors_image", import_seulement=True)
    assert hors_image(set(t_depot["ouverts"]) - ETAT_DU_SERVICE, docker, ignore) == ["docs/panneau/CONTRAT-panneau.md"]
    assert absents(t_copie) == ["docs/panneau/CONTRAT-panneau.md"] and "FileNotFoundError" in t_copie["panne"]


def test_l_outil_metiers_n_importe_plus_la_construction():
    """Le correctif lui-même : les marques du lot 4 viennent d'un module sans lecture de fichier, et la construction
    écrit exactement les chaînes que l'outil cherche (même objet)."""
    from src.collect import graphe_metiers as gm
    from src.collect import marques_lot4 as ml
    texte = (RACINE / "src/collect/marques_lot4.py").read_text(encoding="utf-8")
    assert "import " not in texte.split('"""', 2)[2], "marques_lot4 doit rester sans import (il est lu par le code servi)"
    for nom in ("REGLE_LOT4", "OPTION_NON_DITE", "PARCOURS_NON_PUBLIES", "PARCOURS_LU"):
        assert getattr(gm, nom) is getattr(ml, nom)
    assert not re.search(r"(from|import)\s+src\.collect\.graphe_", (RACINE / "src/v2/metiers.py").read_text(encoding="utf-8"))
