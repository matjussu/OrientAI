"""Générateur de la page « Visite de la base » (scripts/visite, ordre 2026-10-03-1928).

Garanties :
- lecture seule : la base a le même sha avant et après (structurelle : connexion mode=ro&immutable=1 ; vérifiée ici par
  le sha relu, pas par un sabotage, qui demanderait de réécrire l'ouverture) ;
- les chiffres sortent de la base : sur une copie privée d'une source, le compte affiché change (falsification) ;
- l'empreinte affichée est celle de src.collect.base_etape_c.empreinte_canonique ;
- une base qui n'est pas celle de la prod est refusée sans --sha-libre.
Sans la base (hors git), les tests sont ignorés.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
from pathlib import Path

import pytest

from scripts.visite import generer_visite as gv

BASE = Path(os.environ.get("VISITE_BASE", gv.RACINE / "data/processed/base_etape_c.sqlite"))
pytestmark = pytest.mark.skipif(not BASE.is_file(), reason="base de l'étape C absente (hors git)")


def donnees_en_ligne(sortie: Path) -> dict:
    html = (sortie / "visite.html").read_text(encoding="utf-8")
    return json.loads(re.search(r"const D = (\{.*?\});\n", html, re.S).group(1))


@pytest.fixture(scope="module")
def copie(tmp_path_factory) -> Path:
    cible = tmp_path_factory.mktemp("base") / "base.sqlite"
    shutil.copyfile(BASE, cible)
    return cible


@pytest.fixture(scope="module")
def generee(copie, tmp_path_factory):
    sortie = tmp_path_factory.mktemp("sortie")
    sha_avant = gv.sha256_fichier(copie)
    d = gv.generer(copie, sortie, sha_libre=True)
    return sortie, d, sha_avant


def test_lecture_seule_et_sorties(generee, copie):
    sortie, d, sha_avant = generee
    assert gv.sha256_fichier(copie) == sha_avant == d["base"]["sha"]
    # B275 (décision de Jarvis, 29/10) : le plafond de 16 Mo n'avait pas de mesure écrite ; il reste pour la page. Celui des
    # valeurs est relevé sur la mesure de la base P2 (7bcdbbe0b031, 29/10) : visite.html 6 034 554 octets,
    # visite-valeurs.json 35 572 132 (31,8 Mo sur la base L3). Page hors git, non servie ; découpe de la sortie en P3.
    for nom, plafond in (("visite.html", 16_000_000), ("visite-valeurs.json", 40_000_000)):
        taille = (sortie / nom).stat().st_size
        assert 0 < taille < plafond, (nom, taille)
    assert donnees_en_ligne(sortie)["base"]["sha"] == sha_avant


def test_empreinte_est_la_canonique(generee, copie):
    from src.collect.base_etape_c import empreinte_canonique

    _, d, _ = generee
    assert d["base"]["empreinte"] == empreinte_canonique(copie)[0]


def test_comptes_de_la_page_sont_ceux_de_la_base(generee, copie):
    sortie, _, _ = generee
    con = sqlite3.connect(f"file:{copie}?mode=ro", uri=True)
    attendus = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                for t in ("formation", "valeur", "valeur_lue", "source", "champ", "lieu", "noeud", "lien", "fait")}
    con.close()
    page = donnees_en_ligne(sortie)
    assert {t: page["comptes"][t] for t in attendus} == attendus
    assert len(page["formations"]) == attendus["formation"] and len(page["glossaire"]) == attendus["champ"]
    r = page["traitement"]["relecture"]
    assert r["un_par_un"] > 0 and r["par_regle"] > 0  # une preuve portant sur zéro lien ne prouverait rien
    valeurs = json.loads((sortie / "visite-valeurs.json").read_text(encoding="utf-8"))
    assert sum(len(v) for v in valeurs["fiches"].values()) == attendus["valeur_lue"]
    # Lignes « reliées par le graphe » : exactement celles que la vue ajoute. Le premier critère (session « - »)
    # en comptait 31 810 au lieu de 13 559 sur la base 43bd6039c36d : ce test l'aurait rougi.
    ajoutees = attendus["valeur_lue"] - attendus["valeur"]
    marquees = sum(1 for v in valeurs["fiches"].values() for ligne in v if ligne[7])
    assert ajoutees > 0 and marquees == ajoutees == page["valeurs_lignes_rattachees"]


def test_falsification_une_source_retiree_change_la_page(copie, tmp_path):
    sabotee = tmp_path / "sabotee.sqlite"
    shutil.copyfile(copie, sabotee)
    con = sqlite3.connect(sabotee)
    n_avant = con.execute("SELECT COUNT(*) FROM source").fetchone()[0]
    con.execute("DELETE FROM source WHERE source_id = (SELECT source_id FROM source ORDER BY source_id LIMIT 1)")
    con.commit()
    con.close()
    with pytest.raises(SystemExit):  # pas la base de la prod : refusée sans --sha-libre
        gv.generer(sabotee, tmp_path / "refus")
    gv.generer(sabotee, tmp_path / "sortie", sha_libre=True)
    page = donnees_en_ligne(tmp_path / "sortie")
    assert page["comptes"]["source"] == n_avant - 1
    assert len(page["sources"]["liste"]) == n_avant - 1
    assert page["base"]["est_la_prod"] is False
