"""Test d'accès générique d'un lot de couverture (lot L0, ordre 2026-10-27-0900, src/eval/couverture/acces.py).

Témoin d'équivalence, hors de ce fichier (docs/couverture/l0/RAPPORT-L0.md) : la spécification transcrite du test éco
(docs/couverture/l0/spec_acces_eco.json) rejouée par le moteur générique rend les 118 sorties de acces_eco.py à
l'identique, et le même tableau de verdicts. Ici : formulations standard, verdicts, gardes."""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.eval.couverture import acces

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def test_quatre_formulations_de_methode():
    cas = acces.cas_standard({"type": "BTS MCO", "nom": "BTS management commercial opérationnel", "sigle": "BTS MCO",
                              "categorie": "BTS éco", "temoin": "mco", "mention": "BTS MCO", "filtre_types": ["bts"]})
    formes = {(c["formulation"], c["outil"]) for c in cas}
    assert {("nom complet", "chercher_formations"), ("nom complet", "trouver_formation"), ("sigle", "trouver_formation"),
            ("« c'est quoi » (fiche)", "lire_fiche"), ("« ça mène où » (mention)", "metiers"),
            ("« ça mène où » (fiche)", "metiers")} == formes
    assert next(c for c in cas if c["outil"] == "chercher_formations")["arguments"]["types"] == ["bts"]


def _x(**k):
    base = {"type": "t", "outil": "chercher_formations", "erreur": None, "texte": "ok", "vise": "c", "du_type_vise": 1,
            "dit_voies_scientifiques": False, "note_domaine_non_couvert": False, "pas_encore_relie": False}
    return {**base, **k}


@pytest.mark.parametrize("x, attendu", [
    (_x(), "VERT"),
    (_x(du_type_vise=0), "ROUGE (0 du type visé)"),
    (_x(erreur="KeyError: x"), "ROUGE (erreur ou refus)"),
    (_x(outil="metiers", vise=None, du_type_vise=None, pas_encore_relie=True), "ROUGE (pas encore relié)"),
    (_x(type="école", outil="metiers", vise=None, du_type_vise=None, pas_encore_relie=True), "ACCEPTÉ (d)"),
    (_x(type="droit (hors)", vise=None, du_type_vise=None), "ROUGE (aucune note)"),
    (_x(outil="suites", vise=None, du_type_vise=None, dit_voies_scientifiques=True), "ROUGE (chaîne des voies scientifiques)"),
])
def test_verdicts(x, attendu):
    spec = {"acceptes": [{"type": "école", "outil": "metiers", "decision": "d"}], "hors_perimetre": ["droit"]}
    assert acces.verdict(x, spec) == attendu


@pytest.mark.skipif(not BASE.exists(), reason="base de l'étape C non construite")
def test_preparer_tire_les_temoins_de_la_base_et_refuse_le_vide():
    spec = json.loads((RACINE / "docs/couverture/l0/spec_acces_eco.json").read_text(encoding="utf-8"))
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        cat, tem, jouer, non_joues = acces.preparer(spec, con)
        assert len(jouer) + len(non_joues) == 118 and all(v for v in cat.values())
        assert all(t.startswith(("psup:", "psup_app:", "mm:")) for t in tem.values() if t)
        with pytest.raises(ValueError, match="zéro cas"):
            acces.preparer({**spec, "cas": [c for c in spec["cas"] if "id" in c["arguments"]],
                            "temoins": {k: "1 = 0" for k in spec["temoins"]}}, con)
        with pytest.raises(ValueError, match="catégorie inconnue"):
            acces.preparer({**spec, "cas": [{**spec["cas"][0], "vise": "inexistante"}]}, con)
