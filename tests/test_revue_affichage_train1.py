"""Revue d'affichage du train 1 (17/11), C4 : une formation absente de la session 2025 n'est jamais dite « pas en
alternance » ; un « oui » reste (il cite une formation en apprentissage réelle). Le comportement en base se relit sur
la base du train (docs/catalogue/revue/), levier ORIENTIA_SABOTAGE_C=alternance_neuve_dite_non."""
from src.collect.base_etape_c import RAISON_ALTERNANCE_NEUVE, SABOTAGES, alternance_non_fondee


def test_neuve_sans_alternance_connue_non_fondee():
    assert alternance_non_fondee(neuve=True, existe_en_apprentissage=False)
    assert not alternance_non_fondee(neuve=True, existe_en_apprentissage=True)
    assert not alternance_non_fondee(neuve=False, existe_en_apprentissage=False)
    assert "ne disent pas" in RAISON_ALTERNANCE_NEUVE and "alternance_neuve_dite_non" in SABOTAGES


def test_double_licence_dit_ses_deux_mentions():
    from src.collect.base_etape_c import charger_doubles, specialite_double
    ligne = {"mention_1": "Droit", "mention_2": "Science politique"}
    assert specialite_double("mention Droit", ligne) == "mentions Droit et Science politique (double licence)"
    assert specialite_double("mention Droit", None) == "mention Droit"
    d = charger_doubles()
    assert d["psup:50981"]["mention_2"] == "Science politique" and all(x["classe"] == "double_licence" for x in d.values())


def test_identifiant_deduit_espace_univ():
    """Première promotion d'une base V2 (17/11) : l'export plantait (KeyError « univ ») sur un chiffre SISE."""
    from src.collect.base_etape_c import identifiant_deduit
    assert identifiant_deduit("univ:s0021e93f4e6", "univ", "inscrits") is None
    assert identifiant_deduit("psup:7596", "psup", "taux_acces_ens").startswith("cod_aff_form=7596;champ=")


def test_raison_page_d_une_nouvelle():
    from src.collect.base_etape_c import RAISON_PAGE_NEUVE, raison_page
    assert raison_page("page publique non relevée", "2025", neuve=True, non_publiee=False) == RAISON_PAGE_NEUVE
    assert raison_page("page publique non relevée", "2025", neuve=True, non_publiee=True) == "page publique non relevée"
    assert raison_page("page publique non relevée", "2026", neuve=True, non_publiee=False) == "page publique non relevée"
    assert raison_page(None, "2025", neuve=True, non_publiee=False) is None
