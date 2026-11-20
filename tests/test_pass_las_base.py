"""Lot PASS/LAS, construction (docs/couverture/pass_las/CRITERE-pass-las.md, section 1) : bloc « Accès santé », B31,
C1, rentrée corrigée. Les tests de règle tournent sans base ; ceux sur la base construite lisent METIERS_BASE (défaut :
data/processed/base_etape_c.sqlite) et sont ignorés si ce n'est pas une base du lot (pas de champ sante.filieres_*)."""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.collect.base_etape_c import charger_types, regle_de_type
from src.collect.pages_publiques import lire_acces_sante

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
ATTENDUS = RACINE / "docs/couverture/pass_las/mesures/b31_changements_attendus.json"

BLOC = ('<h{n} class="fr-mt-3w">\n Accès santé\n </h{n}>\n<p>Cette formation vous permettra de candidater dans les '
        'filières suivantes :</p><ul><li><span class="fr-badge fr-badge--green-emeraude">Maïeutique</span></li>'
        '<li><span class="fr-badge fr-badge--blue-cumulus">Médecine</span></li></ul><div class="fr-mt-2w">'
        '<a id="lien-nombre-places-sante" class="fr-link" href="https://exemple.fr/places?a=1&amp;b=2" '
        'target="_blank">Nombre de places offertes en MMOP</a></div><div class="fr-col-sm-12">')


@pytest.mark.parametrize("n", [3, 4])
def test_bloc_lu_en_h3_et_en_h4(n):
    """Mesure du 10/10 : 64 pages portent le titre en h3 ; le motif h4 seul les perdait."""
    lu = lire_acces_sante(BLOC.format(n=n))
    assert lu == {"filieres": ["Maïeutique", "Médecine"], "lien_places": "https://exemple.fr/places?a=1&b=2"}


def test_levier_h4_seul_perd_le_titre_h3():
    assert lire_acces_sante(BLOC.format(n=3), h4_seul=True) is None
    assert lire_acces_sante(BLOC.format(n=4), h4_seul=True) is not None


def test_page_sans_bloc():
    assert lire_acces_sante("<h4>Présentation</h4><p>rien</p>") is None


def test_b31_regle_sur_intitule_seulement_apres_les_autres():
    regles = charger_types()
    cupge = regle_de_type(regles, "Autre formation", "Prep'ISIMA", "CUPGE - Prep'ISIMA")
    assert (cupge.regle, cupge.type) == ("T12", "cupge")
    bts = regle_de_type(regles, "Autre formation", "Services informatiques aux organisations",
                        "BTS - Services - Services informatiques aux organisations - en apprentissage")
    assert (bts.regle, bts.type) == ("T13", "bts")
    pass_ = regle_de_type(regles, "PASS", "x", "Licence - Parcours d'Accès Spécifique Santé (PASS)")
    assert pass_.type == "pass"


def test_b31_levier_prefixe_partout_retype_un_pass():
    """Levier de l'audit : les règles sur l'intitulé en tête. Le contrôle T-B31-PREFIXE de la construction l'attrape
    (falsifié le 10/10 : construction refusée) ; ici, la règle elle-même change de comportement."""
    regles = charger_types(sabotage="b31_prefixe_partout")
    assert regle_de_type(regles, "Autre formation", "x", "CUPGE - x").type == "cupge"
    assert regle_de_type(regles, "BTS", "x", "BTS - Production - X").regle == "T13"   # avant T05 : la faute


def _base_du_lot() -> bool:
    if not BASE.exists():
        return False
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    return bool(con.execute("SELECT 1 FROM champ WHERE champ = 'sante.filieres_candidatables'").fetchone())


base_du_lot = pytest.mark.skipif(not _base_du_lot(), reason="base du lot PASS/LAS absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def con():
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


@base_du_lot
def test_b31_les_11_fiches_attendues_sont_retypees(con):
    attendus = json.loads(ATTENDUS.read_text(encoding="utf-8"))["attendus"]
    assert len(attendus) == 11
    # Train 1 (catalogue 2026, lu dans la base, 17/11) : psup_app:45640 et psup_app:45918 (BTS en apprentissage) sont
    # sortis du catalogue 2026 ; les 9 autres restent retypées.
    from src.collect.session_catalogue import fiches_du_catalogue
    sorties = (fiches_du_catalogue(con) or {"sorties": set()})["sorties"]
    assert sum(a["id"] in sorties for a in attendus) == 2
    for a in attendus:
        if a["id"] in sorties:
            continue
        assert con.execute("SELECT type FROM formation WHERE id = ?", (a["id"],)).fetchone()[0] == a["apres"], a
    assert con.execute("SELECT count(*) FROM formation WHERE intitule LIKE 'CUPGE - %' AND type <> 'cupge'").fetchone()[0] == 0
    assert con.execute("SELECT type, count(*) FROM formation WHERE type IN ('pass', 'las') GROUP BY type").fetchall() \
        == [("las", 463), ("pass", 282)]   # train 1 : LAS 64 sorties, 14 neuves ; PASS 16 sorties, 11 neuves (17/11)


@base_du_lot
def test_bloc_sante_720_fiches(con):
    """Compte indépendant : docs/couverture/pass_las/mesures/bloc_acces_sante.json (271 PASS, 449 LAS avec bloc)."""
    mesure = json.loads((RACINE / "docs/couverture/pass_las/mesures/bloc_acces_sante.json").read_text(encoding="utf-8"))
    attendu = {f["id"]: f["filieres_candidatables"] for f in mesure["fiches"] if f["bloc_acces_sante"]}
    assert len(attendu) == 720
    lu = {i: t.split(" ; ") for i, t in con.execute(
        "SELECT id, valeur_texte FROM valeur WHERE champ = 'sante.filieres_candidatables' AND statut = 'disponible'")}
    assert lu == attendu
    assert con.execute("SELECT count(*) FROM valeur WHERE champ = 'sante.lien_places_mmopk' AND statut = 'disponible'"
                       ).fetchone()[0] == 720


@base_du_lot
def test_c1_plus_de_faculte_partenaire(con):
    assert con.execute("SELECT count(*) FROM valeur WHERE raison LIKE '%faculté partenaire%'").fetchone()[0] == 0


@base_du_lot
def test_d4_capacites_disent_l_entree_en_2e_annee(con):
    mill = {m for (m,) in con.execute("SELECT DISTINCT millesime FROM fait WHERE indicateur LIKE 'capacites_mmopk%'")}
    # Relecture d'affichage V3b, point 4 (Claudette 1, 7e9647c7) : « le document ne dit pas quelle entrée en 2e année il
    # vise » devient « il donne cette année sans dire en toutes lettres quelle entrée en 2e année elle désigne ».
    sans = "sans dire en toutes lettres quelle entrée en 2e année elle désigne"
    assert mill and all(m.startswith("entrée en 2e année en septembre") or sans in m for m in mill), mill
    assert any("septembre 2024" in m for m in mill)          # Aix-Marseille, périmé, dit tel quel
    assert any(sans in m and "2025/2026" in m for m in mill)   # Toulouse : le document ne le dit pas en toutes lettres
    assert not any("ne dit pas quelle entrée" in m for m in mill)      # la forme d'avant le point 4 a disparu
