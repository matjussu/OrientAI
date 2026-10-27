"""Décisions de Matteo 13521 (26/10, « Oui reco » sur docs/domaines/eco_gestion/lot1/DECISIONS-ouvertes.md), décision 3 A :
le rattachement InserSup des masters éco-gestion (`paysage_mention_master`) est validé sur le périmètre `eco_gestion`.
Lu dans le fichier de référence réel ; le témoin retire la ligne et le master revient à `propose`."""
from src.collect import graphe_fil_maths as gfm

FID = "mm:temoin-master-eco"


def _lignes():
    refs = gfm.ReferencesFil.charger()
    return refs.relues["paysage_mention_master"]


def test_ligne_eco_gestion_valide_par_13521():
    eco = [x for x in _lignes() if x["perimetre"] == "eco_gestion"]
    assert len(eco) == 1 and eco[0]["statut"] == "valide" and eco[0]["relu_par"] == "Matteo (13521)", eco


def test_master_eco_valide_et_temoin_sans_la_ligne():
    par_cle = {"eco_gestion": {FID}}
    assert gfm.statut_relu(_lignes(), FID, par_cle) == ("valide", "Matteo (13521)", "2026-10-26")
    sans = [x for x in _lignes() if x["perimetre"] != "eco_gestion"]
    assert gfm.statut_relu(sans, FID, par_cle) == ("propose", None, None)
    # Les validations des maths et de l'info ne débordent pas sur l'éco (borne du 07/10).
    assert gfm.statut_relu(_lignes(), FID, {"maths": set(), "info": set(), "eco_gestion": set()}) == ("propose", None, None)
