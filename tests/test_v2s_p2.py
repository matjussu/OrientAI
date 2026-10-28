"""Train P2, version v2s (ordre 2026-10-28-0840) : ce que la version change dans src/v2 pour servir la base L4.

Les tests de schéma et de catalogue ne lisent aucune base (joués en CI). Ceux qui lisent la base locale
(`data/processed/base_etape_c.sqlite`) sont ignorés si elle ne porte pas les types du lot L4, donc en CI comme les autres
tests de base. Hors ligne.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import get_args

import pytest

from src.collect.base_etape_c import TYPES_L4
from src.v2 import outils as o
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
PARAMS_V2R = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True,
                  compact=True)


def _sha(cat) -> str:
    return hashlib.sha256(json.dumps(cat, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _base_l4() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM formation WHERE type = 'efts'").fetchone()[0] > 0


SANS_BASE_L4 = pytest.mark.skipif(not _base_l4(), reason="base L4 (types du lot L4) absente")


# ── B221 : types du lot L4 ─────────────────────────────────────────────────────────────────────
def test_catalogue_v2r_inchange_a_l_octet():
    # Relevé le 28/10 sur `git archive` de 78426391 (fusion de main dans #297, avant tout code de P2).
    assert _sha(o.catalogue(**PARAMS_V2R)) == "e302e7365452506090ad404cf14ae7d9a26e51c6511ce98ef546f7b06d41f6c7"


def test_catalogue_v2s_change_les_seuls_trois_outils_qui_filtrent_par_type():
    avant = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2R)}
    apres = {f["function"]["name"]: f for f in o.catalogue(**PARAMS_V2R, l4=True)}
    assert list(avant) == list(apres)
    assert sorted(n for n in avant if avant[n] != apres[n]) == ["chercher_formations", "lister_valeurs",
                                                                 "trouver_formation"]


def test_types_p2_sont_ceux_du_lot_l4_moins_les_deux_sans_fiche():
    # « fcil » et « dsp » ne portent aucune fiche sur la base L4 (mesure du 28/10) ; les autres sont tous filtrables.
    assert set(TYPES_L4) - set(o.TYPES_P2) == {"fcil", "dsp"}
    assert set(o.TYPES_P2) <= set(get_args(o.TypeFormationL4)) and set(o.TYPES_P2) <= set(o.TYPES_PHRASE)
    assert not set(o.TYPES_P2) & set(get_args(o.TypeFormationEco))


def test_verifier_types_refuse_les_types_l4_sans_la_v2s_et_les_accepte_avec():
    base = [*get_args(o.TypeFormationCs), "master", "autre", "dcg", *o.TYPES_P2]
    with pytest.raises(ValueError, match="ni filtrables ni exclus"):
        o.verifier_types(base)
    o.verifier_types(base, l4=True)
    with pytest.raises(ValueError, match="'fcil'"):
        o.verifier_types([*base, "fcil"], l4=True)


def test_un_type_filtrable_sans_libelle_refuse_l_ouverture_de_la_v2s(monkeypatch):
    monkeypatch.delitem(o.TYPES_PHRASE, "efts")
    with pytest.raises(ValueError, match="sans libellé.*efts"):
        o.verifier_types(["efts"], l4=True)


def test_schema_v2s_admet_les_types_l4_et_l_ancien_les_refuse():
    o.ChercherFormationsL4.model_validate({"types": ["efts", "iep"]})
    with pytest.raises(ValueError):
        o.ChercherFormationsEco.model_validate({"types": ["efts"]})
    o.TrouverFormationL4.model_validate({"texte": "xy", "types": list(get_args(o.TypeFormationL4))})


@SANS_BASE_L4
def test_la_base_l4_ouvre_en_v2s_et_pas_sans():
    from src.eval.couverture.acces import outils_servis
    with pytest.raises(ValueError, match="ni filtrables ni exclus"):
        outils_servis(str(BASE), True, l4=False)
    outils = outils_servis(str(BASE), True)
    r = outils.executer("lister_valeurs", {"champ": "type"}, EtatConversation())
    for t in o.TYPES_P2:
        assert f"{t} (" in r.texte, t


@SANS_BASE_L4
def test_filtre_par_type_l4_rend_toutes_les_fiches_du_type():
    from src.eval.couverture.acces import outils_servis
    outils = outils_servis(str(BASE), True, l4=True)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        comptes = dict(con.execute("SELECT type, count(*) FROM formation GROUP BY type"))
    for t in o.TYPES_P2:
        r = outils.executer("chercher_formations", {"types": [t], "limite": 1}, EtatConversation())
        assert r.erreur is None
        assert (f"{comptes[t]} formation(s) trouvée(s)" in r.texte), (t, r.texte[:200])


# ── B247 : pas de note PASS-LAS quand le filtre de types les écarte ─────────────────────────────
@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "note_sante_sur_types"])
def test_deust_pharmacie_sans_note_pass_las(monkeypatch, sabotage):
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True, l4=True)
    r = outils.executer("chercher_formations", {"types": ["deust"], "intitule_contient": "pharmacie"},
                        EtatConversation())
    assert "DEUST" in r.texte
    assert ("Lu comme une demande" in r.texte) == bool(sabotage)
    # Sans filtre de types, la note reste : « pharmacie » seul oriente vers PASS et LAS.
    r = outils.executer("chercher_formations", {"intitule_contient": "pharmacie"}, EtatConversation())
    assert "Lu comme une demande" in r.texte


# ── B240 : campus à l'étranger du même établissement, hors d'une commune française ──────────────
class _Stub:
    paysage_de = {"a": "P1", "b": "P1", "c": "P2", "d": "P1", "x": "P2"}


def _f(i):
    return {"id": i}


@pytest.mark.parametrize("sabotage", [None, "ailleurs_ignore"])
def test_ailleurs_garde_le_meme_paysage_au_score_plein(monkeypatch, sabotage):
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    garde = [(1.0, _f("a"), [], 0.0), (0.5, _f("c"), [], 0.0)]
    hors = [(1.0, _f("d")), (0.5, _f("b")), (1.0, _f("x"))]
    rendus = [f["id"] for f in o.Outils._ailleurs(_Stub(), garde, hors)]
    # « b » : score partiel ; « x » : son établissement (P2) n'a qu'une fiche montrée partielle.
    assert rendus == ([] if sabotage else ["d"])
    assert o.Outils._ailleurs(_Stub(), garde, []) == []          # sans commune, rien


@SANS_BASE_L4
@pytest.mark.parametrize("sabotage", [None, "ailleurs_ignore"])
def test_e12_dauphine_londres_et_madrid_rendus_avec_commune_paris(monkeypatch, sabotage):
    """Recette P1, E12 (diag_e12_hors_ligne.json) : l'appel du modèle, rejoué hors ligne."""
    from src.eval.couverture.acces import outils_servis
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", sabotage)
    outils = outils_servis(str(BASE), True)
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        etranger = [r[0] for r in con.execute(
            "SELECT f.id FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 WHERE l.code_departement = '99' "
            "AND f.etablissement LIKE '%Dauphine%' ORDER BY f.id")]
    assert len(etranger) == 2                 # Madrid et Londres, tirés de la base (règle 13 iii)
    r = outils.executer("trouver_formation", {"texte": "sciences des organisations", "commune": "Paris"},
                        EtatConversation())
    assert all((i in r.ids) != bool(sabotage) for i in etranger)
    assert ("À l'étranger, le même établissement" in r.texte) != bool(sabotage)


@SANS_BASE_L4
def test_commune_francaise_ne_signale_pas_les_autres_sites_en_france():
    """Contrôle négatif : 30 des 171 appels réels déclenchaient le signal étendu à la France (mesure du 28/10)."""
    from src.eval.couverture.acces import outils_servis
    outils = outils_servis(str(BASE), True)
    r = outils.executer("trouver_formation", {"texte": "BUT informatique", "commune": "Montreuil", "types": ["but"]},
                        EtatConversation())
    assert r.erreur is None and "ailleurs" not in r.meta and "À l'étranger" not in r.texte
