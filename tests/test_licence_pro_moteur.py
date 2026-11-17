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
