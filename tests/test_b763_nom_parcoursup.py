"""B763 (ordre 2026-11-30-0816) : une formation se retrouve par son nom de programme Parcoursup.

Mesure qui l'a imposé (docs/couverture/b763/CONCEPTION.md, base 9956b97769a3, 30/11) : B733 a posé
`etablissement_parcoursup` et `intitule_parcoursup` en base, la recherche ne les lisait pas. Sur 378 requêtes « école +
programme » tirées des 194 groupes que B733 sépare, 113 retrouvaient leur fiche dans les 5 premières lignes ;
« emlyon Global BBA » et « EDC International track » aucune. Règle retenue par Jarvis (order-unblock du 30/11), R1L3 :
les mots du nom Parcoursup, parenthèse de lieu finale et nombres retirés, de 3 lettres au moins, absents des mots de la
fiche, entrent dans `mots_trouver` (lus par `trouver_formation` seulement) : 371 sur 378, 7 recherches témoins sur 179
qui bougent, aucun faux voisin.

Levier de falsification (règle 9) : `ORIENTIA_SABOTAGE_V2=nom_parcoursup_non_lu` (les mots du nom ne sont pas ajoutés) ;
les deux requêtes de l'ordre doivent alors rougir.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from src.chemins import ref
from tests.references import exiger, reference

BASE_B733 = Path(os.environ.get("B733_BASE") or ref("b733-construction-2026-11-29", "base_etape_c.sqlite"))
EMLYON = {"psup:26203", "psup:31992"}           # Global BBA, Campus de Lyon ; Global BBA, Parcours Talents
EDC_INTERNATIONAL = "psup:31981"
CS2I = {"psup_app:48633", "psup_app:48634", "psup_app:49645"}   # « cs2i Bourgogne », que normaliser coupe en « cs 2 i »


def _ouvrir():
    """Ouverts comme la prod v2w (tests/test_relecture_prod_moteur.py, fixture o)."""
    from src.v2.outils import Outils
    x = Outils(chemin_base=BASE_B733, conversation=True, fil=True, l4=True)
    x.activer_metiers(v06=True); x.activer_lot_v2(); x.activer_licence_pro(); x.activer_perimetre()
    return x


@pytest.fixture(scope="module")
def o():
    exiger(BASE_B733)
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    return _ouvrir()


def _lignes(o, texte: str) -> list[str]:
    return re.findall(r"^- \[([^\]]+)\]", o.executer("trouver_formation", {"texte": texte}).texte, re.M)


# ── La règle, sans base ───────────────────────────────────────────────────────────────────────────────────────────────
def test_mots_du_nom_sans_lieu_ni_nombres_ni_mots_courts():
    from src.v2.outils import mots_nom_parcoursup
    m = mots_nom_parcoursup("emlyon business school - Global BBA - Campus de Lyon (Lyon 7e Arrondissement - 69)",
                            "Formation des écoles de commerce et de management Bac + 4",
                            {"formation", "des", "ecoles", "de", "commerce", "et", "management", "lyon"})
    assert {"emlyon", "business", "school", "global", "bba", "campus", "bac"} == m
    # la parenthèse de lieu finale ne donne rien (« arrondissement », « 69 »), un nombre ni un mot de moins de 3 lettres
    assert not m & {"arrondissement", "69", "7", "e", "4", "de"}


def test_cs2i_ne_donne_pas_cs():
    """Seul faux voisin du témoin sous la règle sans seuil de longueur (R1) : « CS SNO » rendait trois fiches cs2i."""
    from src.v2.outils import mots_nom_parcoursup
    m = mots_nom_parcoursup("cs2i Bourgogne - Campus by CCI Nièvre (Nevers - 58)", "BTS - Production", set())
    assert "cs" not in m and "bourgogne" in m and "cci" in m


def test_fiche_sans_nom_parcoursup():
    from src.v2.outils import mots_nom_parcoursup
    assert mots_nom_parcoursup(None, None, set()) == set()


# ── Sur la base neuve, outils ouverts comme la prod ───────────────────────────────────────────────────────────────────
@reference(BASE_B733)
def test_emlyon_global_bba(o):
    assert EMLYON & set(_lignes(o, "emlyon Global BBA")[:5])


@reference(BASE_B733)
def test_edc_international_track(o):
    assert EDC_INTERNATIONAL in _lignes(o, "EDC International track")[:5]


@reference(BASE_B733)
def test_cs_sno_ne_rend_pas_cs2i(o):
    assert not CS2I & set(_lignes(o, "CS SNO"))


@reference(BASE_B733)
def test_mots_du_nom_jamais_dans_le_filtre_ni_l_affichage(o):
    """Les mots du nom ne vont que dans `mots_trouver` : ni le filtre `intitule_contient` (B764, à décider à part), ni
    les mots d'enrichissement. « emlyon » y était déjà (nom de recherche de l'école, couche 1) : « global » et « bba »
    sont les mots que seul le nom Parcoursup apporte à psup:26203."""
    f = o.par_id["psup:26203"]
    for m in ("global", "bba"):
        assert m in f["mots_trouver"] and m not in f["mots_enrichis"] and m not in f["enrichi_norm"].split()
    t = o.executer("chercher_formations", {"intitule_contient": "Global BBA", "limite": 50}).texte
    assert not EMLYON & set(re.findall(r"^- \[([^\]]+)\]", t, re.M))


@reference(BASE_B733)
def test_levier_rend_la_recherche_d_avant_et_rougit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_parcoursup_non_lu")
    x = _ouvrir()
    assert not EMLYON & set(_lignes(x, "emlyon Global BBA")[:5])
    assert EDC_INTERNATIONAL not in _lignes(x, "EDC International track")[:5]
