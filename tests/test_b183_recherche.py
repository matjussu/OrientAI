"""B183 (lot L1, ordre 2026-10-27-1200) : les filtres par lieu et par domaine de la recherche passent d'une sous-requête
corrélée (EXISTS ... WHERE x.id = f.id) à une sous-requête calculée une fois (f.id IN (SELECT ...)), et le filtre par
intitulé lit une clé normalisée gardée par connexion. Garantie : mêmes fiches, dans le même ordre, que l'ancienne forme,
recalculée ici en SQL à côté du code (oracle indépendant du chemin réécrit)."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from src.base_c import outils as bc
from src.collect.communes import cle_nom

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
pytestmark = pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C non construite")


@pytest.fixture
def ordre_par_id(monkeypatch):
    """B722 (29/11) : la liste est rangée par places. La garantie de B183 porte sur la réécriture SQL (mêmes fiches, même
    ordre que la forme corrélée, rangée par id) : elle se joue sous le levier qui rend l'ordre par id, et l'ensemble
    sans le levier est vérifié à part."""
    def sans():
        monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ordre_par_id")
    return sans


def _oracle(con, cond_sql: str, args: list) -> list[str]:
    return [r[0] for r in con.execute(
        f"SELECT f.id FROM formation f WHERE f.espace IN ('psup','psup_app') AND {cond_sql} ORDER BY f.id", args)]


@pytest.mark.parametrize("filtres, cond, args", [
    ({"communes": ["69123"]}, "EXISTS (SELECT 1 FROM lieu l WHERE l.id = f.id AND l.code_insee IN (?))", ["69123"]),
    ({"departements": ["33", "75"]}, "EXISTS (SELECT 1 FROM lieu l WHERE l.id = f.id AND l.code_departement IN (?, ?))",
     ["33", "75"]),
    ({"regions": ["Bretagne"]}, "EXISTS (SELECT 1 FROM lieu l WHERE l.id = f.id AND l.region IN (?))", ["Bretagne"]),
    ({"domaines": ["sante", "info"]}, "EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' "
     "AND r.cle IN (?, ?))", ["sante", "info"]),
])
def test_memes_fiches_que_l_ancienne_forme_correlee(filtres, cond, args, ordre_par_id):
    b = bc.Base.ouvrir(BASE)
    attendu = _oracle(b.con, cond, args)
    assert attendu, "oracle vide : la preuve porterait sur zéro fiche"
    r = bc.chercher_formations(b, limite=None, **filtres)
    assert [x["id"] for x in r["resultats"]] == attendu and r["nb_resultats"] == len(attendu)
    ordre_par_id()
    assert sorted(x["id"] for x in bc.chercher_formations(b, limite=None, **filtres)["resultats"]) == attendu


@pytest.mark.parametrize("motif", ["droit", "Saint-Étienne", "commerce international", "sciences"])
def test_filtre_intitule_comme_la_normalisation_par_fiche(motif, ordre_par_id):
    b = bc.Base.ouvrir(BASE)
    m = cle_nom(motif)
    attendu = [i for i, t in b.con.execute("SELECT id, intitule FROM formation WHERE espace IN ('psup','psup_app') "
                                           "ORDER BY id") if m in cle_nom(t or "")]
    r = bc.chercher_formations(b, limite=None, intitule_contient=motif)
    assert [x["id"] for x in r["resultats"]] == attendu
    ordre_par_id()
    assert sorted(x["id"] for x in bc.chercher_formations(b, limite=None, intitule_contient=motif)["resultats"]) == attendu
    assert b.cles_intitule is not None and len(b.cles_intitule) == b.con.execute("SELECT count(*) FROM formation").fetchone()[0]
