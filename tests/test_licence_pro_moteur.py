"""Licence pro à part entière, partie moteur (docs/catalogue/CONCEPTION-licence-pro-moteur.md) : catalogue, hors ligne.
Le comportement de la recherche se mesure sur la base assemblée (docs/catalogue/mesures/acces_licence_pro.py), rejoué
sous les leviers lp_avec_licences, source_site_pour_sise, alternance_sise_exclue."""
from __future__ import annotations

import json

from src.v2.outils import EXCLUS_DU_FILTRE, TYPES_PHRASE, catalogue

KW = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True,
          compact=True, l4=True, memoire=True)


def _types(cat) -> list:
    f = next(o["function"] for o in cat if o["function"]["name"] == "chercher_formations")
    return json.dumps(f["parameters"], ensure_ascii=False)


def test_licence_pro_filtrable_en_v2w_seulement():
    assert "licence_pro" in _types(catalogue(**KW, licence_pro=True))
    assert "licence_pro" not in _types(catalogue(**KW))
    assert TYPES_PHRASE["licence_pro"] and "licence_pro" in EXCLUS_DU_FILTRE


def test_licence_pro_ne_change_pas_les_autres_versions():
    sans = {k: v for k, v in KW.items() if k != "memoire"}
    assert catalogue(**sans) == catalogue(**sans, licence_pro=False)


# Revue des 20 fiches du 17/11 (Matteo 15637) : ligne InserSup sans taux, accord « 1 autre diplômé ».
def test_insertion_sans_taux_dit_pourquoi(monkeypatch):
    from src.v2 import outils as ov
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    ch = ov._chiffres_insertion({"effectif_sortants": 12})
    assert ch[-1] == ("taux non publié par le ministère : effectif trop faible (12 diplômés sortis des études, moins "
                      "de 20)")
    assert not any("non publié" in c for c in ov._chiffres_insertion({"effectif_sortants": 26,
                                                                       "taux_emploi_salarie_fr_6m": 96.15}))
    assert ov._chiffres_insertion({"effectif_sortants": 12}, dire_sans_taux=False) == [
        "diplômés sortis des études, suivis à 12 mois 12 diplômés"]


def test_insertion_sans_taux_sabotage_rougit(monkeypatch):
    from src.v2 import outils as ov
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_sans_raison")
    assert not any("non publié" in c for c in ov._chiffres_insertion({"effectif_sortants": 12}))


def test_un_seul_poursuivant_s_accorde(monkeypatch):
    from src.v2 import outils as ov
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    ch = ov._chiffres_insertion({"effectif_sortants": 24, "effectif_poursuivants": 1, "taux_emploi_salarie_fr_6m": 52.17})
    assert ch[-1] == ("24 diplômés sortis des études, sur lesquels porte le taux d'emploi ; 1 autre diplômé a poursuivi "
                      "ses études et ne compte pas dans ce taux")
    ch = ov._chiffres_insertion({"effectif_sortants": 26, "effectif_poursuivants": 8, "taux_emploi_salarie_fr_6m": 96.15})
    assert ch[-1].endswith("8 autres diplômés ont poursuivi leurs études et ne comptent pas dans ce taux")
