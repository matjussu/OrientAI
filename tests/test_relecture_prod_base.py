"""PR B de la relecture de la prod (ordre 2026-11-17-2011) : corrections de la construction de la base.

Chaque correction a son témoin, et chaque témoin rougit soit sous un levier de sabotage, soit rejoué sur le code
d'avant la correction (e38961b5, `git archive` dans un dossier jetable : trace dans la description de la PR).
Détail des mécanismes : docs/catalogue/revue/RAPPORT-relecture-prod.md et docs/catalogue/revue/relecture-prod/M*.md.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from src.collect import session_catalogue as sc
from src.collect.alternance import Alternance
from src.collect.communes import ReferentielCommunes
from src.collect.domaines import charger_table
from src.collect.valeur_sourcee import Referentiel

FIX_A = Path(__file__).parent / "fixtures/etape_a"
FIX_B = Path(__file__).parent / "fixtures/etape_b"


# ── R2 : département sur trois caractères du jeu apprentissage ──────────────────────────────────────────────
@pytest.fixture(scope="module")
def communes() -> ReferentielCommunes:
    return ReferentielCommunes(FIX_A / "cog_extrait.csv")


@pytest.mark.parametrize("ville,dep,code", [
    ("Montluçon", "003", "03185"),   # forme du jeu apprentissage (« 078 », « 003 »)
    ("Montluçon", "03", "03185"),    # forme du jeu principal, inchangée
    ("Borgo", "02B", "2B042"),       # Corse sur trois caractères
    ("Schoelcher", "972", "97229"),  # outre-mer : trois chiffres, inchangé
])
def test_r2_departement_trois_caracteres_resolu(communes, ville, dep, code):
    assert communes.resoudre(ville, dep).code_insee == code


def test_r2_ligne_apprentissage_rattachee_a_sa_commune(communes):
    """Une ligne d'apprentissage d'un autre établissement, même diplôme, même commune : rattachée par la commune."""
    ref = Referentiel({"parcoursup_apprentissage_2025": {"telecharge_le": "2026-09-23"}})
    ligne = {"cod_aff_form": "1", "cod_uai": "0030002B", "g_ea_lib_vx": "CFA", "ville_etab": "Montluçon",
             "dep": "003", "form_lib_voe_acc": "BTS - Services", "fil_lib_voe_acc": "Tourisme - en apprentissage"}
    fiche = {"cod_uai": "0030001A", "code_insee": "03185", "form_lib_voe_acc": "BTS - Services",
             "filiere_detaillee": "Tourisme"}
    valeur = Alternance([ligne], communes, ref).rattacher(fiche)["valeur"]
    assert valeur["existe_en_apprentissage"] is True
    assert [f["rattachee_par"] for f in valeur["formations"]] == ["commune"]


# ── M4 : sélectivité vide = rien n'est dit ─────────────────────────────────────────────────────────────────
@pytest.fixture(scope="module")
def apprentissage():
    sources = json.loads((FIX_B / "sources.json").read_text(encoding="utf-8"))
    return sources["apprentissage"][0]


@pytest.mark.parametrize("select_form,attendu", [
    ("", None), (None, None), ("True", "formation sélective"), ("False", "formation non sélective"),
])
def test_m4_selectivite_vide_reste_vide(apprentissage, select_form, attendu):
    ligne = dict(apprentissage, select_form=select_form)
    ref = Referentiel({"parcoursup_apprentissage_2025": {"telecharge_le": "2026-09-23"}})
    alt = Alternance([ligne], ReferentielCommunes(FIX_B / "cog_extrait.csv"), ref)
    fiches = alt.fiches(charger_table(), domaines=None, filis=None)
    assert [f["selectivite_code"] for f in fiches] == [attendu]


ENTETE = ["session", "cod_aff_form", "cod_uai", "g_ea_lib_vx", "contrat_etab", "dep", "dep_lib", "region_etab_aff",
          "acad_mies", "ville_etab", "fili", "form_lib_voe_acc", "fil_lib_voe_acc", "lib_for_voe_ins",
          "lib_comp_voe_ins", "lien_form_psup", "g_olocalisation_des_formations", "select_form"]
ENTETE_CAT = ["annee", "gta", "etab_uai", "etab_nom", "tc", "tf", "nm", "fl", "app", "aut", "region", "departement",
              "commune", "fiche", "etab_gps", "code_formation"]
EPREUVES = "Des épreuves de sélection sont mises en place pour candidater à cette formation"


def _ecrire(p: Path, entete: list[str], lignes: list[dict]) -> Path:
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=entete, delimiter=";")
        w.writeheader()
        for li in lignes:
            w.writerow({k: li.get(k, "") for k in entete})
    return p


def _session(gta, select):
    return {"session": "2025", "cod_aff_form": gta, "cod_uai": "0750001A", "g_ea_lib_vx": "Lycée A",
            "contrat_etab": "Public", "dep": "75", "dep_lib": "Paris", "acad_mies": "Paris", "ville_etab": "Paris",
            "fili": "BTS", "form_lib_voe_acc": "BTS - Services", "fil_lib_voe_acc": "Tourisme", "select_form": select}


def _cat(gta, app="", aut=""):
    return {"annee": "2026", "gta": gta, "etab_uai": "0750001A", "etab_nom": "Lycée A", "tc": "Publics",
            "tf": "BTS", "nm": "BTS - Tourisme", "fl": "Tourisme", "app": app, "aut": aut, "region": "IdF",
            "departement": "Paris", "commune": "Paris", "fiche": "https://x", "code_formation": "100"}


@pytest.fixture
def jeu_m4(tmp_path):
    app = "Formations en apprentissage"
    cat = [_cat("1"), _cat("2", app=app),                                        # présentes en 2025
           _cat("10", aut=EPREUVES), _cat("11"),                                  # neuves Parcoursup
           _cat("20", app=app, aut=f"Licence Accès Santé (LAS),{EPREUVES}"),      # neuve app, mention accolée
           _cat("21", app=app)]                                                   # neuve app, rien de dit
    return (_ecrire(tmp_path / "cat.csv", ENTETE_CAT, cat),
            {"psup": _ecrire(tmp_path / "psup.csv", ENTETE, [_session("1", "formation non sélective")]),
             "app": _ecrire(tmp_path / "app.csv", ENTETE, [_session("2", "False")])})


def test_m4_selective_seulement_sur_la_mention_du_catalogue(jeu_m4):
    cat, sessions = jeu_m4
    fichiers, _ = sc.construire("2026", cat, sessions)
    sel = {e: {li["cod_aff_form"]: li["select_form"] for li in v} for e, v in fichiers["sorties"].items()}
    assert sel["psup"] == {"1": "formation non sélective", "10": "formation sélective", "11": ""}
    assert sel["app"] == {"2": "False", "20": "True", "21": ""}


def test_m4_falsification(jeu_m4, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CATALOGUE", "selection")
    with pytest.raises(AssertionError):
        test_m4_selective_seulement_sur_la_mention_du_catalogue(jeu_m4)


# ── M20 : nom du département rempli depuis son code ──────────────────────────────────────────────────────
def _lignes_m20():
    from src.collect.base_etape_c import Lignes
    l = Lignes()
    l.lieu = [
        {"id": "psup:1", "code_departement": "75", "departement": "Paris"},
        {"id": "psup:2", "code_departement": "79", "departement": "Deux-Sèvres"},
        {"id": "psup:3", "code_departement": "79", "departement": "Deux-sèvres"},
        {"id": "psup:4", "code_departement": "79", "departement": "Deux-Sèvres"},
        {"id": "mm:1", "code_departement": "75", "departement": None},
        {"id": "univ:1", "code_departement": "79", "departement": None},
        {"id": "mm:2", "code_departement": "98", "departement": None},      # code qu'aucun lieu ne nomme
        {"id": "mm:3", "code_departement": None, "departement": None},
    ]
    return l


def test_m20_departement_rempli_depuis_son_code(sabotage=None):
    from src.collect.base_etape_c import Constructeur
    l = _lignes_m20()
    Constructeur.remplir_departements(l, sabotage)
    dep = {li["id"]: li["departement"] for li in l.lieu}
    assert (dep["mm:1"], dep["univ:1"], dep["mm:2"], dep["mm:3"]) == ("Paris", "Deux-Sèvres", None, None)
    assert l.comptes == {"lieux_departement_nomme_par_son_code": 2, "lieux_departement_sans_nom": 1}


def test_m20_falsification():
    from src.collect.base_etape_c import SABOTAGES
    assert "departement_vide" in SABOTAGES
    with pytest.raises(AssertionError):
        test_m20_departement_rempli_depuis_son_code(sabotage="departement_vide")


# ── M9 : définitions du taux d'accès et de la part admise dès l'ouverture ───────────────────────────────────
def _champs():
    from src.collect.base_etape_c import TABLE_CHAMPS
    with open(TABLE_CHAMPS, encoding="utf-8") as f:
        return {r["champ"]: r for r in csv.DictReader(f, delimiter=";")}


def test_m9_definitions_lues_par_le_moteur():
    """Ce que le moteur rend (`_definition_courte`) : la lecture juste, pour les deux espaces du taux d'accès."""
    from src.eval.format_d import _definition_courte
    champs = _champs()
    taux, part = _definition_courte(champs["taux_acces"]), _definition_courte(champs["part_admis_debut_pp"])
    assert "rang du dernier appelé" in taux and "Pour un master" in taux and "candidatures" in taux
    assert "non la part de ceux qui en ont reçu une" in taux
    assert "reçu leur proposition dès l'ouverture" in part and "non la part de ceux qui l'ont acceptée" in part
    # M19 : plus de double négation sous « Ne dit pas : »
    assert not champs["taux_acces"]["ne_dit_pas"].lower().startswith("pas ")
