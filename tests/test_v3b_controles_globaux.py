"""V3b couche 1 : les contrôles GLOBAUX de la base (`base_etape_c.controles_globaux`, la liste que joue la construction)
sur une base construite qui porte la couche 1.

Pourquoi ce test : le 18/11, la première vraie construction a été refusée par T-PRINCIPAL, T-UNIV-CLE, T-ECO-PERIMETRE et
T-ECO-AFFICHAGE, alors que tous les tests de la couche 1 étaient verts : ils ne jouaient que les contrôles T-V3B, sur une
copie de la base servie. Ce trou se ferme ici, par un test (demande de Jarvis du 18/11), pas par une note.

- `V3B_BASE_CONSTRUITE` : chemin d'une base construite avec la couche 1 (lecture seule). Sans elle, sauté.
- Les contrôles relisent le catalogue de la base : poser aussi `ORIENTIA_CATALOGUE=2026` et `ORIENTIA_CATALOGUE_DIR`
  (dossier de sortie de la construction), comme la construction elle-même.
- `V3B_COPIE_TEMOINS` : chemin d'une COPIE JETABLE de cette base, que l'appelant crée et supprime ; chaque levier de
  `controles_v3b.SABOTAGES_CONTROLE` y est appliqué dans une transaction annulée, et le contrôle nommé doit rougir.
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import controles_v3b as C

BASE = os.environ.get("V3B_BASE_CONSTRUITE")
COPIE = os.environ.get("V3B_COPIE_TEMOINS")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_CONSTRUITE absente")
avec_copie = pytest.mark.skipif(not COPIE or not Path(COPIE).is_file(), reason="V3B_COPIE_TEMOINS absente")


def _entrees():
    from src.collect import graphe_debouches, graphe_poursuites_onisep
    from src.collect.sources_officielles import chemin_verifie
    return (graphe_debouches.References.charger(),
            graphe_poursuites_onisep.lire_poursuites(chemin_verifie(graphe_poursuites_onisep.SOURCE)))


@avec_base
def test_controles_globaux_verts_sur_la_base_construite(monkeypatch):
    from src.collect.base_etape_c import controles_globaux
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    n = con.execute("SELECT count(*) FROM formation WHERE id LIKE 'univ:e%'").fetchone()[0]
    assert n == 154                       # une preuve sur zéro fiche d'école ne prouverait rien
    fautes, _ = controles_globaux(con, *_entrees())
    assert fautes == {}


@avec_base
def test_rangement_des_ecoles_neuves_par_leur_regle():
    """Une école neuve au domaine calculé est rangée par SA règle V3B-NSF-* ; une école au domaine non calculé n'est
    rangée par rien et porte la marque. T-PRINCIPAL ne voit pas la différence : le 18/11, les règles « * » A-DEFAUT et
    A-DATA-BUSINESS rangeaient 10 écoles non calculées en « valide » (mode et design au groupe 326), contrôles verts."""
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    lignes = con.execute("""SELECT f.id, f.domaine_regle, l.preuve,
            json_extract(n.attributs_json, '$.domaine_non_precise') FROM formation f JOIN noeud n ON n.noeud_id = f.id
            LEFT JOIN lien l ON l.de = f.id AND l.nature = 'rangee_dans' AND l.role = 'principal'
            WHERE f.id LIKE 'univ:e%'""").fetchall()
    aucun = [x for x in lignes if x[1] == "V3B-AUCUN"]
    assert len(lignes) == 154 and len(aucun) == 10
    assert [x for x in aucun if x[2] is not None or x[3] != 1] == []
    assert [x for x in lignes if x[1] != "V3B-AUCUN" and x[2] != f"regles_par_type.csv:{x[1]}"] == []


def test_un_temoin_par_levier():
    assert set(C.TEMOINS_CONTROLE) == set(C.SABOTAGES_CONTROLE) and len(C.TEMOINS_CONTROLE) == 4


@avec_copie
@pytest.mark.parametrize("levier", sorted(C.TEMOINS_CONTROLE))
def test_levier_fait_rougir_son_controle(levier, monkeypatch):
    from src.collect.base_etape_c import controles_globaux
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    con = sqlite3.connect(COPIE)
    try:
        fautes, _ = controles_globaux(con, *_entrees(), sabotage=levier)
    finally:
        con.rollback()
        con.close()
    assert C.TEMOINS_CONTROLE[levier] in fautes, sorted(fautes)
